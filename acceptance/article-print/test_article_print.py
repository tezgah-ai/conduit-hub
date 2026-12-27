"""article-print capability acceptance test'leri (black-box).

Kullanıcılar, makaleler, etiketler ve yorumlar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Baskı görünümü `page.emulate_media(media="print")` ile açılır. "Görünmez" satırlarından önce aynı öğelerin
ekranda göründüğü doğrulanır; yoksa satırlar boş yere geçerdi.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WHITE_PIXEL = [255, 255, 255]
MIN_CONTRAST = 4.5
DARK_LIMIT = 0.2
COMMENT_INPUT = 'textarea[placeholder="Yorum yazın..."]'

PARAGRAPH = "Baskida okunacak govde paragrafi."
HEADING = "Govdedeki ara baslik"
LIST_ITEM = "Govdedeki liste maddesi"
QUOTE = "Govdedeki alinti cumlesi"
CODE = "govdedeki_kod = 42"
BODY = f"{PARAGRAPH}\n\n## {HEADING}\n\n- {LIST_ITEM}\n\n> {QUOTE}\n\n```\n{CODE}\n```\n"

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


# API yardımcıları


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
        "description": _unique("Açıklama"),
        "body": PARAGRAPH,
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_comment(api, slug):
    """Yeni bir kullanıcıyla yorum yazar -> yorum metni."""
    _, token = _register(api)
    text = _unique("Yorum")
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return text


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _store(page, **values):
    """Preview'ın `localStorage`'ına değer yazar."""
    page.goto("/")
    for key, value in values.items():
        page.evaluate("([k, v]) => localStorage.setItem(k, v)", [key, value])


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(_paragraph(page)).to_be_visible()
    page.wait_for_load_state("networkidle")


def _print(page):
    page.emulate_media(media="print")


def _title(page):
    return page.locator(".article-page .banner h1")


def _author(page, username):
    return page.locator(".article-page .banner").get_by_text(username, exact=True)


def _paragraph(page):
    return page.locator(".article-content p", has_text=PARAGRAPH)


def _toolbar(page):
    return page.get_by_role("toolbar", name="İşlemler")


def _eventually(page, read, done):
    """Gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _visible_count(locator):
    return locator.locator("visible=true").count()


def _missing(page, locators):
    """Görünmeyen öğelerin adları; hepsi görünüyorsa boş liste."""
    return _eventually(
        page,
        lambda: [name for name, locator in locators.items() if not _visible_count(locator)],
        lambda missing: not missing,
    )


def _shown(page, locators):
    """Görünen öğelerin adları; hepsi gizliyse boş liste."""
    return _eventually(
        page,
        lambda: [name for name, locator in locators.items() if _visible_count(locator)],
        lambda shown: not shown,
    )


def _expect_on_screen(page, locators):
    """Kontrol adımı: baskıda gizlenmesi beklenen öğeler ekranda görünür."""
    missing = _missing(page, locators)
    assert missing == [], f"ön koşul: ekranda görünmüyor: {missing}"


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


def _not_white(page, locators):
    """Görünen zemini beyaz olmayan ya da görünmeyen öğeler; sorun yoksa boş liste."""

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS, False)
            if not items:
                problems.append(f"{name}: görünür öğe yok")
            for item in items:
                if item["background"] != WHITE_PIXEL:
                    problems.append(f"{name}: {item['label']} zemin {item['background']}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _low_contrast_texts(page, locators):
    """Kontrastı yetersiz ya da görünmeyen metinler; hepsi okunursa boş liste."""

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS, True)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: {item['label']} kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


# Baskıda yalnızca başlık, yazar ve yazı


def test_visitor_print(page, api, record_property):
    record_property("wi", "AC-article-print-001")
    tag = _unique("etiket")
    author, token = _register(api)
    next_article = _create_article(api, token, tagList=[tag])
    article = _create_article(api, token, tagList=[tag], body=f"{PARAGRAPH}\n\n## {HEADING}\n\n{PARAGRAPH}2")
    comment = _create_comment(api, article["slug"])
    page.goto(f"/article/{article['slug']}")
    paragraph = page.locator(".article-content p").first
    expect(paragraph).to_be_visible()
    page.wait_for_load_state("networkidle")

    banner = page.locator(".article-page .banner")
    menus = {"üst menü": page.locator(".navbar"), "footer": page.locator("footer")}
    tools = {
        "İşlemler çubuğu": _toolbar(page),
        "İçindekiler başlığı": page.get_by_text("İçindekiler", exact=True),
        "İçindekiler bağlantısı": page.get_by_role("link", name=HEADING, exact=True),
    }
    meta = {
        "açıklama": page.get_by_text(article["description"], exact=True),
        "avatar": banner.locator(".article-meta img"),
        "tarih": banner.locator(".article-meta .date"),
        "okuma süresi": banner.locator(".article-meta .reading-time"),
        "Takip et butonu": page.get_by_role("button", name=re.compile(rf"Takip et: {re.escape(author)}")),
    }
    after_body = {
        "etiket": page.get_by_text(tag, exact=True),
        "Sıradaki yazı bölümü": page.locator(".next-article"),
        "Sıradaki yazı başlığı": page.get_by_text(next_article["title"]),
    }
    comments = {
        "yorum metni": page.get_by_text(comment, exact=True),
        "giriş bağlantısı": page.locator('.article-page a[href="/login"]'),
        "kayıt bağlantısı": page.locator('.article-page a[href="/register"]'),
    }
    for elements in (menus, tools, meta, after_body, comments):
        _expect_on_screen(page, elements)

    _print(page)
    content = {
        "başlık": _title(page).get_by_text(article["title"]),
        "yazar adı": _author(page, author),
        "gövde metni": paragraph,
    }
    assert _missing(page, content) == []  # AC-article-print-001/1
    assert _shown(page, menus) == []  # AC-article-print-001/2
    assert _shown(page, tools) == []  # AC-article-print-001/3
    assert _shown(page, meta) == []  # AC-article-print-001/4
    assert _shown(page, after_body) == []  # AC-article-print-001/5
    assert _shown(page, comments) == []  # AC-article-print-001/6


def test_author_print(page, api, record_property):
    record_property("wi", "AC-article-print-002")
    author, token = _register(api)
    article = _create_article(api, token)
    comment = _create_comment(api, article["slug"])
    _open_as(page, author, token, f"/article/{article['slug']}")
    _wait_for_article(page)
    owner_only = {
        "Makaleyi Düzenle": page.get_by_role("link", name="Makaleyi Düzenle"),
        "okuyucu sayısı": page.locator(".read-count"),
    }
    comments = {
        "yorum yazma kutusu": page.locator(COMMENT_INPUT),
        "yorum metni": page.get_by_text(comment, exact=True),
    }
    _expect_on_screen(page, owner_only)
    _expect_on_screen(page, comments)

    _print(page)
    content = {"başlık": _title(page), "yazar adı": _author(page, author), "gövde metni": _paragraph(page)}
    assert _missing(page, content) == []  # AC-article-print-002/1
    assert _shown(page, owner_only) == []  # AC-article-print-002/2
    assert _shown(page, comments) == []  # AC-article-print-002/3


def test_scheduled_draft_print(page, api, record_property):
    record_property("wi", "AC-article-print-003")
    author, token = _register(api)
    article = _create_article(api, token, publishAt="2099-01-15T12:30:00Z")
    assert article.get("draft") is True, f"ön koşul: zamanlanmış makale taslak olmalı ({article})"
    _open_as(page, author, token, f"/article/{article['slug']}")
    _wait_for_article(page)
    draft_info = {
        "Taslak etiketi": page.locator(".article-page").get_by_text("Taslak", exact=True),
        "yayın zamanı": page.locator(".article-page").get_by_text(re.compile("Zamanlandı:")),
    }
    _expect_on_screen(page, draft_info)

    _print(page)
    content = {"başlık": _title(page), "yazar adı": _author(page, author), "gövde metni": _paragraph(page)}
    assert _missing(page, content) == []  # AC-article-print-003/1
    assert _shown(page, draft_info) == []  # AC-article-print-003/2


def test_screen_view_is_unchanged(page, api, record_property):
    record_property("wi", "AC-article-print-004")
    _, token = _register(api)
    article = _create_article(api, token)
    comment = _create_comment(api, article["slug"])
    _store(page, theme="dark")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")

    _print(page)
    page.emulate_media(media="screen")
    elements = {
        "üst menü": page.locator(".navbar"),
        "İşlemler çubuğu": _toolbar(page),
        "yorum metni": page.get_by_text(comment, exact=True),
    }
    assert _missing(page, elements) == []  # AC-article-print-004/1
    assert _eventually(page, lambda: _body_luminance(page), lambda v: v < DARK_LIMIT) < DARK_LIMIT  # AC-article-print-004/2


# Baskıda beyaz zemin ve koyu yazı


def test_print_in_dark_theme(page, api, record_property):
    record_property("wi", "AC-article-print-005")
    author, token = _register(api)
    article = _create_article(api, token, body=BODY)
    _store(page, theme="dark")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")

    _print(page)
    heading = {"başlık": _title(page), "yazar adı": _author(page, author)}
    body_text = {
        "paragraf": _paragraph(page),
        "## başlığı": page.locator(".article-content h2", has_text=HEADING),
        "liste öğesi": page.locator(".article-content li", has_text=LIST_ITEM),
    }
    all_body_text = {
        **body_text,
        "alıntı": page.locator(".article-content blockquote", has_text=QUOTE),
        "kod": page.locator(".article-content pre", has_text=CODE),
    }
    assert _not_white(page, {**heading, **body_text}) == []  # AC-article-print-005/1
    assert _low_contrast_texts(page, heading) == []  # AC-article-print-005/2
    assert _low_contrast_texts(page, all_body_text) == []  # AC-article-print-005/3


def test_print_with_paper_background(page, api, record_property):
    record_property("wi", "AC-article-print-006")
    _, token = _register(api)
    article = _create_article(api, token)
    page.emulate_media(color_scheme="light")
    _store(page, paper="on", theme="light")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    # Kontrol adımı: `Kâğıt` zemin ekranda uygulanmış olmalı.
    expect(page.locator("body")).not_to_have_css("background-color", "rgb(255, 255, 255)")

    _print(page)
    assert _not_white(page, {"başlık": _title(page), "gövde metni": _paragraph(page)}) == []  # AC-article-print-006/1


# Baskıda uzun satır kesilmez


def test_long_code_line_wraps(page, api, record_property):
    record_property("wi", "AC-article-print-007")
    _, token = _register(api)
    article = _create_article(api, token, body=f"{PARAGRAPH}\n\n```\n{'c' * 300}\n```\n")
    page.set_viewport_size({"width": 700, "height": 900})
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    code_block = page.locator(".article-content pre")
    expect(code_block).to_be_visible()

    _print(page)
    expect(code_block).to_be_visible()
    overflow = _eventually(
        page, lambda: code_block.evaluate("el => el.scrollWidth - el.clientWidth"), lambda v: v <= 0
    )
    assert overflow <= 0  # AC-article-print-007/1
    assert page.evaluate("() => document.documentElement.scrollWidth") <= 700  # AC-article-print-007/2
