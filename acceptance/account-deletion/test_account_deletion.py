"""account-deletion capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WRONG_PASSWORD = "yanlis-sifre"
TOKEN_INVALID = {"errors": {"token": ["is invalid"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PASSWORD_INVALID = {"errors": {"password": ["is invalid"]}}
PASSWORD_BLANK = {"errors": {"password": ["can't be blank"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Makale gövdesi"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _comment(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": _unique("yorum")}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _get_ok(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"ön koşul: GET {path} başarısız ({status}, {body})"
    return body


def _delete_account(api, token, body):
    """`DELETE /api/user` -> (status, gövde). `body` `None` ise istek gövdesiz gider."""
    return api.call("DELETE", "/api/user", body, token)


def _password_body(password):
    return {"user": {"password": password}}


def _delete_ok(api, token):
    """Silmenin sonucunu ayrı bir THEN satırı doğrulamayan senaryolarda hesabı siler."""
    status, body = _delete_account(api, token, _password_body(PASSWORD))
    assert status == 204, f"hesap silinemedi ({status}, {body})"


def _login_status(api, email, password):
    return api.post("/api/users/login", {"user": {"email": email, "password": password}})[0]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_settings(page, token, user):
    """Token'ı localStorage'a yazıp `/settings` sayfasını açar ve form dolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])


def _delete_button(page):
    button = page.get_by_role("button", name="Delete Account")
    expect(button).to_be_visible()
    return button


def _navbar_link(page, name):
    return page.locator(".navbar").get_by_role("link", name=name)


def _error_message(page, text):
    return page.locator(".error-messages li").filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))


# Hesabın silinmesi


def test_delete_with_correct_password(api, record_property):
    record_property("wi", "AC-account-deletion-001")
    user, token = _register(api)
    status, _body = _delete_account(api, token, _password_body(PASSWORD))
    assert status == 204  # AC-account-deletion-001/1
    assert api.get("/api/user", token=token) == (401, TOKEN_INVALID)  # AC-account-deletion-001/2
    assert _login_status(api, user["email"], PASSWORD) == 401  # AC-account-deletion-001/3
    assert api.get(f"/api/profiles/{user['username']}")[0] == 404  # AC-account-deletion-001/4


def test_deleted_username_and_email_can_be_reused(api, record_property):
    record_property("wi", "AC-account-deletion-002")
    user, token = _register(api)
    _create_article(api, token)
    _delete_ok(api, token)
    status, _body = api.post("/api/users", {"user": user})
    assert status == 201  # AC-account-deletion-002/1
    listing = _get_ok(api, f"/api/articles?author={user['username']}")
    assert listing["articlesCount"] == 0  # AC-account-deletion-002/2


# Hesapla birlikte içeriğin silinmesi


def test_articles_are_deleted(api, record_property):
    record_property("wi", "AC-account-deletion-003")
    user, token = _register(api)
    _, other_token = _register(api, "okur")
    tag = _unique("etiket")
    article = _create_article(api, token, tagList=[tag])
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _comment(api, other_token, article["slug"])
    _favorite(api, other_token, article["slug"])
    assert tag in _get_ok(api, "/api/tags")["tags"], "ön koşul: etiket listede yok"
    status, _body = _delete_account(api, token, _password_body(PASSWORD))
    assert status == 204  # AC-account-deletion-003/1
    assert api.get(f"/api/articles/{article['slug']}") == (404, ARTICLE_NOT_FOUND)  # AC-account-deletion-003/2
    listing = _get_ok(api, f"/api/articles?author={user['username']}")
    assert listing["articlesCount"] == 0  # AC-account-deletion-003/3
    assert tag not in _get_ok(api, "/api/tags")["tags"]  # AC-account-deletion-003/4


def test_comments_on_other_articles_are_deleted(api, record_property):
    record_property("wi", "AC-account-deletion-004")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    _, third_token = _register(api, "okur")
    slug = _create_article(api, author_token)["slug"]
    deleted_comment = _comment(api, token, slug)
    third_comment = _comment(api, third_token, slug)
    _delete_ok(api, token)
    ids = [comment["id"] for comment in _get_ok(api, f"/api/articles/{slug}/comments")["comments"]]
    assert deleted_comment["id"] not in ids  # AC-account-deletion-004/1
    assert third_comment["id"] in ids  # AC-account-deletion-004/2
    assert api.get(f"/api/articles/{slug}")[0] == 200  # AC-account-deletion-004/3


# Hesapla birlikte etkileşimlerin silinmesi


def test_favorites_count_drops(api, record_property):
    record_property("wi", "AC-account-deletion-005")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _favorite(api, token, slug)
    assert _get_ok(api, f"/api/articles/{slug}")["article"]["favoritesCount"] == 1, "ön koşul: favori sayılmadı"
    _delete_ok(api, token)
    assert _get_ok(api, f"/api/articles/{slug}")["article"]["favoritesCount"] == 0  # AC-account-deletion-005/1


def test_notifications_of_others_are_deleted(api, record_property):
    record_property("wi", "AC-account-deletion-006")
    other, other_token = _register(api, "yazar")
    _, token = _register(api)
    slug = _create_article(api, other_token)["slug"]
    _follow(api, token, other["username"])
    _favorite(api, token, slug)
    _comment(api, token, slug)
    before = _get_ok(api, "/api/notifications", token=other_token)
    assert before["notificationsCount"] == 3, f"ön koşul: bildirimler oluşmadı ({before})"
    _delete_ok(api, token)
    after = _get_ok(api, "/api/notifications", token=other_token)
    assert after["notificationsCount"] == 0  # AC-account-deletion-006/1
    assert after["unreadCount"] == 0  # AC-account-deletion-006/2


def test_delete_followed_and_following_account(api, record_property):
    record_property("wi", "AC-account-deletion-007")
    remaining, remaining_token = _register(api, "kalan")
    user, token = _register(api)
    _follow(api, remaining_token, user["username"])
    _follow(api, token, remaining["username"])
    _create_article(api, token)
    feed = _get_ok(api, "/api/articles/feed", token=remaining_token)
    assert feed["articlesCount"] == 1, f"ön koşul: makale akışta yok ({feed})"
    status, _body = _delete_account(api, token, _password_body(PASSWORD))
    assert status == 204  # AC-account-deletion-007/1
    feed = _get_ok(api, "/api/articles/feed", token=remaining_token)
    assert feed["articlesCount"] == 0  # AC-account-deletion-007/2


# Silmede şifre ve oturum kontrolü


def test_delete_with_wrong_password(api, record_property):
    record_property("wi", "AC-account-deletion-008")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    status, body = _delete_account(api, token, _password_body(WRONG_PASSWORD))
    assert status == 422  # AC-account-deletion-008/1
    assert body == PASSWORD_INVALID  # AC-account-deletion-008/2
    assert api.get("/api/user", token=token)[0] == 200  # AC-account-deletion-008/3
    assert api.get(f"/api/articles/{slug}")[0] == 200  # AC-account-deletion-008/4


def test_delete_without_password(api, record_property):
    record_property("wi", "AC-account-deletion-009")
    _, token = _register(api)
    status, body = _delete_account(api, token, None)
    assert status == 422  # AC-account-deletion-009/1
    assert body == PASSWORD_BLANK  # AC-account-deletion-009/2
    assert api.get("/api/user", token=token)[0] == 200  # AC-account-deletion-009/3


def test_delete_with_non_string_password(api, record_property):
    record_property("wi", "AC-account-deletion-010")
    _, token = _register(api)
    status, body = _delete_account(api, token, _password_body(5))
    assert status == 422  # AC-account-deletion-010/1
    assert body == PASSWORD_INVALID  # AC-account-deletion-010/2


def test_delete_without_token(api, record_property):
    record_property("wi", "AC-account-deletion-011")
    status, body = _delete_account(api, None, None)
    assert status == 401  # AC-account-deletion-011/1
    assert body == TOKEN_MISSING  # AC-account-deletion-011/2


def test_repeated_delete(api, record_property):
    record_property("wi", "AC-account-deletion-012")
    _, token = _register(api)
    _delete_ok(api, token)
    status, body = _delete_account(api, token, _password_body(PASSWORD))
    assert status == 401  # AC-account-deletion-012/1
    assert body == TOKEN_INVALID  # AC-account-deletion-012/2


# Ayarlar sayfasından hesap silme


def test_delete_through_form(page, api, base_url, record_property):
    record_property("wi", "AC-account-deletion-013")
    user, token = _register(api)
    _open_settings(page, token, user)
    button = _delete_button(page)
    page.fill('input[name="currentPassword"]', PASSWORD)
    button.click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-account-deletion-013/1
    expect(_navbar_link(page, "Sign in")).to_be_visible()  # AC-account-deletion-013/3
    assert page.evaluate("() => localStorage.getItem('jwtToken')") is None  # AC-account-deletion-013/2
    assert api.get(f"/api/profiles/{user['username']}")[0] == 404  # AC-account-deletion-013/4


def test_form_with_wrong_password(page, api, base_url, record_property):
    record_property("wi", "AC-account-deletion-014")
    user, token = _register(api)
    _open_settings(page, token, user)
    button = _delete_button(page)
    page.fill('input[name="currentPassword"]', WRONG_PASSWORD)
    button.click()
    expect(_error_message(page, "password is invalid")).to_be_visible()  # AC-account-deletion-014/1
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-account-deletion-014/2
    expect(_navbar_link(page, user["username"])).to_be_visible()  # AC-account-deletion-014/3


def test_form_with_blank_password(page, api, base_url, record_property):
    record_property("wi", "AC-account-deletion-015")
    user, token = _register(api)
    _open_settings(page, token, user)
    _delete_button(page).click()
    expect(_error_message(page, "password can't be blank")).to_be_visible()  # AC-account-deletion-015/1
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-account-deletion-015/2
