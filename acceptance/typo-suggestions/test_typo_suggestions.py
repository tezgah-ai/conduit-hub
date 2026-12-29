"""typo-suggestions capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları ile yazar her testte benzersiz bir son ekle üretilir; testler
birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
ORIGINAL = "Herkez geldi."
CORRECTION = "Herkes geldi."
NOTIFICATION_KINDS = ("follow", "comment", "reply", "mention", "favorite", "article")
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
BLOCKED = {"errors": {"suggestion": ["blocked"]}}
FORBIDDEN = {"errors": {"suggestion": ["forbidden"]}}
NOT_FOUND = {"errors": {"suggestion": ["not found"]}}
ALREADY_EXISTS = {"errors": {"suggestion": ["already exists"]}}
ALREADY_ANSWERED = {"errors": {"suggestion": ["already answered"]}}
BOTH_BLANK = {"errors": {"original": ["can't be blank"], "correction": ["can't be blank"]}}
BLANK_AND_INVALID = {"errors": {"original": ["can't be blank"], "correction": ["is invalid"]}}
TOO_LONG = {"errors": {"original": ["is too long (maximum is 1000 characters)"]}}
SAME_AS_ORIGINAL = {"errors": {"correction": ["is the same as original"]}}
STATUS_INVALID = {"errors": {"status": ["is invalid"]}}
OPEN_BUTTON = "Yazım Hatası Bildir"
SEND_BUTTON = "Gönder"
SENT_TEXT = "Öneriniz yazara gönderildi"
FIXED_BUTTON = "Düzelttim"
DECLINED_BUTTON = "Gerek yok"
ANSWERED_FIXED = "Cevabınız: Düzelttim"
ORIGINAL_FIELD = 'textarea[name="original"]'
CORRECTION_FIELD = 'textarea[name="correction"]'
PHONE = {"width": 360, "height": 740}


# API yardımcıları


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Herkez geldi. Yanlız kaldık.",
        **overrides,
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _scene(api):
    """Yazarın yayımlanmış makalesi ve yazar olmayan `ali`."""
    author, author_token = _register(api, "yazar")
    article = _create_article(api, author_token)
    ali, ali_token = _register(api, "ali")
    return {
        "author": author,
        "author_token": author_token,
        "slug": article["slug"],
        "title": article["title"],
        "ali": ali,
        "ali_token": ali_token,
    }


def _path(slug):
    return f"/api/articles/{slug}/suggestions"


def _payload(original=ORIGINAL, correction=CORRECTION):
    return {"suggestion": {"original": original, "correction": correction}}


def _send(api, token, slug, original=ORIGINAL, correction=CORRECTION):
    """`(status, gövde)` döner."""
    return api.post(_path(slug), _payload(original, correction), token=token)


def _sent(api, token, slug, original=ORIGINAL, correction=CORRECTION):
    """Ön koşul olarak öneri gönderir -> `suggestion`."""
    status, body = _send(api, token, slug, original, correction)
    assert status == 201, f"ön koşul: öneri gönderilemedi ({status}, {body})"
    return body["suggestion"]


def _answer(api, token, slug, suggestion_id, value):
    """`(status, gövde)` döner."""
    return api.put(f"{_path(slug)}/{suggestion_id}", {"suggestion": {"status": value}}, token=token)


def _answered(api, token, slug, suggestion_id, value):
    """Ön koşul olarak öneriyi cevaplar."""
    status, body = _answer(api, token, slug, suggestion_id, value)
    assert status == 200, f"ön koşul: öneri cevaplanamadı ({status}, {body})"


def _list(api, token, slug):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _article(api, token, slug):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp verilen adresi açar ve oturumun yüklenmesini bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler; "bulunmaz" satırları boş yere geçmez."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _error(page, text):
    return page.locator(".error-messages li").filter(has_text=_exact(text))


def _open_form(page):
    _button(page, OPEN_BUTTON).click()
    expect(page.locator(ORIGINAL_FIELD)).to_be_visible()


# Yazım önerisi gönderme


def test_send_suggestion(api, record_property):
    record_property("wi", "AC-typo-suggestions-001")
    scene = _scene(api)
    status, body = _send(api, scene["ali_token"], scene["slug"], f"  {ORIGINAL}  ", CORRECTION)
    assert status == 201  # AC-typo-suggestions-001/1
    suggestion = body["suggestion"]
    assert suggestion["original"] == ORIGINAL  # AC-typo-suggestions-001/2
    assert suggestion["correction"] == CORRECTION  # AC-typo-suggestions-001/3
    assert suggestion["status"] == "pending"  # AC-typo-suggestions-001/4
    assert suggestion["sender"]["username"] == scene["ali"]  # AC-typo-suggestions-001/5


def test_send_on_article_with_closed_comments(api, record_property):
    record_property("wi", "AC-typo-suggestions-002")
    scene = _scene(api)
    status, body = api.post(f"/api/articles/{scene['slug']}/comment-lock", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorumlar kapatılamadı ({status}, {body})"
    status, _body = _send(api, scene["ali_token"], scene["slug"])
    assert status == 201  # AC-typo-suggestions-002/1


# Öneri gönderemeyecek durumlar


def test_blocked_reader_cannot_send(api, record_property):
    record_property("wi", "AC-typo-suggestions-003")
    scene = _scene(api)
    veli, veli_token = _register(api, "veli")
    _block(api, scene["author_token"], veli)
    status, body = _send(api, veli_token, scene["slug"])
    assert status == 403  # AC-typo-suggestions-003/1
    assert body == BLOCKED  # AC-typo-suggestions-003/2
    assert _list(api, scene["author_token"], scene["slug"])["suggestionsCount"] == 0  # AC-typo-suggestions-003/3
    assert _notifications(api, scene["author_token"])["notificationsCount"] == 0  # AC-typo-suggestions-003/4


def test_author_cannot_send_to_own_article(api, record_property):
    record_property("wi", "AC-typo-suggestions-004")
    scene = _scene(api)
    status, body = _send(api, scene["author_token"], scene["slug"])
    assert status == 403  # AC-typo-suggestions-004/1
    assert body == FORBIDDEN  # AC-typo-suggestions-004/2


def test_send_to_draft_without_and_with_token(api, record_property):
    record_property("wi", "AC-typo-suggestions-005")
    _, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token, draft=True)["slug"]
    _, other_token = _register(api, "ali")
    first = _send(api, None, slug)
    second = _send(api, other_token, slug)
    assert first == (401, TOKEN_MISSING)  # AC-typo-suggestions-005/1
    assert second == (404, ARTICLE_NOT_FOUND)  # AC-typo-suggestions-005/2


# Öneri metninin doğrulanması


def test_blank_and_wrong_type_fields(api, record_property):
    record_property("wi", "AC-typo-suggestions-006")
    scene = _scene(api)
    first = api.post(_path(scene["slug"]), {}, token=scene["ali_token"])
    second = _send(api, scene["ali_token"], scene["slug"], "   ", 5)
    assert first == (422, BOTH_BLANK)  # AC-typo-suggestions-006/1
    assert second == (422, BLANK_AND_INVALID)  # AC-typo-suggestions-006/2


def test_length_limit(api, record_property):
    record_property("wi", "AC-typo-suggestions-007")
    scene = _scene(api)
    first_status, _body = _send(api, scene["ali_token"], scene["slug"], "ş" * 1000)
    second = _send(api, scene["ali_token"], scene["slug"], "ş" * 1001)
    assert first_status == 201  # AC-typo-suggestions-007/1
    assert second == (422, TOO_LONG)  # AC-typo-suggestions-007/2


def test_correction_same_as_original(api, record_property):
    record_property("wi", "AC-typo-suggestions-008")
    scene = _scene(api)
    status, body = _send(api, scene["ali_token"], scene["slug"], "Herkes", " Herkes ")
    assert status == 422  # AC-typo-suggestions-008/1
    assert body == SAME_AS_ORIGINAL  # AC-typo-suggestions-008/2


# Tekrarlanan öneri


def test_duplicate_suggestion(api, record_property):
    record_property("wi", "AC-typo-suggestions-009")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    status, body = _send(api, scene["ali_token"], scene["slug"])
    assert status == 422  # AC-typo-suggestions-009/1
    assert body == ALREADY_EXISTS  # AC-typo-suggestions-009/2
    assert _notifications(api, scene["author_token"])["notificationsCount"] == 1  # AC-typo-suggestions-009/3


# Önerileri yalnızca yazar görür


def test_author_lists_suggestions(api, record_property):
    record_property("wi", "AC-typo-suggestions-010")
    scene = _scene(api)
    ayse, ayse_token = _register(api, "ayse")
    _sent(api, scene["ali_token"], scene["slug"])
    _sent(api, ayse_token, scene["slug"], "Yanlız", "Yalnız")
    status, body = api.get(_path(scene["slug"]), token=scene["author_token"])
    assert status == 200  # AC-typo-suggestions-010/1
    items = body["suggestions"]
    assert [item["sender"]["username"] for item in items] == [ayse, scene["ali"]]  # AC-typo-suggestions-010/2
    assert body["suggestionsCount"] == 2  # AC-typo-suggestions-010/3
    fields = {"id", "original", "correction", "status", "createdAt", "sender"}
    assert all(fields <= set(item) and {"username", "image"} <= set(item["sender"]) for item in items)  # AC-typo-suggestions-010/4


def test_non_author_cannot_list(api, record_property):
    record_property("wi", "AC-typo-suggestions-011")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    as_ali = api.get(_path(scene["slug"]), token=scene["ali_token"])
    anonymous_status, _body = api.get(_path(scene["slug"]))
    assert as_ali == (403, FORBIDDEN)  # AC-typo-suggestions-011/1
    assert anonymous_status == 401  # AC-typo-suggestions-011/2


# Öneriyi cevaplama


def test_author_answers_fixed(api, record_property):
    record_property("wi", "AC-typo-suggestions-012")
    scene = _scene(api)
    suggestion = _sent(api, scene["ali_token"], scene["slug"])
    before = _article(api, scene["author_token"], scene["slug"])["body"]
    status, body = _answer(api, scene["author_token"], scene["slug"], suggestion["id"], "fixed")
    assert status == 200  # AC-typo-suggestions-012/1
    assert body["suggestion"]["status"] == "fixed"  # AC-typo-suggestions-012/2
    assert _article(api, scene["author_token"], scene["slug"])["body"] == before  # AC-typo-suggestions-012/3


def test_answer_cannot_be_changed(api, record_property):
    record_property("wi", "AC-typo-suggestions-013")
    scene = _scene(api)
    slug, token = scene["slug"], scene["author_token"]
    suggestion_id = _sent(api, scene["ali_token"], slug)["id"]
    _answered(api, token, slug, suggestion_id, "declined")
    first_status, _body = _answer(api, token, slug, suggestion_id, "declined")
    second = _answer(api, token, slug, suggestion_id, "fixed")
    assert first_status == 200  # AC-typo-suggestions-013/1
    assert second == (422, ALREADY_ANSWERED)  # AC-typo-suggestions-013/2
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 1  # AC-typo-suggestions-013/3


def test_non_author_cannot_answer(api, record_property):
    record_property("wi", "AC-typo-suggestions-014")
    scene = _scene(api)
    suggestion_id = _sent(api, scene["ali_token"], scene["slug"])["id"]
    status, _body = _answer(api, scene["ali_token"], scene["slug"], suggestion_id, "fixed")
    assert status == 403  # AC-typo-suggestions-014/1
    listed = _list(api, scene["author_token"], scene["slug"])["suggestions"]
    assert [(item["id"], item["status"]) for item in listed] == [(suggestion_id, "pending")]  # AC-typo-suggestions-014/2


def test_missing_suggestion_and_invalid_status(api, record_property):
    record_property("wi", "AC-typo-suggestions-015")
    scene = _scene(api)
    slug, token = scene["slug"], scene["author_token"]
    suggestion_id = _sent(api, scene["ali_token"], slug)["id"]
    first = _answer(api, token, slug, "abc", "fixed")
    second = _answer(api, token, slug, suggestion_id, "done")
    assert first == (404, NOT_FOUND)  # AC-typo-suggestions-015/1
    assert second == (422, STATUS_INVALID)  # AC-typo-suggestions-015/2


# Öneri bildirimleri


def test_author_is_notified_despite_preferences(api, record_property):
    record_property("wi", "AC-typo-suggestions-016")
    scene = _scene(api)
    preferences = {kind: False for kind in NOTIFICATION_KINDS}
    status, body = api.put(
        "/api/user", {"user": {"notificationPreferences": preferences}}, token=scene["author_token"]
    )
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"
    _sent(api, scene["ali_token"], scene["slug"])
    listed = _notifications(api, scene["author_token"])
    first = next(iter(listed["notifications"]), {})
    assert first.get("type") == "suggestion"  # AC-typo-suggestions-016/1
    assert first["actor"]["username"] == scene["ali"]  # AC-typo-suggestions-016/2
    assert first["article"] == {"slug": scene["slug"], "title": scene["title"]}  # AC-typo-suggestions-016/3
    assert listed["unreadCount"] == 1  # AC-typo-suggestions-016/4


def test_sender_is_notified_of_answers(api, record_property):
    record_property("wi", "AC-typo-suggestions-017")
    scene = _scene(api)
    slug, token = scene["slug"], scene["author_token"]
    first = _sent(api, scene["ali_token"], slug)
    second = _sent(api, scene["ali_token"], slug, "Yanlız", "Yalnız")
    _answered(api, token, slug, first["id"], "fixed")
    _answered(api, token, slug, second["id"], "declined")
    items = _notifications(api, scene["ali_token"])["notifications"]
    assert [item["type"] for item in items] == ["suggestion_declined", "suggestion_fixed"]  # AC-typo-suggestions-017/1
    assert [item["actor"]["username"] for item in items] == [scene["author"]] * 2  # AC-typo-suggestions-017/2
    assert [item["suggestion"]["original"] for item in items] == ["Yanlız", ORIGINAL]  # AC-typo-suggestions-017/3


def test_no_answer_notification_for_sender_who_blocked_author(api, record_property):
    record_property("wi", "AC-typo-suggestions-018")
    scene = _scene(api)
    suggestion_id = _sent(api, scene["ali_token"], scene["slug"])["id"]
    _block(api, scene["ali_token"], scene["author"])
    status, _body = _answer(api, scene["author_token"], scene["slug"], suggestion_id, "fixed")
    assert status == 200  # AC-typo-suggestions-018/1
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 0  # AC-typo-suggestions-018/2


# Önerilerin silinen içerikle durumu


def test_sender_deletes_account(api, record_property):
    record_property("wi", "AC-typo-suggestions-019")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, scene["ali_token"])
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _list(api, scene["author_token"], scene["slug"])["suggestionsCount"] == 0  # AC-typo-suggestions-019/1
    assert _notifications(api, scene["author_token"])["notificationsCount"] == 0  # AC-typo-suggestions-019/2


def test_deleted_and_restored_article(api, record_property):
    record_property("wi", "AC-typo-suggestions-020")
    scene = _scene(api)
    slug, token = scene["slug"], scene["author_token"]
    suggestion_id = _sent(api, scene["ali_token"], slug)["id"]
    _answered(api, token, slug, suggestion_id, "declined")
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    first_status, _body = api.get(_path(slug), token=token)
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    listed = _list(api, token, body["article"]["slug"])["suggestions"]
    assert first_status == 404  # AC-typo-suggestions-020/1
    assert [(item["id"], item["status"]) for item in listed] == [(suggestion_id, "declined")]  # AC-typo-suggestions-020/2


# Makale sayfasından öneri gönderme


def test_send_from_form(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-021")
    scene = _scene(api)
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    _open_form(page)
    page.locator(ORIGINAL_FIELD).fill(ORIGINAL)
    page.locator(CORRECTION_FIELD).fill(CORRECTION)
    _button(page, SEND_BUTTON).click()
    expect(page.get_by_text(SENT_TEXT)).to_be_visible()  # AC-typo-suggestions-021/1
    fields = page.locator(f"{ORIGINAL_FIELD}, {CORRECTION_FIELD}")
    expect(fields.locator("visible=true")).to_have_count(0)  # AC-typo-suggestions-021/2
    listed = _list(api, scene["author_token"], scene["slug"])["suggestions"]
    assert [(item["original"], item["correction"], item["sender"]["username"]) for item in listed] == [(ORIGINAL, CORRECTION, scene["ali"])]  # AC-typo-suggestions-021/3


def test_no_button_for_author_and_visitor(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-022")
    scene = _scene(api)
    path = f"/article/{scene['slug']}"
    counts = []
    _open_as(page, scene["author"], scene["author_token"], path)
    _wait_for_article(page)
    counts.append(_button(page, OPEN_BUTTON).count())
    page.evaluate("() => localStorage.clear()")
    page.goto(path)
    _wait_for_article(page)
    counts.append(_button(page, OPEN_BUTTON).count())
    assert counts == [0, 0]  # AC-typo-suggestions-022/1


# Öneri formunun hataları


def test_blocked_reader_sees_error_in_form(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-023")
    scene = _scene(api)
    veli, veli_token = _register(api, "veli")
    _block(api, scene["author_token"], veli)
    _open_as(page, veli, veli_token, f"/article/{scene['slug']}")
    _open_form(page)
    page.locator(ORIGINAL_FIELD).fill(ORIGINAL)
    page.locator(CORRECTION_FIELD).fill(CORRECTION)
    _button(page, SEND_BUTTON).click()
    expect(_error(page, "Bu yazara öneri gönderemezsiniz")).to_be_visible()  # AC-typo-suggestions-023/1
    values = [page.locator(field).input_value() for field in (ORIGINAL_FIELD, CORRECTION_FIELD)]
    assert values == [ORIGINAL, CORRECTION]  # AC-typo-suggestions-023/2


def test_empty_form_errors(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-024")
    scene = _scene(api)
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    _open_form(page)
    _button(page, SEND_BUTTON).click()
    expect(_error(page, "Hatalı cümle boş bırakılamaz")).to_be_visible()  # AC-typo-suggestions-024/1
    same_list = page.locator(".error-messages").filter(has_text="Hatalı cümle boş bırakılamaz")
    expect(same_list.locator("li").filter(has_text=_exact("Doğrusu boş bırakılamaz"))).to_be_visible()  # AC-typo-suggestions-024/2


# Yazarın makale sayfasında öneriler


def test_author_answers_on_page(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-025")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    item = page.locator(".typo-suggestions .typo-suggestion")
    expect(item).to_have_count(1)
    page.evaluate("() => { window.__noReload = 1 }")
    _button(item, FIXED_BUTTON).click()
    expect(item).to_contain_text(ANSWERED_FIXED)  # AC-typo-suggestions-025/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"
    expect(_button(item, DECLINED_BUTTON)).to_have_count(0)  # AC-typo-suggestions-025/2
    page.reload()
    expect(item).to_contain_text(ANSWERED_FIXED)  # AC-typo-suggestions-025/3


def test_others_do_not_see_section(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-026")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    path = f"/article/{scene['slug']}"
    counts = []
    _open_as(page, scene["ali"], scene["ali_token"], path)
    _wait_for_article(page)
    counts.append(page.locator(".typo-suggestions").count())
    page.evaluate("() => localStorage.clear()")
    page.goto(path)
    _wait_for_article(page)
    counts.append(page.locator(".typo-suggestions").count())
    assert counts == [0, 0]  # AC-typo-suggestions-026/1


def test_long_suggestion_on_phone(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-027")
    scene = _scene(api)
    long_text = "a" * 300
    _sent(api, scene["ali_token"], scene["slug"], long_text, CORRECTION)
    # Oturum geniş ekranda açılır (dar ekranda menüde username yazmaz), sayfa 360 px genişlikte yeniden yüklenir.
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    page.set_viewport_size(PHONE)
    page.reload()
    expect(page.locator(".typo-suggestions").get_by_text(long_text)).to_be_visible()  # AC-typo-suggestions-027/1
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-typo-suggestions-027/2


def test_section_hidden_in_print_view(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-028")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    _open_as(page, scene["author"], scene["author_token"], f"/article/{scene['slug']}")
    section = page.locator(".typo-suggestions")
    expect(section).to_be_visible()
    page.emulate_media(media="print")
    expect(section).to_be_hidden()  # AC-typo-suggestions-028/1


# Bildirimler sayfasında öneri bildirimleri


def test_author_notification_leads_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-typo-suggestions-029")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"])
    _open_as(page, scene["author"], scene["author_token"], "/notifications")
    link = page.locator(".notification-item a")
    text = f"{scene['ali']}, {scene['title']} makalesi için yazım önerisi gönderdi"
    expect(link).to_have_text(text)  # AC-typo-suggestions-029/1
    link.click()
    expect(page).to_have_url(f"{base_url.rstrip('/')}/article/{scene['slug']}")  # AC-typo-suggestions-029/2


def test_sender_notifications_on_page(page, api, record_property):
    record_property("wi", "AC-typo-suggestions-030")
    scene = _scene(api)
    slug, token = scene["slug"], scene["author_token"]
    first = _sent(api, scene["ali_token"], slug, "Herkez", "Herkes")
    second = _sent(api, scene["ali_token"], slug, "Yanlız", "Yalnız")
    _answered(api, token, slug, first["id"], "fixed")
    _answered(api, token, slug, second["id"], "declined")
    _open_as(page, scene["ali"], scene["ali_token"], "/notifications")
    links = page.locator(".notification-item a")
    prefix = f"{scene['author']}, {scene['title']} makalesindeki"
    fixed = f'{prefix} "Herkez" öneriniz için "Düzelttim" dedi'
    declined = f'{prefix} "Yanlız" öneriniz için "Gerek yok" dedi'
    expect(links.filter(has_text=_exact(fixed))).to_have_count(1)  # AC-typo-suggestions-030/1
    expect(links.filter(has_text=_exact(declined))).to_have_count(1)  # AC-typo-suggestions-030/2
