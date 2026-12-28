"""theme capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WHITE = "rgb(255, 255, 255)"
DARK_LIMIT = 0.2
MIN_CONTRAST = 4.5

# Eşleşen her görünür öğenin görünen zeminini (ata zeminleriyle birlikte, saydamlık dahil) canvas'ta
# üst üste boyar. `text` istenirse öğenin ve alt öğelerinin kendi metni olanlar için metin rengini de boyar.
_PAINT_JS = """
(elements, text) => {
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
    const targets = text
        ? elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText)
        : elements;
    return targets.filter(visible).map(el => {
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
        if (text) paint(getComputedStyle(el).color, opacity);
        return {
            label: `${el.tagName.toLowerCase()}.${el.className} "${el.textContent.trim().slice(0, 30)}"`,
            background,
            color: text ? pixel() : null,
        };
    });
}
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


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _toggle(page):
    return page.locator(".theme-toggle")


def _named_toggle(page):
    button = page.locator(".navbar").get_by_role("button", name="Koyu tema", exact=True)
    return button.and_(_toggle(page))


def _navbar_link(page, name):
    return page.locator(".navbar").get_by_role("link", name=name)


def _open_home(page):
    page.goto("/")
    expect(page.locator(".navbar")).to_be_visible()


def _store_dark_theme(page):
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")


def _stored_theme_after(page, expected):
    """`theme` değeri `expected` olana kadar en çok 5 sn bekler ve son değeri döner."""
    return _eventually(page, lambda: page.evaluate("() => localStorage.getItem('theme')"), lambda v: v == expected)


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _body_luminance(page):
    return _luminance(page.locator("body").evaluate_all(_PAINT_JS, False)[0]["background"])


def _light_backgrounds(page, selectors):
    """Zemini koyu olmayan ya da sayfada bulunamayan öğeler; hepsi koyuysa boş liste."""

    def read():
        problems = []
        for selector in selectors:
            items = page.locator(selector).evaluate_all(_PAINT_JS, False)
            if not items:
                problems.append(f"{selector}: görünür öğe yok")
            for item in items:
                value = _luminance(item["background"])
                if value >= DARK_LIMIT:
                    problems.append(f"{selector}: {item['label']} parlaklık {value:.3f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _low_contrast_texts(page, selectors):
    """Kontrastı yetersiz ya da sayfada bulunamayan metinler; hepsi okunursa boş liste."""

    def read():
        problems = []
        for selector in selectors:
            items = page.locator(selector).evaluate_all(_PAINT_JS, True)
            if not items:
                problems.append(f"{selector}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{selector}: {item['label']} kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


# Cihaz tercihine uyan varsayılan tema


def test_first_visit_is_light(page, record_property):
    record_property("wi", "AC-theme-001")
    page.emulate_media(color_scheme="light")
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-theme-001/1
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-theme-001/2
    expect(_named_toggle(page)).to_be_visible()  # AC-theme-001/3
    expect(_toggle(page)).to_have_attribute("aria-pressed", "false")  # AC-theme-001/4


def test_unknown_stored_value_is_light(page, record_property):
    record_property("wi", "AC-theme-003")
    page.emulate_media(color_scheme="light")
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'mavi')")
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-theme-003/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "false")  # AC-theme-003/2


def test_first_visit_follows_dark_preference(page, record_property):
    record_property("wi", "AC-theme-010")
    page.emulate_media(color_scheme="dark")
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")  # AC-theme-010/1
    assert _eventually(page, lambda: _body_luminance(page), lambda v: v < DARK_LIMIT) < DARK_LIMIT  # AC-theme-010/2
    expect(_toggle(page)).to_have_attribute("aria-pressed", "true")  # AC-theme-010/3
    assert page.evaluate("() => localStorage.getItem('theme')") is None  # AC-theme-010/4


def test_open_page_follows_preference_change(page, record_property):
    record_property("wi", "AC-theme-012")
    page.emulate_media(color_scheme="light")
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    # Sayfa yenilenirse bu işaret kaybolur.
    page.evaluate("() => { window.notReloaded = true; }")
    page.emulate_media(color_scheme="dark")
    theme = _eventually(page, lambda: page.locator("html").get_attribute("data-theme"), lambda v: v == "dark")
    assert (theme, page.evaluate("() => window.notReloaded === true")) == ("dark", True)  # AC-theme-012/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "true")  # AC-theme-012/2


# Temayı değiştirme ve saklama


def test_turn_dark_theme_on(page, record_property):
    record_property("wi", "AC-theme-004")
    _open_home(page)
    _named_toggle(page).click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")  # AC-theme-004/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "true")  # AC-theme-004/2
    assert _stored_theme_after(page, "dark") == "dark"  # AC-theme-004/3
    assert _eventually(page, lambda: _body_luminance(page), lambda v: v < DARK_LIMIT) < DARK_LIMIT  # AC-theme-004/4


def test_return_to_light_theme(page, record_property):
    record_property("wi", "AC-theme-005")
    _store_dark_theme(page)
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    _named_toggle(page).click()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-theme-005/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "false")  # AC-theme-005/2
    assert _stored_theme_after(page, "light") == "light"  # AC-theme-005/3
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-theme-005/4


def test_theme_survives_reload_and_navigation(page, record_property):
    record_property("wi", "AC-theme-006")
    _open_home(page)
    _named_toggle(page).click()
    page.reload()
    _navbar_link(page, "Giriş Yap").click()
    expect(page).to_have_url(re.compile(r"/login$"))
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")  # AC-theme-006/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "true")  # AC-theme-006/2


def test_theme_survives_logout(page, api, record_property):
    record_property("wi", "AC-theme-007")
    _, token = _register(api)
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    _named_toggle(page).click()
    page.get_by_role("button", name="Çıkış Yap").click()
    expect(_navbar_link(page, "Giriş Yap")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")  # AC-theme-007/1
    assert _stored_theme_after(page, "dark") == "dark"  # AC-theme-007/2


def test_chosen_light_theme_overrides_dark_preference(page, record_property):
    record_property("wi", "AC-theme-011")
    page.emulate_media(color_scheme="dark")
    _open_home(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    _named_toggle(page).click()
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-theme-011/1
    expect(_toggle(page)).to_have_attribute("aria-pressed", "false")  # AC-theme-011/2
    assert _stored_theme_after(page, "light") == "light"  # AC-theme-011/3


# Koyu temada okunabilirlik


def test_dark_home_page_is_readable(page, api, record_property):
    record_property("wi", "AC-theme-008")
    _, token = _register(api)
    tag = _unique("t")
    # Sayfa boyu 50: 51 makale sayfalamayı gösterir.
    for _ in range(51):
        _create_article(api, token, tagList=[tag])
    _store_dark_theme(page)
    page.goto("/")
    expect(page.locator(".article-preview :is(h1, h2, h3)").first).to_be_visible()
    expect(page.locator(".sidebar .tag-pill").first).to_be_visible()
    expect(page.locator(".page-link").first).to_be_visible()
    surfaces = [".navbar", ".feed-toggle .nav-link.active", ".page-link", "footer"]
    assert _light_backgrounds(page, surfaces) == []  # AC-theme-008/1
    # Kart başlığının başlık seviyesi dergi yerleşimine bağlıdır.
    texts = [".navbar-brand", ".navbar .nav-link", ".article-preview :is(h1, h2, h3)", ".sidebar .tag-pill"]
    assert _low_contrast_texts(page, texts) == []  # AC-theme-008/2


def test_dark_article_page_is_readable(page, api, record_property):
    record_property("wi", "AC-theme-009")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    _store_dark_theme(page)
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    card = ".card:not(.comment-form)"
    expect(page.locator(card)).to_be_visible()
    expect(page.locator(".comment-form textarea")).to_be_visible()
    surfaces = [card, f"{card} .card-footer", ".comment-form textarea"]
    assert _light_backgrounds(page, surfaces) == []  # AC-theme-009/1
    texts = [".article-page .banner h1", ".article-content p", f"{card} .card-block"]
    assert _low_contrast_texts(page, texts) == []  # AC-theme-009/2
