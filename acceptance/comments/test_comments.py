"""comments capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import time
import uuid
from datetime import datetime
from urllib.parse import unquote_to_bytes
from xml.etree import ElementTree

from playwright.sync_api import expect

PASSWORD = "jakejake"
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}(:?\d{2})?)?$")
INVALID_TOKEN = "abc.def.ghi"
MISSING_ID = 2147483647
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_BODIES = ".card:not(.comment-form) .card-block"
COMMENT_INPUT = 'textarea[placeholder="Yorum yazın..."]'
EDITED_LABEL = re.compile(r"\bDüzenlendi\b")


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


def _author_with_article(api):
    """-> (yazarın username'i, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token)


def _path(slug):
    return f"/api/articles/{slug}/comments"


def _post_comment(api, token, slug, comment):
    return api.post(_path(slug), {"comment": comment}, token=token)


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = _post_comment(api, token, slug, {"body": text})
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _comments(api, slug):
    status, body = api.get(_path(slug))
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _ids(comments):
    return [comment["id"] for comment in comments]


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


def _post_button(page):
    return page.get_by_role("button", name="Yorum Gönder")


# Yorum ekleme


def test_add_comment(api, record_property):
    record_property("wi", "AC-comments-001")
    _, _, article = _author_with_article(api)
    username, token = _register(api)
    profile = {"bio": "I work at statefarm", "image": f"https://example.com/{username}.png"}
    status, body = api.put("/api/user", {"user": profile}, token=token)
    assert status == 200, f"ön koşul: bio ve image yazılamadı ({status}, {body})"
    status, body = _post_comment(api, token, article["slug"], {"body": "It takes a Jacobian"})
    assert status == 201  # AC-comments-001/1
    comment = body["comment"]
    assert type(comment["id"]) is int  # AC-comments-001/2
    assert comment["body"] == "It takes a Jacobian"  # AC-comments-001/3
    assert ISO_DATETIME.match(comment["createdAt"])  # AC-comments-001/4
    assert ISO_DATETIME.match(comment["updatedAt"])  # AC-comments-001/5
    author = comment["author"]
    assert author["username"] == username  # AC-comments-001/6
    assert author["bio"] == profile["bio"]  # AC-comments-001/7
    assert author["image"] == profile["image"]  # AC-comments-001/8
    assert author["following"] is False  # AC-comments-001/9


# Yorum ekleme kontrolleri


def test_blank_body(api, record_property):
    record_property("wi", "AC-comments-002")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": ""})
    assert status == 422  # AC-comments-002/1
    assert body == {"errors": {"body": ["can't be blank"]}}  # AC-comments-002/2
    assert _comments(api, article["slug"]) == []  # AC-comments-002/3


def test_missing_body(api, record_property):
    record_property("wi", "AC-comments-003")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {})
    assert status == 422  # AC-comments-003/1
    assert body == {"errors": {"body": ["can't be blank"]}}  # AC-comments-003/2


def test_non_string_body(api, record_property):
    record_property("wi", "AC-comments-004")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": 5})
    assert status == 422  # AC-comments-004/1
    assert body == {"errors": {"body": ["is invalid"]}}  # AC-comments-004/2


def test_add_without_token(api, record_property):
    record_property("wi", "AC-comments-005")
    _, _, article = _author_with_article(api)
    status, body = api.post(_path(article["slug"]), {"comment": {"body": "It takes a Jacobian"}})
    assert status == 401  # AC-comments-005/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comments-005/2
    assert _comments(api, article["slug"]) == []  # AC-comments-005/3


def test_add_to_missing_article(api, record_property):
    record_property("wi", "AC-comments-006")
    _, token = _register(api)
    status, body = _post_comment(api, token, "no-such-article", {"body": "x"})
    assert status == 404  # AC-comments-006/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-006/2


# Yorumları okuma


def test_list_without_session_newest_first(api, record_property):
    record_property("wi", "AC-comments-007")
    _, token, article = _author_with_article(api)
    other_article = _create_article(api, token)
    first = _create_comment(api, token, article["slug"], "ilk")
    second = _create_comment(api, token, article["slug"], "ikinci")
    _create_comment(api, token, other_article["slug"], "öteki")
    status, body = api.get(_path(article["slug"]))
    assert status == 200  # AC-comments-007/1
    assert [comment["body"] for comment in body["comments"]] == ["ikinci", "ilk"]  # AC-comments-007/2
    assert body["comments"] == [second, first]  # AC-comments-007/3


def test_article_without_comments(api, record_property):
    record_property("wi", "AC-comments-008")
    _, _, article = _author_with_article(api)
    status, body = api.get(_path(article["slug"]))
    assert status == 200  # AC-comments-008/1
    assert body == {"comments": []}  # AC-comments-008/2


def test_list_with_invalid_token(api, record_property):
    record_property("wi", "AC-comments-009")
    _, _, article = _author_with_article(api)
    status, _body = api.get(_path(article["slug"]), token=INVALID_TOKEN)
    assert status == 200  # AC-comments-009/1


def test_list_of_missing_article(api, record_property):
    record_property("wi", "AC-comments-010")
    status, body = api.get(_path("no-such-article"))
    assert status == 404  # AC-comments-010/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-010/2


# Yorum silme


def test_owner_deletes_comment(api, record_property):
    record_property("wi", "AC-comments-011")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}", token=token)
    assert status == 204  # AC-comments-011/1
    assert body is None  # AC-comments-011/2
    assert comment["id"] not in _ids(_comments(api, article["slug"]))  # AC-comments-011/3


def test_third_user_cannot_delete_others_comment(api, record_property):
    record_property("wi", "AC-comments-012")
    _, author_token, article = _author_with_article(api)
    _, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article["slug"])
    # Kontrol adımı: 403 satırı, makale yazarının silme yetkisi varken de üçüncü kullanıcıyı sınamalı.
    other = _create_comment(api, owner_token, article["slug"], "yazarın sileceği yorum")
    status, body = api.delete(_comment_path(article["slug"], other["id"]), token=author_token)
    assert status == 204, f"kontrol: makale yazarı yorumu silemedi ({status}, {body})"
    _, token = _register(api)
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}", token=token)
    assert status == 403  # AC-comments-012/1
    assert body == {"errors": {"comment": ["forbidden"]}}  # AC-comments-012/2
    assert comment["id"] in _ids(_comments(api, article["slug"]))  # AC-comments-012/3


def test_delete_missing_comment(api, record_property):
    record_property("wi", "AC-comments-013")
    _, token, article = _author_with_article(api)
    status, body = api.delete(f"{_path(article['slug'])}/{MISSING_ID}", token=token)
    assert status == 404  # AC-comments-013/1
    assert body == {"errors": {"comment": ["not found"]}}  # AC-comments-013/2


def test_delete_non_numeric_comment_id(api, record_property):
    record_property("wi", "AC-comments-014")
    _, token, article = _author_with_article(api)
    status, body = api.delete(f"{_path(article['slug'])}/abc", token=token)
    assert status == 404  # AC-comments-014/1
    assert body == {"errors": {"comment": ["not found"]}}  # AC-comments-014/2


def test_delete_comment_through_other_article(api, record_property):
    record_property("wi", "AC-comments-015")
    _, token, article_a = _author_with_article(api)
    article_b = _create_article(api, token)
    comment = _create_comment(api, token, article_a["slug"])
    status, _body = api.delete(f"{_path(article_b['slug'])}/{comment['id']}", token=token)
    assert status == 404  # AC-comments-015/1
    assert comment["id"] in _ids(_comments(api, article_a["slug"]))  # AC-comments-015/2


def test_delete_without_token(api, record_property):
    record_property("wi", "AC-comments-016")
    _, token, article = _author_with_article(api)
    comment = _create_comment(api, token, article["slug"])
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}")
    assert status == 401  # AC-comments-016/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comments-016/2
    assert comment["id"] in _ids(_comments(api, article["slug"]))  # AC-comments-016/3


def test_delete_on_missing_article(api, record_property):
    record_property("wi", "AC-comments-017")
    _, token = _register(api)
    status, body = api.delete(f"{_path('no-such-article')}/1", token=token)
    assert status == 404  # AC-comments-017/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-017/2


# Makale yazarının yorum silmesi


def test_article_author_deletes_others_comment(api, record_property):
    record_property("wi", "AC-comments-044")
    _, author_token, article = _author_with_article(api)
    _, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article["slug"])
    status, before = api.get("/api/notifications", token=author_token)
    assert status == 200 and before["notificationsCount"] == 1, f"ön koşul: yorum bildirimi yok ({status}, {before})"
    status, body = api.delete(_comment_path(article["slug"], comment["id"]), token=author_token)
    assert status == 204  # AC-comments-044/1
    assert body is None  # AC-comments-044/2
    status, listed = api.get(_path(article["slug"]), token=owner_token)
    assert status == 200, f"GET {_path(article['slug'])} başarısız ({status}, {listed})"
    assert comment["id"] not in _ids(listed["comments"])  # AC-comments-044/3
    status, after = api.get("/api/notifications", token=author_token)
    assert status == 200, f"bildirimler okunamadı ({status}, {after})"
    assert after["notificationsCount"] == 0  # AC-comments-044/4


def test_author_cannot_delete_comment_on_others_article(api, record_property):
    record_property("wi", "AC-comments-045")
    _, ali_token, article_a = _author_with_article(api)
    _, _, article_b = _author_with_article(api)
    _, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article_b["slug"])
    # Kontrol adımı: `ali` kendi makalesinde başkasının yorumunu silebiliyor; aşağıdaki ret bu yetkinin sınırıdır.
    own = _create_comment(api, owner_token, article_a["slug"])
    status, body = api.delete(_comment_path(article_a["slug"], own["id"]), token=ali_token)
    assert status == 204, f"kontrol: makale yazarı yorumu silemedi ({status}, {body})"
    status_a, _body = api.delete(_comment_path(article_a["slug"], comment["id"]), token=ali_token)
    status_b, _body = api.delete(_comment_path(article_b["slug"], comment["id"]), token=ali_token)
    assert status_a == 404  # AC-comments-045/1
    assert status_b == 403  # AC-comments-045/2
    assert comment["id"] in _ids(_comments(api, article_b["slug"]))  # AC-comments-045/3


# Makale silinince yorumların silinmesi


def test_delete_article_with_comments(api, record_property):
    record_property("wi", "AC-comments-018")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _create_comment(api, token, article["slug"])
    status, _body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204  # AC-comments-018/1
    assert api.get(_path(article["slug"]))[0] == 404  # AC-comments-018/2


# Makale sayfasında yorumları gösterme


def _svg_text(img):
    """`img` öğesinin SVG data URL'indeki `<text>` metni; `src` bir SVG data URL olana kadar bekler."""
    expect(img).to_have_attribute("src", re.compile(r"^data:image/svg\+xml"))
    header, data = img.get_attribute("src").split(",", 1)
    raw = base64.b64decode(data) if header.endswith(";base64") else unquote_to_bytes(data)
    texts = [el for el in ElementTree.fromstring(raw).iter() if el.tag.rsplit("}", 1)[-1] == "text"]
    assert len(texts) == 1, f"SVG'de tek bir <text> öğesi bekleniyordu: {raw!r}"
    return "".join(texts[0].itertext()).strip()


def test_visitor_sees_comments(page, api, record_property):
    record_property("wi", "AC-comments-019")
    _, _, article = _author_with_article(api)
    username, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    assert comment["author"]["image"] is None, "ön koşul: yorum sahibinin resmi olmamalı"
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_contain_text(comment["body"])  # AC-comments-019/1
    card = page.locator(COMMENT_CARDS)
    expect(card.get_by_text(username, exact=True).first).to_be_visible()  # AC-comments-019/2
    avatar = card.locator(".comment-author-img")
    assert _svg_text(avatar) == "J"  # AC-comments-019/3


def test_html_in_comment_does_not_run(page, api, record_property):
    record_property("wi", "AC-comments-020")
    _, token, article = _author_with_article(api)
    text = '<img src="x" onerror="window.__xss = 1">'
    _create_comment(api, token, article["slug"], text)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(text)  # AC-comments-020/1
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)  # `onerror` asenkron çalışır
    assert page.evaluate("() => typeof window.__xss") == "undefined"  # AC-comments-020/2


# Makale sayfasından yorum ekleme


def test_add_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-021")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    _mark_page(page)
    comment_input.fill("Harika yazı")
    _post_button(page).click()
    expect(page.locator(COMMENT_BODIES)).to_contain_text("Harika yazı")  # AC-comments-021/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(comment_input).to_have_value("")  # AC-comments-021/2
    assert "Harika yazı" in [c["body"] for c in _comments(api, article["slug"])]  # AC-comments-021/3


def test_empty_comment_shows_api_error(page, api, record_property):
    record_property("wi", "AC-comments-022")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(_post_button(page)).to_be_visible()
    _post_button(page).click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Metin boş bırakılamaz\s*$"))).to_be_visible()  # AC-comments-022/1
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-022/2


# Makale sayfasından yorum silme


def test_owner_deletes_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-023")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    _open_with_token(page, token, f"/article/{article['slug']}")
    trash = page.locator(f"{COMMENT_CARDS} .mod-options .ion-trash-a")
    expect(trash).to_be_visible()
    _mark_page(page)
    with page.expect_response(lambda r: r.url.endswith(f"/comments/{comment['id']}") and r.request.method == "DELETE"):
        trash.click()
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-023/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    assert comment["id"] not in _ids(_comments(api, article["slug"]))  # AC-comments-023/2


def test_third_user_sees_no_trash_icon(page, api, record_property):
    record_property("wi", "AC-comments-024")
    _, author_token, article = _author_with_article(api)
    _, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article["slug"])
    username, token = _register(api)
    path = f"/article/{article['slug']}"
    trash = page.locator(f"{COMMENT_CARDS} .ion-trash-a")
    # Kontrol adımı: aynı yorumda makale yazarı simgeyi görür; "bulunmaz" satırı boş yere geçmez.
    _open_with_token(page, author_token, path)
    expect(trash).to_be_visible()
    _open_with_token(page, token, path)
    # Kontrol adımı: yorum ve oturum yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(page.locator(COMMENT_BODIES)).to_contain_text(comment["body"])
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(trash).to_have_count(0)  # AC-comments-024/1


def test_article_author_deletes_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-046")
    _, author_token, article = _author_with_article(api)
    _, owner_token = _register(api)
    comment = _create_comment(api, owner_token, article["slug"])
    _open_with_token(page, author_token, f"/article/{article['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_contain_text(comment["body"])
    trash = page.locator(f"{COMMENT_CARDS} .mod-options .ion-trash-a")
    expect(trash).to_be_visible()
    _mark_page(page)
    with page.expect_response(lambda r: r.url.endswith(f"/comments/{comment['id']}") and r.request.method == "DELETE"):
        trash.click()
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-046/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    assert comment["id"] not in _ids(_comments(api, article["slug"]))  # AC-comments-046/2


# Oturumsuz ziyaretçiye yorum formu yerine linkler


def test_visitor_sees_login_and_register_links(page, api, record_property):
    record_property("wi", "AC-comments-025")
    _, _, article = _author_with_article(api)
    page.goto(f"/article/{article['slug']}")
    article_page = page.locator(".article-page")
    expect(article_page.locator('a[href="/login"]')).not_to_have_count(0)  # AC-comments-025/2
    expect(article_page.locator('a[href="/register"]')).not_to_have_count(0)  # AC-comments-025/3
    expect(page.locator(COMMENT_INPUT)).to_have_count(0)  # AC-comments-025/1


# Yorum düzenleme


def _comment_path(slug, comment_id):
    return f"{_path(slug)}/{comment_id}"


def _edit_comment(api, token, slug, comment_id, comment):
    return api.put(_comment_path(slug, comment_id), {"comment": comment}, token=token)


def _edited(api, token, slug, comment_id, text):
    """Ön koşul olarak yorumu düzenler -> güncel Comment."""
    status, body = _edit_comment(api, token, slug, comment_id, {"body": text})
    assert status == 200, f"ön koşul: yorum düzenlenemedi ({status}, {body})"
    return body["comment"]


def _comment_scene(api, text="ilk metin"):
    """Yazarın makalesi ve başka bir kullanıcının yorumu."""
    author, author_token, article = _author_with_article(api)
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


def _find(comments, comment_id):
    """Listedeki yorum; yoksa boş dict."""
    return next((comment for comment in comments if comment["id"] == comment_id), {})


def _listed_body(api, slug, comment_id):
    return _find(_comments(api, slug), comment_id).get("body")


def _instant(value):
    assert isinstance(value, str) and ISO_DATETIME.match(value), f"ISO 8601 tarih-saat değil: {value!r}"
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _tick():
    """Sonraki yazmanın anı, saniye hassasiyetinde bile öncekinden farklı olsun."""
    time.sleep(1.1)


def test_owner_edits_comment(api, record_property):
    record_property("wi", "AC-comments-026")
    scene = _comment_scene(api)
    slug, created = scene["slug"], scene["comment"]
    _tick()
    status, body = _edit_comment(api, scene["owner_token"], slug, created["id"], {"body": "  yeni metin  "})
    assert status == 200  # AC-comments-026/1
    comment = body["comment"]
    assert comment["body"] == "  yeni metin  "  # AC-comments-026/2
    assert _instant(comment.get("editedAt")) > _instant(comment["createdAt"])  # AC-comments-026/3
    assert comment["updatedAt"] == comment["editedAt"]  # AC-comments-026/4
    assert (comment["id"], comment["createdAt"]) == (created["id"], created["createdAt"])  # AC-comments-026/5
    assert _find(_comments(api, slug), created["id"]) == comment  # AC-comments-026/6


def test_second_edit_writes_latest_instant(api, record_property):
    record_property("wi", "AC-comments-027")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    _tick()
    first = _edited(api, scene["owner_token"], slug, comment_id, "birinci düzeltme")
    _tick()
    status, body = _edit_comment(api, scene["owner_token"], slug, comment_id, {"body": "ikinci düzeltme"})
    assert status == 200  # AC-comments-027/1
    assert _instant(body["comment"].get("editedAt")) > _instant(first.get("editedAt"))  # AC-comments-027/2


def test_save_with_same_text(api, record_property):
    record_property("wi", "AC-comments-028")
    scene = _comment_scene(api)
    created = scene["comment"]
    _tick()
    status, body = _edit_comment(api, scene["owner_token"], scene["slug"], created["id"], {"body": created["body"]})
    assert status == 200  # AC-comments-028/1
    comment = body["comment"]
    assert comment.get("editedAt", "alan yok") is None  # AC-comments-028/2
    assert comment["updatedAt"] == created["updatedAt"]  # AC-comments-028/3


def test_edit_keeps_order(api, record_property):
    record_property("wi", "AC-comments-029")
    scene = _comment_scene(api, "ilk")
    slug = scene["slug"]
    _create_comment(api, scene["owner_token"], slug, "ikinci")
    _tick()
    _edit_comment(api, scene["owner_token"], slug, scene["comment"]["id"], {"body": "ilk düzeltildi"})
    assert [c["body"] for c in _comments(api, slug)] == ["ikinci", "ilk düzeltildi"]  # AC-comments-029/1


def test_edit_hidden_comment(api, record_property):
    record_property("wi", "AC-comments-030")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    status, body = api.post(f"{_comment_path(slug, comment_id)}/hide", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    status, body = _edit_comment(api, scene["owner_token"], slug, comment_id, {"body": "gizliyken yeni metin"})
    assert status == 200  # AC-comments-030/1
    assert body["comment"]["hidden"] is True  # AC-comments-030/2
    assert comment_id not in _ids(_comments(api, slug))  # AC-comments-030/3


def test_edit_creates_no_notification(api, record_property):
    record_property("wi", "AC-comments-031")
    scene = _comment_scene(api)
    status, before = api.get("/api/notifications", token=scene["author_token"])
    assert status == 200, f"ön koşul: bildirimler okunamadı ({status}, {before})"
    _edited(api, scene["owner_token"], scene["slug"], scene["comment"]["id"], "düzeltilmiş metin")
    _status, after = api.get("/api/notifications", token=scene["author_token"])
    assert after["notificationsCount"] == before["notificationsCount"]  # AC-comments-031/1


# Yorum düzenleme kontrolleri


def test_edit_with_invalid_body(api, record_property):
    record_property("wi", "AC-comments-032")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    responses = [
        _edit_comment(api, scene["owner_token"], slug, comment_id, payload)
        for payload in ({"body": ""}, {}, {"body": 5})
    ]
    assert [status for status, _ in responses] == [422, 422, 422]  # AC-comments-032/1
    blank = {"errors": {"body": ["can't be blank"]}}
    assert [body for _, body in responses[:2]] == [blank, blank]  # AC-comments-032/2
    assert responses[2][1] == {"errors": {"body": ["is invalid"]}}  # AC-comments-032/3
    listed = _find(_comments(api, slug), comment_id)
    assert (listed.get("body"), listed.get("editedAt", "alan yok")) == ("ilk metin", None)  # AC-comments-032/4


def test_edit_without_token(api, record_property):
    record_property("wi", "AC-comments-033")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    status, body = api.put(_comment_path(slug, comment_id), {"comment": {"body": "yeni metin"}})
    assert status == 401  # AC-comments-033/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comments-033/2
    assert _listed_body(api, slug, comment_id) == "ilk metin"  # AC-comments-033/3


def test_article_author_cannot_edit_others_comment(api, record_property):
    record_property("wi", "AC-comments-034")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    status, body = _edit_comment(api, scene["author_token"], slug, comment_id, {"body": ""})
    assert status == 403  # AC-comments-034/1
    assert body == {"errors": {"comment": ["forbidden"]}}  # AC-comments-034/2
    assert _listed_body(api, slug, comment_id) == "ilk metin"  # AC-comments-034/3


def test_edit_missing_comment(api, record_property):
    record_property("wi", "AC-comments-035")
    _, token, article = _author_with_article(api)
    responses = [
        _edit_comment(api, token, article["slug"], comment_id, {"body": "yeni metin"})
        for comment_id in (MISSING_ID, "abc")
    ]
    assert [status for status, _ in responses] == [404, 404]  # AC-comments-035/1
    not_found = {"errors": {"comment": ["not found"]}}
    assert [body for _, body in responses] == [not_found, not_found]  # AC-comments-035/2


def test_edit_comment_through_other_article(api, record_property):
    record_property("wi", "AC-comments-036")
    _, token, article_a = _author_with_article(api)
    article_b = _create_article(api, token)
    comment = _create_comment(api, token, article_a["slug"], "ilk metin")
    status, body = _edit_comment(api, token, article_b["slug"], comment["id"], {"body": "yeni metin"})
    assert status == 404  # AC-comments-036/1
    assert body == {"errors": {"comment": ["not found"]}}  # AC-comments-036/2
    assert _listed_body(api, article_a["slug"], comment["id"]) == "ilk metin"  # AC-comments-036/3


def test_edit_on_missing_article(api, record_property):
    record_property("wi", "AC-comments-037")
    _, token = _register(api)
    status, body = _edit_comment(api, token, "no-such-article", 1, {"body": "yeni metin"})
    assert status == 404  # AC-comments-037/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-037/2


# Comment cevabında editedAt alanı


def test_new_comment_is_not_edited(api, record_property):
    record_property("wi", "AC-comments-038")
    _, token, article = _author_with_article(api)
    comment = _create_comment(api, token, article["slug"])
    assert comment.get("editedAt", "alan yok") is None  # AC-comments-038/1
    listed = _find(_comments(api, article["slug"]), comment["id"])
    assert listed.get("editedAt", "alan yok") is None  # AC-comments-038/2


# Makale sayfasından yorum düzenleme


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


def _open_editor(page, scene):
    """Yorum sahibi olarak makale sayfasını açıp `Düzenle` düğmesine basar -> yorum kartı."""
    _open_with_token(page, scene["owner_token"], f"/article/{scene['slug']}")
    card = page.locator(COMMENT_CARDS)
    edit = _button(card, "Düzenle")
    expect(edit).to_be_visible()
    _mark_page(page)
    edit.click()
    return card


def test_edit_button_only_for_owner(page, api, record_property):
    record_property("wi", "AC-comments-039")
    scene = _comment_scene(api)
    path = f"/article/{scene['slug']}"
    card = page.locator(COMMENT_CARDS)
    edit = _button(card, "Düzenle")

    _open_with_token(page, scene["owner_token"], path)
    expect(edit).to_be_visible()  # AC-comments-039/1

    _open_with_token(page, scene["author_token"], path)
    # Kontrol adımı: yorum ve oturum yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(page.locator(COMMENT_BODIES)).to_contain_text("ilk metin")
    expect(page.locator(".navbar")).to_contain_text(scene["author"])
    expect(edit).to_have_count(0)  # AC-comments-039/2

    page.evaluate("() => localStorage.clear()")
    page.goto(path)
    expect(page.locator(COMMENT_BODIES)).to_contain_text("ilk metin")
    expect(page.locator('.navbar a[href="/login"]')).to_be_visible()
    expect(edit).to_have_count(0)  # AC-comments-039/3


def test_edit_and_save_in_place(page, api, record_property):
    record_property("wi", "AC-comments-040")
    scene = _comment_scene(api)
    card = _open_editor(page, scene)
    textarea = card.locator("textarea")
    textarea.fill("düzeltilmiş metin")
    _button(card, "Kaydet").click()
    # Önce editörün kapanması beklenir: açıkken `textarea` içeriği de kartın metnine karışabilir.
    expect(textarea).to_have_count(0)  # AC-comments-040/2
    expect(page.locator(COMMENT_BODIES)).to_contain_text("düzeltilmiş metin")  # AC-comments-040/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(card.get_by_text(EDITED_LABEL).first).to_be_visible()  # AC-comments-040/3
    assert _listed_body(api, scene["slug"], scene["comment"]["id"]) == "düzeltilmiş metin"  # AC-comments-040/4


def test_cancel_edit(page, api, record_property):
    record_property("wi", "AC-comments-041")
    scene = _comment_scene(api)
    card = _open_editor(page, scene)
    textarea = card.locator("textarea")
    expect(textarea).to_have_value("ilk metin")
    textarea.fill("vazgeçilen değişiklik")
    _button(card, "Vazgeç").click()
    # Önce editörün kapanması beklenir: açıkken `textarea` içeriği de kartın metnine karışabilir.
    expect(textarea).to_have_count(0)
    expect(page.locator(COMMENT_BODIES)).to_contain_text("ilk metin")  # AC-comments-041/1
    expect(card.get_by_text(EDITED_LABEL)).to_have_count(0)  # AC-comments-041/2
    assert _listed_body(api, scene["slug"], scene["comment"]["id"]) == "ilk metin"  # AC-comments-041/3


def test_save_blank_text_shows_api_error(page, api, record_property):
    record_property("wi", "AC-comments-042")
    scene = _comment_scene(api)
    card = _open_editor(page, scene)
    textarea = card.locator("textarea")
    textarea.fill("")
    _button(card, "Kaydet").click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Metin boş bırakılamaz\s*$"))).to_be_visible()  # AC-comments-042/1
    # `textarea`, `Kaydet` ve `Vazgeç` aynı kartta birlikte aranır.
    editor = card.filter(has=page.locator("textarea")).filter(has=_button(page, "Kaydet"))
    expect(editor.filter(has=_button(page, "Vazgeç"))).to_be_visible()  # AC-comments-042/2
    assert _listed_body(api, scene["slug"], scene["comment"]["id"]) == "ilk metin"  # AC-comments-042/3


# Düzenlenmiş yorum işareti


def test_visitor_sees_edited_label(page, api, record_property):
    record_property("wi", "AC-comments-043")
    scene = _comment_scene(api, "değişecek yorum")
    slug = scene["slug"]
    _create_comment(api, scene["owner_token"], slug, "dokunulmamış yorum")
    _edited(api, scene["owner_token"], slug, scene["comment"]["id"], "sonradan düzeltilmiş yorum")
    page.goto(f"/article/{slug}")
    cards = page.locator(COMMENT_CARDS)
    edited_card = cards.filter(has_text="sonradan düzeltilmiş yorum")
    other_card = cards.filter(has_text="dokunulmamış yorum")
    expect(edited_card.get_by_text(EDITED_LABEL).first).to_be_visible()  # AC-comments-043/1
    expect(other_card).to_be_visible()
    expect(other_card.get_by_text(EDITED_LABEL)).to_have_count(0)  # AC-comments-043/2


# Makalede yorumları kapatma ve açma


def _lock_path(slug):
    return f"/api/articles/{slug}/comment-lock"


def _close_comments(api, token, slug):
    """Ön koşul olarak makaleyi yorumlara kapatır."""
    status, body = api.post(_lock_path(slug), token=token)
    assert status == 200, f"ön koşul: yorumlar kapatılamadı ({status}, {body})"


def _article(api, slug):
    status, body = api.get(f"/api/articles/{slug}")
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _comments_closed(api, slug):
    """`commentsClosed` alanı; alan yoksa "alan yok"."""
    return _article(api, slug).get("commentsClosed", "alan yok")


def _closed_value(body):
    """Cevaptaki `article.commentsClosed`; yoksa "alan yok"."""
    return ((body or {}).get("article") or {}).get("commentsClosed", "alan yok")


def test_author_closes_comments(api, record_property):
    record_property("wi", "AC-comments-047")
    _, token, article = _author_with_article(api)
    _tick()
    status, body = api.post(_lock_path(article["slug"]), token=token)
    assert status == 200  # AC-comments-047/1
    assert _closed_value(body) is True  # AC-comments-047/2
    locked = body["article"]
    assert (locked["createdAt"], locked["updatedAt"]) == (article["createdAt"], article["updatedAt"])  # AC-comments-047/3
    assert _comments_closed(api, article["slug"]) is True  # AC-comments-047/4


def test_author_reopens_comments(api, record_property):
    record_property("wi", "AC-comments-048")
    _, token, article = _author_with_article(api)
    _close_comments(api, token, article["slug"])
    status, body = api.delete(_lock_path(article["slug"]), token=token)
    assert status == 200  # AC-comments-048/1
    assert _closed_value(body) is False  # AC-comments-048/2
    _, other_token = _register(api)
    status, body = _post_comment(api, other_token, article["slug"], {"body": "x"})
    assert status == 201  # AC-comments-048/3


def test_repeated_close_and_open(api, record_property):
    record_property("wi", "AC-comments-049")
    _, token, article = _author_with_article(api)
    path = _lock_path(article["slug"])
    responses = [call(path, token=token) for call in (api.post, api.post, api.delete, api.delete)]
    assert [status for status, _ in responses] == [200, 200, 200, 200]  # AC-comments-049/1
    assert [_closed_value(body) for _, body in responses] == [True, True, False, False]  # AC-comments-049/2


# Yorum kapatma kontrolleri


def test_close_and_open_without_token(api, record_property):
    record_property("wi", "AC-comments-050")
    _, _, article = _author_with_article(api)
    path = _lock_path(article["slug"])
    responses = [api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401, 401]  # AC-comments-050/1
    missing = {"errors": {"token": ["is missing"]}}
    assert [body for _, body in responses] == [missing, missing]  # AC-comments-050/2
    assert _comments_closed(api, article["slug"]) is False  # AC-comments-050/3


def test_other_user_cannot_close_or_open(api, record_property):
    record_property("wi", "AC-comments-051")
    _, author_token, article = _author_with_article(api)
    _close_comments(api, author_token, article["slug"])
    _, other_token = _register(api)
    path = _lock_path(article["slug"])
    responses = [api.post(path, token=other_token), api.delete(path, token=other_token)]
    assert [status for status, _ in responses] == [403, 403]  # AC-comments-051/1
    forbidden = {"errors": {"article": ["forbidden"]}}
    assert [body for _, body in responses] == [forbidden, forbidden]  # AC-comments-051/2
    assert _comments_closed(api, article["slug"]) is True  # AC-comments-051/3


def test_close_missing_article_and_draft(api, record_property):
    record_property("wi", "AC-comments-052")
    _, token, article = _author_with_article(api)
    fields = {"title": f"Taslak {uuid.uuid4().hex[:10]}", "description": "d", "body": "b", "draft": True}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201 and body["article"].get("draft") is True, f"ön koşul: taslak oluşmadı ({status}, {body})"
    draft = body["article"]
    # Kontrol adımı: endpoint yayımlanmış makalede çalışıyor; aşağıdaki 404 adresin hiç olmamasından gelmiyor.
    _close_comments(api, token, article["slug"])
    responses = [api.post(_lock_path(slug), token=token) for slug in (draft["slug"], "no-such-article")]
    assert [status for status, _ in responses] == [404, 404]  # AC-comments-052/1
    not_found = {"errors": {"article": ["not found"]}}
    assert [body for _, body in responses] == [not_found, not_found]  # AC-comments-052/2


# Kapalı makaleye yorum eklenememesi


def test_comment_on_closed_article(api, record_property):
    record_property("wi", "AC-comments-053")
    _, author_token, article = _author_with_article(api)
    _close_comments(api, author_token, article["slug"])
    _, other_token = _register(api)
    responses = [
        _post_comment(api, token, article["slug"], {"body": "x"}) for token in (other_token, author_token)
    ]
    assert [status for status, _ in responses] == [403, 403]  # AC-comments-053/1
    closed = {"errors": {"comments": ["closed"]}}
    assert [body for _, body in responses] == [closed, closed]  # AC-comments-053/2
    assert _comments(api, article["slug"]) == []  # AC-comments-053/3


def test_check_order_on_closed_article(api, record_property):
    record_property("wi", "AC-comments-054")
    _, author_token, article = _author_with_article(api)
    _close_comments(api, author_token, article["slug"])
    _, token = _register(api)
    first_status, _body = api.post(_path(article["slug"]), {"comment": {"body": ""}})
    second_status, second_body = _post_comment(api, token, article["slug"], {"body": ""})
    assert first_status == 401  # AC-comments-054/1
    assert second_status == 403  # AC-comments-054/2
    assert second_body == {"errors": {"comments": ["closed"]}}  # AC-comments-054/3


# Kapalı makalede mevcut yorumlar


def _closed_scene(api, text="ilk metin"):
    """Başka bir kullanıcının yorum yaptığı, sonradan yorumlara kapatılan makale."""
    scene = _comment_scene(api, text)
    _close_comments(api, scene["author_token"], scene["slug"])
    return scene


def test_existing_comments_remain(api, record_property):
    record_property("wi", "AC-comments-055")
    scene = _closed_scene(api)
    status, body = api.get(_path(scene["slug"]))
    assert status == 200  # AC-comments-055/1
    assert scene["comment"]["id"] in _ids(body["comments"])  # AC-comments-055/2


def test_manage_comment_on_closed_article(api, record_property):
    record_property("wi", "AC-comments-056")
    scene = _closed_scene(api)
    path = _comment_path(scene["slug"], scene["comment"]["id"])
    status, _body = _edit_comment(api, scene["owner_token"], scene["slug"], scene["comment"]["id"], {"body": "yeni"})
    assert status == 200  # AC-comments-056/1
    status, _body = api.post(f"{path}/hide", token=scene["author_token"])
    assert status == 200  # AC-comments-056/2
    status, _body = api.delete(path, token=scene["owner_token"])
    assert status == 204  # AC-comments-056/3


# Article cevabında commentsClosed alanı


def test_new_article_is_open(api, record_property):
    record_property("wi", "AC-comments-057")
    username, _, article = _author_with_article(api)
    assert article.get("commentsClosed", "alan yok") is False  # AC-comments-057/1
    status, body = api.get(f"/api/articles?author={username}")
    assert status == 200, f"makale listesi okunamadı ({status}, {body})"
    assert body["articles"][0].get("commentsClosed", "alan yok") is False  # AC-comments-057/2


# Makale sayfasından yorumları kapatma


CLOSED_TEXT = "Yorumlar kapalı"


def _close_button(page):
    return page.get_by_role("button", name="Yorumları Kapat")


def _open_button(page):
    return page.get_by_role("button", name="Yorumları Aç")


def _open_menu(page):
    page.get_by_role("button", name="Diğer işlemler").click()


def _closed_notice(page):
    return page.locator(".article-page").get_by_text(CLOSED_TEXT)


def test_author_closes_comments_from_page(page, api, record_property):
    record_property("wi", "AC-comments-058")
    _, token, article = _author_with_article(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(page.locator(COMMENT_INPUT)).to_be_visible()
    _open_menu(page)
    expect(_close_button(page).first).to_be_visible()
    _mark_page(page)
    _close_button(page).first.click()
    expect(_closed_notice(page).first).to_be_visible()  # AC-comments-058/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(page.locator(COMMENT_INPUT)).to_have_count(0)  # AC-comments-058/2
    _open_menu(page)
    expect(_open_button(page).first).to_be_visible()  # AC-comments-058/3
    expect(_close_button(page)).to_have_count(0)
    assert _comments_closed(api, article["slug"]) is True  # AC-comments-058/4


def test_author_opens_comments_from_page(page, api, record_property):
    record_property("wi", "AC-comments-059")
    _, token, article = _author_with_article(api)
    _close_comments(api, token, article["slug"])
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(_closed_notice(page).first).to_be_visible()
    _open_menu(page)
    expect(_open_button(page).first).to_be_visible()
    _mark_page(page)
    _open_button(page).first.click()
    expect(page.locator(COMMENT_INPUT)).to_be_visible()  # AC-comments-059/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(_closed_notice(page)).to_have_count(0)  # AC-comments-059/2
    assert _comments_closed(api, article["slug"]) is False  # AC-comments-059/3


def test_others_see_no_lock_buttons(page, api, record_property):
    record_property("wi", "AC-comments-060")
    _, author_token, article = _author_with_article(api)
    username, token = _register(api)
    path = f"/article/{article['slug']}"
    close_counts, open_counts = [], []

    # Oturumsuz ziyaretçi: sayfa yüklenmeden sayılırsa "bulunmaz" satırları boş yere geçerdi.
    page.goto(path)
    expect(page.locator('.article-page a[href="/register"]').first).to_be_visible()
    page.wait_for_load_state("networkidle")
    close_counts.append(_close_button(page).count())
    open_counts.append(_open_button(page).count())

    _open_with_token(page, token, path)
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(page.locator(COMMENT_INPUT)).to_be_visible()
    page.wait_for_load_state("networkidle")
    close_counts.append(_close_button(page).count())
    open_counts.append(_open_button(page).count())

    # Kontrol adımı: aynı makalede yazar düğmeyi görür; "bulunmaz" satırları boş yere geçmez.
    _open_with_token(page, author_token, path)
    _open_menu(page)
    expect(_close_button(page).first).to_be_visible()

    assert close_counts == [0, 0]  # AC-comments-060/1
    assert open_counts == [0, 0]  # AC-comments-060/2


# Kapalı makalenin sayfası


def test_read_closed_article(page, api, record_property):
    record_property("wi", "AC-comments-061")
    scene = _closed_scene(api, "kapanmadan önceki yorum")
    username, token = _register(api)
    path = f"/article/{scene['slug']}"
    article_page = page.locator(".article-page")
    links = article_page.locator('p:has(a[href="/login"]), p:has(a[href="/register"])')
    # Önce oturumsuz ziyaretçi, sonra yazar olmayan kullanıcı.
    for session_token in (None, token):
        if session_token is None:
            page.goto(path)
        else:
            _open_with_token(page, session_token, path)
            expect(page.locator(".navbar")).to_contain_text(username)
        expect(_closed_notice(page).first).to_be_visible()  # AC-comments-061/1
        expect(page.locator(COMMENT_BODIES)).to_contain_text("kapanmadan önceki yorum")  # AC-comments-061/4
        page.wait_for_load_state("networkidle")
        expect(page.locator(COMMENT_INPUT)).to_have_count(0)  # AC-comments-061/2
        expect(links).to_have_count(0)  # AC-comments-061/3


def test_comment_after_closed_while_page_open(page, api, record_property):
    record_property("wi", "AC-comments-062")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    _close_comments(api, author_token, article["slug"])
    comment_input.fill("geç kaldım")
    _post_button(page).click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Yorumlar kapalı\s*$"))).to_be_visible()  # AC-comments-062/1
    expect(comment_input).to_have_value("geç kaldım")  # AC-comments-062/2
    assert "geç kaldım" not in [c["body"] for c in _comments(api, article["slug"])]  # AC-comments-062/3


# Yorumda link, kalın ve eğik yazı


REPLY_BODIES = ".card.comment-reply .card-block"


def _open_comment(page, api, text):
    """Metni `text` olan tek yorumlu makalenin sayfasını oturumsuz açar -> yorumun metin alanı."""
    _, token, article = _author_with_article(api)
    _create_comment(api, token, article["slug"], text)
    page.goto(f"/article/{article['slug']}")
    body = page.locator(COMMENT_BODIES)
    expect(body).to_be_visible()
    return body


def _link(body, href):
    """Metin alanındaki, `href` değeri tam olarak verilen link."""
    return body.locator(f'a[href="{href}"]')


def test_written_url_is_a_link(page, api, record_property):
    record_property("wi", "AC-comments-071")
    body = _open_comment(page, api, "Kaynak: https://example.com/yazi.")
    url = "https://example.com/yazi"
    expect(_link(body, url)).to_have_text(url)  # AC-comments-071/1
    expect(body).to_have_text("Kaynak: https://example.com/yazi.")  # AC-comments-071/2


def test_named_link(page, api, record_property):
    record_property("wi", "AC-comments-072")
    body = _open_comment(page, api, "[belge](https://example.com/docs) burada")
    expect(_link(body, "https://example.com/docs")).to_have_text("belge")  # AC-comments-072/1
    expect(body).to_have_text("belge burada")  # AC-comments-072/2


def test_unsafe_address_is_not_a_link(page, api, record_property):
    record_property("wi", "AC-comments-073")
    body = _open_comment(page, api, "[tıkla](javascript:window.__xss=1) ve [bak](data:text/html,x)")
    # Metin satırı önce beklenir: biçimli gösterim çizilmeden "bulunmaz" satırı boş yere geçerdi.
    expect(body).to_have_text("tıkla ve bak")  # AC-comments-073/2
    expect(body.locator("a")).to_have_count(0)  # AC-comments-073/1


def test_underscore_inside_address_is_kept(page, api, record_property):
    record_property("wi", "AC-comments-074")
    url = "https://example.com/_ilk_/son_hali"
    body = _open_comment(page, api, f"{url} ve dosya_adi_son")
    expect(_link(body, url)).to_have_text(url)  # AC-comments-074/1
    expect(body).to_contain_text("dosya_adi_son")  # AC-comments-074/2
    expect(body.locator("em")).to_have_count(0)  # AC-comments-074/3


def test_long_link_does_not_overflow_on_phone(page, api, record_property):
    record_property("wi", "AC-comments-075")
    url = "https://example.com/" + "a" * 300
    page.set_viewport_size({"width": 360, "height": 740})
    body = _open_comment(page, api, url)
    link = _link(body, url)
    expect(link).to_be_visible()
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"sayfa yana {overflow}px taşıyor"  # AC-comments-075/1
    card_box, link_box = page.locator(COMMENT_CARDS).bounding_box(), link.bounding_box()
    left, right = card_box["x"] - 1, card_box["x"] + card_box["width"] + 1
    assert left <= link_box["x"] and link_box["x"] + link_box["width"] <= right  # AC-comments-075/2


def test_address_is_shown_undecoded(page, api, record_property):
    record_property("wi", "AC-comments-082")
    body = _open_comment(page, api, "https://example.com/%73ayfa")
    expect(body.locator("a")).to_have_text("https://example.com/%73ayfa")  # AC-comments-082/1


def test_send_bold_and_italic_comment(page, api, record_property):
    record_property("wi", "AC-comments-076")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    _mark_page(page)
    text = "**bir** __iki__ *üç* _dört_"
    comment_input.fill(text)
    _post_button(page).click()
    body = page.locator(COMMENT_BODIES)
    expect(body.locator("strong")).to_have_text(["bir", "iki"])  # AC-comments-076/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(body.locator("em")).to_have_text(["üç", "dört"])  # AC-comments-076/2
    expect(body).to_have_text("bir iki üç dört")  # AC-comments-076/3
    assert [c["body"] for c in _comments(api, article["slug"])] == [text]  # AC-comments-076/4


def test_editor_shows_written_text(page, api, record_property):
    record_property("wi", "AC-comments-077")
    scene = _comment_scene(api, "**eski**")
    card = _open_editor(page, scene)
    textarea = card.locator("textarea")
    expect(textarea).to_have_value("**eski**")  # AC-comments-077/1
    textarea.fill("*yeni*")
    _button(card, "Kaydet").click()
    expect(textarea).to_have_count(0)
    expect(page.locator(COMMENT_BODIES).locator("em")).to_have_text("yeni")  # AC-comments-077/2
    assert _page_mark(page) == 1, "sayfa yenilendi"


def test_reply_is_formatted(page, api, record_property):
    record_property("wi", "AC-comments-078")
    scene = _comment_scene(api)
    slug = scene["slug"]
    status, body = api.post(
        f"{_comment_path(slug, scene['comment']['id'])}/replies",
        {"comment": {"body": "**evet** https://example.com/a"}},
        token=scene["author_token"],
    )
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    page.goto(f"/article/{slug}")
    reply = page.locator(REPLY_BODIES)
    expect(reply).to_be_visible()
    expect(reply.locator("strong")).to_have_text("evet")  # AC-comments-078/1
    expect(_link(reply, "https://example.com/a")).to_have_count(1)  # AC-comments-078/2


# Yorumda başka biçim yoktur


def test_other_markdown_stays_plain(page, api, record_property):
    record_property("wi", "AC-comments-079")
    lines = ["# Başlık", "- madde", "> alıntı", "~~çizik~~", "`kod`"]
    body = _open_comment(page, api, "\n".join(lines))
    in_order = re.compile(".*".join(re.escape(line) for line in lines), re.DOTALL)
    expect(body).to_have_text(in_order)  # AC-comments-079/1
    expect(body.locator("h1, ul, blockquote, del, s, code")).to_have_count(0)  # AC-comments-079/2


def test_image_syntax_shows_no_image(page, api, record_property):
    record_property("wi", "AC-comments-080")
    url = "https://example.com/kedi.png"
    body = _open_comment(page, api, f"![kedi]({url})")
    # Link satırı önce beklenir: biçimli gösterim çizilmeden "bulunmaz" satırı boş yere geçerdi.
    expect(_link(body, url)).to_have_text("kedi")  # AC-comments-080/2
    expect(body.locator("img")).to_have_count(0)  # AC-comments-080/1


def test_marks_that_are_not_formatting(page, api, record_property):
    record_property("wi", "AC-comments-081")
    body = _open_comment(page, api, r"2 * 3 * 4, **yarım, \*yıldız\*, www.example.com, notlar.md")
    expect(body).to_have_text("2 * 3 * 4, **yarım, *yıldız*, www.example.com, notlar.md")  # AC-comments-081/1
    expect(body.locator("a, strong, em")).to_have_count(0)  # AC-comments-081/2


# En çok beğenilen yorumun üstte gösterilmesi


def _liked_by(api, slug, comment, count=1):
    """Ön koşul olarak yorumu `count` ayrı kullanıcıya beğendirir."""
    for _ in range(count):
        _, token = _register(api)
        status, body = api.post(f"{_comment_path(slug, comment['id'])}/like", token=token)
        assert status == 200, f"ön koşul: yorum beğenilemedi ({status}, {body})"


def _create_reply(api, token, slug, comment_id, text):
    status, body = api.post(f"{_comment_path(slug, comment_id)}/replies", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    return body["comment"]


def _ranking_scene(api, *texts):
    """Yazarın makalesine başka bir kullanıcının sırayla yazdığı yorumlar."""
    author, author_token, article = _author_with_article(api)
    _, owner_token = _register(api)
    slug = article["slug"]
    comments = {text: _create_comment(api, owner_token, slug, text) for text in texts}
    return {
        "author": author,
        "author_token": author_token,
        "owner_token": owner_token,
        "slug": slug,
        "comments": comments,
    }


def test_most_liked_comment_is_first(page, api, record_property):
    record_property("wi", "AC-comments-063")
    scene = _ranking_scene(api, "eski", "orta", "yeni")
    slug, comments = scene["slug"], scene["comments"]
    _liked_by(api, slug, comments["eski"], 2)
    _liked_by(api, slug, comments["orta"])
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["eski", "yeni", "orta"])  # AC-comments-063/1


def test_newest_comment_wins_like_tie(page, api, record_property):
    record_property("wi", "AC-comments-064")
    scene = _ranking_scene(api, "ilk", "ikinci", "üçüncü")
    slug, comments = scene["slug"], scene["comments"]
    _liked_by(api, slug, comments["ilk"])
    _liked_by(api, slug, comments["ikinci"])
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["ikinci", "üçüncü", "ilk"])  # AC-comments-064/1


def test_replies_move_with_top_comment(page, api, record_property):
    record_property("wi", "AC-comments-065")
    scene = _ranking_scene(api, "ilk", "ikinci")
    slug, first = scene["slug"], scene["comments"]["ilk"]
    for text in ("cevap1", "cevap2"):
        _create_reply(api, scene["owner_token"], slug, first["id"], text)
    _liked_by(api, slug, first)
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["ilk", "cevap1", "cevap2", "ikinci"])  # AC-comments-065/1


def test_liked_reply_stays_under_parent(page, api, record_property):
    record_property("wi", "AC-comments-066")
    scene = _ranking_scene(api, "ilk", "ikinci", "üçüncü")
    slug, comments = scene["slug"], scene["comments"]
    reply = _create_reply(api, scene["owner_token"], slug, comments["ikinci"]["id"], "cevap")
    _liked_by(api, slug, reply, 2)
    _liked_by(api, slug, comments["ilk"])
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["ilk", "üçüncü", "ikinci", "cevap"])  # AC-comments-066/1


def test_hidden_comment_is_not_moved_to_top(page, api, record_property):
    record_property("wi", "AC-comments-067")
    scene = _ranking_scene(api, "ilk", "ikinci")
    slug, first = scene["slug"], scene["comments"]["ilk"]
    _liked_by(api, slug, first)
    status, body = api.post(f"{_comment_path(slug, first['id'])}/hide", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    _open_with_token(page, scene["author_token"], f"/article/{slug}")
    expect(page.locator(".navbar")).to_contain_text(scene["author"])
    # Gizli yorumun kartında `Gizli` yazısı da bulunur; metinler kart içinde aranır.
    in_order = [re.compile("ikinci"), re.compile("ilk")]
    expect(page.locator(COMMENT_BODIES)).to_have_text(in_order)  # AC-comments-067/1


def test_new_comment_goes_below_top_comment(page, api, record_property):
    record_property("wi", "AC-comments-068")
    scene = _ranking_scene(api, "eski", "yeni")
    slug = scene["slug"]
    _liked_by(api, slug, scene["comments"]["eski"])
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{slug}")
    bodies = page.locator(COMMENT_BODIES)
    expect(bodies).to_have_count(2)
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    _mark_page(page)
    comment_input.fill("taze")
    _post_button(page).click()
    expect(bodies).to_have_text(["eski", "taze", "yeni"])  # AC-comments-068/1
    assert _page_mark(page) == 1, "sayfa yenilendi"


def test_like_reorders_only_after_reload(page, api, record_property):
    record_property("wi", "AC-comments-069")
    scene = _ranking_scene(api, "ilk", "ikinci")
    username, token = _register(api)
    _open_with_token(page, token, f"/article/{scene['slug']}")
    expect(page.locator(".navbar")).to_contain_text(username)
    bodies = page.locator(COMMENT_BODIES)
    expect(bodies).to_have_count(2)
    first_body = page.locator(".card-block", has_text=re.compile(r"^\s*ilk\s*$"))
    card = page.locator(COMMENT_CARDS).filter(has=first_body)
    like = _button(card, "Yorumu beğen (0)")
    expect(like).to_be_visible()
    with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/like")) as response:
        like.click()
    assert response.value.status == 200, f"beğeni kaydedilemedi ({response.value.status})"
    expect(_button(card, "Yorum beğenisini geri al (1)")).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(bodies).to_have_text(["ikinci", "ilk"])  # AC-comments-069/1
    page.reload()
    expect(bodies).to_have_text(["ilk", "ikinci"])  # AC-comments-069/2


def test_orphan_reply_can_be_top_comment(page, api, record_property):
    record_property("wi", "AC-comments-070")
    scene = _ranking_scene(api, "ilk")
    slug, first = scene["slug"], scene["comments"]["ilk"]
    reply = _create_reply(api, scene["owner_token"], slug, first["id"], "cevap")
    _create_comment(api, scene["owner_token"], slug, "ikinci")
    _liked_by(api, slug, reply)
    status, body = api.delete(_comment_path(slug, first["id"]), token=scene["owner_token"])
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["cevap", "ikinci"])  # AC-comments-070/1


# Yorum uzunluk sınırı

TOO_LONG_ERROR = {"errors": {"body": ["is too long (maximum is 5000 characters)"]}}
TOO_LONG_TEXT = "Metin en fazla 5000 karakter olabilir"
REPLY_INPUT = 'textarea[placeholder="Cevap yazın..."]'


def test_comment_of_exactly_5000_characters(api, record_property):
    record_property("wi", "AC-comments-083")
    _, token, article = _author_with_article(api)
    text = "a" * 5000
    status, body = _post_comment(api, token, article["slug"], {"body": text})
    assert status == 201  # AC-comments-083/1
    assert body["comment"]["body"] == text  # AC-comments-083/2


def test_comment_of_5001_characters(api, record_property):
    record_property("wi", "AC-comments-084")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": "a" * 5001})
    assert status == 422  # AC-comments-084/1
    assert body == TOO_LONG_ERROR  # AC-comments-084/2
    assert _comments(api, article["slug"]) == []  # AC-comments-084/3


def test_length_counts_code_points_and_whitespace(api, record_property):
    record_property("wi", "AC-comments-085")
    _, token, article = _author_with_article(api)
    first_status, first_body = _post_comment(api, token, article["slug"], {"body": "😀" * 5000})
    second_status, second_body = _post_comment(api, token, article["slug"], {"body": " " + "a" * 4999 + "\n"})
    assert first_status == 201, first_body  # AC-comments-085/1
    assert second_status == 422  # AC-comments-085/2
    assert second_body == TOO_LONG_ERROR  # AC-comments-085/3


def test_reply_length_limit(api, record_property):
    record_property("wi", "AC-comments-086")
    scene = _comment_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    path = f"{_comment_path(slug, comment_id)}/replies"
    token = scene["author_token"]
    first_status, first_body = api.post(path, {"comment": {"body": "a" * 5001}}, token=token)
    second_status, second_body = api.post(path, {"comment": {"body": "a" * 5000}}, token=token)
    assert first_status == 422  # AC-comments-086/1
    assert first_body == TOO_LONG_ERROR  # AC-comments-086/2
    assert second_status == 201, second_body  # AC-comments-086/3
    replies = [c for c in _comments(api, slug) if c.get("parentId") == comment_id]
    assert len(replies) == 1  # AC-comments-086/4


def test_edit_length_limit(api, record_property):
    record_property("wi", "AC-comments-087")
    scene = _comment_scene(api, "kısa")
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    status, body = _edit_comment(api, scene["owner_token"], slug, comment_id, {"body": "a" * 5001})
    assert status == 422  # AC-comments-087/1
    assert body == TOO_LONG_ERROR  # AC-comments-087/2
    listed = _find(_comments(api, slug), comment_id)
    assert (listed.get("body"), listed.get("editedAt", "alan yok")) == ("kısa", None)  # AC-comments-087/3
    status, body = _edit_comment(api, scene["owner_token"], slug, comment_id, {"body": "a" * 5000})
    assert status == 200, body  # AC-comments-087/4


def test_long_profane_comment_gets_length_error(api, record_property):
    record_property("wi", "AC-comments-088")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": "shit " + "a" * 5000})
    assert status == 422  # AC-comments-088/1
    assert body == TOO_LONG_ERROR  # AC-comments-088/2


# Uzunluk hatasının makale sayfasında gösterilmesi


def _too_long_errors(page):
    """`Metin en fazla 5000 karakter olabilir` yazan `.error-messages` listesi."""
    return page.locator(".error-messages").filter(has_text=TOO_LONG_TEXT)


def _ten_comment_page(page, api):
    """On yorumlu makaleyi 360x740 ekranda, yorumların sahibi olarak açar -> (scene, en alttaki yorum kartı)."""
    scene = _comment_scene(api, "en eski yorum")
    for number in range(2, 11):
        _create_comment(api, scene["owner_token"], scene["slug"], f"sonraki yorum {number}")
    page.set_viewport_size({"width": 360, "height": 740})
    _open_with_token(page, scene["owner_token"], f"/article/{scene['slug']}")
    cards = page.locator(COMMENT_CARDS)
    expect(cards).to_have_count(10)
    bottom = cards.last
    expect(bottom).to_contain_text("en eski yorum")
    return scene, bottom


def test_long_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-089")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    text = "a" * 5001
    comment_input.fill(text)
    _post_button(page).click()
    expect(_too_long_errors(page)).to_be_visible()  # AC-comments-089/1
    expect(comment_input).to_have_value(text)  # AC-comments-089/2
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-089/3


def test_long_reply_to_bottom_comment_shows_error_in_view(page, api, record_property):
    record_property("wi", "AC-comments-090")
    _, bottom = _ten_comment_page(page, api)
    _button(bottom, "Cevapla").click()
    form = page.locator(".reply-form")
    reply_input = form.locator(REPLY_INPUT)
    text = "a" * 5001
    reply_input.fill(text)
    _button(form, "Cevabı Gönder").click()
    expect(_too_long_errors(page)).to_be_in_viewport(ratio=0.99)  # AC-comments-090/1
    expect(reply_input).to_have_value(text)  # AC-comments-090/2


def test_long_edit_of_bottom_comment_shows_error_in_view(page, api, record_property):
    record_property("wi", "AC-comments-091")
    scene, bottom = _ten_comment_page(page, api)
    _button(bottom, "Düzenle").click()
    textarea = bottom.locator("textarea")
    text = "a" * 5001
    textarea.fill(text)
    _button(bottom, "Kaydet").click()
    expect(_too_long_errors(page)).to_be_in_viewport(ratio=0.99)  # AC-comments-091/1
    expect(textarea).to_have_value(text)  # AC-comments-091/2
    assert _listed_body(api, scene["slug"], scene["comment"]["id"]) == "en eski yorum"  # AC-comments-091/3
