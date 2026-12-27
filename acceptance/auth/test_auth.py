"""auth capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import random
import re
import string
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

PASSWORD = "jakejake"
JWT = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")


def _new_user():
    username = f"jake-{uuid.uuid4().hex[:10]}"
    return {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    user = _new_user()
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _login_request(email, password):
    return {"user": {"email": email, "password": password}}


def _register_as(api, **fields):
    """Verilen alanlarla yeni bir kullanıcı kaydeder -> gönderilen bilgiler."""
    user = {**_new_user(), **fields}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user


def _long_username(length):
    """Tam `length` karakterlik, benzersiz bir username."""
    return uuid.uuid4().hex.ljust(length, "a")


def _long_email(length):
    """Tam `length` karakterlik, benzersiz, local part'ı 64 karakter olan geçerli bir e-posta."""
    local = uuid.uuid4().hex.ljust(64, "a")
    head = f"{'b' * 63}.{'c' * 63}."
    tail = ".com"
    last = "d" * (length - len(local) - len("@") - len(head) - len(tail))
    return f"{local}@{head}{last}{tail}"


def _open_form(page, path, button):
    page.goto(path)
    expect(page.get_by_role("button", name=button, exact=True)).to_be_visible()


def _nav_link(page, href, text):
    return page.locator(f'.navbar a[href="{href}"]').filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))


def _error(page, message):
    return page.locator(".error-messages li").filter(has_text=re.compile(rf"^\s*{re.escape(message)}\s*$"))


def _sign_in(page, api):
    """Yeni bir kullanıcıyı kaydedip giriş formundan giriş yaptırır."""
    user, _ = _register(api)
    _open_form(page, "/login", "Giriş Yap")
    page.fill('input[name="email"]', user["email"])
    page.fill('input[name="password"]', user["password"])
    page.get_by_role("button", name="Giriş Yap", exact=True).click()
    expect(_nav_link(page, f"/profile/{user['username']}", user["username"])).to_be_visible()
    return user


def _open_home_with_token(page, token):
    """Token'ı localStorage'a bir kez yazıp ana sayfayı yeniden açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/")


def _stored_token(page):
    return page.evaluate("() => localStorage.getItem('jwtToken')")


def _debug(page, function):
    return page.evaluate(
        "name => window.__conduit_debug__ ? window.__conduit_debug__[name]() : 'debug interface yok'", function
    )


def _auth_state(page, expected):
    """Oturum durumu `expected` olana kadar bekler ve son durumu döner."""
    try:
        page.wait_for_function(
            "state => window.__conduit_debug__?.getAuthState() === state", arg=expected, timeout=5000
        )
    except PlaywrightTimeoutError:
        pass  # sonucu çağıran assertion değerlendirir
    return _debug(page, "getAuthState")


# Kullanıcı kaydı


def test_register_with_valid_data(page, record_property):
    record_property("wi", "AC-auth-001")
    new = _new_user()
    response = page.request.post("/api/users", data={"user": new})
    assert response.status == 201  # AC-auth-001/1
    assert response.headers["content-type"].startswith("application/json")  # AC-auth-001/2
    user = response.json()["user"]
    assert user["username"] == new["username"]  # AC-auth-001/3
    assert user["email"] == new["email"]  # AC-auth-001/4
    assert user["bio"] is None  # AC-auth-001/5
    assert user["image"] is None  # AC-auth-001/6
    assert JWT.match(user["token"])  # AC-auth-001/7
    assert "password" not in user  # AC-auth-001/8


# Alan doğrulaması


def test_register_with_all_fields_missing(api, record_property):
    record_property("wi", "AC-auth-002")
    status, body = api.post("/api/users", {"user": {}})
    assert status == 422  # AC-auth-002/1
    assert body == {"errors": {"username": ["can't be blank"], "email": ["can't be blank"], "password": ["can't be blank"]}}  # AC-auth-002/2


def test_register_with_empty_and_null_fields(api, record_property):
    record_property("wi", "AC-auth-003")
    status, body = api.post("/api/users", {"user": {"username": "", "email": _new_user()["email"], "password": None}})
    assert status == 422  # AC-auth-003/1
    assert body == {"errors": {"username": ["can't be blank"], "password": ["can't be blank"]}}  # AC-auth-003/2


def test_register_with_invalid_email(api, record_property):
    record_property("wi", "AC-auth-004")
    status, body = api.post("/api/users", {"user": {**_new_user(), "email": "not-an-email"}})
    assert status == 422  # AC-auth-004/1
    assert body == {"errors": {"email": ["is invalid"]}}  # AC-auth-004/2


def test_register_with_non_string_field(api, record_property):
    record_property("wi", "AC-auth-005")
    status, body = api.post("/api/users", {"user": {**_new_user(), "username": 5}})
    assert status == 422  # AC-auth-005/1
    assert body == {"errors": {"username": ["is invalid"]}}  # AC-auth-005/2


def test_validation_precedes_uniqueness(api, record_property):
    record_property("wi", "AC-auth-006")
    existing, _ = _register(api)
    status, body = api.post("/api/users", {"user": {**existing, "email": "not-an-email"}})
    assert status == 422  # AC-auth-006/1
    assert body == {"errors": {"email": ["is invalid"]}}  # AC-auth-006/2


# Username ve e-posta tekliği


def test_register_with_taken_username(api, record_property):
    record_property("wi", "AC-auth-007")
    existing, _ = _register(api)
    status, body = api.post("/api/users", {"user": {**_new_user(), "username": existing["username"]}})
    assert status == 409  # AC-auth-007/1
    assert body == {"errors": {"username": ["has already been taken"]}}  # AC-auth-007/2


def test_register_with_taken_email(api, record_property):
    record_property("wi", "AC-auth-008")
    existing, _ = _register(api)
    status, body = api.post("/api/users", {"user": {**_new_user(), "email": existing["email"]}})
    assert status == 409  # AC-auth-008/1
    assert body == {"errors": {"email": ["has already been taken"]}}  # AC-auth-008/2


def test_register_with_taken_username_and_email(api, record_property):
    record_property("wi", "AC-auth-009")
    existing, _ = _register(api)
    status, body = api.post("/api/users", {"user": existing})
    assert status == 409  # AC-auth-009/1
    assert body == {"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}  # AC-auth-009/2


def test_register_with_username_in_other_case(api, record_property):
    record_property("wi", "AC-auth-031")
    existing, _ = _register(api)
    status, body = api.post("/api/users", {"user": {**_new_user(), "username": existing["username"].upper()}})
    assert status == 409  # AC-auth-031/1
    assert body == {"errors": {"username": ["has already been taken"]}}  # AC-auth-031/2


def test_register_with_email_in_other_case(api, record_property):
    record_property("wi", "AC-auth-032")
    suffix = uuid.uuid4().hex[:10]
    _register_as(api, email=f"foo-{suffix}@x.com")
    status, body = api.post("/api/users", {"user": {**_new_user(), "email": f"Foo-{suffix}@X.com"}})
    assert status == 409  # AC-auth-032/1
    assert body == {"errors": {"email": ["has already been taken"]}}  # AC-auth-032/2


def test_concurrent_registrations_with_same_email(api, record_property):
    record_property("wi", "AC-auth-033")
    suffix = uuid.uuid4().hex[:10]
    users = [{**_new_user(), "email": email} for email in (f"foo-{suffix}@x.com", f"FOO-{suffix}@x.com")]
    barrier = threading.Barrier(len(users))

    def register(user):
        barrier.wait(timeout=10)
        return api.post("/api/users", {"user": user})[0]

    with ThreadPoolExecutor(max_workers=len(users)) as pool:
        statuses = list(pool.map(register, users))
    assert statuses.count(201) == 1, statuses  # AC-auth-033/1
    assert statuses.count(409) == 1, statuses  # AC-auth-033/2


# Kayıtta kenar boşluğu


def test_register_trims_edges_and_keeps_case(api, record_property):
    record_property("wi", "AC-auth-036")
    suffix = uuid.uuid4().hex[:10]
    username = f"JakeDoe{suffix}"
    email = f"Jake.Doe.{suffix}@jake.jake"
    status, body = api.post(
        "/api/users", {"user": {"username": f"  {username}  ", "email": f"  {email}  ", "password": PASSWORD}}
    )
    assert status == 201  # AC-auth-036/1
    assert body["user"]["username"] == username  # AC-auth-036/2
    assert body["user"]["email"] == email  # AC-auth-036/3


def test_register_with_whitespace_only_fields(api, record_property):
    record_property("wi", "AC-auth-037")
    status, body = api.post("/api/users", {"user": {"username": "   ", "email": "   ", "password": PASSWORD}})
    assert status == 422  # AC-auth-037/1
    assert body == {"errors": {"username": ["can't be blank"], "email": ["can't be blank"]}}  # AC-auth-037/2


def test_register_taken_values_with_surrounding_spaces(api, record_property):
    record_property("wi", "AC-auth-038")
    existing, _ = _register(api)
    padded = {"username": f" {existing['username']} ", "email": f" {existing['email']} ", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": padded})
    assert status == 409  # AC-auth-038/1
    assert body == {"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}  # AC-auth-038/2


# Kayıtta uzunluk sınırı


def test_register_with_values_at_length_limit(api, record_property):
    record_property("wi", "AC-auth-039")
    new = {"username": f"  {_long_username(100)}  ", "email": _long_email(254), "password": PASSWORD}
    status, body = api.post("/api/users", {"user": new})
    assert status == 201  # AC-auth-039/1
    assert len(body["user"]["username"]) == 100  # AC-auth-039/2
    assert len(body["user"]["email"]) == 254  # AC-auth-039/3


def test_register_with_values_over_length_limit(api, record_property):
    record_property("wi", "AC-auth-040")
    new = {"username": _long_username(101), "email": _long_email(255), "password": PASSWORD}
    status, body = api.post("/api/users", {"user": new})
    assert status == 422  # AC-auth-040/1
    assert body == {"errors": {"username": ["is too long (maximum is 100 characters)"], "email": ["is too long (maximum is 254 characters)"]}}  # AC-auth-040/2


def test_register_with_huge_username(api, record_property):
    record_property("wi", "AC-auth-041")
    username = "".join(random.choices(string.ascii_letters + string.digits, k=100_000))
    status, body = api.post("/api/users", {"user": {**_new_user(), "username": username}})
    assert status == 422  # AC-auth-041/1
    assert body == {"errors": {"username": ["is too long (maximum is 100 characters)"]}}  # AC-auth-041/2


# Giriş


def test_login_with_valid_credentials(api, record_property):
    record_property("wi", "AC-auth-010")
    existing, _ = _register(api)
    status, body = api.post("/api/users/login", _login_request(existing["email"], existing["password"]))
    assert status == 200  # AC-auth-010/1
    assert body["user"]["username"] == existing["username"]  # AC-auth-010/2
    assert body["user"]["email"] == existing["email"]  # AC-auth-010/3
    assert api.get("/api/user", token=body["user"]["token"])[0] == 200  # AC-auth-010/4


def test_login_with_wrong_password(api, record_property):
    record_property("wi", "AC-auth-011")
    existing, _ = _register(api)
    status, body = api.post("/api/users/login", _login_request(existing["email"], "wrong-password"))
    assert status == 401  # AC-auth-011/1
    assert body == {"errors": {"credentials": ["invalid"]}}  # AC-auth-011/2


def test_login_with_unknown_email(api, record_property):
    record_property("wi", "AC-auth-012")
    status, body = api.post("/api/users/login", _login_request("nobody@jake.jake", PASSWORD))
    assert status == 401  # AC-auth-012/1
    assert body == {"errors": {"credentials": ["invalid"]}}  # AC-auth-012/2


def test_login_with_missing_fields(api, record_property):
    record_property("wi", "AC-auth-013")
    status, body = api.post("/api/users/login", {"user": {}})
    assert status == 422  # AC-auth-013/1
    assert body == {"errors": {"email": ["can't be blank"], "password": ["can't be blank"]}}  # AC-auth-013/2


def test_login_with_invalid_email(api, record_property):
    record_property("wi", "AC-auth-014")
    status, body = api.post("/api/users/login", _login_request("not-an-email", PASSWORD))
    assert status == 422  # AC-auth-014/1
    assert body == {"errors": {"email": ["is invalid"]}}  # AC-auth-014/2


def test_login_with_email_in_other_case(api, record_property):
    record_property("wi", "AC-auth-034")
    suffix = uuid.uuid4().hex[:10]
    existing = _register_as(api, email=f"Jake.Doe.{suffix}@jake.jake")
    status, body = api.post(
        "/api/users/login", _login_request(f"jake.doe.{suffix}@JAKE.JAKE", existing["password"])
    )
    assert status == 200  # AC-auth-034/1
    assert body["user"]["email"] == existing["email"]  # AC-auth-034/2


def test_login_with_surrounding_spaces_in_email(api, record_property):
    record_property("wi", "AC-auth-035")
    existing, _ = _register(api)
    status, _body = api.post("/api/users/login", _login_request(f"  {existing['email']}  ", existing["password"]))
    assert status == 200  # AC-auth-035/1


# Mevcut kullanıcı


def test_current_user_with_valid_token(api, record_property):
    record_property("wi", "AC-auth-015")
    existing, token = _register(api)
    status, body = api.get("/api/user", token=token)
    assert status == 200  # AC-auth-015/1
    assert body["user"]["username"] == existing["username"]  # AC-auth-015/2
    assert body["user"]["email"] == existing["email"]  # AC-auth-015/3
    assert JWT.match(body["user"]["token"])  # AC-auth-015/4


def test_current_user_without_token(api, record_property):
    record_property("wi", "AC-auth-016")
    status, body = api.get("/api/user")
    assert status == 401  # AC-auth-016/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-auth-016/2


def test_current_user_with_invalid_token(api, record_property):
    record_property("wi", "AC-auth-017")
    status, body = api.get("/api/user", token="abc.def.ghi")
    assert status == 401  # AC-auth-017/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-auth-017/2


def test_current_user_with_other_scheme(page, api, record_property):
    record_property("wi", "AC-auth-018")
    _, token = _register(api)
    response = page.request.get("/api/user", headers={"Authorization": f"Bearer {token}"})
    assert response.status == 401  # AC-auth-018/1
    assert response.json() == {"errors": {"token": ["is missing"]}}  # AC-auth-018/2


# Kayıt ve giriş formları


def test_register_through_form(page, base_url, record_property):
    record_property("wi", "AC-auth-019")
    new = _new_user()
    _open_form(page, "/register", "Kayıt Ol")
    page.fill('input[name="username"]', new["username"])
    page.fill('input[name="email"]', new["email"])
    page.fill('input[name="password"]', new["password"])
    page.get_by_role("button", name="Kayıt Ol", exact=True).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/")  # AC-auth-019/1
    expect(page.locator(".navbar")).to_contain_text(new["username"])  # AC-auth-019/2
    assert _stored_token(page)  # AC-auth-019/3


def test_login_through_form(page, api, base_url, record_property):
    record_property("wi", "AC-auth-020")
    existing, _ = _register(api)
    _open_form(page, "/login", "Giriş Yap")
    page.fill('input[name="email"]', existing["email"])
    page.fill('input[name="password"]', existing["password"])
    page.get_by_role("button", name="Giriş Yap", exact=True).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/")  # AC-auth-020/1
    expect(page.locator(".navbar")).to_contain_text(existing["username"])  # AC-auth-020/2
    assert _stored_token(page)  # AC-auth-020/3


def test_register_form_shows_taken_email(page, api, base_url, record_property):
    record_property("wi", "AC-auth-021")
    existing, _ = _register(api)
    _open_form(page, "/register", "Kayıt Ol")
    page.fill('input[name="username"]', _new_user()["username"])
    page.fill('input[name="email"]', existing["email"])
    page.fill('input[name="password"]', PASSWORD)
    page.get_by_role("button", name="Kayıt Ol", exact=True).click()
    expect(_error(page, "E-posta zaten kullanılıyor")).to_be_visible()  # AC-auth-021/1
    expect(page).to_have_url(base_url.rstrip("/") + "/register")  # AC-auth-021/2


def test_empty_register_form_shows_errors(page, record_property):
    record_property("wi", "AC-auth-022")
    _open_form(page, "/register", "Kayıt Ol")
    page.get_by_role("button", name="Kayıt Ol", exact=True).click()
    expect(_error(page, "Kullanıcı adı boş bırakılamaz")).to_be_visible()  # AC-auth-022/1
    expect(_error(page, "E-posta boş bırakılamaz")).to_be_visible()  # AC-auth-022/2
    expect(_error(page, "Şifre boş bırakılamaz")).to_be_visible()  # AC-auth-022/3


def test_login_form_shows_wrong_password(page, api, base_url, record_property):
    record_property("wi", "AC-auth-023")
    existing, _ = _register(api)
    _open_form(page, "/login", "Giriş Yap")
    page.fill('input[name="email"]', existing["email"])
    page.fill('input[name="password"]', "wrong-password")
    page.get_by_role("button", name="Giriş Yap", exact=True).click()
    expect(_error(page, "E-posta ya da şifre hatalı")).to_be_visible()  # AC-auth-023/1
    expect(page).to_have_url(base_url.rstrip("/") + "/login")  # AC-auth-023/2
    assert _stored_token(page) is None  # AC-auth-023/3


# Navbar


def test_navbar_without_session(page, record_property):
    record_property("wi", "AC-auth-024")
    page.goto("/")
    expect(_nav_link(page, "/login", "Giriş Yap")).to_be_visible()  # AC-auth-024/1
    expect(_nav_link(page, "/register", "Kayıt Ol")).to_be_visible()  # AC-auth-024/2
    expect(page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True)).to_be_visible()  # AC-auth-024/3


def test_navbar_with_session(page, api, record_property):
    record_property("wi", "AC-auth-025")
    user = _sign_in(page, api)
    page.goto("/")
    expect(_nav_link(page, f"/profile/{user['username']}", user["username"])).to_be_visible()  # AC-auth-025/1
    expect(page.locator(".navbar").get_by_role("link", name="Giriş Yap", exact=True)).to_have_count(0)  # AC-auth-025/2
    expect(page.locator(".navbar").get_by_role("link", name="Kayıt Ol", exact=True)).to_have_count(0)  # AC-auth-025/3


# Kalıcı oturum


def test_session_survives_reload(page, api, record_property):
    record_property("wi", "AC-auth-026")
    user = _sign_in(page, api)
    page.reload()
    expect(_nav_link(page, f"/profile/{user['username']}", user["username"])).to_be_visible()  # AC-auth-026/1
    assert _auth_state(page, "authenticated") == "authenticated"  # AC-auth-026/2


def test_invalid_token_is_removed_on_load(page, record_property):
    record_property("wi", "AC-auth-027")
    _open_home_with_token(page, "abc.def.ghi")
    expect(_nav_link(page, "/login", "Giriş Yap")).to_be_visible()  # AC-auth-027/1
    state = _auth_state(page, "unauthenticated")
    assert _stored_token(page) is None  # AC-auth-027/2
    assert state == "unauthenticated"  # AC-auth-027/3


def test_server_error_keeps_token(page, api, record_property):
    record_property("wi", "AC-auth-028")
    _, token = _register(api)
    page.route("**/api/user", lambda route: route.fulfill(status=500, body="error"))
    _open_home_with_token(page, token)
    assert _auth_state(page, "unavailable") == "unavailable"  # AC-auth-028/1
    assert _stored_token(page) == token  # AC-auth-028/2


# Debug interface


def test_debug_interface_with_session(page, api, record_property):
    record_property("wi", "AC-auth-029")
    user = _sign_in(page, api)
    assert _debug(page, "getToken") == _stored_token(page)  # AC-auth-029/1
    assert _auth_state(page, "authenticated") == "authenticated"  # AC-auth-029/2
    current = _debug(page, "getCurrentUser")
    assert {"username", "email", "bio", "image", "token"} <= set(current) and current["username"] == user["username"]  # AC-auth-029/3


def test_debug_interface_without_session(page, record_property):
    record_property("wi", "AC-auth-030")
    page.goto("/")
    _auth_state(page, "unauthenticated")
    assert _debug(page, "getToken") is None  # AC-auth-030/1
    assert _debug(page, "getAuthState") == "unauthenticated"  # AC-auth-030/2
    assert _debug(page, "getCurrentUser") is None  # AC-auth-030/3
