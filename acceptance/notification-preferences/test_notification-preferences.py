"""notification-preferences capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları her testte benzersiz bir son ekle üretilir; testler
birbirinin verisine dayanmaz.
"""
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

PASSWORD = "jakejake"
KINDS = ("follow", "comment", "reply", "mention", "favorite", "article", "announcement", "recommendation", "goal")
LABELS = {
    "follow": "Yeni takipçi",
    "comment": "Makalelerime yorum",
    "reply": "Yorumlarıma cevap",
    "mention": "Yorumda benden bahsedilmesi",
    "favorite": "Makalelerimin favorilenmesi",
    "article": "Takip ettiklerimden yeni makale",
    "announcement": "Takip ettiklerimden duyuru",
    "recommendation": "Takip ettiklerimden yazı önerisi",
    "goal": "Haftalık okuma hedefine ulaşınca",
}
INVALID_PREFERENCES = {"errors": {"notificationPreferences": ["is invalid"]}}
SOON_SECONDS = 8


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


def _current_user(api, token):
    status, body = api.get("/api/user", token=token)
    assert status == 200, f"GET /api/user başarısız ({status}, {body})"
    return body["user"]


def _preferences(user):
    """User nesnesindeki dokuz türün değeri; eksik alan `None` olur."""
    preferences = user.get("notificationPreferences") or {}
    return {kind: preferences.get(kind) for kind in KINDS}


def _set_preferences(api, token, value, *kinds):
    """Verilen türleri `value` yapar."""
    preferences = {kind: value for kind in kinds}
    status, body = api.put("/api/user", {"user": {"notificationPreferences": preferences}}, token=token)
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Makale gövdesi", **overrides}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _reply(api, token, slug, comment_id, text="Katılıyorum"):
    path = f"/api/articles/{slug}/comments/{comment_id}/replies"
    status, body = api.post(path, {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _types(body):
    return [notification["type"] for notification in body["notifications"]]


def _wait_past(publish_at):
    """Uygulamaya istek göndermeden yayın zamanının geçmesini bekler."""
    remaining = (publish_at - datetime.now(timezone.utc)).total_seconds()
    time.sleep(max(remaining, 0) + 2)


def _events_for_ali(api, disabled):
    """`ali` verilen türleri kapatır, `veli` altı türün her biri için bir olay üretir -> `ali` token'ı."""
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _, author_token = _register(api, "yazar")
    _set_preferences(api, ali_token, False, *disabled)
    own = _create_article(api, ali_token)
    other = _create_article(api, author_token)
    comment = _comment(api, ali_token, other["slug"])
    _follow(api, ali_token, veli)

    _follow(api, veli_token, ali)
    _favorite(api, veli_token, own["slug"])
    _comment(api, veli_token, own["slug"])
    _reply(api, veli_token, other["slug"], comment["id"])
    _comment(api, veli_token, other["slug"], f"bak @{ali}")
    _create_article(api, veli_token)
    return ali_token


# Tarayıcı yardımcıları


def _open_settings(page, token, username):
    """Token'ı localStorage'a yazıp `/settings` sayfasını açar ve form dolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(username)


def _checkbox(page, kind):
    return page.get_by_role("checkbox", name=LABELS[kind], exact=True)


def _is_preference_save(response):
    return response.url.endswith("/api/user") and response.request.method == "PUT"


# Bildirim tercihinin saklanması


def test_new_account_has_all_types_enabled(api, record_property):
    record_property("wi", "AC-notification-preferences-001")
    _, token = _register(api)
    user = _current_user(api, token)
    assert _preferences(user) == {kind: True for kind in KINDS}  # AC-notification-preferences-001/1


def test_disable_single_type(api, record_property):
    record_property("wi", "AC-notification-preferences-002")
    _, token = _register(api)
    status, body = api.put("/api/user", {"user": {"notificationPreferences": {"favorite": False}}}, token=token)
    assert status == 200  # AC-notification-preferences-002/1
    assert _preferences(body["user"])["favorite"] is False  # AC-notification-preferences-002/2
    stored = _preferences(_current_user(api, token))
    assert stored == {**{kind: True for kind in KINDS}, "favorite": False}  # AC-notification-preferences-002/3


# Geçersiz bildirim tercihi


def test_invalid_preferences_are_rejected(api, record_property):
    record_property("wi", "AC-notification-preferences-003")
    _, token = _register(api)
    results = [
        api.put("/api/user", {"user": {"bio": "yeni", "notificationPreferences": value}}, token=token)
        for value in (None, {"follow": False, "comment": "false"})
    ]
    assert [status for status, _body in results] == [422, 422]  # AC-notification-preferences-003/1
    assert [body for _status, body in results] == [INVALID_PREFERENCES] * 2  # AC-notification-preferences-003/2
    user = _current_user(api, token)
    assert (user["bio"], _preferences(user)) == (None, {kind: True for kind in KINDS})  # AC-notification-preferences-003/3


# Kapalı türde bildirim oluşmaması


def test_disabled_follow_reply_and_article(api, record_property):
    record_property("wi", "AC-notification-preferences-004")
    ali_token = _events_for_ali(api, ("follow", "reply", "article"))
    body = _notifications(api, ali_token)
    assert sorted(_types(body)) == ["comment", "favorite", "mention"]  # AC-notification-preferences-004/1
    assert body["unreadCount"] == 3  # AC-notification-preferences-004/2


def test_disabled_favorite_comment_and_mention(api, record_property):
    record_property("wi", "AC-notification-preferences-005")
    ali_token = _events_for_ali(api, ("favorite", "comment", "mention"))
    body = _notifications(api, ali_token)
    assert sorted(_types(body)) == ["article", "follow", "reply"]  # AC-notification-preferences-005/1
    assert body["unreadCount"] == 3  # AC-notification-preferences-005/2


def test_old_notifications_are_kept(api, record_property):
    record_property("wi", "AC-notification-preferences-006")
    _, author_token = _register(api, "yazar")
    _, reader_token = _register(api, "okur")
    article = _create_article(api, author_token)
    _favorite(api, reader_token, article["slug"])
    _set_preferences(api, author_token, False, "favorite")
    body = _notifications(api, author_token)
    assert _types(body)[:1] == ["favorite"]  # AC-notification-preferences-006/1
    assert (body["notificationsCount"], body["unreadCount"]) == (1, 1)  # AC-notification-preferences-006/2


def test_reenabled_type_notifies_only_new_events(api, record_property):
    record_property("wi", "AC-notification-preferences-007")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    article = _create_article(api, author_token)
    _set_preferences(api, author_token, False, "favorite")
    _favorite(api, ali_token, article["slug"])
    _set_preferences(api, author_token, True, "favorite")
    _favorite(api, ayse_token, article["slug"])
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 1  # AC-notification-preferences-007/1
    assert body["notifications"][0]["actor"]["username"] == ayse  # AC-notification-preferences-007/2


# Yorumda açık kalan bildirim türü


def test_mentioned_author_with_comment_disabled(api, record_property):
    record_property("wi", "AC-notification-preferences-008")
    author, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    article = _create_article(api, author_token)
    _set_preferences(api, author_token, False, "comment")
    _comment(api, commenter_token, article["slug"], f"@{author}")
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 1  # AC-notification-preferences-008/1
    assert _types(body)[:1] == ["mention"]  # AC-notification-preferences-008/2


def test_mentioned_comment_owner_with_reply_disabled(api, record_property):
    record_property("wi", "AC-notification-preferences-009")
    ali, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token)
    comment = _comment(api, ali_token, article["slug"])
    _set_preferences(api, ali_token, False, "reply")
    _reply(api, veli_token, article["slug"], comment["id"], f"@{ali} haklısın")
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 1  # AC-notification-preferences-009/1
    assert _types(body)[:1] == ["mention"]  # AC-notification-preferences-009/2


def test_reply_to_author_comment_with_comment_disabled(api, record_property):
    record_property("wi", "AC-notification-preferences-014")
    author, author_token = _register(api, "yazar")
    _, veli_token = _register(api, "veli")
    article = _create_article(api, author_token)
    comment = _comment(api, author_token, article["slug"])
    _set_preferences(api, author_token, False, "comment")
    _reply(api, veli_token, article["slug"], comment["id"], f"@{author} haklısın")
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 1  # AC-notification-preferences-014/1
    assert _types(body)[:1] == ["reply"]  # AC-notification-preferences-014/2


# Yayın zamanından sonraki tercih değişikliği


def test_disabling_after_publish_time_keeps_article_notification(api, record_property):
    record_property("wi", "AC-notification-preferences-010")
    author, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _follow(api, ali_token, author)
    publish_at = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    article = _create_article(api, author_token, publishAt=publish_at.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    _wait_past(publish_at)
    _set_preferences(api, ali_token, False, "article")
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 1  # AC-notification-preferences-010/1
    assert _types(body)[:1] == ["article"]  # AC-notification-preferences-010/2


# Ayarlarda bildirim tercihleri


def test_settings_checkboxes_and_labels(page, api, record_property):
    record_property("wi", "AC-notification-preferences-011")
    username, token = _register(api)
    _open_settings(page, token, username)
    for kind in KINDS:
        expect(page.locator(f'input[type="checkbox"][name="notify-{kind}"]:visible')).to_be_checked()  # AC-notification-preferences-011/1
    for kind in KINDS:
        expect(_checkbox(page, kind)).to_have_attribute("name", f"notify-{kind}")  # AC-notification-preferences-011/2


def test_checkbox_change_is_saved_immediately(page, api, record_property):
    record_property("wi", "AC-notification-preferences-012")
    username, token = _register(api)
    status, body = api.put("/api/user", {"user": {"bio": "eski"}}, token=token)
    assert status == 200, f"ön koşul: bio yazılamadı ({status}, {body})"
    _open_settings(page, token, username)
    bio = page.locator('textarea[name="bio"]')
    expect(bio).to_have_value("eski")
    bio.fill("kaydedilmemiş metin")
    box = _checkbox(page, "favorite")
    expect(box).to_be_checked()
    with page.expect_response(_is_preference_save):
        box.click()
    user = _current_user(api, token)
    assert _preferences(user)["favorite"] is False  # AC-notification-preferences-012/1
    expect(box).to_be_enabled()
    page.wait_for_timeout(500)  # cevap işlendikten sonra formu sıfırlayan bir uygulama da yakalansın
    expect(bio).to_have_value("kaydedilmemiş metin")  # AC-notification-preferences-012/2
    assert user["bio"] == "eski"  # AC-notification-preferences-012/3
    page.reload()
    expect(page.locator('input[name="username"]')).to_have_value(username)
    expect(box).not_to_be_checked()  # AC-notification-preferences-012/4


# Bildirim tercihi kaydedilemediğinde


def test_checkbox_save_failure(page, api, record_property):
    record_property("wi", "AC-notification-preferences-013")
    username, token = _register(api)

    def fail_save(route):
        if route.request.method == "PUT":
            route.fulfill(status=500, body="error")
        else:
            route.fallback()

    page.route("**/api/user", fail_save)
    _open_settings(page, token, username)
    box = _checkbox(page, "follow")
    expect(box).to_be_checked()
    with page.expect_response(_is_preference_save):
        box.click()
    # Kendisinden önceki son `h2` başlığı `Bildirimler` olan hata satırı, o bölümün içindedir.
    error = page.locator(
        "xpath=//*[contains(concat(' ', normalize-space(@class), ' '), ' error-messages ')]"
        "//li[preceding::h2[1][normalize-space()='Bildirimler']]"
    ).filter(has_text=re.compile(r"^\s*İstek tamamlanamadı\s*$"))
    expect(error).to_be_visible()  # AC-notification-preferences-013/2
    expect(box).to_be_checked()  # AC-notification-preferences-013/1
