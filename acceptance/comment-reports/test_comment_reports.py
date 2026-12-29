"""comment-reports capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları her testte benzersiz bir son ekle üretilir; testler birbirinin
verisine dayanmaz.
"""
import json
import re
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import expect

PASSWORD = "jakejake"
FORBIDDEN = {"errors": {"comment": ["forbidden"]}}
NOT_FOUND = {"errors": {"comment": ["not found"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ALREADY_EXISTS = {"errors": {"report": ["already exists"]}}
BLANK = {"errors": {"reason": ["can't be blank"]}}
INVALID = {"errors": {"reason": ["is invalid"]}}
NO_REPORTS = {"reports": []}
COMMENT_CARDS = ".card:not(.comment-form)"
REASON_NAMES = ("Hakaret", "Taciz", "Spam", "Diğer")
REPORT_BUTTON = "Şikâyet Et"
REPORTED_TEXT = "Şikâyet edildi"
DISMISS_BUTTON = "Şikâyeti Kapat"
REPORT_LINE = re.compile(r"^\s*Şikâyet:")
RACE_ROUNDS = 20
PHONE = {"width": 360, "height": 740}


# API yardımcıları


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{uuid.uuid4().hex[:10]}"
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


def _comments_path(slug):
    return f"/api/articles/{slug}/comments"


def _comment_path(slug, comment_id):
    return f"{_comments_path(slug)}/{comment_id}"


def _reports_path(slug, comment_id):
    return f"{_comment_path(slug, comment_id)}/reports"


def _list_path(slug):
    return f"/api/articles/{slug}/comment-reports"


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(_comments_path(slug), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _scene(api, text="It takes a Jacobian"):
    """Yazarın makalesi, `ali` kullanıcısının yorumu ve şikâyet edecek `veli`."""
    author, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token)["slug"]
    ali, ali_token = _register(api, "ali")
    comment = _create_comment(api, ali_token, slug, text)
    veli, veli_token = _register(api, "veli")
    return {
        "author": author,
        "author_token": author_token,
        "slug": slug,
        "ali": ali,
        "ali_token": ali_token,
        "veli": veli,
        "veli_token": veli_token,
        "id": comment["id"],
    }


def _report(api, token, slug, comment_id, reason="insult"):
    """`(status, gövde)` döner."""
    return api.post(_reports_path(slug, comment_id), {"report": {"reason": reason}}, token=token)


def _reported(api, token, slug, comment_id, reason="insult"):
    """Ön koşul olarak yorumu şikâyet eder."""
    status, body = _report(api, token, slug, comment_id, reason)
    assert status == 201, f"ön koşul: yorum şikâyet edilemedi ({status}, {body})"


def _report_list(api, token, slug):
    status, body = api.get(_list_path(slug), token=token)
    assert status == 200, f"GET {_list_path(slug)} başarısız ({status}, {body})"
    return body


def _reasons(report_list, comment_id):
    """Listede yorumun `reasons` alanı; yorum listede yoksa `None`."""
    return next((item["reasons"] for item in report_list["reports"] if item["commentId"] == comment_id), None)


def _comments(api, slug, token=None):
    status, body = api.get(_comments_path(slug), token=token)
    assert status == 200, f"GET {_comments_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _reported_field(api, slug, comment_id, token=None):
    """Yorum listesindeki `reported` alanı; alan ya da yorum yoksa "alan yok"."""
    comment = next((c for c in _comments(api, slug, token) if c["id"] == comment_id), {})
    return comment.get("reported", "alan yok")


def _hide(api, token, slug, comment_id):
    status, body = api.post(f"{_comment_path(slug, comment_id)}/hide", token=token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp verilen adresi açar ve oturumun yüklenmesini bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _mark_page(page):
    """Sayfa yenilenirse kaybolan bir işaret bırakır."""
    page.evaluate("() => { window.__noReload = 1 }")


def _page_mark(page):
    return page.evaluate("() => window.__noReload")


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


def _card(page, text):
    """Metni tam olarak `text` olan yorum kartı."""
    body = page.locator(".card-block", has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))
    return page.locator(COMMENT_CARDS).filter(has=body)


def _option(card, name):
    """Neden seçeneği: etiketli girdi (radio) ya da düğme."""
    return (
        card.get_by_label(name, exact=True)
        .or_(card.get_by_role("radio", name=name, exact=True))
        .or_(card.get_by_role("button", name=name, exact=True))
    )


def _loaded_card(page, text):
    """Kart ve sayfanın bütün istekleri yüklenene kadar bekler; "bulunmaz" satırları boş yere geçmez."""
    card = _card(page, text)
    expect(card).to_be_visible()
    page.wait_for_load_state("networkidle")
    return card


# Yorumu şikâyet etme


def test_report_others_comment(api, record_property):
    record_property("wi", "AC-comment-reports-001")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    status, body = _report(api, scene["veli_token"], slug, comment_id)
    assert status == 201  # AC-comment-reports-001/1
    assert body == {"report": {"reason": "insult"}}  # AC-comment-reports-001/2
    assert _reported_field(api, slug, comment_id, scene["veli_token"]) is True  # AC-comment-reports-001/3
    others = (scene["ali_token"], scene["author_token"], None)
    seen = [_reported_field(api, slug, comment_id, token) for token in others]
    assert seen == [False, False, False]  # AC-comment-reports-001/4


def test_report_other_reasons_and_reply(api, record_property):
    record_property("wi", "AC-comment-reports-002")
    scene = _scene(api, "birinci")
    slug = scene["slug"]
    second = _create_comment(api, scene["ali_token"], slug, "ikinci")
    _, other_token = _register(api, "ayse")
    status, body = api.post(
        f"{_comment_path(slug, scene['id'])}/replies", {"comment": {"body": "cevap"}}, token=other_token
    )
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    targets = (scene["id"], second["id"], body["comment"]["id"])
    statuses = [
        _report(api, scene["veli_token"], slug, comment_id, reason)[0]
        for comment_id, reason in zip(targets, ("harassment", "spam", "other"))
    ]
    assert statuses == [201, 201, 201]  # AC-comment-reports-002/1


# Aynı yorum ikinci kez şikâyet edilemez


def test_second_report_is_rejected(api, record_property):
    record_property("wi", "AC-comment-reports-003")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id, "insult")
    status, body = _report(api, scene["veli_token"], slug, comment_id, "spam")
    assert status == 422  # AC-comment-reports-003/1
    assert body == ALREADY_EXISTS  # AC-comment-reports-003/2
    listed = _report_list(api, scene["author_token"], slug)
    assert _reasons(listed, comment_id) == {"insult": 1}  # AC-comment-reports-003/3


def test_concurrent_reports(api, record_property):
    record_property("wi", "AC-comment-reports-004")
    scene = _scene(api)
    slug, token = scene["slug"], scene["veli_token"]
    comment_ids, statuses = [], []
    # Tek bir istek çifti çoğu zaman çakışmaz; her turda yeni bir yorum için iki istek birlikte gönderilir.
    with ThreadPoolExecutor(max_workers=2) as pool:
        for number in range(RACE_ROUNDS):
            comment_id = _create_comment(api, scene["ali_token"], slug, f"yorum {number}")["id"]
            barrier = threading.Barrier(2)

            def send(target=comment_id, gate=barrier):
                gate.wait(timeout=10)
                return _report(api, token, slug, target)[0]

            futures = [pool.submit(send) for _ in range(2)]
            comment_ids.append(comment_id)
            statuses.append(sorted(future.result() for future in futures))
    assert statuses == [[201, 422]] * RACE_ROUNDS  # AC-comment-reports-004/1
    listed = _report_list(api, scene["author_token"], slug)
    reasons = [_reasons(listed, comment_id) for comment_id in comment_ids]
    assert reasons == [{"insult": 1}] * RACE_ROUNDS  # AC-comment-reports-004/2


# Şikâyet nedeni doğrulaması


def test_missing_and_invalid_reason(api, record_property):
    record_property("wi", "AC-comment-reports-005")
    scene = _scene(api)
    path = _reports_path(scene["slug"], scene["id"])
    payloads = (
        {},
        {"report": {"reason": ""}},
        {"report": {"reason": "Insult"}},
        {"report": {"reason": "  "}},
        {"report": {"reason": 5}},
    )
    responses = [api.post(path, payload, token=scene["veli_token"]) for payload in payloads]
    assert [status for status, _ in responses] == [422] * 5  # AC-comment-reports-005/1
    assert [body for _, body in responses[:2]] == [BLANK, BLANK]  # AC-comment-reports-005/2
    assert [body for _, body in responses[2:]] == [INVALID, INVALID, INVALID]  # AC-comment-reports-005/3
    assert _report_list(api, scene["author_token"], scene["slug"]) == NO_REPORTS  # AC-comment-reports-005/4


# Kimin neyi şikâyet edebileceği


def test_report_without_token(api, record_property):
    record_property("wi", "AC-comment-reports-006")
    scene = _scene(api)
    status, body = api.post(_reports_path(scene["slug"], scene["id"]), {"report": {"reason": "insult"}})
    assert status == 401  # AC-comment-reports-006/1
    assert body == TOKEN_MISSING  # AC-comment-reports-006/2


def test_owner_and_author_cannot_report(api, record_property):
    record_property("wi", "AC-comment-reports-007")
    scene = _scene(api)
    responses = [
        _report(api, token, scene["slug"], scene["id"]) for token in (scene["ali_token"], scene["author_token"])
    ]
    assert [status for status, _ in responses] == [403, 403]  # AC-comment-reports-007/1
    assert [body for _, body in responses] == [FORBIDDEN, FORBIDDEN]  # AC-comment-reports-007/2
    assert _report_list(api, scene["author_token"], scene["slug"]) == NO_REPORTS  # AC-comment-reports-007/3


def test_report_missing_comment_or_article(api, record_property):
    record_property("wi", "AC-comment-reports-008")
    scene = _scene(api)
    article_b = _create_article(api, scene["author_token"])
    token = scene["veli_token"]
    first_two = [
        _report(api, token, article_b["slug"], scene["id"]),
        _report(api, token, scene["slug"], "abc"),
    ]
    third = _report(api, token, "no-such-article", scene["id"])
    assert first_two == [(404, NOT_FOUND), (404, NOT_FOUND)]  # AC-comment-reports-008/1
    assert third == (404, ARTICLE_NOT_FOUND)  # AC-comment-reports-008/2


def test_report_invisible_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-reports-009")
    scene = _scene(api)
    _hide(api, scene["author_token"], scene["slug"], scene["id"])
    status, body = _report(api, scene["veli_token"], scene["slug"], scene["id"])
    assert status == 404  # AC-comment-reports-009/1
    assert body == NOT_FOUND  # AC-comment-reports-009/2


def test_report_on_closed_article_while_blocked(api, record_property):
    record_property("wi", "AC-comment-reports-010")
    scene = _scene(api)
    status, body = api.post(f"/api/articles/{scene['slug']}/comment-lock", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorumlar kapatılamadı ({status}, {body})"
    status, body = api.post(f"/api/profiles/{scene['veli']}/block", token=scene["author_token"])
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"
    status, _body = _report(api, scene["veli_token"], scene["slug"], scene["id"])
    assert status == 201  # AC-comment-reports-010/1


# Makale yazarının şikâyetleri görmesi


def test_author_sees_anonymous_reports(api, record_property):
    record_property("wi", "AC-comment-reports-011")
    scene = _scene(api, "birinci")
    slug, comment_id = scene["slug"], scene["id"]
    _create_comment(api, scene["ali_token"], slug, "ikinci")
    second, second_token = _register(api, "ayse")
    third, third_token = _register(api, "okur")
    _reported(api, scene["veli_token"], slug, comment_id, "insult")
    _reported(api, second_token, slug, comment_id, "insult")
    _reported(api, third_token, slug, comment_id, "spam")
    status, body = api.get(_list_path(slug), token=scene["author_token"])
    assert status == 200  # AC-comment-reports-011/1
    assert body == {"reports": [{"commentId": comment_id, "reasons": {"insult": 2, "spam": 1}}]}  # AC-comment-reports-011/2
    text = json.dumps(body, ensure_ascii=False)
    assert [name for name in (scene["veli"], second, third) if name in text] == []  # AC-comment-reports-011/3


# Şikâyeti kapatma


def test_author_dismisses_reports(api, record_property):
    record_property("wi", "AC-comment-reports-012")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id)
    path = _reports_path(slug, comment_id)
    statuses = [api.delete(path, token=scene["author_token"])[0] for _ in range(2)]
    assert statuses == [204, 204]  # AC-comment-reports-012/1
    assert _report_list(api, scene["author_token"], slug) == NO_REPORTS  # AC-comment-reports-012/2
    assert comment_id in [comment["id"] for comment in _comments(api, slug)]  # AC-comment-reports-012/3


def test_report_after_dismissal(api, record_property):
    record_property("wi", "AC-comment-reports-013")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id, "insult")
    status, body = api.delete(_reports_path(slug, comment_id), token=scene["author_token"])
    assert status == 204, f"ön koşul: şikâyet kapatılamadı ({status}, {body})"
    _, ayse_token = _register(api, "ayse")
    veli_status, _body = _report(api, scene["veli_token"], slug, comment_id, "spam")
    ayse_status, _body = _report(api, ayse_token, slug, comment_id, "spam")
    assert veli_status == 422  # AC-comment-reports-013/1
    assert ayse_status == 201  # AC-comment-reports-013/2
    listed = _report_list(api, scene["author_token"], slug)
    assert _reasons(listed, comment_id) == {"spam": 1}  # AC-comment-reports-013/3


# Şikâyetleri yalnızca makale yazarı yönetir


def test_only_author_manages_reports(api, record_property):
    record_property("wi", "AC-comment-reports-014")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id)

    def list_and_dismiss(token):
        return [api.get(_list_path(slug), token=token), api.delete(_reports_path(slug, comment_id), token=token)]

    anonymous = list_and_dismiss(None)
    others = list_and_dismiss(scene["ali_token"]) + list_and_dismiss(scene["veli_token"])
    assert [status for status, _ in anonymous] == [401, 401]  # AC-comment-reports-014/1
    assert others == [(403, FORBIDDEN)] * 4  # AC-comment-reports-014/2
    listed = _report_list(api, scene["author_token"], slug)
    assert _reasons(listed, comment_id) is not None  # AC-comment-reports-014/3


def test_manage_reports_of_missing_article_or_comment(api, record_property):
    record_property("wi", "AC-comment-reports-015")
    _, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token)["slug"]
    first = api.get(_list_path("no-such-article"), token=author_token)
    second = api.delete(_reports_path(slug, "abc"), token=author_token)
    assert first == (404, ARTICLE_NOT_FOUND)  # AC-comment-reports-015/1
    assert second == (404, NOT_FOUND)  # AC-comment-reports-015/2


# Şikâyetlerin ömrü


def test_delete_reported_comment(api, record_property):
    record_property("wi", "AC-comment-reports-016")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id)
    status, _body = api.delete(_comment_path(slug, comment_id), token=scene["author_token"])
    assert status == 204  # AC-comment-reports-016/1
    assert _report_list(api, scene["author_token"], slug) == NO_REPORTS  # AC-comment-reports-016/2


def test_reporter_account_deleted(api, record_property):
    record_property("wi", "AC-comment-reports-017")
    scene = _scene(api)
    _reported(api, scene["veli_token"], scene["slug"], scene["id"])
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, scene["veli_token"])
    assert status == 204  # AC-comment-reports-017/1
    assert _report_list(api, scene["author_token"], scene["slug"]) == NO_REPORTS  # AC-comment-reports-017/2


def test_edit_and_hide_keep_reports(api, record_property):
    record_property("wi", "AC-comment-reports-018")
    scene = _scene(api)
    slug, comment_id = scene["slug"], scene["id"]
    _reported(api, scene["veli_token"], slug, comment_id, "insult")
    status, body = api.put(
        _comment_path(slug, comment_id), {"comment": {"body": "yeni metin"}}, token=scene["ali_token"]
    )
    assert status == 200, f"ön koşul: yorum düzenlenemedi ({status}, {body})"
    _hide(api, scene["author_token"], slug, comment_id)
    listed = _report_list(api, scene["author_token"], slug)
    assert _reasons(listed, comment_id) == {"insult": 1}  # AC-comment-reports-018/1


# Sayfadan şikâyet etme


def test_report_from_page(page, api, record_property):
    record_property("wi", "AC-comment-reports-019")
    scene = _scene(api, "şikâyet edilecek yorum")
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "şikâyet edilecek yorum")
    _mark_page(page)
    _button(card, REPORT_BUTTON).click()
    _option(card, "Hakaret").click()
    _button(card, "Gönder").click()
    reported = card.get_by_text(REPORTED_TEXT, exact=True)
    expect(reported).to_be_visible()  # AC-comment-reports-019/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(_button(card, REPORT_BUTTON)).to_have_count(0)  # AC-comment-reports-019/2
    page.reload()
    expect(reported).to_be_visible()  # AC-comment-reports-019/3


def test_cannot_send_without_reason_and_can_cancel(page, api, record_property):
    record_property("wi", "AC-comment-reports-020")
    scene = _scene(api, "vazgeçilecek yorum")
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "vazgeçilecek yorum")
    _button(card, REPORT_BUTTON).click()
    expect(_button(card, "Gönder")).to_be_disabled()  # AC-comment-reports-020/1
    _button(card, "Vazgeç").click()
    for name in REASON_NAMES:
        expect(_option(card, name)).to_be_hidden()
    expect(_button(card, REPORT_BUTTON)).to_be_visible()  # AC-comment-reports-020/2
    assert _report_list(api, scene["author_token"], scene["slug"]) == NO_REPORTS  # AC-comment-reports-020/3


def test_no_report_button_for_author_owner_and_visitor(page, api, record_property):
    record_property("wi", "AC-comment-reports-021")
    scene = _scene(api, "düğmesiz yorum")
    path = f"/article/{scene['slug']}"
    counts = []
    page.goto(path)
    counts.append(_button(_loaded_card(page, "düğmesiz yorum"), REPORT_BUTTON).count())
    for username, token in ((scene["author"], scene["author_token"]), (scene["ali"], scene["ali_token"])):
        _open_as(page, username, token, path)
        counts.append(_button(_loaded_card(page, "düğmesiz yorum"), REPORT_BUTTON).count())
    assert counts == [0, 0, 0]  # AC-comment-reports-021/1


def test_already_reported_elsewhere(page, api, record_property):
    record_property("wi", "AC-comment-reports-022")
    scene = _scene(api, "başka yerde şikâyet edilen yorum")
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "başka yerde şikâyet edilen yorum")
    expect(_button(card, REPORT_BUTTON)).to_be_visible()
    _reported(api, scene["veli_token"], scene["slug"], scene["id"])
    _button(card, REPORT_BUTTON).click()
    _option(card, "Hakaret").click()
    _button(card, "Gönder").click()
    error = page.locator(".error-messages li").filter(
        has_text=re.compile(r"^\s*Bu yorumu zaten şikâyet ettiniz\s*$")
    )
    expect(error).to_be_visible()  # AC-comment-reports-022/1


# Sayfada şikâyetleri yönetme


def test_author_sees_reports_on_page(page, api, record_property):
    record_property("wi", "AC-comment-reports-023")
    scene = _scene(api, "çok şikâyet edilen yorum")
    second, second_token = _register(api, "ayse")
    third, third_token = _register(api, "okur")
    for token, reason in ((scene["veli_token"], "insult"), (second_token, "insult"), (third_token, "spam")):
        _reported(api, token, scene["slug"], scene["id"], reason)
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    card = _card(page, "çok şikâyet edilen yorum")
    expect(card.get_by_text("Şikâyet: Hakaret (2), Spam (1)")).to_be_visible()
    expect(_button(card, DISMISS_BUTTON)).to_be_visible()  # AC-comment-reports-023/1
    text = card.inner_text()
    assert [name for name in (scene["veli"], second, third) if name in text] == []  # AC-comment-reports-023/2


def test_others_do_not_see_reports_on_page(page, api, record_property):
    record_property("wi", "AC-comment-reports-024")
    scene = _scene(api, "gizlice şikâyet edilen yorum")
    _reported(api, scene["veli_token"], scene["slug"], scene["id"])
    path = f"/article/{scene['slug']}"
    lines, buttons = [], []

    def look():
        _loaded_card(page, "gizlice şikâyet edilen yorum")
        lines.append(page.get_by_text(REPORT_LINE).count())
        buttons.append(_button(page, DISMISS_BUTTON).count())

    page.goto(path)
    look()
    _open_as(page, scene["ali"], scene["ali_token"], path)
    look()
    assert lines == [0, 0]  # AC-comment-reports-024/1
    assert buttons == [0, 0]  # AC-comment-reports-024/2


def test_author_dismisses_from_page(page, api, record_property):
    record_property("wi", "AC-comment-reports-025")
    scene = _scene(api, "şikâyeti kapatılacak yorum")
    _reported(api, scene["veli_token"], scene["slug"], scene["id"])
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    card = _card(page, "şikâyeti kapatılacak yorum")
    line = card.get_by_text(REPORT_LINE)
    dismiss = _button(card, DISMISS_BUTTON)
    expect(line).to_be_visible()
    _mark_page(page)
    dismiss.click()
    expect(line).to_have_count(0)
    expect(dismiss).to_have_count(0)  # AC-comment-reports-025/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    page.wait_for_load_state("networkidle")
    expect(card).to_be_visible()  # AC-comment-reports-025/2


def test_author_deletes_reported_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comment-reports-026")
    scene = _scene(api, "silinecek yorum")
    _reported(api, scene["veli_token"], scene["slug"], scene["id"])
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    card = _card(page, "silinecek yorum")
    expect(card.get_by_text(REPORT_LINE)).to_be_visible()
    _mark_page(page)
    with page.expect_response(
        lambda r: r.url.endswith(f"/comments/{scene['id']}") and r.request.method == "DELETE"
    ):
        card.locator(".ion-trash-a").click()
    expect(card).to_have_count(0)  # AC-comment-reports-026/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    assert _report_list(api, scene["author_token"], scene["slug"]) == NO_REPORTS  # AC-comment-reports-026/2


def _outside_comment_section(page, locators):
    """Yorum bölümünün (yorum formu ve kartlarını kaplayan alan) ya da ekran genişliğinin dışına taşan öğeler."""
    boxes = [card.bounding_box() for card in page.locator(".card").all()]
    left = max(0, min(box["x"] for box in boxes))
    right = min(PHONE["width"], max(box["x"] + box["width"] for box in boxes))
    top = min(box["y"] for box in boxes)
    bottom = max(box["y"] + box["height"] for box in boxes)
    outside = []
    for name, locator in locators.items():
        box = locator.bounding_box()
        inside = (
            box["x"] >= left - 1
            and box["x"] + box["width"] <= right + 1
            and box["y"] >= top - 1
            and box["y"] + box["height"] <= bottom + 1
        )
        if not inside:
            outside.append((name, box))
    return outside


def test_report_form_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-comment-reports-027")
    scene = _scene(api, "telefonda şikâyet edilecek yorum")
    # Oturum geniş ekranda açılır: 900 px'ten dar ekranda menüde username yerine `Profil` yazar, makalede menü yoktur.
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    page.set_viewport_size(PHONE)
    card = _card(page, "telefonda şikâyet edilecek yorum")
    _button(card, REPORT_BUTTON).click()
    items = {name: _option(card, name) for name in REASON_NAMES}
    items.update({name: _button(card, name) for name in ("Gönder", "Vazgeç")})
    for locator in items.values():
        expect(locator).to_be_visible()
    assert _outside_comment_section(page, items) == []  # AC-comment-reports-027/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-comment-reports-027/2
