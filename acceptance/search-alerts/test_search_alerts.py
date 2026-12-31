"""search-alerts capability acceptance test'leri (black-box).

Kullanıcılar ve aranan kelimeler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `u` ve `v` metinleri `_word()` ile, `ali` ve `ayse` kullanıcıları `_register()` ile üretilir.
"""
import time
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
SEARCHES_PATH = "/api/user/saved-searches"
EXPORT_PATH = "/api/user/export"
SEARCH_NOT_FOUND = {"errors": {"savedSearch": ["not found"]}}
NOTIFY_INVALID = {"errors": {"notify": ["is invalid"]}}
CHECKBOX_NAME = "Yeni yazı bildirimi"
SOON_SECONDS = 8


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _word():
    """Küçük harfli, URL'de kodlanması gerekmeyen benzersiz tek kelime."""
    return f"aranan{uuid.uuid4().hex[:12]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Makale gövdesi", **overrides}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _update_article(api, token, slug, **fields):
    status, body = api.put(f"/api/articles/{slug}", {"article": fields}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _create_search(api, token, q, name=None, **filters):
    """Ön koşul olarak arama kaydeder -> id."""
    fields = {"name": name or _unique("Arama"), "q": q, **filters}
    status, body = api.post(SEARCHES_PATH, {"savedSearch": fields}, token=token)
    assert status == 201, f"ön koşul: arama kaydedilemedi ({status}, {body})"
    return body["savedSearch"]["id"]


def _notification_path(search_id):
    return f"{SEARCHES_PATH}/{search_id}/notification"


def _set_notify(api, token, search_id, value):
    status, body = api.put(_notification_path(search_id), {"savedSearch": {"notify": value}}, token=token)
    assert status == 200, f"ön koşul: bildirim ayarı değiştirilemedi ({status}, {body})"


def _search_with_alert(api, token, q, **filters):
    """Bildirimi açık kayıtlı arama -> id."""
    search_id = _create_search(api, token, q, **filters)
    _set_notify(api, token, search_id, True)
    return search_id


def _searches(api, token):
    status, body = api.get(SEARCHES_PATH, token=token)
    assert status == 200, f"GET {SEARCHES_PATH} başarısız ({status}, {body})"
    return body["savedSearches"]


def _search(api, token, search_id):
    return next(item for item in _searches(api, token) if item["id"] == search_id)


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _count(api, token):
    return _notifications(api, token)["notificationsCount"]


def _types(body):
    return [notification["type"] for notification in body["notifications"]]


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _wait_past(publish_at):
    """Uygulamaya istek göndermeden yayın zamanının geçmesini bekler."""
    remaining = (_instant(publish_at) - datetime.now(timezone.utc)).total_seconds()
    time.sleep(max(remaining, 0) + 2)


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _section(page):
    return page.locator(".saved-searches")


def _edit_button(page):
    return _section(page).get_by_role("button", name="Düzenle", exact=True)


def _alert_checkbox(page):
    return _section(page).get_by_role("checkbox", name=CHECKBOX_NAME, exact=True)


def _is_notification_setting_response(response):
    path = urlsplit(response.url).path
    return (
        response.request.method == "PUT"
        and path.startswith(SEARCHES_PATH)
        and path.endswith("/notification")
    )


# Kayıtlı arama başına bildirim ayarı


def test_notify_is_off_by_default(api, record_property):
    record_property("wi", "AC-search-alerts-001")
    _, token = _register(api)
    search_id = _create_search(api, token, _word())
    saved = _search(api, token, search_id)
    assert saved.get("notify") is False  # AC-search-alerts-001/1


def test_enable_single_search(api, record_property):
    record_property("wi", "AC-search-alerts-002")
    _, token = _register(api)
    first = _create_search(api, token, _word(), name="A")
    second = _create_search(api, token, _word(), name="B")
    status, body = api.put(_notification_path(first), {"savedSearch": {"notify": True}}, token=token)
    assert status == 200 and body["savedSearch"].get("notify") is True  # AC-search-alerts-002/1
    renamed_status, renamed = api.put(f"{SEARCHES_PATH}/{first}", {"savedSearch": {"name": "C"}}, token=token)
    assert renamed_status == 200, f"ön koşul: ad değiştirilemedi ({renamed_status}, {renamed})"
    assert _search(api, token, first).get("notify") is True  # AC-search-alerts-002/2
    assert _search(api, token, second).get("notify") is False  # AC-search-alerts-002/3
    export_status, export = api.get(EXPORT_PATH, token=token)
    assert export_status == 200, f"GET {EXPORT_PATH} başarısız ({export_status}, {export})"
    exported = {item["name"]: item.get("notify") for item in export["savedSearches"]}
    assert exported.get("C") is True  # AC-search-alerts-002/4


# Geçersiz ya da yetkisiz bildirim ayarı


def test_non_boolean_notify_is_rejected(api, record_property):
    record_property("wi", "AC-search-alerts-003")
    _, token = _register(api)
    search_id = _create_search(api, token, _word())
    responses = [
        api.put(_notification_path(search_id), {"savedSearch": fields}, token=token)
        for fields in ({"notify": "true"}, {})
    ]
    assert [status for status, _ in responses] == [422, 422]  # AC-search-alerts-003/1
    assert [body for _, body in responses] == [NOTIFY_INVALID, NOTIFY_INVALID]  # AC-search-alerts-003/2
    assert _search(api, token, search_id).get("notify") is False  # AC-search-alerts-003/3


def test_other_user_and_anonymous_cannot_enable(api, record_property):
    record_property("wi", "AC-search-alerts-004")
    _, ali_token = _register(api, "ali")
    search_id = _create_search(api, ali_token, _word())
    _, other_token = _register(api)
    payload = {"savedSearch": {"notify": True}}
    other = api.put(_notification_path(search_id), payload, token=other_token)
    anonymous = api.put(_notification_path(search_id), payload)
    assert other == (404, SEARCH_NOT_FOUND)  # AC-search-alerts-004/1
    assert anonymous[0] == 401  # AC-search-alerts-004/2
    assert _search(api, ali_token, search_id).get("notify") is False  # AC-search-alerts-004/3


# Uyan yeni yazının bildirimi


def test_matching_article_notifies(api, record_property):
    record_property("wi", "AC-search-alerts-005")
    u = _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    author, author_token = _register(api, "yazar")
    article = _create_article(api, author_token, title=f"Baslik {u.upper()}")
    body = _notifications(api, ali_token)
    assert _types(body)[:1] == ["search"]  # AC-search-alerts-005/1
    notification = body["notifications"][0]
    assert notification["actor"]["username"] == author  # AC-search-alerts-005/2
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-search-alerts-005/3
    assert body["unreadCount"] == 1  # AC-search-alerts-005/4


def test_non_matching_article_and_disabled_search(api, record_property):
    record_property("wi", "AC-search-alerts-006")
    u, v = _word(), _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _create_search(api, ali_token, v)
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, body=f"Metin {v}")
    assert _count(api, ali_token) == 0  # AC-search-alerts-006/1


def test_publishing_draft_notifies(api, record_property):
    record_property("wi", "AC-search-alerts-007")
    u = _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _, author_token = _register(api, "yazar")
    draft = _create_article(api, author_token, body=f"Metin {u}", draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    first = _notifications(api, ali_token)
    _update_article(api, author_token, draft["slug"], draft=False)
    second = _notifications(api, ali_token)
    assert first["notificationsCount"] == 0  # AC-search-alerts-007/1
    assert second["notificationsCount"] == 1  # AC-search-alerts-007/2


def test_due_scheduled_article_notifies(api, record_property):
    record_property("wi", "AC-search-alerts-008")
    u = _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _, author_token = _register(api, "yazar")
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    publish_at = moment.strftime("%Y-%m-%dT%H:%M:%SZ")
    article = _create_article(api, author_token, body=f"Metin {u}", publishAt=publish_at)
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    _wait_past(publish_at)
    body = _notifications(api, ali_token)
    assert _types(body)[:1] == ["search"]  # AC-search-alerts-008/1
    assert _instant(body["notifications"][0]["createdAt"]) == _instant(publish_at)  # AC-search-alerts-008/2


def test_period_and_sort_do_not_filter_notification(api, record_property):
    record_property("wi", "AC-search-alerts-009")
    u = _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u, period="week", sort="favorites")
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, body=f"Metin {u}")
    assert _count(api, ali_token) == 1  # AC-search-alerts-009/1


# Yazı başına tek bildirim


def test_two_matching_searches_notify_once(api, record_property):
    record_property("wi", "AC-search-alerts-010")
    u, v = _word(), _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _search_with_alert(api, ali_token, v)
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, body=f"Metin {u} ve {v}")
    assert _count(api, ali_token) == 1  # AC-search-alerts-010/1


def test_followed_author_gives_only_article_notification(api, record_property):
    record_property("wi", "AC-search-alerts-011")
    u = _word()
    _, ali_token = _register(api, "ali")
    author, author_token = _register(api, "yazar")
    _follow(api, ali_token, author)
    _search_with_alert(api, ali_token, u)
    _create_article(api, author_token, body=f"Metin {u}")
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 1  # AC-search-alerts-011/1
    assert body["notifications"][0]["type"] == "article"  # AC-search-alerts-011/2


def test_disabled_article_type_gives_search_notification(api, record_property):
    record_property("wi", "AC-search-alerts-012")
    u = _word()
    _, ali_token = _register(api, "ali")
    author, author_token = _register(api, "yazar")
    _follow(api, ali_token, author)
    status, body = api.put("/api/user", {"user": {"notificationPreferences": {"article": False}}}, token=ali_token)
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"
    _search_with_alert(api, ali_token, u)
    _create_article(api, author_token, body=f"Metin {u}")
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 1  # AC-search-alerts-012/1
    assert body["notifications"][0]["type"] == "search"  # AC-search-alerts-012/2


def test_updating_article_does_not_notify_again(api, record_property):
    record_property("wi", "AC-search-alerts-013")
    u, v = _word(), _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _search_with_alert(api, ali_token, v)
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token, body=f"Metin {u}")
    assert _types(_notifications(api, ali_token)) == ["search"], "ön koşul: arama bildirimi oluşmadı"
    status, body = api.post("/api/notifications/read", token=ali_token)
    assert status == 200, f"ön koşul: bildirimler okunmuş yapılamadı ({status}, {body})"
    _update_article(api, author_token, article["slug"], body=f"Metin {u} ve {v}")
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 1  # AC-search-alerts-013/1
    assert body["unreadCount"] == 0  # AC-search-alerts-013/2


# Kendi yazısı ve engel


def test_own_article_does_not_notify(api, record_property):
    record_property("wi", "AC-search-alerts-014")
    u = _word()
    _, ali_token = _register(api, "ali")
    _search_with_alert(api, ali_token, u)
    _create_article(api, ali_token, body=f"Metin {u}")
    assert _count(api, ali_token) == 0  # AC-search-alerts-014/1


def test_block_in_either_direction_prevents_notification(api, record_property):
    record_property("wi", "AC-search-alerts-015")
    u = _word()
    _, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    author, author_token = _register(api, "yazar")
    _search_with_alert(api, ali_token, u)
    _search_with_alert(api, ayse_token, u)
    _block(api, ali_token, author)
    _block(api, author_token, ayse)
    _create_article(api, author_token, body=f"Metin {u}")
    assert _count(api, ali_token) == 0  # AC-search-alerts-015/1
    assert _count(api, ayse_token) == 0  # AC-search-alerts-015/2


# Ayar değişikliğinin kapsamı


def test_earlier_articles_are_not_notified(api, record_property):
    record_property("wi", "AC-search-alerts-016")
    u = _word()
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, body=f"Metin {u}")
    _, ali_token = _register(api, "ali")
    search_id = _create_search(api, ali_token, u)
    _set_notify(api, ali_token, search_id, True)
    assert _count(api, ali_token) == 0  # AC-search-alerts-016/1


def test_disabled_and_deleted_searches_stop_notifying(api, record_property):
    record_property("wi", "AC-search-alerts-017")
    u, v = _word(), _word()
    _, ali_token = _register(api, "ali")
    u_search = _search_with_alert(api, ali_token, u)
    v_search = _search_with_alert(api, ali_token, v)
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, body=f"Metin {u}")
    assert _types(_notifications(api, ali_token)) == ["search"], "ön koşul: arama bildirimi oluşmadı"
    _set_notify(api, ali_token, u_search, False)
    status, body = api.delete(f"{SEARCHES_PATH}/{v_search}", token=ali_token)
    assert status == 204, f"ön koşul: arama silinemedi ({status}, {body})"
    _, other_token = _register(api, "yazar")
    _create_article(api, other_token, body=f"Metin {u} ve {v}")
    assert _count(api, ali_token) == 1  # AC-search-alerts-017/1


# Web'de kayıtlı arama bildirimi kutusu


def test_enable_with_checkbox(page, api, record_property):
    record_property("wi", "AC-search-alerts-018")
    _, token = _register(api)
    _create_search(api, token, _word())
    _open_with_token(page, token, "/")
    _edit_button(page).click()
    checkbox = _alert_checkbox(page)
    expect(checkbox).not_to_be_checked()
    # `check()` yerine `click()`: kutu cevaptan sonra işaretlenen bir uygulama da kabul edilir.
    with page.expect_response(_is_notification_setting_response):
        checkbox.click()
    page.reload()
    _edit_button(page).click()
    expect(checkbox).to_be_visible()
    expect(checkbox).to_be_checked()  # AC-search-alerts-018/1


def test_failed_save_reverts_checkbox(page, api, record_property):
    record_property("wi", "AC-search-alerts-019")
    _, token = _register(api)
    search_id = _create_search(api, token, _word())
    page.route(
        f"**{_notification_path(search_id)}",
        lambda route: route.fulfill(status=500, body="error"),
    )
    _open_with_token(page, token, "/")
    _edit_button(page).click()
    checkbox = _alert_checkbox(page)
    expect(checkbox).not_to_be_checked()
    with page.expect_response(_is_notification_setting_response):
        checkbox.click()
    # Önce hata metni beklenir: kutu tıklamadan önce de işaretsizdi.
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-search-alerts-019/2
    expect(checkbox).to_be_visible()
    expect(checkbox).not_to_be_checked()  # AC-search-alerts-019/1


# Bildirimler sayfasında arama bildirimi


def test_search_notification_links_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-search-alerts-020")
    u = _word()
    _, token = _register(api)
    _search_with_alert(api, token, u)
    author, author_token = _register(api, "yazar")
    article = _create_article(api, author_token, body=f"Metin {u}")
    _open_with_token(page, token, "/notifications")
    link = page.locator(".notification-item").get_by_role("link")
    expect(link).to_be_visible()
    text = f"{author}, {article['title']} makalesi kayıtlı aramanıza uyuyor"
    expect(link).to_have_text(text)  # AC-search-alerts-020/1
    link.click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-search-alerts-020/2
