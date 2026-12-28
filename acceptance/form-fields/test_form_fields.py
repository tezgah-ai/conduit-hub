"""form-fields capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}
HEIGHT = 46
# Ölçümlerde alt piksel yuvarlama payı.
EPSILON = 0.5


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


def _sign_in(page, token):
    """Token'ı localStorage'a bir kez yazar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _measure(locator):
    """Görünen kutunun yüksekliği, yazı boyutu ve köşe yarıçapı."""
    expect(locator).to_be_visible()
    style = locator.evaluate("e => [getComputedStyle(e).fontSize, getComputedStyle(e).borderRadius]")
    return {"height": locator.bounding_box()["height"], "font": style[0], "radius": style[1]}


def _wrong_heights(measures):
    return {key: m["height"] for key, m in measures.items() if abs(m["height"] - HEIGHT) > EPSILON}


def _wrong(measures, field, expected):
    return {key: m[field] for key, m in measures.items() if m[field] != expected}


def test_editor_fields(page, api, record_property):
    record_property("wi", "AC-form-fields-001")
    _, token = _register(api)
    _sign_in(page, token)
    selectors = {
        "başlık": 'input[name="title"]',
        "açıklama": 'input[name="description"]',
        "etiket": 'input[placeholder="Etiket girin"]',
        "yayın zamanı": 'input[name="publishAt"]',
    }
    measures = {}
    for viewport in (DESKTOP, PHONE):
        page.set_viewport_size(viewport)
        page.goto("/editor")
        for name, selector in selectors.items():
            measures[(viewport["width"], name)] = _measure(page.locator(selector))
    assert _wrong_heights(measures) == {}  # AC-form-fields-001/1
    assert _wrong(measures, "font", "16px") == {}  # AC-form-fields-001/2
    assert _wrong(measures, "radius", "10px") == {}  # AC-form-fields-001/3


def test_settings_fields(page, api, record_property):
    record_property("wi", "AC-form-fields-002")
    username, token = _register(api)
    _sign_in(page, token)
    measures = {}
    for viewport in (DESKTOP, PHONE):
        page.set_viewport_size(viewport)
        page.goto("/settings")
        expect(page.locator('input[name="username"]')).to_have_value(username)
        for name in ("image", "username", "email", "password", "currentPassword"):
            measures[(viewport["width"], name)] = _measure(page.locator(f'input[name="{name}"]'))
    assert _wrong_heights(measures) == {}  # AC-form-fields-002/1
    assert _wrong(measures, "font", "16px") == {}  # AC-form-fields-002/2
    assert _wrong(measures, "radius", "10px") == {}  # AC-form-fields-002/3


def test_auth_and_password_fields(page, record_property):
    record_property("wi", "AC-form-fields-003")
    # Her sayfada ölçümden önce görünmesi beklenen bir alan.
    pages = {
        "/login": "password",
        "/register": "username",
        "/forgot-password": "email",
        "/reset-password?token=abc": "password",
    }
    measures = {}
    for path, name in pages.items():
        page.goto(path)
        expect(page.locator(f'input[name="{name}"]')).to_be_visible()
        for index, field in enumerate(page.locator("form input:visible").all()):
            measures[(path, index)] = _measure(field)
    assert _wrong_heights(measures) == {}  # AC-form-fields-003/1
    assert _wrong(measures, "font", "16px") == {}  # AC-form-fields-003/2
    assert _wrong(measures, "radius", "10px") == {}  # AC-form-fields-003/3


def test_search_field(page, record_property):
    record_property("wi", "AC-form-fields-004")
    measures = {}
    for viewport in (DESKTOP, PHONE):
        page.set_viewport_size(viewport)
        page.goto("/")
        measures[viewport["width"]] = _measure(page.get_by_placeholder("Makale ara", exact=True))
    assert _wrong_heights(measures) == {}  # AC-form-fields-004/1
    assert _wrong(measures, "font", "16px") == {}  # AC-form-fields-004/2
    assert _wrong(measures, "radius", "10px") == {}  # AC-form-fields-004/3


def test_multiline_fields_font_size(page, api, record_property):
    record_property("wi", "AC-form-fields-005")
    _, token = _register(api)
    article = _create_article(api, token)
    _sign_in(page, token)
    page.goto("/editor")
    body = _measure(page.locator('textarea[name="body"]'))
    page.goto("/settings")
    bio = _measure(page.locator('textarea[name="bio"]'))
    page.goto(f"/article/{article['slug']}")
    comment = _measure(page.locator('textarea[placeholder="Yorum yazın..."]'))
    assert body["font"] == "16px"  # AC-form-fields-005/1
    assert bio["font"] == "16px"  # AC-form-fields-005/2
    assert comment["font"] == "16px"  # AC-form-fields-005/3
