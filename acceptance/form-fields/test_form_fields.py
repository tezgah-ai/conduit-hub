"""form-fields capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}
HEIGHT = 46
# Ölçümlerde alt piksel yuvarlama payı.
EPSILON = 0.5
# Üst üste duran iki öğe arasında beklenen en küçük dikey boşluk.
MIN_GAP = 8
ORIGINAL_FIELD = 'textarea[name="original"]'
CORRECTION_FIELD = 'textarea[name="correction"]'

# Öğedeki ilk dolu metin düğümünün kutusu; öğenin iç boşluğu (padding) ya da sardığı alanlar ölçüme girmez.
_TEXT_BOX_JS = """
el => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node && !node.textContent.trim()) node = walker.nextNode();
    const range = document.createRange();
    range.selectNodeContents(node);
    const rect = range.getBoundingClientRect();
    return { x: rect.x, y: rect.y, width: rect.width, height: rect.height };
}
"""

# Liste linkinin satırı: `li` varsa o, yoksa `Oluştur` düğmesini içermeyen en dıştaki kapsayıcı.
_ROW_BOX_JS = """
(link, button) => {
    let row = link.closest('li');
    if (!row) {
        row = link;
        while (row.parentElement && !row.parentElement.contains(button)) row = row.parentElement;
    }
    const rect = row.getBoundingClientRect();
    return { x: rect.x, y: rect.y, width: rect.width, height: rect.height };
}
"""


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


def _create_list(api, token, name):
    status, body = api.post("/api/user/lists", {"list": {"name": name}}, token=token)
    assert status == 201, f"ön koşul: liste açılamadı ({status}, {body})"
    return body["list"]["id"]


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _text_box(locator):
    expect(locator).to_be_visible()
    return locator.evaluate(_TEXT_BOX_JS)


def _space(upper, lower):
    """Üstteki kutunun alt kenarı ile alttaki kutunun üst kenarı arasındaki boşluk."""
    return lower["y"] - (upper["y"] + upper["height"])


def _too_tight(gaps):
    return {key: gap for key, gap in gaps.items() if gap < MIN_GAP - EPSILON}


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _new_name_field(page):
    return page.get_by_role("textbox", name="Yeni liste adı")


def test_new_list_form_spacing_on_my_lists(page, api, record_property):
    record_property("wi", "AC-form-fields-006")
    field_to_button, button_to_empty_text, button_to_first_row = {}, {}, {}
    for viewport in (DESKTOP, PHONE):
        width = viewport["width"]
        _, token = _register(api)
        _sign_in(page, token)
        page.set_viewport_size(viewport)
        page.goto("/lists")
        empty = page.get_by_text("Henüz listeniz yok.", exact=True)
        expect(empty).to_be_visible()
        page.wait_for_load_state("networkidle")
        field_to_button[width] = _space(_box(_new_name_field(page)), _box(_button(page, "Oluştur")))
        button_to_empty_text[width] = _space(_box(_button(page, "Oluştur")), _text_box(empty))

        _create_list(api, token, "Tatil")
        page.reload()
        link = page.get_by_role("link", name=re.compile(r"^\s*Tatil(\s|\d|$)"))
        expect(link).to_be_visible()
        page.wait_for_load_state("networkidle")
        button = _button(page, "Oluştur")
        expect(button).to_be_visible()
        row = link.evaluate(_ROW_BOX_JS, button.element_handle())
        button_to_first_row[width] = _space(_box(button), row)
    assert _too_tight(field_to_button) == {}  # AC-form-fields-006/1
    assert _too_tight(button_to_empty_text) == {}  # AC-form-fields-006/2
    assert _too_tight(button_to_first_row) == {}  # AC-form-fields-006/3


def test_new_list_form_spacing_in_panel(page, api, record_property):
    record_property("wi", "AC-form-fields-007")
    _, token = _register(api)
    article = _create_article(api, token)
    _sign_in(page, token)
    page.goto(f"/article/{article['slug']}")
    # Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
    toolbar = page.get_by_role("toolbar", name="İşlemler")
    toolbar.get_by_role("button", name=re.compile(r"Listeye Ekle\s*$")).click()
    expect(_new_name_field(page)).to_be_visible()
    page.wait_for_load_state("networkidle")
    gap = _space(_box(_new_name_field(page)), _box(_button(page, "Oluştur")))
    assert gap >= MIN_GAP - EPSILON  # AC-form-fields-007/1


def test_rename_list_form_spacing(page, api, record_property):
    record_property("wi", "AC-form-fields-008")
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _sign_in(page, token)
    page.goto(f"/lists/{list_id}")
    _button(page, "Adını Değiştir").click()
    name_field = page.get_by_role("textbox", name="Liste adı", exact=True)
    field = _box(name_field)
    to_save = _space(field, _box(_button(page, "Kaydet")))
    to_cancel = _space(field, _box(_button(page, "Vazgeç")))
    assert to_save >= MIN_GAP - EPSILON  # AC-form-fields-008/1
    assert to_cancel >= MIN_GAP - EPSILON  # AC-form-fields-008/2


def test_typo_form_spacing(page, api, record_property):
    record_property("wi", "AC-form-fields-009")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    _, token = _register(api)
    _sign_in(page, token)
    button_to_label, original_to_label, correction_to_send = {}, {}, {}
    for viewport in (DESKTOP, PHONE):
        width = viewport["width"]
        page.set_viewport_size(viewport)
        page.goto(f"/article/{article['slug']}")
        _button(page, "Yazım Hatası Bildir").click()
        expect(page.locator(ORIGINAL_FIELD)).to_be_visible()
        page.wait_for_load_state("networkidle")
        button_to_label[width] = _space(
            _box(_button(page, "Yazım Hatası Bildir")),
            _text_box(page.get_by_text("Hatalı cümle", exact=True)),
        )
        original_to_label[width] = _space(
            _box(page.locator(ORIGINAL_FIELD)), _text_box(page.get_by_text("Doğrusu", exact=True))
        )
        correction_to_send[width] = _space(_box(page.locator(CORRECTION_FIELD)), _box(_button(page, "Gönder")))
    assert _too_tight(button_to_label) == {}  # AC-form-fields-009/1
    assert _too_tight(original_to_label) == {}  # AC-form-fields-009/2
    assert _too_tight(correction_to_send) == {}  # AC-form-fields-009/3


def test_typo_errors_and_confirmation_spacing(page, api, record_property):
    record_property("wi", "AC-form-fields-010")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    _, token = _register(api)
    _sign_in(page, token)
    page.goto(f"/article/{article['slug']}")
    _button(page, "Yazım Hatası Bildir").click()
    expect(page.locator(ORIGINAL_FIELD)).to_be_visible()
    page.wait_for_load_state("networkidle")

    _button(page, "Gönder").click()
    first_error = page.locator(".error-messages li").first
    expect(first_error).to_be_visible()
    to_errors = _space(_box(_button(page, "Yazım Hatası Bildir")), _box(first_error))

    page.locator(ORIGINAL_FIELD).fill("Herkez geldi.")
    page.locator(CORRECTION_FIELD).fill("Herkes geldi.")
    _button(page, "Gönder").click()
    sent = page.get_by_text("Öneriniz yazara gönderildi")
    expect(sent).to_be_visible()
    to_confirmation = _space(_box(_button(page, "Yazım Hatası Bildir")), _text_box(sent))

    assert to_errors >= MIN_GAP - EPSILON  # AC-form-fields-010/1
    assert to_confirmation >= MIN_GAP - EPSILON  # AC-form-fields-010/2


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
