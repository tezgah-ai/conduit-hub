"""settings capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import uuid
from urllib.parse import unquote_to_bytes
from xml.etree import ElementTree

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

PASSWORD = "jakejake"
NEW_PASSWORD = "newpassword"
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


def _update(api, token, fields):
    return api.put("/api/user", {"user": fields}, token=token)


def _register_with_profile(api):
    """`bio` ve `image` değerleri dolu bir kullanıcı -> (bilgiler, token)."""
    user, token = _register(api)
    profile = {"bio": "I work at statefarm", "image": f"https://example.com/{user['username']}.png"}
    status, body = _update(api, token, profile)
    assert status == 200, f"ön koşul: bio ve image yazılamadı ({status}, {body})"
    return {**user, **profile}, token


def _current_user(api, token):
    status, body = api.get("/api/user", token=token)
    assert status == 200, f"GET /api/user başarısız ({status}, {body})"
    return body["user"]


def _login_status(api, email, password):
    return api.post("/api/users/login", {"user": {"email": email, "password": password}})[0]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_settings(page, token, user):
    """`/settings` sayfasını açar ve form kullanıcının bilgileriyle dolana kadar bekler."""
    _open_with_token(page, token, "/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])


def _save(page):
    """`Ayarları Kaydet` butonuna basar ve `PUT /api/user` cevabını bekler."""
    with page.expect_response(lambda r: r.url.endswith("/api/user") and r.request.method == "PUT"):
        page.get_by_role("button", name="Ayarları Kaydet").click()


def _navbar_link(page, name):
    return page.locator(".navbar").get_by_role("link", name=name)


def _stored_token(page):
    return page.evaluate("() => localStorage.getItem('jwtToken')")


def _auth_state(page, expected):
    """Oturum durumu `expected` olana kadar bekler ve son durumu döner."""
    try:
        page.wait_for_function(
            "state => window.__conduit_debug__?.getAuthState() === state", arg=expected, timeout=5000
        )
    except PlaywrightTimeoutError:
        pass  # sonucu çağıran assertion değerlendirir
    return page.evaluate(
        "() => window.__conduit_debug__ ? window.__conduit_debug__.getAuthState() : 'debug interface yok'"
    )


# Kullanıcı bilgilerini güncelleme


def test_update_sent_fields(api, record_property):
    record_property("wi", "AC-settings-001")
    existing, token = _register(api)
    status, body = _update(api, token, {"bio": "I like to skateboard", "image": "https://example.com/jake.png"})
    assert status == 200  # AC-settings-001/1
    user = body["user"]
    assert user["bio"] == "I like to skateboard"  # AC-settings-001/2
    assert user["image"] == "https://example.com/jake.png"  # AC-settings-001/3
    assert user["username"] == existing["username"]  # AC-settings-001/4
    assert user["email"] == existing["email"]  # AC-settings-001/5
    assert JWT.match(user["token"]) and api.get("/api/user", token=user["token"])[0] == 200  # AC-settings-001/6
    assert "password" not in user  # AC-settings-001/7


def test_update_username_and_email(api, record_property):
    record_property("wi", "AC-settings-002")
    _, token = _register(api)
    new = _new_user()
    status, _body = _update(api, token, {"username": new["username"], "email": new["email"]})
    assert status == 200  # AC-settings-002/1
    current = _current_user(api, token)
    assert current["username"] == new["username"]  # AC-settings-002/2
    assert current["email"] == new["email"]  # AC-settings-002/3


def test_empty_string_and_null_clear_bio_and_image(api, record_property):
    record_property("wi", "AC-settings-003")
    _, token = _register_with_profile(api)
    status, body = _update(api, token, {"bio": "", "image": None})
    assert status == 200  # AC-settings-003/1
    assert body["user"]["bio"] is None  # AC-settings-003/2
    assert body["user"]["image"] is None  # AC-settings-003/3


def test_empty_update_changes_nothing(api, record_property):
    record_property("wi", "AC-settings-004")
    _, token = _register(api)
    before = _current_user(api, token)
    status, body = _update(api, token, {})
    assert status == 200  # AC-settings-004/1
    fields = ("username", "email", "bio", "image")
    assert {f: body["user"][f] for f in fields} == {f: before[f] for f in fields}  # AC-settings-004/2


def test_change_password(api, record_property):
    record_property("wi", "AC-settings-005")
    existing, token = _register(api)
    status, _body = _update(api, token, {"password": NEW_PASSWORD})
    assert status == 200  # AC-settings-005/1
    assert _login_status(api, existing["email"], NEW_PASSWORD) == 200  # AC-settings-005/2
    assert _login_status(api, existing["email"], PASSWORD) == 401  # AC-settings-005/3


# Güncellemede alan doğrulaması


def test_update_with_blank_required_fields(api, record_property):
    record_property("wi", "AC-settings-006")
    _, token = _register(api)
    status, body = _update(api, token, {"email": "", "username": None, "password": ""})
    assert status == 422  # AC-settings-006/1
    assert body == {"errors": {"email": ["can't be blank"], "username": ["can't be blank"], "password": ["can't be blank"]}}  # AC-settings-006/2


def test_update_with_invalid_fields(api, record_property):
    record_property("wi", "AC-settings-007")
    _, token = _register(api)
    status, body = _update(api, token, {"email": "not-an-email", "bio": 5})
    assert status == 422  # AC-settings-007/1
    assert body == {"errors": {"email": ["is invalid"], "bio": ["is invalid"]}}  # AC-settings-007/2


def test_rejected_update_is_not_partially_applied(api, record_property):
    record_property("wi", "AC-settings-008")
    _, token = _register(api)
    status, _body = _update(api, token, {"bio": "yeni", "email": "not-an-email"})
    assert status == 422  # AC-settings-008/1
    assert _current_user(api, token)["bio"] is None  # AC-settings-008/2


# Güncellemede username ve e-posta tekliği


def test_update_with_taken_username(api, record_property):
    record_property("wi", "AC-settings-009")
    other, _ = _register(api)
    existing, token = _register(api)
    status, body = _update(api, token, {"username": other["username"]})
    assert status == 409  # AC-settings-009/1
    assert body == {"errors": {"username": ["has already been taken"]}}  # AC-settings-009/2
    assert _current_user(api, token)["username"] == existing["username"]  # AC-settings-009/3


def test_update_with_taken_email(api, record_property):
    record_property("wi", "AC-settings-010")
    other, _ = _register(api)
    _, token = _register(api)
    status, body = _update(api, token, {"email": other["email"]})
    assert status == 409  # AC-settings-010/1
    assert body == {"errors": {"email": ["has already been taken"]}}  # AC-settings-010/2


def test_update_with_own_username_and_email(api, record_property):
    record_property("wi", "AC-settings-011")
    existing, token = _register(api)
    status, _body = _update(api, token, {"username": existing["username"], "email": existing["email"]})
    assert status == 200  # AC-settings-011/1


def test_update_with_taken_values_in_other_case(api, record_property):
    record_property("wi", "AC-settings-029")
    other, _ = _register(api)
    existing, token = _register(api)
    status, body = _update(api, token, {"username": other["username"].upper(), "email": other["email"].upper()})
    assert status == 409  # AC-settings-029/1
    assert body == {"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}  # AC-settings-029/2
    assert _current_user(api, token)["username"] == existing["username"]  # AC-settings-029/3


def test_change_case_of_own_username(api, record_property):
    record_property("wi", "AC-settings-030")
    existing, token = _register(api)
    username = existing["username"].capitalize()
    status, body = _update(api, token, {"username": username})
    assert status == 200  # AC-settings-030/1
    assert body["user"]["username"] == username  # AC-settings-030/2


# Güncellemede kenar boşluğu ve uzunluk sınırı


def test_update_trims_edges(api, record_property):
    record_property("wi", "AC-settings-026")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    username = f"JakeNew{suffix}"
    email = f"Jake.New.{suffix}@jake.jake"
    status, body = _update(api, token, {"username": f"  {username}  ", "email": f"  {email}  "})
    assert status == 200  # AC-settings-026/1
    assert body["user"]["username"] == username  # AC-settings-026/2
    assert body["user"]["email"] == email  # AC-settings-026/3


def test_update_with_whitespace_only_fields(api, record_property):
    record_property("wi", "AC-settings-027")
    existing, token = _register(api)
    status, body = _update(api, token, {"username": "   ", "email": "   "})
    assert status == 422  # AC-settings-027/1
    assert body == {"errors": {"username": ["can't be blank"], "email": ["can't be blank"]}}  # AC-settings-027/2
    assert _current_user(api, token)["username"] == existing["username"]  # AC-settings-027/3


def test_update_with_values_over_length_limit(api, record_property):
    record_property("wi", "AC-settings-028")
    _, token = _register(api)
    before = _current_user(api, token)
    username = uuid.uuid4().hex.ljust(101, "a")
    # 255 karakter: 64 karakterlik local part ve en çok 63 karakterlik domain label'ları
    email = f"{uuid.uuid4().hex.ljust(64, 'a')}@{'b' * 63}.{'c' * 63}.{'d' * 58}.com"
    status, body = _update(api, token, {"username": username, "email": email, "bio": "yeni"})
    assert status == 422  # AC-settings-028/1
    assert body == {"errors": {"username": ["is too long (maximum is 100 characters)"], "email": ["is too long (maximum is 254 characters)"]}}  # AC-settings-028/2
    assert _current_user(api, token)["bio"] == before["bio"]  # AC-settings-028/3


# Güncelleme kimlik doğrulaması ister


def test_update_without_token(api, record_property):
    record_property("wi", "AC-settings-012")
    status, body = api.put("/api/user", {"user": {"email": "not-an-email"}})
    assert status == 401  # AC-settings-012/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-settings-012/2


def test_update_with_invalid_token(api, record_property):
    record_property("wi", "AC-settings-013")
    status, body = api.put("/api/user", {"user": {}}, token="abc.def.ghi")
    assert status == 401  # AC-settings-013/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-settings-013/2


# Ayarlar sayfası formu


def test_settings_form_is_prefilled(page, api, record_property):
    record_property("wi", "AC-settings-014")
    user, token = _register_with_profile(api)
    _open_with_token(page, token, "/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])  # AC-settings-014/1
    expect(page.locator('input[name="email"]')).to_have_value(user["email"])  # AC-settings-014/2
    expect(page.locator('textarea[name="bio"]')).to_have_value(user["bio"])  # AC-settings-014/3
    expect(page.locator('input[name="image"]')).to_have_value(user["image"])  # AC-settings-014/4
    expect(page.locator('input[name="password"]')).to_have_value("")  # AC-settings-014/5


# Ayarların formdan kaydedilmesi


def test_save_through_form(page, api, base_url, record_property):
    record_property("wi", "AC-settings-015")
    user, token = _register(api)
    _open_settings(page, token, user)
    username = _new_user()["username"]
    image = f"https://example.com/{username}.png"
    page.fill('input[name="username"]', username)
    page.fill('textarea[name="bio"]', "I like to skateboard")
    page.fill('input[name="image"]', image)
    _save(page)
    expect(page.locator(".navbar")).to_contain_text(username)  # AC-settings-015/2
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-settings-015/1
    expect(page.locator(".navbar .user-pic")).to_have_attribute("src", image)  # AC-settings-015/3
    assert _current_user(api, token)["bio"] == "I like to skateboard"  # AC-settings-015/4


def test_save_with_blank_password(page, api, record_property):
    record_property("wi", "AC-settings-016")
    user, token = _register(api)
    _open_settings(page, token, user)
    page.fill('textarea[name="bio"]', "I like to skateboard")
    _save(page)
    page.reload()
    expect(page.locator('textarea[name="bio"]')).to_have_value("I like to skateboard")  # AC-settings-016/1
    assert _login_status(api, user["email"], PASSWORD) == 200  # AC-settings-016/2


def test_change_password_through_form(page, api, record_property):
    record_property("wi", "AC-settings-017")
    user, token = _register(api)
    _open_settings(page, token, user)
    page.fill('input[name="password"]', NEW_PASSWORD)
    _save(page)
    expect(page.locator('input[name="password"]')).to_have_value("")  # AC-settings-017/1
    assert _login_status(api, user["email"], NEW_PASSWORD) == 200  # AC-settings-017/2
    assert _login_status(api, user["email"], PASSWORD) == 401  # AC-settings-017/3


def test_form_shows_api_error(page, api, base_url, record_property):
    record_property("wi", "AC-settings-018")
    other, _ = _register(api)
    user, token = _register(api)
    _open_settings(page, token, user)
    page.fill('input[name="username"]', other["username"])
    _save(page)
    error = page.locator(".error-messages li").filter(
        has_text=re.compile(r"^\s*Kullanıcı adı zaten kullanılıyor\s*$")
    )
    expect(error).to_be_visible()  # AC-settings-018/1
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-settings-018/2
    expect(page.locator(".navbar")).to_contain_text(user["username"])  # AC-settings-018/3


def _svg_text(img):
    """`img` öğesinin SVG data URL'indeki `<text>` metni; `src` bir SVG data URL olana kadar bekler."""
    expect(img).to_have_attribute("src", re.compile(r"^data:image/svg\+xml"))
    header, data = img.get_attribute("src").split(",", 1)
    raw = base64.b64decode(data) if header.endswith(";base64") else unquote_to_bytes(data)
    texts = [el for el in ElementTree.fromstring(raw).iter() if el.tag.rsplit("}", 1)[-1] == "text"]
    assert len(texts) == 1, f"SVG'de tek bir <text> öğesi bekleniyordu: {raw!r}"
    return "".join(texts[0].itertext()).strip()


def test_removed_image_shows_initial_avatar(page, api, record_property):
    record_property("wi", "AC-settings-019")
    user, token = _register_with_profile(api)
    _open_settings(page, token, user)
    page.fill('input[name="image"]', "")
    _save(page)
    assert _svg_text(page.locator(".navbar .user-pic")) == user["username"][0].upper()  # AC-settings-019/1


# Navbar'da ayarlar linki


def test_navbar_settings_link(page, api, base_url, record_property):
    record_property("wi", "AC-settings-020")
    _, token = _register(api)
    _open_with_token(page, token, "/")
    _navbar_link(page, "Ayarlar").click()
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-settings-020/1


# Oturumu kapatma


def test_logout(page, api, base_url, record_property):
    record_property("wi", "AC-settings-021")
    user, token = _register(api)
    _open_settings(page, token, user)
    page.get_by_role("button", name="Çıkış Yap").click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-settings-021/1
    state = _auth_state(page, "unauthenticated")
    assert _stored_token(page) is None  # AC-settings-021/2
    assert state == "unauthenticated"  # AC-settings-021/3
    expect(_navbar_link(page, "Giriş Yap")).to_be_visible()  # AC-settings-021/4
    expect(_navbar_link(page, "Ayarlar")).to_have_count(0)  # AC-settings-021/5


# Ayarlar sayfasına erişim


def test_visitor_is_redirected_to_login(page, base_url, record_property):
    record_property("wi", "AC-settings-022")
    page.goto("/settings")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-settings-022/1


def test_invalid_token_is_redirected_to_login(page, base_url, record_property):
    record_property("wi", "AC-settings-023")
    _open_with_token(page, "abc.def.ghi", "/settings")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-settings-023/1


def test_reload_keeps_session(page, api, base_url, record_property):
    record_property("wi", "AC-settings-024")
    user, token = _register(api)
    _open_settings(page, token, user)
    page.reload()
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])  # AC-settings-024/2
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-settings-024/1


def test_unverifiable_session_stays_on_settings(page, api, base_url, record_property):
    record_property("wi", "AC-settings-025")
    user, token = _register(api)
    # Kontrol adımı: API çalışırken form bu adreste görünür; yoksa "input bulunmaz" satırı boş yere geçerdi.
    _open_settings(page, token, user)
    page.route("**/api/user", lambda route: route.fulfill(status=500, body="error"))
    page.reload()
    state = _auth_state(page, "unavailable")
    assert state == "unavailable", "ön koşul: oturum doğrulanamıyor durumu oluşmadı"
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-settings-025/1
    expect(page.locator('input[name="email"]')).to_have_count(0)  # AC-settings-025/2
    assert _stored_token(page) == token  # AC-settings-025/3


# Ayarlar sayfasının bölümleri

WIDE = {"width": 1280, "height": 720}
NARROW = {"width": 360, "height": 740}
SECTION_BUTTONS = ("Ayarları Kaydet", "Verilerimi İndir", "Çıkış Yap", "Hesabı Sil")
# Ölçümlerde alt piksel yuvarlama payı.
EPSILON = 0.01


def _open_settings_at(page, api, viewport):
    """Verilen pencere boyutunda, yeni bir kullanıcıyla `/settings` sayfasını açar."""
    user, token = _register(api)
    page.set_viewport_size(viewport)
    _open_settings(page, token, user)


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _heading(page, name):
    return page.get_by_role("heading", level=2, name=name, exact=True)


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def test_section_headings(page, api, record_property):
    record_property("wi", "AC-settings-031")
    _open_settings_at(page, api, WIDE)
    # Kapalı onay pencerelerindeki görünmeyen başlıklar sayfanın başlığı sayılmaz.
    headings = ["Profil", "Bildirimler", "Susturulan etiketler", "Sessize alınan yazarlar", "Verileriniz", "Silinen yazılar", "Oturum", "Hesabı sil"]
    expect(page.locator("h2:visible")).to_have_text(headings)  # AC-settings-031/1
    # Görünür `h2` başlıkları ve dört buton, belgedeki sıralarıyla.
    order = page.locator("h2, button").evaluate_all(
        """(elements, buttons) => elements
            .filter(el => el.getClientRects().length > 0)
            .map(el => ({ tag: el.tagName, text: el.textContent.trim() }))
            .filter(item => item.tag === 'H2' || buttons.includes(item.text))
            .map(item => item.text)""",
        list(SECTION_BUTTONS),
    )
    assert order == ["Profil", "Ayarları Kaydet", "Bildirimler", "Susturulan etiketler", "Sessize alınan yazarlar", "Verileriniz", "Verilerimi İndir", "Silinen yazılar", "Oturum", "Çıkış Yap", "Hesabı sil", "Hesabı Sil"]  # AC-settings-031/2


def test_wide_screen_heading_is_on_the_left(page, api, record_property):
    record_property("wi", "AC-settings-032")
    _open_settings_at(page, api, WIDE)
    heading = _box(_heading(page, "Profil"))
    field = _box(page.locator('input[name="username"]'))
    assert heading["x"] + heading["width"] <= field["x"] + EPSILON  # AC-settings-032/1


def test_narrow_screen_heading_is_on_top(page, api, record_property):
    record_property("wi", "AC-settings-033")
    _open_settings_at(page, api, NARROW)
    heading = _box(_heading(page, "Profil"))
    field = _box(page.locator('input[name="image"]'))
    assert heading["y"] + heading["height"] <= field["y"] + EPSILON  # AC-settings-033/1
    # Navbar dışındaki görünür form alanları ve butonlardan ekrana sığmayanlar.
    outside = page.locator("input, textarea, button").evaluate_all(
        """(elements, width) => elements
            .filter(el => !el.closest('nav') && el.getClientRects().length > 0)
            .filter(el => {
                const box = el.getBoundingClientRect();
                return box.left < -0.01 || box.right > width + 0.01;
            })
            .map(el => el.outerHTML.slice(0, 80))""",
        NARROW["width"],
    )
    assert outside == []  # AC-settings-033/2


# Ayarlar butonları bölümlere binmez


def test_wide_screen_save_button_does_not_overlap(page, api, record_property):
    record_property("wi", "AC-settings-034")
    _open_settings_at(page, api, WIDE)
    heading = _box(_heading(page, "Verileriniz"))
    save = _box(_button(page, "Ayarları Kaydet"))
    assert save["y"] + save["height"] <= heading["y"] - 16 + EPSILON  # AC-settings-034/1
    heights = {name: _box(_button(page, name))["height"] for name in SECTION_BUTTONS}
    assert min(heights.values()) >= 44 - EPSILON, heights  # AC-settings-034/2


def test_narrow_screen_save_button_does_not_overlap(page, api, record_property):
    record_property("wi", "AC-settings-035")
    _open_settings_at(page, api, NARROW)
    heading = _box(_heading(page, "Verileriniz"))
    save = _box(_button(page, "Ayarları Kaydet"))
    assert save["y"] + save["height"] <= heading["y"] - 16 + EPSILON  # AC-settings-035/1
    field = _box(page.locator('input[name="password"]'))
    apart = (
        save["x"] + save["width"] <= field["x"] + EPSILON
        or field["x"] + field["width"] <= save["x"] + EPSILON
        or save["y"] + save["height"] <= field["y"] + EPSILON
        or field["y"] + field["height"] <= save["y"] + EPSILON
    )
    assert apart, (save, field)  # AC-settings-035/2


# Ayarlar sayfasının başlığı

# Öğenin içindeki yazının sol kenarı; ortalanmış yazıda öğenin kutusu değil yazının kutusu ölçülür.
_TEXT_LEFT_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    return range.getBoundingClientRect().left;
}
"""


def _page_heading(page, name):
    heading = page.get_by_role("heading", level=1, name=name, exact=True)
    expect(heading).to_be_visible()
    return heading


def _font(locator):
    return locator.evaluate("e => [getComputedStyle(e).fontSize, getComputedStyle(e).fontWeight]")


def test_page_heading_is_left_and_bold(page, api, record_property):
    record_property("wi", "AC-settings-036")
    user, token = _register(api)
    _open_with_token(page, token, "/")
    offsets, weights, sizes, expected_sizes = {}, {}, {}, {}
    for viewport in (WIDE, NARROW):
        width = viewport["width"]
        page.set_viewport_size(viewport)
        page.goto("/settings")
        expect(page.locator('input[name="username"]')).to_have_value(user["username"])
        title = _page_heading(page, "Ayarlarınız")
        offsets[width] = abs(title.evaluate(_TEXT_LEFT_JS) - _box(_heading(page, "Profil"))["x"])
        sizes[width], weights[width] = _font(title)
        page.goto("/notifications")
        expected_sizes[width] = _font(_page_heading(page, "Bildirimler"))[0]
    assert max(offsets.values()) <= 1, offsets  # AC-settings-036/1
    assert weights == {WIDE["width"]: "800", NARROW["width"]: "800"}  # AC-settings-036/2
    assert sizes == expected_sizes  # AC-settings-036/3


# Ayar kaydı hatası görünür


def _settled_scroll(page):
    """Kaydırma bitince `scrollY`: art arda 5 okuma aynı kalana kadar en çok 10 sn bekler."""
    position, same = page.evaluate("() => window.scrollY"), 0
    for _ in range(100):
        page.wait_for_timeout(100)
        current = page.evaluate("() => window.scrollY")
        same = same + 1 if current == position else 0
        position = current
        if same == 5:
            break
    return position


def _open_loaded_settings(page, token, user, viewport):
    """Verilen pencere boyutunda `/settings` sayfasını açar ve bütün bölümlerin yüklenmesini bekler."""
    page.set_viewport_size(viewport)
    _open_settings(page, token, user)
    page.wait_for_load_state("networkidle")


def _scroll_to_save_button(page):
    """Sayfayı `Ayarları Kaydet` butonuna kadar kaydırır; buton pencerenin üstüne yakın durur."""
    button = _button(page, "Ayarları Kaydet")
    button.evaluate("el => window.scrollBy({top: el.getBoundingClientRect().top - 150, behavior: 'instant'})")
    expect(button).to_be_in_viewport(ratio=0.99)
    # Ön koşul: formun başı, yani hata listesinin yeri ekranda değildir.
    expect(page.locator('input[name="image"]')).not_to_be_in_viewport()


def _error_list(page, message):
    return page.locator(".error-messages", has_text=message)


def test_rejected_save_shows_error_on_phone(page, api, record_property):
    record_property("wi", "AC-settings-037")
    user, token = _register(api)
    links = [{"name": f"Adres {i}", "url": f"https://example.com/{i}"} for i in range(1, 6)]
    status, body = _update(api, token, {"links": links})
    assert status == 200, f"ön koşul: adresler kaydedilemedi ({status}, {body})"
    _open_loaded_settings(page, token, user, NARROW)
    urls = page.get_by_label("Web adresi", exact=True)
    expect(urls).to_have_count(5)
    urls.nth(4).fill("example.com")
    _scroll_to_save_button(page)
    _save(page)
    expect(_error_list(page, "Web adresi geçersiz")).to_be_in_viewport(ratio=0.99)  # AC-settings-037/1
    expect(urls.nth(4)).to_have_value("example.com")  # AC-settings-037/2


def test_rejected_save_shows_error_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-settings-038")
    other, _ = _register(api)
    user, token = _register(api)
    links = [{"name": f"Adres {i}", "url": f"https://example.com/{i}"} for i in range(1, 6)]
    status, body = _update(api, token, {"links": links})
    assert status == 200, f"ön koşul: adresler kaydedilemedi ({status}, {body})"
    _open_loaded_settings(page, token, user, WIDE)
    expect(page.get_by_label("Web adresi", exact=True)).to_have_count(5)
    page.fill('input[name="username"]', other["username"])
    page.fill('textarea[name="bio"]', "I like to skateboard")
    _scroll_to_save_button(page)
    _save(page)
    error = _error_list(page, "Kullanıcı adı zaten kullanılıyor")
    expect(error).to_be_in_viewport(ratio=0.99)  # AC-settings-038/1
    expect(page.locator('input[name="username"]')).to_have_value(other["username"])  # AC-settings-038/2
    expect(page.locator('textarea[name="bio"]')).to_have_value("I like to skateboard")  # AC-settings-038/3


def test_same_save_error_is_shown_again(page, api, record_property):
    record_property("wi", "AC-settings-039")
    other, _ = _register(api)
    user, token = _register(api)
    _open_loaded_settings(page, token, user, NARROW)
    page.fill('input[name="username"]', other["username"])
    _scroll_to_save_button(page)
    _save(page)
    error = _error_list(page, "Kullanıcı adı zaten kullanılıyor")
    expect(error).to_be_visible()
    # İlk hatanın başlattığı kaydırma bitmeden yeniden kaydırılmaz.
    _settled_scroll(page)
    _scroll_to_save_button(page)
    expect(error).not_to_be_in_viewport()
    _save(page)
    expect(error).to_be_in_viewport(ratio=0.99)  # AC-settings-039/1


def test_server_error_on_save_is_shown(page, api, record_property):
    record_property("wi", "AC-settings-040")
    user, token = _register(api)
    _open_loaded_settings(page, token, user, NARROW)
    page.route(
        "**/api/user",
        lambda route: route.fulfill(status=500, body="error") if route.request.method == "PUT" else route.fallback(),
    )
    page.fill('textarea[name="bio"]', "I like to skateboard")
    _scroll_to_save_button(page)
    _save(page)
    expect(_error_list(page, "İstek tamamlanamadı")).to_be_in_viewport(ratio=0.99)  # AC-settings-040/1
    expect(page.locator('textarea[name="bio"]')).to_have_value("I like to skateboard")  # AC-settings-040/2


def test_successful_save_does_not_scroll(page, api, record_property):
    record_property("wi", "AC-settings-041")
    user, token = _register(api)
    _open_loaded_settings(page, token, user, NARROW)
    page.fill('textarea[name="bio"]', "I like to skateboard")
    _scroll_to_save_button(page)
    expect(page.locator(".error-messages:visible")).to_have_count(0)
    before = _settled_scroll(page)
    assert before > 0, "ön koşul: sayfa butona kadar kaydırılamadı"
    with page.expect_response(lambda r: r.url.endswith("/api/user") and r.request.method == "PUT") as info:
        _button(page, "Ayarları Kaydet").click()
    assert info.value.status == 200, f"ön koşul: kayıt başarısız ({info.value.status})"
    info.value.finished()
    # Başarılı kaydın görünür bir işareti yoktur; cevabın ekrana yansıması için beklenir.
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1000)
    assert _settled_scroll(page) == before  # AC-settings-041/1
