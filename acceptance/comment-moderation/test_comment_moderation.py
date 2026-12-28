"""comment-moderation capability acceptance test'leri (black-box).

Her testte kullanıcılar ve makaleler benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
MISSING_ID = 2147483647
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_BODIES = ".card:not(.comment-form) .card-block"
HIDDEN_LABEL = re.compile(r"\bGizli\b")
MODERATION_BUTTON = re.compile(r"^\s*(Gizle|Göster)\s*$")
FORBIDDEN = {"errors": {"comment": ["forbidden"]}}
COMMENT_NOT_FOUND = {"errors": {"comment": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
RACE_ROUNDS = 20
RACE_WORKERS = 3


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Makale gövdesi",
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _path(slug):
    return f"/api/articles/{slug}/comments"


def _hide_path(slug, comment_id):
    return f"{_path(slug)}/{comment_id}/hide"


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(_path(slug), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _scene(api, text="It takes a Jacobian"):
    """Yazarın makalesi ve başka bir kullanıcının yorumu."""
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    owner, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article["slug"], text)
    return {
        "author": author,
        "author_token": author_token,
        "owner": owner,
        "owner_token": owner_token,
        "slug": article["slug"],
        "comment": comment,
    }


def _hide(api, token, slug, comment_id):
    status, body = api.post(_hide_path(slug, comment_id), token=token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    return body["comment"]


def _hidden_scene(api, text="It takes a Jacobian"):
    """`_scene` ve yorum, makale yazarı tarafından gizlenmiş."""
    scene = _scene(api, text)
    _hide(api, scene["author_token"], scene["slug"], scene["comment"]["id"])
    return scene


def _comments(api, slug, token=None):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _ids(comments):
    return [comment["id"] for comment in comments]


def _find(comments, comment_id):
    """Listedeki yorum; yoksa boş dict."""
    return next((comment for comment in comments if comment["id"] == comment_id), {})


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _mark_page(page):
    """Sayfa yenilenirse kaybolan bir işaret bırakır."""
    page.evaluate("() => { window.__noReload = 1 }")


def _page_mark(page):
    return page.evaluate("() => window.__noReload")


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


# Yorumu gizleme ve yeniden açma


def test_author_hides_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-001")
    scene = _scene(api)
    created = scene["comment"]
    status, body = api.post(f"/api/profiles/{scene['owner']}/follow", token=scene["author_token"])
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    status, body = api.post(_hide_path(scene["slug"], created["id"]), token=scene["author_token"])
    assert status == 200  # AC-comment-moderation-001/1
    comment = body["comment"]
    assert comment["hidden"] is True  # AC-comment-moderation-001/2
    fields = ("id", "body", "createdAt", "updatedAt")
    assert {f: comment[f] for f in fields} == {f: created[f] for f in fields}  # AC-comment-moderation-001/3
    assert comment["author"]["following"] is True  # AC-comment-moderation-001/4


def test_hide_is_idempotent(api, record_property):
    record_property("wi", "AC-comment-moderation-002")
    scene = _hidden_scene(api)
    status, body = api.post(_hide_path(scene["slug"], scene["comment"]["id"]), token=scene["author_token"])
    assert status == 200  # AC-comment-moderation-002/1
    assert body["comment"]["hidden"] is True  # AC-comment-moderation-002/2


def test_author_unhides_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-003")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    status, body = api.delete(_hide_path(scene["slug"], comment_id), token=scene["author_token"])
    assert status == 200  # AC-comment-moderation-003/1
    assert body["comment"]["hidden"] is False  # AC-comment-moderation-003/2
    assert comment_id in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-003/3


def test_unhide_visible_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-004")
    scene = _scene(api)
    status, body = api.delete(_hide_path(scene["slug"], scene["comment"]["id"]), token=scene["author_token"])
    assert status == 200  # AC-comment-moderation-004/1
    assert body["comment"]["hidden"] is False  # AC-comment-moderation-004/2


# Gizleme isteklerinin kontrolleri


def test_hide_and_unhide_without_token(api, record_property):
    record_property("wi", "AC-comment-moderation-005")
    scene = _scene(api)
    comment_id = scene["comment"]["id"]
    path = _hide_path(scene["slug"], comment_id)
    post_status, post_body = api.post(path)
    delete_status, delete_body = api.delete(path)
    assert [post_status, delete_status] == [401, 401]  # AC-comment-moderation-005/1
    assert [post_body, delete_body] == [TOKEN_MISSING, TOKEN_MISSING]  # AC-comment-moderation-005/2
    assert comment_id in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-005/3


def test_comment_owner_cannot_hide_or_unhide(api, record_property):
    record_property("wi", "AC-comment-moderation-006")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    path = _hide_path(scene["slug"], comment_id)
    post_status, post_body = api.post(path, token=scene["owner_token"])
    delete_status, delete_body = api.delete(path, token=scene["owner_token"])
    assert [post_status, delete_status] == [403, 403]  # AC-comment-moderation-006/1
    assert [post_body, delete_body] == [FORBIDDEN, FORBIDDEN]  # AC-comment-moderation-006/2
    comments = _comments(api, scene["slug"], token=scene["author_token"])
    assert _find(comments, comment_id).get("hidden") is True  # AC-comment-moderation-006/3


def test_other_user_cannot_hide(api, record_property):
    record_property("wi", "AC-comment-moderation-007")
    scene = _scene(api)
    comment_id = scene["comment"]["id"]
    _, token = _register(api)
    status, body = api.post(_hide_path(scene["slug"], comment_id), token=token)
    assert status == 403  # AC-comment-moderation-007/1
    assert body == FORBIDDEN  # AC-comment-moderation-007/2
    assert comment_id in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-007/3


def test_hide_on_missing_article(api, record_property):
    record_property("wi", "AC-comment-moderation-008")
    _, token = _register(api)
    status, body = api.post(_hide_path("no-such-article", 1), token=token)
    assert status == 404  # AC-comment-moderation-008/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comment-moderation-008/2


def test_hide_missing_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-009")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    _, token = _register(api)
    numeric_status, numeric_body = api.post(_hide_path(article["slug"], MISSING_ID), token=token)
    text_status, text_body = api.post(_hide_path(article["slug"], "abc"), token=token)
    assert [numeric_status, text_status] == [404, 404]  # AC-comment-moderation-009/1
    assert [numeric_body, text_body] == [COMMENT_NOT_FOUND, COMMENT_NOT_FOUND]  # AC-comment-moderation-009/2


def test_hide_through_other_article(api, record_property):
    record_property("wi", "AC-comment-moderation-010")
    scene = _scene(api)
    comment_id = scene["comment"]["id"]
    article_b = _create_article(api, scene["author_token"])
    # Kontrol adımı: endpoint hiç yokken de 404 döner; önce A makalesi üzerinden çalıştığı doğrulanır.
    _hide(api, scene["author_token"], scene["slug"], comment_id)
    status, body = api.delete(_hide_path(scene["slug"], comment_id), token=scene["author_token"])
    assert status == 200, f"ön koşul: yorum yeniden açılamadı ({status}, {body})"
    status, _body = api.post(_hide_path(article_b["slug"], comment_id), token=scene["author_token"])
    assert status == 404  # AC-comment-moderation-010/1
    assert comment_id in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-010/2


# Comment cevabında hidden alanı


def test_new_comment_is_not_hidden(api, record_property):
    record_property("wi", "AC-comment-moderation-011")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    assert comment.get("hidden") is False  # AC-comment-moderation-011/1
    listed = _find(_comments(api, article["slug"]), comment["id"])
    assert listed.get("hidden") is False  # AC-comment-moderation-011/2


# Gizli yorumu görme ve silme


def test_visitor_does_not_get_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-012")
    scene = _scene(api, "açık")
    hidden = _create_comment(api, scene["owner_token"], scene["slug"], "gizli")
    _hide(api, scene["author_token"], scene["slug"], hidden["id"])
    anonymous_status, anonymous_body = api.get(_path(scene["slug"]))
    invalid_status, invalid_body = api.get(_path(scene["slug"]), token=INVALID_TOKEN)
    assert [anonymous_status, invalid_status] == [200, 200]  # AC-comment-moderation-012/1
    bodies = [[c["body"] for c in response["comments"]] for response in (anonymous_body, invalid_body)]
    assert bodies == [["açık"], ["açık"]]  # AC-comment-moderation-012/2


def test_other_user_does_not_get_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-013")
    scene = _hidden_scene(api)
    _, token = _register(api)
    comments = _comments(api, scene["slug"], token=token)
    assert scene["comment"]["id"] not in _ids(comments)  # AC-comment-moderation-013/1


def test_article_author_gets_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-014")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    comments = _comments(api, scene["slug"], token=scene["author_token"])
    assert comment_id in _ids(comments)  # AC-comment-moderation-014/1
    assert _find(comments, comment_id)["hidden"] is True  # AC-comment-moderation-014/2


def test_comment_owner_gets_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-015")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    comments = _comments(api, scene["slug"], token=scene["owner_token"])
    assert comment_id in _ids(comments)  # AC-comment-moderation-015/1
    assert _find(comments, comment_id)["hidden"] is True  # AC-comment-moderation-015/2


def test_owner_deletes_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-016")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    status, _body = api.delete(f"{_path(scene['slug'])}/{comment_id}", token=scene["owner_token"])
    assert status == 204  # AC-comment-moderation-016/1
    comments = _comments(api, scene["slug"], token=scene["author_token"])
    assert comment_id not in _ids(comments)  # AC-comment-moderation-016/2


def test_article_author_deletes_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-moderation-017")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    status, _body = api.delete(f"{_path(scene['slug'])}/{comment_id}", token=scene["author_token"])
    assert status == 204  # AC-comment-moderation-017/1
    comments = _comments(api, scene["slug"], token=scene["owner_token"])
    assert comment_id not in _ids(comments)  # AC-comment-moderation-017/2


# Makale sayfasında yorum moderasyonu


def test_author_hides_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comment-moderation-018")
    scene = _scene(api)
    comment_id = scene["comment"]["id"]
    _open_with_token(page, scene["author_token"], f"/article/{scene['slug']}")
    card = page.locator(COMMENT_CARDS)
    hide = _button(card, "Gizle")
    expect(hide).to_be_visible()
    _mark_page(page)
    with page.expect_response(
        lambda r: r.url.endswith(f"/comments/{comment_id}/hide") and r.request.method == "POST"
    ):
        hide.click()
    expect(card.get_by_text(HIDDEN_LABEL).first).to_be_visible()  # AC-comment-moderation-018/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(_button(card, "Göster")).to_be_visible()  # AC-comment-moderation-018/2
    expect(hide).to_have_count(0)
    assert comment_id not in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-018/3


def test_author_unhides_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comment-moderation-019")
    scene = _hidden_scene(api)
    comment_id = scene["comment"]["id"]
    _open_with_token(page, scene["author_token"], f"/article/{scene['slug']}")
    card = page.locator(COMMENT_CARDS)
    unhide = _button(card, "Göster")
    expect(unhide).to_be_visible()
    expect(card.get_by_text(HIDDEN_LABEL).first).to_be_visible()
    _mark_page(page)
    with page.expect_response(
        lambda r: r.url.endswith(f"/comments/{comment_id}/hide") and r.request.method == "DELETE"
    ):
        unhide.click()
    expect(card.get_by_text(HIDDEN_LABEL)).to_have_count(0)  # AC-comment-moderation-019/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(_button(card, "Gizle")).to_be_visible()  # AC-comment-moderation-019/2
    expect(unhide).to_have_count(0)
    assert comment_id in _ids(_comments(api, scene["slug"]))  # AC-comment-moderation-019/3


def test_comment_owner_sees_hidden_comment_on_page(page, api, record_property):
    record_property("wi", "AC-comment-moderation-020")
    scene = _hidden_scene(api)
    text = scene["comment"]["body"]
    _open_with_token(page, scene["owner_token"], f"/article/{scene['slug']}")
    # Kontrol adımı: oturum yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(page.locator(".navbar")).to_contain_text(scene["owner"])
    card = page.locator(COMMENT_CARDS)
    labelled = card.filter(has_text=text).filter(has=page.get_by_text(HIDDEN_LABEL))
    expect(labelled).to_be_visible()  # AC-comment-moderation-020/1
    expect(page.get_by_role("button", name=MODERATION_BUTTON)).to_have_count(0)  # AC-comment-moderation-020/2


def test_visitor_does_not_see_hidden_comment_on_page(page, api, record_property):
    record_property("wi", "AC-comment-moderation-021")
    scene = _scene(api, "açık")
    hidden = _create_comment(api, scene["owner_token"], scene["slug"], "gizli")
    _hide(api, scene["author_token"], scene["slug"], hidden["id"])
    page.goto(f"/article/{scene['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["açık"])  # AC-comment-moderation-021/1
    expect(page.get_by_role("button", name=MODERATION_BUTTON)).to_have_count(0)  # AC-comment-moderation-021/2


def test_hide_deleted_comment_shows_api_error(page, api, record_property):
    record_property("wi", "AC-comment-moderation-022")
    scene = _scene(api)
    comment_id = scene["comment"]["id"]
    _open_with_token(page, scene["author_token"], f"/article/{scene['slug']}")
    hide = _button(page.locator(COMMENT_CARDS), "Gizle")
    expect(hide).to_be_visible()
    status, body = api.delete(f"{_path(scene['slug'])}/{comment_id}", token=scene["owner_token"])
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"
    hide.click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Yorum bulunamadı\s*$"))).to_be_visible()  # AC-comment-moderation-022/1


# Gizleme sürerken silinen yorum


def _hide_while_deleting(api, token, path, delete):
    """`delete` sürerken `path` adresine art arda POST ve DELETE gönderir -> (silme cevabı, gizleme cevapları).

    Yarış penceresi dardır: tek bir istek çifti çoğu zaman çakışmaz. Bu yüzden silme cevabı gelene kadar
    birkaç thread istek göndermeye devam eder.
    """
    deleted = threading.Event()

    def send(offset):
        responses = []
        while not deleted.is_set():
            method = "POST" if (offset + len(responses)) % 2 == 0 else "DELETE"
            responses.append(api.call(method, path, token=token))
        return responses

    with ThreadPoolExecutor(max_workers=RACE_WORKERS) as pool:
        senders = [pool.submit(send, offset) for offset in range(RACE_WORKERS)]
        time.sleep(0.05)  # silme başladığında gizleme istekleri yolda olsun
        try:
            delete_response = delete()
        finally:
            deleted.set()
        responses = [response for sender in senders for response in sender.result()]
    return delete_response, responses


def test_comment_deleted_while_hiding(api, record_property):
    record_property("wi", "AC-comment-moderation-023")
    scene = _scene(api, "birinci")
    slug, author_token, owner_token = scene["slug"], scene["author_token"], scene["owner_token"]
    second = _create_comment(api, owner_token, slug, "ikinci")
    first = scene["comment"]
    responses, delete_statuses, remaining, others = [], [], [], []
    for number in range(RACE_ROUNDS):
        if number:
            first = _create_comment(api, owner_token, slug, "birinci")
        comment_path = f"{_path(slug)}/{first['id']}"
        (delete_status, _body), hide_responses = _hide_while_deleting(
            api, author_token, f"{comment_path}/hide", lambda: api.delete(comment_path, token=owner_token)
        )
        delete_statuses.append(delete_status)
        responses += hide_responses
        comments = _comments(api, slug, token=author_token)
        remaining += [comment_id for comment_id in _ids(comments) if comment_id == first["id"]]
        listed = _find(comments, second["id"])
        others.append((listed.get("body"), listed.get("hidden")))
    unexpected = [status for status, _body in responses if status not in (200, 404)]
    assert unexpected == []  # AC-comment-moderation-023/1
    wrong_bodies = [body for status, body in responses if status == 404 and body != COMMENT_NOT_FOUND]
    assert wrong_bodies == []  # AC-comment-moderation-023/2
    assert delete_statuses == [204] * RACE_ROUNDS  # AC-comment-moderation-023/3
    assert remaining == []  # AC-comment-moderation-023/4
    assert others == [("ikinci", second["hidden"])] * RACE_ROUNDS  # AC-comment-moderation-023/5


def test_comment_owner_account_deleted_while_hiding(api, record_property):
    record_property("wi", "AC-comment-moderation-024")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    responses, delete_statuses, remaining = [], [], []
    for _number in range(RACE_ROUNDS):
        _, owner_token = _register(api)
        comment_id = _create_comment(api, owner_token, slug)["id"]
        (delete_status, _body), hide_responses = _hide_while_deleting(
            api,
            author_token,
            _hide_path(slug, comment_id),
            lambda: api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, owner_token),
        )
        delete_statuses.append(delete_status)
        responses += hide_responses
        remaining += [i for i in _ids(_comments(api, slug, token=author_token)) if i == comment_id]
    unexpected = [status for status, _body in responses if status not in (200, 404)]
    assert unexpected == []  # AC-comment-moderation-024/1
    wrong_bodies = [body for status, body in responses if status == 404 and body != COMMENT_NOT_FOUND]
    assert wrong_bodies == []  # AC-comment-moderation-024/2
    assert delete_statuses == [204] * RACE_ROUNDS  # AC-comment-moderation-024/3
    assert remaining == []  # AC-comment-moderation-024/4
