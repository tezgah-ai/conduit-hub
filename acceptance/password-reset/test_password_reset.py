"""password-reset capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
Gönderilen mailler test posta kutusundan (`GET /api/test/mails`) okunur.
"""
import re
import time
import uuid
from urllib.parse import parse_qs, quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
NEW_PASSWORD = "newpassword"
RESET_PATH = "/api/users/password-reset"
URL = re.compile(r"""https?://[^\s"'<>]+""")
TOKEN_INVALID = {"errors": {"token": ["is invalid"]}}
SENT_TEXT = "Bu e-postaya ait bir hesap varsa yenileme bağlantısı gönderdik."
RESET_TEXT = "Şifreniz yenilendi. Yeni şifrenizle giriş yapın."


def _suffix():
    return uuid.uuid4().hex[:10]


def _register(api, email=None):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, oturum token'ı)."""
    username = f"jake-{_suffix()}"
    user = {"username": username, "email": email or f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _request(api, email):
    return api.post(RESET_PATH, {"user": {"email": email}})


def _reset(api, token, password):
    return api.put(RESET_PATH, {"user": {"token": token, "password": password}})


def _login_status(api, email, password):
    return api.post("/api/users/login", {"user": {"email": email, "password": password}})[0]


def _get_mails(api, email):
    return api.get(f"/api/test/mails?to={quote(email)}")


def _wait_mails(api, email, count=1):
    """Adrese en az `count` mail yazılana kadar en çok 5 saniye bekler -> son (status, gövde)."""
    for _ in range(50):
        status, body = _get_mails(api, email)
        if status == 200 and len(body["mails"]) >= count:
            break
        time.sleep(0.1)
    return status, body


def _mails(api, email, count=1):
    """Ön koşul: adrese en az `count` mail yazılmıştır -> mailler (en yeni önce)."""
    status, body = _wait_mails(api, email, count)
    assert status == 200 and len(body["mails"]) >= count, f"ön koşul: {count} mail bekleniyordu ({status}, {body})"
    return body["mails"]


def _reset_links(text):
    """Metindeki, yolu `/reset-password` olan ve `token` parametresi taşıyan URL'ler."""
    links = []
    for match in URL.findall(text):
        link = match.rstrip(".,;:!?)]}")
        parts = urlsplit(link)
        if parts.path == "/reset-password" and parse_qs(parts.query).get("token"):
            links.append(link)
    return links


def _link_in(mail):
    links = _reset_links(mail["body"])
    assert links, f"ön koşul: mailde şifre yenileme bağlantısı yok ({mail})"
    return links[0]


def _token_in(mail):
    return parse_qs(urlsplit(_link_in(mail)).query)["token"][0]


def _ask_link(api, email, count=1):
    """Ön koşul: bağlantı istenir ve `count`. mail beklenir -> mailler (en yeni önce)."""
    status, body = _request(api, email)
    assert status == 204, f"ön koşul: bağlantı istenemedi ({status}, {body})"
    return _mails(api, email, count)


def _user_with_token(api):
    """Kayıtlı ve bağlantı istemiş kullanıcı -> (bilgiler, oturum token'ı, maildeki reset token'ı)."""
    user, session = _register(api)
    mail = _ask_link(api, user["email"])[0]
    return user, session, _token_in(mail)


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_forgot_password(page):
    page.goto("/forgot-password")
    expect(page.locator('input[name="email"]')).to_be_visible()


def _send_button(page):
    return page.get_by_role("button", name="Yenileme bağlantısı gönder")


def _submit_new_password(page, password):
    field = page.locator('input[name="password"]')
    expect(field).to_be_visible()
    field.fill(password)
    page.get_by_role("button", name="Şifreyi yenile").click()


# Şifre yenileme bağlantısı isteme


def test_registered_email_receives_link(api, base_url, record_property):
    record_property("wi", "AC-password-reset-001")
    user, _ = _register(api)
    status, _body = _request(api, user["email"])
    assert status == 204  # AC-password-reset-001/1
    _, body = _wait_mails(api, user["email"])
    mails = (body or {}).get("mails", [])
    assert mails and mails[0]["to"] == user["email"]  # AC-password-reset-001/2
    assert any(link.startswith(_url(base_url, "/")) for link in _reset_links(mails[0]["body"]))  # AC-password-reset-001/3


def test_unknown_email_gets_same_response(api, record_property):
    record_property("wi", "AC-password-reset-002")
    email = f"nobody-{_suffix()}@jake.jake"
    status, _body = _request(api, email)
    assert status == 204  # AC-password-reset-002/1
    status, body = _get_mails(api, email)
    assert status == 200 and body["mails"] == []  # AC-password-reset-002/2


def test_email_case_and_surrounding_spaces(api, record_property):
    record_property("wi", "AC-password-reset-003")
    suffix = _suffix()
    user, _ = _register(api, email=f"Jake.Doe-{suffix}@jake.jake")
    status, _body = _request(api, f"  jake.doe-{suffix}@JAKE.JAKE  ")
    assert status == 204  # AC-password-reset-003/1
    _, body = _wait_mails(api, user["email"])
    assert any(_reset_links(mail["body"]) for mail in (body or {}).get("mails", []))  # AC-password-reset-003/2


def test_missing_email(api, record_property):
    record_property("wi", "AC-password-reset-004")
    status, body = api.post(RESET_PATH, {"user": {}})
    assert status == 422  # AC-password-reset-004/1
    assert body == {"errors": {"email": ["can't be blank"]}}  # AC-password-reset-004/2


def test_invalid_email(api, record_property):
    record_property("wi", "AC-password-reset-005")
    status, body = _request(api, "not-an-email")
    assert status == 422  # AC-password-reset-005/1
    assert body == {"errors": {"email": ["is invalid"]}}  # AC-password-reset-005/2


# Bağlantıyla yeni şifre belirleme


def test_new_password_is_set(api, record_property):
    record_property("wi", "AC-password-reset-006")
    user, _, token = _user_with_token(api)
    status, _body = _reset(api, token, NEW_PASSWORD)
    assert status == 204  # AC-password-reset-006/1
    assert _login_status(api, user["email"], NEW_PASSWORD) == 200  # AC-password-reset-006/2
    assert _login_status(api, user["email"], PASSWORD) == 401  # AC-password-reset-006/3


def test_used_link_is_rejected(api, record_property):
    record_property("wi", "AC-password-reset-007")
    user, _, token = _user_with_token(api)
    status, body = _reset(api, token, NEW_PASSWORD)
    assert status == 204, f"ön koşul: şifre değiştirilemedi ({status}, {body})"
    status, body = _reset(api, token, "thirdpassword")
    assert status == 422  # AC-password-reset-007/1
    assert body == TOKEN_INVALID  # AC-password-reset-007/2
    assert _login_status(api, user["email"], NEW_PASSWORD) == 200  # AC-password-reset-007/3


def test_made_up_token_is_rejected(api, record_property):
    record_property("wi", "AC-password-reset-008")
    status, body = _reset(api, "not-a-real-token", NEW_PASSWORD)
    assert status == 422  # AC-password-reset-008/1
    assert body == TOKEN_INVALID  # AC-password-reset-008/2


def test_missing_fields(api, record_property):
    record_property("wi", "AC-password-reset-009")
    status, body = api.put(RESET_PATH, {"user": {}})
    assert status == 422  # AC-password-reset-009/1
    assert body == {"errors": {"token": ["can't be blank"], "password": ["can't be blank"]}}  # AC-password-reset-009/2


def test_blank_password_does_not_consume_link(api, record_property):
    record_property("wi", "AC-password-reset-010")
    _, _, token = _user_with_token(api)
    status, body = _reset(api, token, "")
    assert status == 422, f"ön koşul: boş şifre reddedilmedi ({status}, {body})"
    status, _body = _reset(api, token, NEW_PASSWORD)
    assert status == 204  # AC-password-reset-010/1


# Eski bağlantıların geçersizleşmesi


def test_new_link_invalidates_previous(api, record_property):
    record_property("wi", "AC-password-reset-011")
    user, _, first_token = _user_with_token(api)
    _ask_link(api, user["email"], count=2)
    status, body = _reset(api, first_token, NEW_PASSWORD)
    assert status == 422  # AC-password-reset-011/1
    assert body == TOKEN_INVALID  # AC-password-reset-011/2


def test_password_change_in_settings_invalidates_link(api, record_property):
    record_property("wi", "AC-password-reset-012")
    _, session, token = _user_with_token(api)
    status, body = api.put("/api/user", {"user": {"password": "settingspassword"}}, token=session)
    assert status == 200, f"ön koşul: şifre ayarlardan değiştirilemedi ({status}, {body})"
    status, body = _reset(api, token, NEW_PASSWORD)
    assert status == 422  # AC-password-reset-012/1
    assert body == TOKEN_INVALID  # AC-password-reset-012/2


# Test posta kutusu


def test_mails_are_listed_newest_first(api, record_property):
    record_property("wi", "AC-password-reset-013")
    user, _ = _register(api)
    _ask_link(api, user["email"])
    _ask_link(api, user["email"], count=2)
    status, body = _get_mails(api, user["email"])
    assert status == 200  # AC-password-reset-013/1
    mails = body["mails"]
    assert len(mails) == 2  # AC-password-reset-013/2
    assert _reset(api, _token_in(mails[0]), NEW_PASSWORD)[0] == 204  # AC-password-reset-013/3


# Şifre yenileme sayfaları


def test_login_page_links_to_forgot_password(page, base_url, record_property):
    record_property("wi", "AC-password-reset-014")
    page.goto("/login")
    link = page.get_by_role("link", name="Şifremi unuttum")
    expect(link).to_be_visible()
    link.click()
    expect(page).to_have_url(_url(base_url, "/forgot-password"))  # AC-password-reset-014/1
    expect(page.locator('input[name="email"]')).to_be_visible()
    expect(_send_button(page)).to_be_visible()  # AC-password-reset-014/2


def test_request_link_from_form(page, api, record_property):
    record_property("wi", "AC-password-reset-015")
    user, _ = _register(api)
    _open_forgot_password(page)
    page.locator('input[name="email"]').fill(user["email"])
    _send_button(page).click()
    expect(page.get_by_text(SENT_TEXT)).to_be_visible()  # AC-password-reset-015/1
    _, body = _wait_mails(api, user["email"])
    assert any(_reset_links(mail["body"]) for mail in (body or {}).get("mails", []))  # AC-password-reset-015/2


def test_set_new_password_from_link(page, api, base_url, record_property):
    record_property("wi", "AC-password-reset-016")
    user, _ = _register(api)
    mail = _ask_link(api, user["email"])[0]
    page.goto(_link_in(mail))
    _submit_new_password(page, NEW_PASSWORD)
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-password-reset-016/1
    expect(page.get_by_text(RESET_TEXT)).to_be_visible()  # AC-password-reset-016/2
    assert _login_status(api, user["email"], NEW_PASSWORD) == 200  # AC-password-reset-016/3


def test_invalid_link_shows_error(page, record_property):
    record_property("wi", "AC-password-reset-017")
    page.goto("/reset-password?token=not-a-real-token")
    _submit_new_password(page, NEW_PASSWORD)
    expect(page.locator(".error-messages")).to_contain_text("Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş")  # AC-password-reset-017/1
    assert urlsplit(page.url).path == "/reset-password"  # AC-password-reset-017/2


def test_blank_email_form_shows_error(page, record_property):
    record_property("wi", "AC-password-reset-018")
    _open_forgot_password(page)
    _send_button(page).click()
    expect(page.locator(".error-messages")).to_contain_text("E-posta boş bırakılamaz")  # AC-password-reset-018/1
