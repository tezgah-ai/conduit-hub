"""button-style capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import itertools
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PHONE = {"width": 360, "height": 740}
COMMENT_CARDS = ".card:not(.comment-form)"
EPS = 0.5
DESKTOP = {"width": 1280, "height": 720}

# `Okuma ayarları` panelindeki seçenek grupları ve butonları.
OPTIONS = {
    "Yazı boyutu": ["Küçük", "Normal", "Büyük", "En büyük"],
    "Yazı tipi": ["Tırnaklı", "Düz"],
    "Zemin": ["Beyaz", "Kâğıt", "Gece"],
}
DEFAULTS = ["Normal", "Tırnaklı", "Beyaz"]

# Bir butonun yazı kalınlığı, dolguları (üst, sağ, alt, sol), kutusu ve en büyük köşe yarıçapı (px).
_OPTION_JS = """
element => {
    const rect = element.getBoundingClientRect();
    const style = getComputedStyle(element);
    const radius = value => {
        const first = value.split(' ')[0];
        return first.endsWith('%') ? parseFloat(first) * rect.height / 100 : parseFloat(first);
    };
    return {
        weight: style.fontWeight,
        padding: [style.paddingTop, style.paddingRight, style.paddingBottom, style.paddingLeft],
        width: rect.width,
        height: rect.height,
        radius: Math.max(...[style.borderTopLeftRadius, style.borderTopRightRadius,
            style.borderBottomRightRadius, style.borderBottomLeftRadius].map(radius)),
    };
}
"""

# Görünen `.btn` öğelerinin kutusu, köşe yarıçapları (px), yazı kalınlığı, `.btn` öğeleri
# arasındaki sırası ve araç çubuğunda olup olmadığı.
_BUTTONS_JS = """
elements => elements
    .map((e, index) => [e, index])
    .filter(([e]) => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden')
    .map(([e, index]) => {
        const rect = e.getBoundingClientRect();
        const style = getComputedStyle(e);
        const radius = value => {
            const first = value.split(' ')[0];
            return first.endsWith('%') ? parseFloat(first) * rect.height / 100 : parseFloat(first);
        };
        return {
            index,
            inBar: e.closest('[role="toolbar"]') !== null,
            label: `${e.tagName.toLowerCase()}.${e.className} "${e.textContent.trim().slice(0, 30)}"`,
            left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom, height: rect.height,
            radius: Math.min(...[style.borderTopLeftRadius, style.borderTopRightRadius,
                style.borderBottomRightRadius, style.borderBottomLeftRadius].map(radius)),
            weight: style.fontWeight,
        };
    })
"""


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_comment(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": "ilk metin"}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"


def _login(page, token):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _open_commented_article(page, slug):
    """Makale sayfasını açar; yorum, yorum formu ve butonlar çizilene kadar bekler."""
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_CARDS)).to_be_visible()
    expect(page.locator(".comment-form .btn")).to_be_visible()
    expect(page.locator(".article-page .banner .btn").first).to_be_visible()


def _buttons(page):
    buttons = page.locator(".btn").evaluate_all(_BUTTONS_JS)
    assert buttons, "ön koşul: sayfada görünen `.btn` öğesi yok"
    return buttons


def _too_low(buttons):
    return [f"{b['label']}: yükseklik {b['height']}" for b in buttons if b["height"] < 44]


def _not_pill(buttons):
    return [
        f"{b['label']}: yarıçap {b['radius']}, yükseklik {b['height']}"
        for b in buttons
        if b["radius"] < b["height"] / 2 - EPS
    ]


def _gaps(first, second):
    """İki kutu arasındaki (yatay, dikey) boşluk; o eksende örtüşüyorlarsa negatiftir."""
    horizontal = max(second["left"] - first["right"], first["left"] - second["right"])
    vertical = max(second["top"] - first["bottom"], first["top"] - second["bottom"])
    return horizontal, vertical


def _button_pairs(page):
    """Görünen `.btn` çiftleri.

    Sabit araç çubuğunun altından sayfa içeriği kayar. Bu yüzden biri çubukta, öteki içerikte olan
    çift, içerikteki buton görünümün ortasına kaydırıldıktan sonra ölçülür.
    """
    pairs = []
    for first, second in itertools.combinations(_buttons(page), 2):
        if first["inBar"] != second["inBar"]:
            content = second if first["inBar"] else first
            page.locator(".btn").nth(content["index"]).evaluate(
                "element => element.scrollIntoView({block: 'center', behavior: 'instant'})"
            )
            current = {button["index"]: button for button in _buttons(page)}
            first, second = current[first["index"]], current[second["index"]]
        pairs.append((first, second))
    return pairs


# Hap biçimi


def test_home_page_buttons(page, api, record_property):
    record_property("wi", "AC-button-style-001")
    _, token = _register(api)
    _create_article(api, token)
    page.goto("/")
    expect(page.locator(".article-preview .btn").first).to_be_visible()
    buttons = _buttons(page)
    assert _too_low(buttons) == []  # AC-button-style-001/1
    assert _not_pill(buttons) == []  # AC-button-style-001/2
    assert [f"{b['label']}: {b['weight']}" for b in buttons if b["weight"] != "700"] == []  # AC-button-style-001/3


def test_article_and_comment_buttons(page, api, record_property):
    record_property("wi", "AC-button-style-002")
    _, author = _register(api)
    slug = _create_article(api, author)["slug"]
    _create_comment(api, author, slug)
    _, reader = _register(api)
    _login(page, reader)
    _open_commented_article(page, slug)
    buttons = _buttons(page)
    assert _too_low(buttons) == []  # AC-button-style-002/1
    assert _not_pill(buttons) == []  # AC-button-style-002/2


def test_author_pages_buttons(page, api, record_property):
    record_property("wi", "AC-button-style-003")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _login(page, token)
    # (adres, sayfanın çizildiğini gösteren öğe)
    pages = [
        (f"/article/{slug}", ".article-page .banner .btn"),
        ("/editor", 'input[name="title"]'),
        ("/settings", 'input[name="username"]'),
        (f"/profile/{username}", ".profile-page .btn"),
    ]
    low, square = [], []
    for path, ready in pages:
        page.goto(path)
        expect(page.locator(ready).first).to_be_visible()
        expect(page.locator(".btn:visible").first).to_be_visible()
        buttons = _buttons(page)
        low += [f"{path}: {problem}" for problem in _too_low(buttons)]
        square += [f"{path}: {problem}" for problem in _not_pill(buttons)]
    assert low == []  # AC-button-style-003/1
    assert square == []  # AC-button-style-003/2


# Butonlar arası boşluk


def test_author_article_page_on_phone(page, api, record_property):
    record_property("wi", "AC-button-style-004")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    page.set_viewport_size(PHONE)
    _login(page, token)
    _open_commented_article(page, slug)
    page.wait_for_load_state("networkidle")
    overlapping, close = [], []
    for first, second in _button_pairs(page):
        horizontal, vertical = _gaps(first, second)
        names = f"{first['label']} / {second['label']}"
        if horizontal < -EPS and vertical < -EPS:
            overlapping.append(names)
        if horizontal < 8 - EPS and vertical < 8 - EPS:
            close.append(f"{names}: yatay {horizontal}, dikey {vertical}")
    assert overlapping == []  # AC-button-style-004/1
    assert close == []  # AC-button-style-004/2


def test_save_and_cancel_are_apart(page, api, record_property):
    record_property("wi", "AC-button-style-005")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    _login(page, token)
    page.goto(f"/article/{slug}")
    card = page.locator(COMMENT_CARDS)
    card.get_by_role("button", name="Düzenle", exact=True).click()
    save = card.get_by_role("button", name="Kaydet", exact=True)
    cancel = card.get_by_role("button", name="Vazgeç", exact=True)
    expect(save).to_be_visible()
    expect(cancel).to_be_visible()
    boxes = []
    for button in (save, cancel):
        box = button.bounding_box()
        boxes.append({"left": box["x"], "top": box["y"], "right": box["x"] + box["width"], "bottom": box["y"] + box["height"]})
    assert max(_gaps(*boxes)) >= 8 - EPS  # AC-button-style-005/1


# Okuma ayarlarındaki seçenek butonları


def _option(page, group, name):
    return page.get_by_role("group", name=group, exact=True).get_by_role("button", name=name, exact=True)


def _open_reading_settings(page, slug):
    """Makale sayfasını açar, `Okuma ayarları` düğmesine basar ve bütün seçenekler görünene kadar bekler."""
    page.goto(f"/article/{slug}")
    page.get_by_role("button", name="Okuma ayarları", exact=True).click()
    for group, names in OPTIONS.items():
        for name in names:
            expect(_option(page, group, name)).to_be_visible()


def test_reading_option_buttons(page, api, record_property):
    record_property("wi", "AC-button-style-006")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    selected_weight, other_weight, padding, low, narrow, round_corners = [], [], [], [], [], []
    for viewport in (PHONE, DESKTOP):
        page.set_viewport_size(viewport)
        _open_reading_settings(page, slug)
        for group, names in OPTIONS.items():
            for name in names:
                box = _option(page, group, name).evaluate(_OPTION_JS)
                label = f"{viewport['width']}px {group} / {name}"
                if name in DEFAULTS:
                    if box["weight"] != "700":
                        selected_weight.append(f"{label}: {box['weight']}")
                elif box["weight"] != "400":
                    other_weight.append(f"{label}: {box['weight']}")
                if box["padding"] != ["4px", "8px", "4px", "8px"]:
                    padding.append(f"{label}: {box['padding']}")
                if box["height"] < 44:
                    low.append(f"{label}: yükseklik {box['height']}")
                if box["width"] < 44:
                    narrow.append(f"{label}: genişlik {box['width']}")
                if box["radius"] >= box["height"] / 2:
                    round_corners.append(f"{label}: yarıçap {box['radius']}, yükseklik {box['height']}")
    assert selected_weight == []  # AC-button-style-006/1
    assert other_weight == []  # AC-button-style-006/2
    assert padding == []  # AC-button-style-006/3
    assert low == []  # AC-button-style-006/4
    assert narrow == []  # AC-button-style-006/5
    assert round_corners == []  # AC-button-style-006/6


def test_bold_follows_selection(page, api, record_property):
    record_property("wi", "AC-button-style-007")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _open_reading_settings(page, slug)
    normal = _option(page, "Yazı boyutu", "Normal")
    large = _option(page, "Yazı boyutu", "Büyük")
    expect(normal).to_have_attribute("aria-pressed", "true")
    large.click()
    expect(large).to_have_css("font-weight", "700")  # AC-button-style-007/1
    expect(normal).to_have_css("font-weight", "400")  # AC-button-style-007/2
