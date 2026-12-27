"""auth-pages capability acceptance test'leri (black-box).

Kullanıcılar ve e-posta adresleri her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
SENT_TEXT = "Bu e-postaya ait bir hesap varsa yenileme bağlantısı gönderdik."
MIN_CONTRAST = 4.5
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}
EPS = 0.5

# (adres, gönderme butonunun adı)
PAGES = [
    ("/login", "Giriş Yap"),
    ("/register", "Kayıt Ol"),
    ("/forgot-password", "Yenileme bağlantısı gönder"),
    ("/reset-password?token=abc", "Şifreyi yenile"),
]

# Alana bağlı, metni `text` olan etiketin görünen metin kutusu alanın üstünde mi? Sorun yoksa null döner.
# Etiket alanı sarabilir; bu yüzden etiketin kutusu değil, metninin kutusu ölçülür.
_LABEL_JS = """
(field, text) => {
    const label = [...field.labels].find(l => l.textContent.trim() === text);
    if (!label) return `${text}: alana bağlı etiket yok`;
    const range = document.createRange();
    range.selectNodeContents(label);
    const walker = document.createTreeWalker(label, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode()) && !node.textContent.trim());
    if (!node) return `${text}: etiket metni yok`;
    range.selectNodeContents(node);
    const rect = range.getBoundingClientRect();
    const style = getComputedStyle(node.parentElement);
    if (rect.width <= 4 || rect.height <= 4 || style.visibility === 'hidden') return `${text}: etiket görünmüyor`;
    const top = field.getBoundingClientRect().top;
    return rect.bottom <= top + 0.5 ? null : `${text}: etiket alanın üstünde değil (${rect.bottom} > ${top})`;
}
"""

# Her öğenin metin rengini, görünen zemini (ata zeminleriyle birlikte) üstünde canvas'ta boyar.
_PAINT_JS = """
(element) => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha = 1) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const chain = [];
    for (let node = element; node; node = node.parentElement) chain.unshift(node);
    paint('#ffffff');
    let opacity = 1;
    for (const node of chain) {
        const style = getComputedStyle(node);
        opacity *= Number(style.opacity);
        paint(style.backgroundColor, opacity);
    }
    const background = pixel();
    paint(getComputedStyle(element).color, opacity);
    return { background, color: pixel() };
}
"""


def _suffix():
    return uuid.uuid4().hex[:10]


def _register(api):
    """Yeni bir kullanıcı kaydeder -> e-posta adresi."""
    username = f"jake-{_suffix()}"
    email = f"{username}@jake.jake"
    status, body = api.post("/api/users", {"user": {"username": username, "email": email, "password": PASSWORD}})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return email


def _field(page, name):
    return page.locator(f'input[name="{name}"]')


def _submit(page, name):
    return page.locator("form").get_by_role("button", name=name, exact=True)


def _label(page, text):
    return page.locator("label").filter(has_text=text).first


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _field_boxes(page):
    fields = page.locator("form input:visible")
    expect(fields.first).to_be_visible()
    return [field.bounding_box() for field in fields.all()]


def _radii(locator, height):
    """Dört köşenin yarıçapı (px)."""
    values = locator.evaluate(
        """e => { const s = getComputedStyle(e); return [s.borderTopLeftRadius, s.borderTopRightRadius,
        s.borderBottomRightRadius, s.borderBottomLeftRadius]; }"""
    )
    result = []
    for value in values:
        first = value.split()[0]
        result.append(float(first[:-1]) * height / 100 if first.endswith("%") else float(first[:-2]))
    return result


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _low_contrast(page, theme):
    """Başlık ve alan etiketlerinden okunmayan ya da bulunamayanlar; renk geçişi için en çok 5 sn bekler."""
    targets = {
        "başlık": page.get_by_role("heading", name="Giriş Yap", exact=True),
        "E-posta etiketi": _label(page, "E-posta"),
        "Şifre etiketi": _label(page, "Şifre"),
    }
    for _ in range(50):
        problems = []
        for name, target in targets.items():
            if not target.is_visible():
                problems.append(f"{theme}: {name} görünmüyor")
                continue
            painted = target.evaluate(_PAINT_JS)
            value = _contrast(painted["color"], painted["background"])
            if value < MIN_CONTRAST:
                problems.append(f"{theme}: {name} kontrast {value:.2f}")
        if not problems:
            break
        page.wait_for_timeout(100)
    return problems


# Dar ve ortalanmış form kolonu


def test_login_page_on_wide_screen(page, record_property):
    record_property("wi", "AC-auth-pages-001")
    page.set_viewport_size(DESKTOP)
    page.goto("/login")
    email = _box(_field(page, "email"))
    assert email["width"] <= 420 + EPS  # AC-auth-pages-001/1
    right_gap = page.evaluate("() => document.documentElement.clientWidth") - email["x"] - email["width"]
    assert abs(email["x"] - right_gap) <= 2  # AC-auth-pages-001/2
    heading = page.get_by_role("heading", name="Giriş Yap", exact=True)
    lefts = [_box(heading)["x"], _box(page.get_by_role("link", name="Hesabınız yok mu?"))["x"], email["x"]]
    assert max(lefts) - min(lefts) <= 2  # AC-auth-pages-001/3
    style = heading.evaluate("e => [getComputedStyle(e).fontSize, getComputedStyle(e).fontWeight]")
    assert style == ["48px", "800"]  # AC-auth-pages-001/4


def test_four_pages_on_phone(page, record_property):
    record_property("wi", "AC-auth-pages-002")
    page.set_viewport_size(PHONE)
    problems = []
    for path, button in PAGES:
        page.goto(path)
        boxes = [_box(page.get_by_role("heading", level=1)), *_field_boxes(page), _box(_submit(page, button))]
        for box in boxes:
            if box["x"] < 16 - EPS or box["x"] + box["width"] > PHONE["width"] - 16 + EPS:
                problems.append(f"{path}: {box}")
    assert problems == []  # AC-auth-pages-002/1


# Alanların görünür etiketi


def test_register_page_labels(page, record_property):
    record_property("wi", "AC-auth-pages-003")
    page.goto("/register")
    expect(_field(page, "email")).to_be_visible()
    email_label = _label(page, "E-posta")
    expect(email_label).to_be_visible()
    email_label.click()
    expect(_field(page, "email")).to_be_focused()  # AC-auth-pages-003/1
    fields = {"Kullanıcı adı": "username", "E-posta": "email", "Şifre": "password"}
    problems = [_field(page, name).evaluate(_LABEL_JS, text) for text, name in fields.items()]
    assert [p for p in problems if p] == []  # AC-auth-pages-003/2
    shapes = []
    for name in fields.values():
        field = _field(page, name)
        radius = field.evaluate("e => getComputedStyle(e).borderRadius")
        shapes.append((name, field.bounding_box()["height"] >= 46, radius))
    assert shapes == [(name, True, "10px") for name in fields.values()]  # AC-auth-pages-003/3


def test_password_pages_labels(page, record_property):
    record_property("wi", "AC-auth-pages-004")
    page.goto("/forgot-password")
    email = page.get_by_label("E-posta", exact=True)
    expect(email).to_be_visible()
    expect(_label(page, "E-posta")).to_be_visible()
    assert email.evaluate(_LABEL_JS, "E-posta") is None  # AC-auth-pages-004/1
    page.goto("/reset-password?token=abc")
    password = page.get_by_label("Yeni şifre", exact=True)
    expect(password).to_be_visible()
    expect(_label(page, "Yeni şifre")).to_be_visible()
    assert password.evaluate(_LABEL_JS, "Yeni şifre") is None  # AC-auth-pages-004/2


def test_labels_are_readable_in_both_themes(page, record_property):
    record_property("wi", "AC-auth-pages-005")
    page.emulate_media(color_scheme="light")
    page.goto("/login")
    expect(_field(page, "email")).to_be_visible()
    problems = _low_contrast(page, "açık")
    page.locator(".navbar").get_by_role("button", name="Koyu tema", exact=True).click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    problems += _low_contrast(page, "koyu")
    assert problems == []  # AC-auth-pages-005/1


# Gönderme butonu


def test_submit_button_of_four_pages(page, record_property):
    record_property("wi", "AC-auth-pages-006")
    page.set_viewport_size(DESKTOP)
    widths, positions, shapes = [], [], []
    for path, name in PAGES:
        page.goto(path)
        fields = _field_boxes(page)
        button = _submit(page, name)
        box = _box(button)
        if any(abs(box["width"] - field["width"]) > 2 for field in fields):
            widths.append(f"{path}: buton {box['width']}, alanlar {[f['width'] for f in fields]}")
        if box["y"] < max(f["y"] + f["height"] for f in fields) - EPS:
            positions.append(f"{path}: {box}")
        radii = _radii(button, box["height"])
        if box["height"] < 44 or min(radii) < box["height"] / 2 - EPS:
            shapes.append(f"{path}: yükseklik {box['height']}, yarıçap {radii}")
    assert widths == []  # AC-auth-pages-006/1
    assert positions == []  # AC-auth-pages-006/2
    assert shapes == []  # AC-auth-pages-006/3


# İletiler


def test_wrong_password_message_is_in_column(page, api, record_property):
    record_property("wi", "AC-auth-pages-007")
    email = _register(api)
    page.goto("/login")
    _field(page, "email").fill(email)
    _field(page, "password").fill("yanlis-sifre")
    _submit(page, "Giriş Yap").click()
    errors = _box(page.locator(".error-messages"))
    field = _box(_field(page, "email"))
    assert errors["y"] + errors["height"] <= field["y"] + EPS  # AC-auth-pages-007/1
    left, right = errors["x"], errors["x"] + errors["width"]
    assert left >= field["x"] - EPS and right <= field["x"] + field["width"] + EPS  # AC-auth-pages-007/2
    expect(_field(page, "email")).to_have_value(email)  # AC-auth-pages-007/3


def test_reset_link_message_is_in_column(page, record_property):
    record_property("wi", "AC-auth-pages-008")
    page.goto("/forgot-password")
    _field(page, "email").fill(f"nobody-{_suffix()}@jake.jake")
    _submit(page, "Yenileme bağlantısı gönder").click()
    message = _box(page.get_by_text(SENT_TEXT))
    field = _box(_field(page, "email"))
    above = message["y"] + message["height"] <= field["y"] + EPS
    inside = message["x"] >= field["x"] - EPS and message["x"] + message["width"] <= field["x"] + field["width"] + EPS
    assert (above, inside) == (True, True), f"ileti {message}, alan {field}"  # AC-auth-pages-008/1
