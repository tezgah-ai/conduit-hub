"""announcements capability acceptance test'leri (black-box).

Senaryolardaki `ali` ve `veli` kullanıcıları her testte benzersiz bir son ekle üretilir; testler birbirinin
verisine dayanmaz.
"""
import re
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from playwright.sync_api import expect

PASSWORD = "jakejake"
ANNOUNCEMENTS_PATH = "/api/announcements"
TEXT = "Bu hafta yazı yok"
HELP = "24 saatte bir duyuru yazabilirsiniz; silmek bu hakkı geri vermez."
DAILY_LIMIT = {"errors": {"announcement": ["daily limit reached"]}}
BLANK = {"errors": {"body": ["can't be blank"]}}
INVALID = {"errors": {"body": ["is invalid"]}}
TOO_LONG = {"errors": {"body": ["is too long (maximum is 280 characters)"]}}
NOT_FOUND = {"errors": {"announcement": ["not found"]}}
FORBIDDEN = {"errors": {"announcement": ["forbidden"]}}
PROFILE_NOT_FOUND = {"errors": {"profile": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
RACE_ROUNDS = 5


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _author_with_follower(api):
    """-> (yazar, yazar token'ı, takipçi token'ı)"""
    author, author_token = _register(api, "yazar")
    _, follower_token = _register(api, "okur")
    _follow(api, follower_token, author)
    return author, author_token, follower_token


def _post(api, token, text):
    return api.post(ANNOUNCEMENTS_PATH, {"announcement": {"body": text}}, token=token)


def _publish(api, token, text=TEXT):
    """Ön koşul: duyuru yayımlanır -> `announcement` nesnesi."""
    status, body = _post(api, token, text)
    assert status == 201, f"ön koşul: duyuru yayımlanamadı ({status}, {body})"
    return body["announcement"]


def _delete(api, token, announcement_id):
    return api.delete(f"{ANNOUNCEMENTS_PATH}/{announcement_id}", token=token)


def _latest(api, username, token=None):
    """-> (status, gövde)"""
    return api.get(f"{ANNOUNCEMENTS_PATH}/latest?author={username}", token=token)


def _latest_announcement(api, username, token=None):
    """-> `announcement` alanı; `null` ise `None`."""
    status, body = _latest(api, username, token)
    assert status == 200, f"son duyuru okunamadı ({status}, {body})"
    assert "announcement" in body, f"cevapta `announcement` alanı yok ({body})"
    return body["announcement"]


def _latest_text(api, username, token=None):
    return (_latest_announcement(api, username, token) or {}).get("body")


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _types(body):
    return [notification["type"] for notification in body["notifications"]]


def _is_iso_datetime(value):
    if not isinstance(value, str) or "T" not in value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _announcement(page):
    return page.locator(".announcement")


def _textarea(page):
    return page.locator('textarea[name="announcement"]')


def _publish_button(page):
    return page.get_by_role("button", name="Duyuru Yayımla", exact=True)


def _delete_button(page):
    return page.get_by_role("button", name="Duyuruyu Sil", exact=True)


def _error(page, text):
    return page.locator(".error-messages li").filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))


def _is_latest_response(response):
    return response.request.method == "GET" and f"{ANNOUNCEMENTS_PATH}/latest" in response.url


def _is_publish_response(response):
    return response.request.method == "POST" and response.url.endswith(ANNOUNCEMENTS_PATH)


def _is_delete_response(response):
    return response.request.method == "DELETE" and f"{ANNOUNCEMENTS_PATH}/" in response.url


# Duyuru yayımlama


def test_publish_announcement(api, record_property):
    record_property("wi", "AC-announcements-001")
    _, token = _register(api)
    status, body = _post(api, token, "  Bu hafta yazı yok\nHaftaya görüşürüz  ")
    assert status == 201  # AC-announcements-001/1
    announcement = body["announcement"]
    assert announcement["body"] == "Bu hafta yazı yok\nHaftaya görüşürüz"  # AC-announcements-001/2
    assert type(announcement["id"]) is int  # AC-announcements-001/3
    assert _is_iso_datetime(announcement["createdAt"])  # AC-announcements-001/4


# Duyuru metninin doğrulanması


def test_blank_and_wrong_type_body(api, record_property):
    record_property("wi", "AC-announcements-002")
    username, token = _register(api)
    payloads = ({}, {"announcement": {"body": "   "}}, {"announcement": {"body": 5}})
    results = [api.post(ANNOUNCEMENTS_PATH, payload, token=token) for payload in payloads]
    assert [status for status, _body in results] == [422, 422, 422]  # AC-announcements-002/1
    assert [body for _status, body in results[:2]] == [BLANK, BLANK]  # AC-announcements-002/2
    assert results[2][1] == INVALID  # AC-announcements-002/3
    assert _latest_announcement(api, username) is None  # AC-announcements-002/4


def test_body_length_limit(api, record_property):
    record_property("wi", "AC-announcements-003")
    _, token = _register(api)
    too_long = _post(api, token, "a" * 281)
    status, _body = _post(api, token, "a" * 280)
    assert too_long == (422, TOO_LONG)  # AC-announcements-003/1
    assert status == 201  # AC-announcements-003/2


# Günlük duyuru sınırı


def test_second_announcement_same_day(api, record_property):
    record_property("wi", "AC-announcements-004")
    author, author_token, follower_token = _author_with_follower(api)
    _publish(api, author_token, "birinci")
    status, body = _post(api, author_token, "ikinci")
    assert status == 422  # AC-announcements-004/1
    assert body == DAILY_LIMIT  # AC-announcements-004/2
    assert _latest_text(api, author) == "birinci"  # AC-announcements-004/3
    assert _notifications(api, follower_token)["notificationsCount"] == 1  # AC-announcements-004/4


def test_delete_does_not_restore_daily_right(api, record_property):
    record_property("wi", "AC-announcements-005")
    _, token = _register(api)
    announcement = _publish(api, token)
    status, body = _delete(api, token, announcement["id"])
    assert status == 204, f"ön koşul: duyuru silinemedi ({status}, {body})"
    status, body = _post(api, token, "yeni duyuru")
    assert status == 422  # AC-announcements-005/1
    assert body == DAILY_LIMIT  # AC-announcements-005/2


def test_concurrent_publish(api, record_property):
    record_property("wi", "AC-announcements-006")
    statuses, counts = [], []
    # Tek deneme çoğu zaman çakışmaz; her turda yeni bir yazar kullanılır.
    for _round in range(RACE_ROUNDS):
        _, author_token, follower_token = _author_with_follower(api)
        barrier = threading.Barrier(2)

        def send(text):
            barrier.wait()
            return _post(api, author_token, text)[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            statuses.append(sorted(pool.map(send, ("birinci", "ikinci"))))
        counts.append(_notifications(api, follower_token)["notificationsCount"])
    assert statuses == [[201, 422]] * RACE_ROUNDS  # AC-announcements-006/1
    assert counts == [1] * RACE_ROUNDS  # AC-announcements-006/2


# Takipçilere duyuru bildirimi


def test_follower_is_notified(api, record_property):
    record_property("wi", "AC-announcements-007")
    author, author_token, follower_token = _author_with_follower(api)
    _, stranger_token = _register(api, "yabanci")
    _publish(api, author_token, TEXT)
    body = _notifications(api, follower_token)
    assert _types(body)[:1] == ["announcement"]  # AC-announcements-007/1
    notification = body["notifications"][0]
    assert notification["actor"]["username"] == author  # AC-announcements-007/2
    assert notification.get("article", "alan yok") is None  # AC-announcements-007/3
    assert notification["announcement"]["body"] == TEXT  # AC-announcements-007/4
    assert body["unreadCount"] == 1  # AC-announcements-007/5
    others = _types(_notifications(api, stranger_token)) + _types(_notifications(api, author_token))
    assert "announcement" not in others  # AC-announcements-007/6


def test_disabled_type_is_not_notified(api, record_property):
    record_property("wi", "AC-announcements-008")
    author, author_token, follower_token = _author_with_follower(api)
    preferences = {"notificationPreferences": {"announcement": False}}
    status, body = api.put("/api/user", {"user": preferences}, token=follower_token)
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"
    _publish(api, author_token)
    assert _notifications(api, follower_token)["notificationsCount"] == 0  # AC-announcements-008/1
    assert _latest_text(api, author, follower_token) == TEXT  # AC-announcements-008/2


# Son duyuruyu okuma


def test_latest_is_public(api, record_property):
    record_property("wi", "AC-announcements-009")
    author, author_token = _register(api, "yazar")
    silent, _ = _register(api, "sessiz")
    _publish(api, author_token)
    first_status, first = _latest(api, author)
    second_status, second = _latest(api, silent)
    assert [first_status, second_status] == [200, 200]  # AC-announcements-009/1
    assert first["announcement"]["body"] == TEXT  # AC-announcements-009/2
    assert second.get("announcement", "alan yok") is None  # AC-announcements-009/3


def test_latest_of_unknown_user(api, record_property):
    record_property("wi", "AC-announcements-010")
    status, body = _latest(api, _unique("nobody"))
    assert status == 404  # AC-announcements-010/1
    assert body == PROFILE_NOT_FOUND  # AC-announcements-010/2


# Duyuruyu silme


def test_deleted_announcement_disappears(api, record_property):
    record_property("wi", "AC-announcements-011")
    author, author_token, follower_token = _author_with_follower(api)
    announcement = _publish(api, author_token)
    assert _notifications(api, follower_token)["notificationsCount"] == 1, "ön koşul: bildirim oluşmadı"
    first_status, _body = _delete(api, author_token, announcement["id"])
    second = _delete(api, author_token, announcement["id"])
    assert first_status == 204  # AC-announcements-011/1
    assert second == (404, NOT_FOUND)  # AC-announcements-011/2
    assert _latest_announcement(api, author) is None  # AC-announcements-011/3
    body = _notifications(api, follower_token)
    assert (body["notificationsCount"], body["unreadCount"]) == (0, 0)  # AC-announcements-011/4


def test_cannot_delete_others_announcement(api, record_property):
    record_property("wi", "AC-announcements-012")
    ali, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    announcement = _publish(api, ali_token)
    status, body = _delete(api, veli_token, announcement["id"])
    assert status == 403  # AC-announcements-012/1
    assert body == FORBIDDEN  # AC-announcements-012/2
    assert (_latest_announcement(api, ali) or {}).get("id") == announcement["id"]  # AC-announcements-012/3


# Duyuru isteklerinde oturum


def test_write_and_delete_require_token(api, record_property):
    record_property("wi", "AC-announcements-013")
    _, token = _register(api)
    announcement = _publish(api, token)
    results = [_post(api, None, "oturumsuz"), _delete(api, None, announcement["id"])]
    assert [status for status, _body in results] == [401, 401]  # AC-announcements-013/1
    assert [body for _status, body in results] == [TOKEN_MISSING] * 2  # AC-announcements-013/2


# Engellenen kullanıcıdan duyuruyu gizleme


def test_blocked_user_does_not_see_announcement(api, record_property):
    record_property("wi", "AC-announcements-014")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow(api, veli_token, ali)
    _publish(api, ali_token)
    assert _notifications(api, veli_token)["notificationsCount"] == 1, "ön koşul: bildirim oluşmadı"
    status, body = api.post(f"/api/profiles/{veli}/block", token=ali_token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"
    latest = _latest_announcement(api, ali, veli_token)
    notifications = _notifications(api, veli_token)
    status, export = api.get("/api/user/export", token=veli_token)
    assert status == 200, f"dışa aktarma başarısız ({status}, {export})"
    assert latest is None  # AC-announcements-014/1
    assert (notifications["notificationsCount"], notifications["unreadCount"]) == (0, 0)  # AC-announcements-014/2
    assert "announcement" not in _types(export)  # AC-announcements-014/3


def test_unblock_restores_announcement(api, record_property):
    record_property("wi", "AC-announcements-015")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow(api, veli_token, ali)
    _publish(api, ali_token)
    assert _notifications(api, veli_token)["notificationsCount"] == 1, "ön koşul: bildirim oluşmadı"
    status, body = api.post(f"/api/profiles/{veli}/block", token=ali_token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"
    status, body = api.delete(f"/api/profiles/{veli}/block", token=ali_token)
    assert status == 200, f"ön koşul: engel kaldırılamadı ({status}, {body})"
    assert _latest_text(api, ali, veli_token) == TEXT  # AC-announcements-015/1
    assert _notifications(api, veli_token)["notificationsCount"] == 1  # AC-announcements-015/2


# Hesapla birlikte duyuruların silinmesi


def test_account_deletion_removes_announcement(api, record_property):
    record_property("wi", "AC-announcements-016")
    _, author_token, follower_token = _author_with_follower(api)
    _publish(api, author_token)
    assert _notifications(api, follower_token)["notificationsCount"] == 1, "ön koşul: bildirim oluşmadı"
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, author_token)
    assert status == 204  # AC-announcements-016/1
    assert _notifications(api, follower_token)["notificationsCount"] == 0  # AC-announcements-016/2


# Profilde duyuru yazma ve silme


def test_publish_from_profile(page, api, record_property):
    record_property("wi", "AC-announcements-017")
    username, token = _register(api)
    _open_with_token(page, token, f"/profile/{username}")
    expect(_textarea(page)).to_be_visible()
    page.evaluate("() => { window.__sameDocument = true; }")
    _textarea(page).fill(TEXT)
    _publish_button(page).click()
    expect(_announcement(page)).to_be_visible()
    expect(_announcement(page)).to_contain_text(TEXT, use_inner_text=True)  # AC-announcements-017/1
    assert page.evaluate("() => window.__sameDocument === true"), "sayfa yenilendi"
    expect(_textarea(page)).to_have_value("")  # AC-announcements-017/2
    expect(page.get_by_text(HELP, exact=True)).to_be_visible()  # AC-announcements-017/3


def test_delete_from_profile(page, api, record_property):
    record_property("wi", "AC-announcements-018")
    username, token = _register(api)
    _publish(api, token)
    _open_with_token(page, token, f"/profile/{username}")
    expect(_announcement(page)).to_be_visible()
    expect(_announcement(page)).to_contain_text(TEXT, use_inner_text=True)
    with page.expect_response(_is_delete_response):
        _delete_button(page).click()
    expect(_announcement(page)).to_have_count(0)  # AC-announcements-018/1
    with page.expect_response(_is_latest_response):
        page.reload()
    expect(_textarea(page)).to_be_visible()
    page.wait_for_timeout(500)  # cevap işlendikten sonra görünen bir duyuru da yakalansın
    expect(_announcement(page)).to_have_count(0)  # AC-announcements-018/2


# Duyuru hataları


def test_limit_and_length_messages(page, api, record_property):
    record_property("wi", "AC-announcements-019")
    username, token = _register(api)
    _publish(api, token)
    _open_with_token(page, token, f"/profile/{username}")
    expect(_announcement(page)).to_be_visible()
    expect(_announcement(page)).to_contain_text(TEXT, use_inner_text=True)
    _textarea(page).fill("ikinci")
    with page.expect_response(_is_publish_response):
        _publish_button(page).click()
    daily_limit = "24 saatte en fazla bir duyuru yazabilirsiniz"
    expect(_error(page, daily_limit)).to_be_visible()
    expect(_error(page, daily_limit)).to_have_text(daily_limit, use_inner_text=True)  # AC-announcements-019/1
    expect(_textarea(page)).to_have_value("ikinci")  # AC-announcements-019/2
    _textarea(page).fill("a" * 281)
    with page.expect_response(_is_publish_response):
        _publish_button(page).click()
    too_long = "Metin en fazla 280 karakter olabilir"
    expect(_error(page, too_long)).to_be_visible()
    expect(_error(page, too_long)).to_have_text(too_long, use_inner_text=True)  # AC-announcements-019/3


# Başkasının profilinde duyuru


def test_visitor_sees_announcement(page, api, record_property):
    record_property("wi", "AC-announcements-020")
    author, author_token = _register(api, "yazar")
    silent, _ = _register(api, "sessiz")
    _publish(api, author_token, "<b>ara</b>")
    page.goto(f"/profile/{author}")
    expect(_announcement(page)).to_be_visible()
    expect(_announcement(page)).to_contain_text("<b>ara</b>", use_inner_text=True)  # AC-announcements-020/1
    expect(_textarea(page).or_(_delete_button(page))).to_have_count(0)  # AC-announcements-020/2
    with page.expect_response(_is_latest_response):
        page.goto(f"/profile/{silent}")
    expect(page.locator(".user-info").get_by_text(silent, exact=True).first).to_be_visible()
    page.wait_for_timeout(500)  # cevap işlendikten sonra görünen bir öğe de yakalansın
    expect(_announcement(page)).to_have_count(0)  # AC-announcements-020/3


def test_long_text_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-announcements-021")
    author, author_token = _register(api, "yazar")
    text = "W" * 280
    _publish(api, author_token, text)
    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(f"/profile/{author}")
    expect(_announcement(page)).to_be_visible()
    expect(_announcement(page)).to_contain_text(text, use_inner_text=True)
    page.wait_for_timeout(500)  # yerleşim otursun
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-announcements-021/1


# Bildirimler sayfasında duyuru


def test_notification_item_links_to_profile(page, api, base_url, record_property):
    record_property("wi", "AC-announcements-022")
    author, author_token, follower_token = _author_with_follower(api)
    _publish(api, author_token, TEXT)
    _open_with_token(page, follower_token, "/notifications")
    link = page.locator(".notification-item a")
    expect(link).to_be_visible()
    expect(link).to_have_text(f"{author} bir duyuru yayımladı: {TEXT}", use_inner_text=True)  # AC-announcements-022/1
    link.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{author}"))  # AC-announcements-022/2
