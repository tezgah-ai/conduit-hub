"""visual-style capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import uuid
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
MIN_CONTRAST = 4.5
UI_FONT = "Schibsted Grotesk"
TEXT_FONT = "Literata"
FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}
FONT_SUFFIXES = (".woff", ".woff2", ".ttf", ".otf", ".eot")

# Eşleşen her görünür öğenin kendi metni olan düğümleri için görünen zemini (ata zeminleriyle birlikte,
# saydamlık dahil) ve metin rengini canvas'ta üst üste boyar.
_PAINT_JS = """
elements => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha = 1) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const visible = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
    const hasOwnText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    return elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText).filter(visible).map(el => {
        const chain = [];
        for (let node = el; node; node = node.parentElement) chain.unshift(node);
        paint('#ffffff');
        let opacity = 1;
        for (const node of chain) {
            const style = getComputedStyle(node);
            opacity *= Number(style.opacity);
            paint(style.backgroundColor, opacity);
        }
        const background = pixel();
        paint(getComputedStyle(el).color, opacity);
        return {
            label: `${el.tagName.toLowerCase()}.${el.className} "${el.textContent.trim().slice(0, 30)}"`,
            background,
            color: pixel(),
        };
    });
}
"""

_FIRST_FAMILY_JS = """
elements => elements.map(el => getComputedStyle(el).fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, ''))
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


def _create_article(api, token, **overrides):
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _store_theme(page, theme):
    page.goto("/")
    page.evaluate("theme => localStorage.setItem('theme', theme)", theme)


def _colors(locator):
    """-> (zemin rengi, metin rengi)."""
    return tuple(locator.evaluate("el => [getComputedStyle(el).backgroundColor, getComputedStyle(el).color]"))


def _eventual_colors(page, locator, expected):
    return _eventually(page, lambda: _colors(locator), lambda value: value == expected)


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _low_contrast_texts(page, selectors):
    """Kontrastı yetersiz ya da sayfada bulunamayan metinler; hepsi okunursa boş liste."""

    def read():
        problems = []
        for selector in selectors:
            items = page.locator(selector).evaluate_all(_PAINT_JS)
            if not items:
                problems.append(f"{selector}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{selector}: {item['label']} kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _wrong_families(locators, expected):
    """İlk yazı tipi adı `expected` ile başlamayan ya da sayfada bulunamayan öğeler."""
    problems = []
    for name, locator in locators.items():
        families = locator.evaluate_all(_FIRST_FAMILY_JS)
        if not families:
            problems.append(f"{name}: öğe yok")
        problems += [f"{name}: {family}" for family in families if not family.startswith(expected)]
    return problems


def _loaded_families(page):
    return page.evaluate(
        """async () => {
            await document.fonts.ready;
            return [...document.fonts].filter(f => f.status === 'loaded')
                .map(f => f.family.replace(/^["']|["']$/g, ''));
        }"""
    )


# Tasarımın yazı tipleri


def test_fonts_of_article_page(page, api, record_property):
    record_property("wi", "AC-visual-style-001")
    _, token = _register(api)
    paragraph = "Çığ düşünce şoför ğ, ü, ş, ı, İ, ö, ç harflerini yazdı."
    article = _create_article(api, token, body=paragraph)
    page.goto(f"/article/{article['slug']}")
    title = page.get_by_role("heading", name=article["title"]).first
    text = page.locator(".article-content p").filter(has_text=paragraph)
    expect(title).to_be_visible()
    expect(text).to_be_visible()
    expect(page.locator(".navbar .nav-link").first).to_be_visible()
    ui = {"başlık": title, "navbar linkleri": page.locator(".navbar .nav-link")}
    assert _wrong_families(ui, UI_FONT) == []  # AC-visual-style-001/1
    assert _wrong_families({"gövde paragrafı": text}, TEXT_FONT) == []  # AC-visual-style-001/2
    loaded = _eventually(
        page,
        lambda: _loaded_families(page),
        lambda families: all(any(f.startswith(font) for f in families) for font in (UI_FONT, TEXT_FONT)),
    )
    assert [font for font in (UI_FONT, TEXT_FONT) if not any(f.startswith(font) for f in loaded)] == []  # AC-visual-style-001/3


def test_no_external_font_requests(page, api, base_url, record_property):
    record_property("wi", "AC-visual-style-002")
    _, token = _register(api)
    article = _create_article(api, token, body="Çığ, şoför ve ağaç.")
    requests = []
    page.on("request", lambda request: requests.append((request.resource_type, request.url)))
    for path, ready in (("/", ".article-preview"), (f"/article/{article['slug']}", ".article-content p")):
        page.goto(path)
        expect(page.locator(ready).first).to_be_visible()
        page.wait_for_load_state("networkidle")
        _loaded_families(page)
    own = urlsplit(base_url).netloc
    fonts = [
        url
        for kind, url in requests
        if urlsplit(url).scheme in ("http", "https")
        and (kind == "font" or urlsplit(url).path.lower().endswith(FONT_SUFFIXES))
    ]
    # Hiç yazı tipi dosyası istenmezse satır boş yere geçerdi.
    assert fonts and [url for url in fonts if urlsplit(url).netloc != own] == []  # AC-visual-style-002/1
    assert [url for _, url in requests if urlsplit(url).hostname in FONT_HOSTS] == []  # AC-visual-style-002/2


# Tasarımın açık ve koyu renkleri


def test_light_theme_colors(page, record_property):
    record_property("wi", "AC-visual-style-003")
    _store_theme(page, "light")
    page.goto("/register")
    button = page.get_by_role("button", name="Kayıt Ol")
    expect(button).to_be_visible()
    body = ("rgb(255, 255, 255)", "rgb(18, 21, 19)")
    assert _eventual_colors(page, page.locator("body"), body) == body  # AC-visual-style-003/1
    primary = ("rgb(13, 92, 58)", "rgb(255, 255, 255)")
    assert _eventual_colors(page, button, primary) == primary  # AC-visual-style-003/2


def test_dark_theme_colors(page, record_property):
    record_property("wi", "AC-visual-style-004")
    _store_theme(page, "dark")
    page.goto("/register")
    button = page.get_by_role("button", name="Kayıt Ol")
    expect(button).to_be_visible()
    body = ("rgb(18, 20, 19)", "rgb(236, 238, 234)")
    assert _eventual_colors(page, page.locator("body"), body) == body  # AC-visual-style-004/1
    primary = ("rgb(127, 220, 169)", "rgb(6, 37, 26)")
    assert _eventual_colors(page, button, primary) == primary  # AC-visual-style-004/2


def test_danger_button_color(page, api, record_property):
    record_property("wi", "AC-visual-style-005")
    _, token = _register(api)
    _store_theme(page, "light")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    button = page.get_by_role("button", name="Hesabı Sil")
    expect(button).to_be_visible()
    color = lambda: _colors(button)[1]
    light = "rgb(176, 44, 28)"
    assert _eventually(page, color, lambda value: value == light) == light  # AC-visual-style-005/1
    page.get_by_role("button", name="Koyu tema", exact=True).click()
    dark = "rgb(245, 154, 140)"
    assert _eventually(page, color, lambda value: value == dark) == dark  # AC-visual-style-005/2


def test_light_muted_texts_are_readable(page, api, record_property):
    record_property("wi", "AC-visual-style-006")
    _, token = _register(api)
    _create_article(api, token, tagList=[_unique("t")])
    _store_theme(page, "light")
    page.goto("/")
    expect(page.locator(".article-preview .date").first).to_be_visible()
    expect(page.locator(".sidebar .tag-pill").first).to_be_visible()
    assert _low_contrast_texts(page, [".navbar .nav-link"]) == []  # AC-visual-style-006/1
    muted = [".article-preview .date", ".article-preview .preview-link p", ".sidebar .tag-pill"]
    assert _low_contrast_texts(page, muted) == []  # AC-visual-style-006/2
