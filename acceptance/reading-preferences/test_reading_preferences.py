"""reading-preferences capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WHITE = "rgb(255, 255, 255)"
WHITE_PIXEL = [255, 255, 255]
PAPER_PIXEL = [246, 239, 223]  # #f6efdf
DARK_LIMIT = 0.2
MIN_CONTRAST = 4.5

PARAGRAPH = "Okuma ayarlarini deneyen govde paragrafi."
LIST_ITEM = "Govdedeki liste maddesi"
HEADING = "Govdedeki ara baslik"
BODY = f"{PARAGRAPH}\n\n- {LIST_ITEM}\n\n## {HEADING}\n"
COMMENT = "Makaleye birakilan yorum metni."

SERIF_LAST = re.compile(r"(^|,\s*)serif$")
SANS_LAST = re.compile(r"(^|,\s*)sans-serif$")

SIZES = ["Küçük", "Normal", "Büyük", "En büyük"]
FONTS = ["Tırnaklı", "Düz"]
PAPERS = ["Beyaz", "Kâğıt", "Gece"]

PAGE_SURFACES = ["body", ".navbar", "footer"]
CARD = ".card:not(.comment-form)"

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


# `.cover` ile alt öğeleri arasında saydam olmayan ilk zemin rengi.
_COVER_COLOR_JS = """
cover => [cover, ...cover.querySelectorAll('*')]
    .map(el => getComputedStyle(el).backgroundColor)
    .find(color => color !== 'rgba(0, 0, 0, 0)' && color !== 'transparent') ?? null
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
    """Gövdesinde bir paragraf, bir liste ve bir `##` başlığı olan makale."""
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": BODY}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_comment(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": COMMENT}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"


def _new_slug(api):
    _, token = _register(api)
    return _create_article(api, token)["slug"]


def _store(page, **values):
    """Preview'ın `localStorage`'ına değer yazar; anahtardaki `_` yerine `-` konur."""
    page.goto("/")
    for key, value in values.items():
        page.evaluate("([k, v]) => localStorage.setItem(k, v)", [key.replace("_", "-"), value])


def _stored(page, key, expected):
    return _eventually(page, lambda: page.evaluate("k => localStorage.getItem(k)", key), lambda v: v == expected)


def _paragraph(page):
    return page.locator(".article-content p", has_text=PARAGRAPH)


def _list_item(page):
    return page.locator(".article-content li", has_text=LIST_ITEM)


def _heading(page):
    return page.locator(".article-content h2", has_text=HEADING)


def _open_article(page, slug):
    page.goto(f"/article/{slug}")
    expect(_paragraph(page)).to_be_visible()


def _settings_button(page):
    return page.get_by_role("button", name="Okuma ayarları", exact=True)


def _group(page, name):
    return page.get_by_role("group", name=name, exact=True)


def _option(page, group, name):
    return _group(page, group).get_by_role("button", name=name, exact=True)


def _size(page, name):
    return _option(page, "Yazı boyutu", name)


def _font(page, name):
    return _option(page, "Yazı tipi", name)


def _paper(page, name):
    return _option(page, "Zemin", name)


def _open_panel(page):
    expect(_settings_button(page)).to_be_visible()
    _settings_button(page).click()
    expect(_group(page, "Yazı boyutu")).to_be_visible()


def _theme_toggle(page):
    return page.locator(".theme-toggle")


def _navbar_theme_button(page):
    button = page.locator(".navbar").get_by_role("button", name="Koyu tema", exact=True)
    return button.and_(_theme_toggle(page))


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _missing_buttons(page, group, names):
    """Grupta görünmeyen butonlar; hepsi görünüyorsa boş liste."""
    return _eventually(
        page,
        lambda: [name for name in names if not _option(page, group, name).is_visible()],
        lambda missing: not missing,
    )


def _font_family(locator):
    return locator.evaluate("el => getComputedStyle(el).fontFamily")


def _line_height_ratio(locator):
    return locator.evaluate(
        "el => parseFloat(getComputedStyle(el).lineHeight) / parseFloat(getComputedStyle(el).fontSize)"
    )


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


def _background_problems(page, selectors, is_problem):
    """`is_problem` zeminli ya da sayfada bulunamayan öğeler; sorun yoksa boş liste."""

    def read():
        problems = []
        for selector in selectors:
            items = page.locator(selector).evaluate_all(_PAINT_JS, False)
            if not items:
                problems.append(f"{selector}: görünür öğe yok")
            for item in items:
                if is_problem(item["background"]):
                    problems.append(f"{selector}: {item['label']} zemin {item['background']}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _not_paper(page, selectors):
    return _background_problems(page, selectors, lambda background: background != PAPER_PIXEL)


def _paper_surfaces(page, selectors):
    return _background_problems(page, selectors, lambda background: background == PAPER_PIXEL)


def _white_surfaces(page, selectors):
    return _background_problems(page, selectors, lambda background: background == WHITE_PIXEL)


def _banner_differs_from_cover(page):
    """`.banner` görünen zemini içindeki `.cover` zemininden farklıysa sorun listesi; aynıysa boş liste."""
    banner = page.locator(".article-page .banner")
    cover = banner.locator(".cover")
    expect(cover).to_be_visible()

    def read():
        color = cover.evaluate(_COVER_COLOR_JS)
        expected = [int(float(v)) for v in re.findall(r"[\d.]+", color or "")[:3]]
        seen = banner.evaluate_all(_PAINT_JS, False)[0]["background"]
        return [] if seen == expected else [f"bant {seen}, kapak {color}"]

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


# Okuma ayarları paneli


def test_visitor_opens_panel(page, api, record_property):
    record_property("wi", "AC-reading-preferences-001")
    slug = _new_slug(api)
    page.emulate_media(color_scheme="light")
    _open_article(page, slug)
    expect(_settings_button(page)).to_be_visible()
    _settings_button(page).click()
    expect(_settings_button(page)).to_have_attribute("aria-expanded", "true")  # AC-reading-preferences-001/1
    assert _missing_buttons(page, "Yazı boyutu", SIZES) == []  # AC-reading-preferences-001/2
    assert _missing_buttons(page, "Yazı tipi", FONTS) == []  # AC-reading-preferences-001/3
    assert _missing_buttons(page, "Zemin", PAPERS) == []  # AC-reading-preferences-001/4
    defaults = [_size(page, "Normal"), _font(page, "Tırnaklı"), _paper(page, "Beyaz")]
    pressed = _eventually(
        page, lambda: [b.get_attribute("aria-pressed") for b in defaults], lambda v: v == ["true"] * 3
    )
    assert pressed == ["true", "true", "true"]  # AC-reading-preferences-001/5


def test_panel_closes(page, api, record_property):
    record_property("wi", "AC-reading-preferences-002")
    _open_article(page, _new_slug(api))
    _open_panel(page)
    _settings_button(page).click()
    expect(_settings_button(page)).to_have_attribute("aria-expanded", "false")  # AC-reading-preferences-002/1
    expect(_group(page, "Yazı boyutu")).to_be_hidden()  # AC-reading-preferences-002/2


# Makale yazı boyutu


def test_enlarge_text(page, api, record_property):
    record_property("wi", "AC-reading-preferences-003")
    _open_article(page, _new_slug(api))
    _open_panel(page)
    _size(page, "Büyük").click()
    expect(_paragraph(page)).to_have_css("font-size", "22px")  # AC-reading-preferences-003/1
    expect(_list_item(page)).to_have_css("font-size", "22px")  # AC-reading-preferences-003/2
    expect(_heading(page)).to_have_css("font-size", "34px")  # AC-reading-preferences-003/3
    expect(_size(page, "Büyük")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-003/4


def test_largest_size(page, api, record_property):
    record_property("wi", "AC-reading-preferences-004")
    _open_article(page, _new_slug(api))
    _open_panel(page)
    _size(page, "En büyük").click()
    expect(_paragraph(page)).to_have_css("font-size", "24px")  # AC-reading-preferences-004/1
    assert _line_height_ratio(_paragraph(page)) >= 1.4  # AC-reading-preferences-004/2


def test_small_size_and_back_to_normal(page, api, record_property):
    record_property("wi", "AC-reading-preferences-005")
    _open_article(page, _new_slug(api))
    _open_panel(page)
    _size(page, "Küçük").click()
    expect(_paragraph(page)).to_have_css("font-size", "18px")
    _size(page, "Normal").click()
    expect(_paragraph(page)).to_have_css("font-size", "20px")  # AC-reading-preferences-005/1
    expect(_size(page, "Normal")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-005/2


def test_enlarge_text_on_phone(page, api, record_property):
    record_property("wi", "AC-reading-preferences-018")
    slug = _new_slug(api)
    page.set_viewport_size({"width": 390, "height": 844})
    _open_article(page, slug)
    _open_panel(page)
    _size(page, "Büyük").click()
    expect(_paragraph(page)).to_have_css("font-size", "20px")  # AC-reading-preferences-018/1


# Liste, tablo ve alıntı yazısı

TABLE = "| Alan | Uzunluk |\n|---|---|\n| ad | 20 |"
QUOTE = "Govdedeki alinti metni"
QUOTED_ITEM = "Alinti icindeki liste maddesi"


def _open_body(page, api, body):
    """Verilen gövdeli makaleyi açar; gövde PARAGRAPH ile başlar."""
    _, token = _register(api)
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": f"{PARAGRAPH}\n\n{body}"}
    status, response = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {response})"
    _open_article(page, response["article"]["slug"])


def _cells(page):
    return page.locator(".article-content table th, .article-content table td")


def _items(page):
    return page.locator(".article-content li")


def _quote(page):
    return page.locator(".article-content blockquote").get_by_text(QUOTE, exact=True)


def _sizes(page, locator, count, expected):
    """Öğelerin `font-size` değerleri; `count` öğenin hepsi `expected` olana kadar en çok 5 sn okur."""
    return _eventually(
        page,
        lambda: locator.evaluate_all("els => els.map(el => getComputedStyle(el).fontSize)"),
        lambda sizes: sizes == [expected] * count,
    )


def test_list_table_and_quote_match_paragraph(page, api, record_property):
    record_property("wi", "AC-reading-preferences-022")
    page.set_viewport_size({"width": 1280, "height": 720})
    body = f"- {LIST_ITEM}\n  - Ic ice madde\n\n1. Numarali madde\n\n{TABLE}\n\n> {QUOTE}"
    _open_body(page, api, body)
    assert _sizes(page, _items(page), 3, "20px") == ["20px"] * 3  # AC-reading-preferences-022/1
    assert _sizes(page, _cells(page), 4, "20px") == ["20px"] * 4  # AC-reading-preferences-022/2
    expect(_quote(page)).to_have_css("font-size", "20px")  # AC-reading-preferences-022/3


def test_largest_size_applies_to_table_and_quote(page, api, record_property):
    record_property("wi", "AC-reading-preferences-023")
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_body(page, api, f"{TABLE}\n\n> {QUOTE}\n>\n> - {QUOTED_ITEM}")
    _open_panel(page)
    _size(page, "En büyük").click()
    assert _sizes(page, _cells(page), 4, "24px") == ["24px"] * 4  # AC-reading-preferences-023/1
    expect(_quote(page)).to_have_css("font-size", "24px")  # AC-reading-preferences-023/2
    item = page.locator(".article-content blockquote li", has_text=QUOTED_ITEM)
    expect(item).to_have_css("font-size", "24px")  # AC-reading-preferences-023/3
    ratios = [_line_height_ratio(element) for element in (*_cells(page).all(), item)]
    assert len(ratios) == 5 and all(ratio >= 1.4 for ratio in ratios), ratios  # AC-reading-preferences-023/4


def test_list_and_table_size_on_phone(page, api, record_property):
    record_property("wi", "AC-reading-preferences-024")
    page.set_viewport_size({"width": 390, "height": 844})
    _open_body(page, api, f"- {LIST_ITEM}\n\n{TABLE}")
    expect(_list_item(page)).to_have_css("font-size", "18px")  # AC-reading-preferences-024/1
    assert _sizes(page, _cells(page), 4, "18px") == ["18px"] * 4  # AC-reading-preferences-024/2


# Kod yazısı

CODE_BODY = "Paragrafta `satir ici` kod vardir.\n\n```\nblok satiri\n```"


def _block_code(page):
    return page.locator(".article-content pre code")


def _inline_code(page):
    return page.locator(".article-content p code")


def test_code_size_at_normal(page, api, record_property):
    record_property("wi", "AC-reading-preferences-026")
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_body(page, api, CODE_BODY)
    expect(_block_code(page)).to_have_css("font-size", "15px")  # AC-reading-preferences-026/1
    expect(_inline_code(page)).to_have_css("font-size", "17.5px")  # AC-reading-preferences-026/2


def test_largest_size_applies_to_code(page, api, record_property):
    record_property("wi", "AC-reading-preferences-027")
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_body(page, api, CODE_BODY)
    _open_panel(page)
    _size(page, "En büyük").click()
    expect(_block_code(page)).to_have_css("font-size", "19px")  # AC-reading-preferences-027/1
    expect(_inline_code(page)).to_have_css("font-size", "21.5px")  # AC-reading-preferences-027/2
    # Küçük pay: piksele çevrilen satır yüksekliğinin kayan nokta yuvarlaması.
    assert _line_height_ratio(_block_code(page)) >= 1.4 - 1e-6  # AC-reading-preferences-027/3


# Makale yazı tipi


def test_switch_to_sans_font(page, api, record_property):
    record_property("wi", "AC-reading-preferences-015")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    _open_article(page, slug)
    title = page.locator(".article-page .banner h1")
    comment = page.locator(f"{CARD} .card-block").get_by_text(COMMENT)
    expect(title).to_be_visible()
    expect(comment).to_be_visible()
    _open_panel(page)
    before = (_font_family(title), _font_family(comment))
    _font(page, "Düz").click()
    expect(_paragraph(page)).to_have_css("font-family", SANS_LAST)  # AC-reading-preferences-015/1
    expect(_list_item(page)).to_have_css("font-family", SANS_LAST)  # AC-reading-preferences-015/2
    assert (_font_family(title), _font_family(comment)) == before  # AC-reading-preferences-015/3
    expect(_font(page, "Düz")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-015/4


def test_return_to_serif_font(page, api, record_property):
    record_property("wi", "AC-reading-preferences-016")
    _open_article(page, _new_slug(api))
    _open_panel(page)
    _font(page, "Düz").click()
    expect(_paragraph(page)).to_have_css("font-family", SANS_LAST)
    _font(page, "Tırnaklı").click()
    expect(_paragraph(page)).to_have_css("font-family", SERIF_LAST)  # AC-reading-preferences-016/1
    expect(_font(page, "Tırnaklı")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-016/2


def test_sans_font_applies_to_table(page, api, record_property):
    record_property("wi", "AC-reading-preferences-025")
    _open_body(page, api, TABLE)
    _open_panel(page)

    def families():
        return _cells(page).evaluate_all("els => els.map(el => getComputedStyle(el).fontFamily)")

    def all_match(values, pattern):
        return len(values) == 4 and all(pattern.search(value) for value in values)

    before = _eventually(page, families, lambda values: all_match(values, SERIF_LAST))
    assert all_match(before, SERIF_LAST), f"ön koşul: tablo tırnaklı değil ({before})"
    _font(page, "Düz").click()
    after = _eventually(page, families, lambda values: all_match(values, SANS_LAST))
    assert all_match(after, SANS_LAST), after  # AC-reading-preferences-025/1


# Zemin seçimi


def test_turn_paper_background_on(page, api, record_property):
    record_property("wi", "AC-reading-preferences-006")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    page.emulate_media(color_scheme="light")
    _store(page, jwtToken=token)
    _open_article(page, slug)
    expect(page.locator(CARD)).to_be_visible()
    expect(page.locator(".comment-form textarea")).to_be_visible()
    _open_panel(page)
    _paper(page, "Kâğıt").click()
    assert _not_paper(page, PAGE_SURFACES) == []  # AC-reading-preferences-006/1
    assert _banner_differs_from_cover(page) == []  # AC-reading-preferences-006/2
    surfaces = [CARD, f"{CARD} .card-footer", ".comment-form textarea"]
    assert _white_surfaces(page, surfaces) == []  # AC-reading-preferences-006/3
    texts = [".article-page .banner h1", ".article-content p", f"{CARD} .card-block"]
    assert _low_contrast_texts(page, texts) == []  # AC-reading-preferences-006/4
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-reading-preferences-006/5
    expect(_paper(page, "Kâğıt")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-006/6


def test_return_to_white_background(page, api, record_property):
    record_property("wi", "AC-reading-preferences-007")
    slug = _new_slug(api)
    _store(page, paper="on", theme="light")
    _open_article(page, slug)
    _open_panel(page)
    _paper(page, "Beyaz").click()
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-reading-preferences-007/1
    expect(_paper(page, "Beyaz")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-007/2


def test_dark_theme_from_panel(page, api, record_property):
    record_property("wi", "AC-reading-preferences-008")
    slug = _new_slug(api)
    page.emulate_media(color_scheme="light")
    _open_article(page, slug)
    _open_panel(page)
    _paper(page, "Gece").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")  # AC-reading-preferences-008/1
    expect(_theme_toggle(page)).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-008/2
    assert _stored(page, "theme", "dark") == "dark"  # AC-reading-preferences-008/3


def test_paper_survives_navbar_theme_round_trip(page, api, record_property):
    record_property("wi", "AC-reading-preferences-009")
    slug = _new_slug(api)
    page.emulate_media(color_scheme="light")
    _open_article(page, slug)
    _open_panel(page)
    _paper(page, "Kâğıt").click()
    expect(_paper(page, "Kâğıt")).to_have_attribute("aria-pressed", "true")
    _navbar_theme_button(page).click()
    expect(_paper(page, "Gece")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-009/1
    assert _eventually(page, lambda: _body_luminance(page), lambda v: v < DARK_LIMIT) < DARK_LIMIT  # AC-reading-preferences-009/2
    _navbar_theme_button(page).click()
    assert _not_paper(page, ["body"]) == []  # AC-reading-preferences-009/3
    expect(_paper(page, "Kâğıt")).to_have_attribute("aria-pressed", "true")  # AC-reading-preferences-009/4


def test_dark_theme_to_paper(page, api, record_property):
    record_property("wi", "AC-reading-preferences-010")
    slug = _new_slug(api)
    _store(page, theme="dark")
    _open_article(page, slug)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    _open_panel(page)
    _paper(page, "Kâğıt").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")  # AC-reading-preferences-010/1
    assert _not_paper(page, ["body"]) == []  # AC-reading-preferences-010/2
    expect(_theme_toggle(page)).to_have_attribute("aria-pressed", "false")  # AC-reading-preferences-010/3


# Kâğıt zemin yalnızca makale sayfasındadır


def test_home_page_is_white_after_paper(page, api, record_property):
    record_property("wi", "AC-reading-preferences-012")
    slug = _new_slug(api)
    page.emulate_media(color_scheme="light")
    _open_article(page, slug)
    _open_panel(page)
    _paper(page, "Kâğıt").click()
    expect(_paper(page, "Kâğıt")).to_have_attribute("aria-pressed", "true")
    page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True).click()
    expect(page.locator(".article-page")).to_have_count(0)
    expect(page.locator(".home-page .feed-toggle")).to_be_visible()
    assert _paper_surfaces(page, PAGE_SURFACES) == []  # AC-reading-preferences-012/1
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-reading-preferences-012/2
    assert _stored(page, "paper", "on") == "on"  # AC-reading-preferences-012/3


def test_article_after_other_page_is_paper(page, api, record_property):
    record_property("wi", "AC-reading-preferences-014")
    slug = _new_slug(api)
    _store(page, paper="on", theme="light")
    page.goto("/login")
    expect(page.locator('input[name="email"]')).to_be_visible()
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-reading-preferences-014/1
    _open_article(page, slug)
    assert _not_paper(page, ["body"]) == []  # AC-reading-preferences-014/2


# Okuma ayarlarının saklanması


def test_size_survives_reload_and_other_article(page, api, record_property):
    record_property("wi", "AC-reading-preferences-011")
    first, second = _new_slug(api), _new_slug(api)
    _open_article(page, first)
    _open_panel(page)
    _size(page, "Büyük").click()
    expect(_size(page, "Büyük")).to_have_attribute("aria-pressed", "true")
    page.reload()
    _open_article(page, second)
    expect(_paragraph(page)).to_have_css("font-size", "22px")  # AC-reading-preferences-011/1
    assert _stored(page, "reading-size", "large") == "large"  # AC-reading-preferences-011/2


def test_font_survives_reload_and_other_article(page, api, record_property):
    record_property("wi", "AC-reading-preferences-017")
    first, second = _new_slug(api), _new_slug(api)
    _open_article(page, first)
    _open_panel(page)
    _font(page, "Düz").click()
    expect(_font(page, "Düz")).to_have_attribute("aria-pressed", "true")
    page.reload()
    _open_article(page, second)
    expect(_paragraph(page)).to_have_css("font-family", SANS_LAST)  # AC-reading-preferences-017/1
    assert _stored(page, "reading-font", "sans") == "sans"  # AC-reading-preferences-017/2


def test_unknown_stored_values_are_defaults(page, api, record_property):
    record_property("wi", "AC-reading-preferences-013")
    slug = _new_slug(api)
    page.emulate_media(color_scheme="light")
    _store(page, reading_size="dev", reading_font="el-yazisi", paper="mavi")
    _open_article(page, slug)
    expect(_paragraph(page)).to_have_css("font-size", "20px")  # AC-reading-preferences-013/1
    expect(_paragraph(page)).to_have_css("font-family", SERIF_LAST)  # AC-reading-preferences-013/2
    expect(page.locator("body")).to_have_css("background-color", WHITE)  # AC-reading-preferences-013/3


# Kâğıt zeminde kenarlık ve ayraçlar

PAPER_LINE = "rgb(227, 217, 192)"  # #e3d9c0

# Üç grubu birlikte saran öğeden yukarı doğru ilk üst kenarlıklı kutu paneldir; sayfa bölümlerine çıkılmaz.
_PANEL_BORDER_JS = """
element => {
    for (let node = element; node && !node.matches('.banner, .article-page, body'); node = node.parentElement) {
        const style = getComputedStyle(node);
        if (style.borderTopStyle !== 'none' && parseFloat(style.borderTopWidth) > 0) return style.borderTopColor;
    }
    return null;
}
"""


def _panel_border(page):
    """Okuma ayarları panelinin `border-top-color` değeri; kenarlıklı panel bulunamazsa None."""
    wrappers = page.locator("*")
    for name in ("Yazı boyutu", "Yazı tipi", "Zemin"):
        wrappers = wrappers.filter(has=_group(page, name))
    # Saran öğeler iç içedir; belge sırasında sonuncusu en içtekidir.
    return wrappers.last.evaluate(_PANEL_BORDER_JS)


def _border_color(locator, side="top"):
    return locator.evaluate("(el, side) => getComputedStyle(el).getPropertyValue(`border-${side}-color`)", side)


def _paper_lines(page, selectors):
    """Üst çizgisi kâğıt tonunda olan ya da sayfada bulunamayan öğeler; sorun yoksa boş liste."""

    def read():
        problems = []
        for selector in selectors:
            items = page.locator(selector)
            if not items.count():
                problems.append(f"{selector}: öğe yok")
            for item in items.all():
                if _border_color(item) == PAPER_LINE:
                    problems.append(f"{selector}: kâğıt tonunda")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _open_commented_article_on_paper(page, api):
    """Ziyaretçi, kâğıt zemin saklıyken yorumlu bir makalede paneli açar."""
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)
    _store(page, paper="on", theme="light")
    _open_article(page, slug)
    expect(page.locator(CARD)).to_be_visible()
    _open_panel(page)
    expect(_paper(page, "Kâğıt")).to_have_attribute("aria-pressed", "true")


def test_lines_are_paper_toned_on_paper(page, api, record_property):
    record_property("wi", "AC-reading-preferences-019")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    # `Sıradaki yazı` bölümü için aynı etiketli, okuyana ait olmayan daha eski bir makale gerekir.
    tag = _unique("etiket")
    slugs = []
    for _ in range(2):
        fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": BODY, "tagList": [tag]}
        status, body = api.post("/api/articles", {"article": fields}, token=author_token)
        assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
        slugs.append(body["article"]["slug"])
    slug = slugs[-1]
    _create_comment(api, reader_token, slug)
    page.emulate_media(color_scheme="light")
    _store(page, jwtToken=reader_token)
    _open_article(page, slug)
    expect(page.locator(".navbar")).to_contain_text(reader)
    banner = page.locator(".banner")
    footer = page.locator("footer")
    next_line = page.locator(".next-article hr")
    card = page.locator(CARD)
    card_footer = page.locator(f"{CARD} .card-footer")
    # Yorum formu da bir `.card`'dır; ayraç, yorum alanındaki ilk karttan önceki son `hr`dir.
    comments_line = page.locator(".article-page .card").first.locator("xpath=preceding::hr[1]")
    expect(card).to_be_visible()
    expect(next_line).to_be_visible()
    _open_panel(page)
    _paper(page, "Kâğıt").click()
    assert _eventually(page, lambda: _panel_border(page), lambda v: v == PAPER_LINE) == PAPER_LINE  # AC-reading-preferences-019/1
    banner_lines = _eventually(
        page,
        lambda: [_border_color(banner, side) for side in ("top", "bottom")],
        lambda v: v == [PAPER_LINE] * 2,
    )
    assert banner_lines == [PAPER_LINE, PAPER_LINE]  # AC-reading-preferences-019/2
    expect(footer).to_have_css("border-top-color", PAPER_LINE)  # AC-reading-preferences-019/3
    expect(next_line).to_have_css("border-top-color", PAPER_LINE)  # AC-reading-preferences-019/4
    expect(comments_line).to_have_css("border-top-color", PAPER_LINE)  # AC-reading-preferences-019/5
    expect(card).to_have_css("border-top-color", PAPER_LINE)  # AC-reading-preferences-019/6
    expect(card_footer).to_have_css("border-top-color", PAPER_LINE)  # AC-reading-preferences-019/7


def test_no_paper_lines_on_white(page, api, record_property):
    record_property("wi", "AC-reading-preferences-020")
    _open_commented_article_on_paper(page, api)
    _paper(page, "Beyaz").click()
    expect(_paper(page, "Beyaz")).to_have_attribute("aria-pressed", "true")
    panel = _eventually(page, lambda: _panel_border(page), lambda v: v not in (None, PAPER_LINE))
    assert panel not in (None, PAPER_LINE)  # AC-reading-preferences-020/1
    assert _paper_lines(page, [".banner", "footer", CARD]) == []  # AC-reading-preferences-020/2


def test_no_paper_lines_on_night(page, api, record_property):
    record_property("wi", "AC-reading-preferences-021")
    _open_commented_article_on_paper(page, api)
    _paper(page, "Gece").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    panel = _eventually(page, lambda: _panel_border(page), lambda v: v not in (None, PAPER_LINE))
    assert panel not in (None, PAPER_LINE)  # AC-reading-preferences-021/1
    assert _paper_lines(page, [".banner", "footer", CARD]) == []  # AC-reading-preferences-021/2
