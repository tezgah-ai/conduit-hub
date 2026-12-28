"""magazine-home capability acceptance test'leri (black-box).

Kullanıcılar, etiketler ve makaleler her testte üretilir; akış testleri yeni bir okuyucu ile yeni bir
yazar kullandığı için birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
MIN_CONTRAST = 4.5
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5
THEMES = ("light", "dark")
LEAD_CLASS = re.compile(r"(^|\s)lead-article(\s|$)")
# Manşet de kart da olmayan `.article-preview` öğeleri.
LIST_CARDS = ".article-preview:not(.lead-article):not(.card-article)"

# `.cover` ile alt öğeleri arasında saydam olmayan ilk zemin rengi.
_COVER_COLOR_JS = """
cover => [cover, ...cover.querySelectorAll('*')]
    .map(el => getComputedStyle(el).backgroundColor)
    .find(color => color !== 'rgba(0, 0, 0, 0)' && color !== 'transparent') ?? null
"""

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
            label: el.textContent.trim().slice(0, 30),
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
    fields = {"title": _unique("Makale"), "description": _unique("Açıklama"), "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_articles(api, count, **overrides):
    _, token = _register(api)
    return [_create_article(api, token, **overrides) for _ in range(count)]


def _favorite(api, slug, times=1):
    """Makaleyi `times` ayrı yeni kullanıcıya favoriletir."""
    for _ in range(times):
        _, token = _register(api)
        status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
        assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _followed_author(api, titles):
    """Yeni yazar `titles` sırasıyla yayımlar; yeni okuyucu yazarı takip eder -> (okuyucu, token, makaleler)."""
    author, author_token = _register(api)
    reader, reader_token = _register(api)
    status, body = api.post(f"/api/profiles/{author}/follow", token=reader_token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    articles = {title: _create_article(api, author_token, title=title) for title in titles}
    return reader, reader_token, articles


def _expected_lead(api):
    """`Genel Akış` ilk sayfasının manşeti: en çok beğenilen, eşitlikte en yeni makale."""
    status, body = api.get("/api/articles?limit=50&offset=0")
    assert status == 200, f"ön koşul: makale listesi alınamadı ({status}, {body})"
    return max(body["articles"], key=lambda a: (a["favoritesCount"], a["createdAt"]))


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _open_following(page, api, titles, favorites=None):
    reader, token, articles = _followed_author(api, titles)
    for title, times in (favorites or {}).items():
        _favorite(api, articles[title]["slug"], times)
    _open_as(page, reader, token, "/?feed=following")


def _previews(page):
    return page.locator(".article-preview")


def _lead(page):
    return page.locator(".lead-article")


def _cards(page):
    return page.locator(".card-article")


def _list_cards(page):
    return page.locator(LIST_CARDS)


def _headings(locator):
    return locator.get_by_role("heading")


def _card_by_title(page, title):
    return _previews(page).filter(has=page.get_by_role("heading", name=title, exact=True))


def _has_class(locator, name):
    return locator.evaluate_all("(elements, name) => elements.map(el => el.classList.contains(name))", name)


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _card_boxes(page):
    expect(_cards(page)).to_have_count(3)
    return [_box(card) for card in _cards(page).all()]


def _bottom(box):
    return box["y"] + box["height"]


def _font_size(locator):
    return locator.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")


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


def _low_contrast(page, locators):
    """`{ad: locator}` içindeki kontrastı yetersiz ya da görünmeyen metinler; hepsi okunursa boş liste."""
    for locator in locators.values():
        expect(locator).to_be_visible()

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS, True)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: '{item['label']}' kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


# Manşet, üç kart ve liste


def test_global_feed_opens_like_a_magazine(page, api, record_property):
    record_property("wi", "AC-magazine-home-001")
    _create_articles(api, 5)
    page.goto("/")
    expect(_previews(page).nth(4)).to_be_visible()
    page.wait_for_load_state("networkidle")
    total = _previews(page).count()
    leads = _has_class(_previews(page), "lead-article")
    cards = _has_class(_previews(page), "card-article")
    assert leads == [True] + [False] * (total - 1)  # AC-magazine-home-001/1
    assert cards == [False, True, True, True] + [False] * (total - 4)  # AC-magazine-home-001/2


def test_order_is_kept_without_favorites(page, api, record_property):
    record_property("wi", "AC-magazine-home-002")
    _open_following(page, api, ["A", "B", "C", "D", "E"])
    expect(_headings(_lead(page))).to_have_text("E")  # AC-magazine-home-002/1
    expect(_headings(_cards(page))).to_have_text(["D", "C", "B"])  # AC-magazine-home-002/2
    expect(_headings(_list_cards(page))).to_have_text(["A"])  # AC-magazine-home-002/3


def test_single_article_is_only_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-003")
    _open_following(page, api, [_unique("Makale")])
    expect(_previews(page)).to_have_count(1)
    expect(_previews(page)).to_have_class(LEAD_CLASS)  # AC-magazine-home-003/1


def test_list_too_short_for_three_cards(page, api, record_property):
    record_property("wi", "AC-magazine-home-004")
    _open_following(page, api, ["A", "B", "C"])
    expect(_headings(_lead(page))).to_have_text("C")  # AC-magazine-home-004/1
    expect(_cards(page)).to_have_count(0)  # AC-magazine-home-004/2
    expect(_headings(page.locator(".article-preview:not(.lead-article)"))).to_have_text(["B", "A"])  # AC-magazine-home-004/3


def test_exactly_four_articles(page, api, record_property):
    record_property("wi", "AC-magazine-home-005")
    _open_following(page, api, [_unique("Makale") for _ in range(4)])
    expect(_previews(page)).to_have_count(4)
    found = _eventually(page, lambda: (_lead(page).count(), _cards(page).count()), lambda v: v == (1, 3))
    assert found == (1, 3)  # AC-magazine-home-005/1
    expect(_list_cards(page)).to_have_count(0)  # AC-magazine-home-005/2


def test_popular_feed_has_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-006")
    _create_articles(api, 4)
    status, body = api.get("/api/articles?sort=favorites&limit=50&offset=0")
    assert status == 200, f"ön koşul: makale listesi alınamadı ({status}, {body})"
    page.goto("/?feed=popular")
    expect(_headings(_lead(page))).to_have_text(body["articles"][0]["title"])  # AC-magazine-home-006/1
    expect(_cards(page)).to_have_count(3)  # AC-magazine-home-006/2


# Düz liste gösterilen sayfalar


def test_second_page_has_no_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-007")
    _create_articles(api, 55)
    page.goto("/?page=2")
    expect(_previews(page).first).to_be_visible()  # AC-magazine-home-007/1
    page.wait_for_load_state("networkidle")
    expect(page.locator(".lead-article, .card-article")).to_have_count(0)  # AC-magazine-home-007/2


def test_tag_page_and_search_have_no_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-008")
    _, token = _register(api)
    tag, word = _unique("t"), uuid.uuid4().hex[:12]
    for index in range(5):
        _create_article(api, token, title=f"{word} {index}", tagList=[tag])
    counts, magazine = [], []
    for path in (f"/tag/{tag}", f"/?q={word}"):
        page.goto(path)
        expect(_previews(page).first).to_be_visible()
        page.wait_for_load_state("networkidle")
        counts.append(page.locator(".article-preview:visible").count())
        magazine.append(page.locator(".lead-article, .card-article").count())
    assert counts == [5, 5]  # AC-magazine-home-008/1
    assert magazine == [0, 0]  # AC-magazine-home-008/2


# Dergi yerleşimi


def test_layout_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-magazine-home-009")
    _create_articles(api, 5)
    page.set_viewport_size({"width": 1280, "height": 720})
    page.goto("/")
    expect(_previews(page).nth(4)).to_be_visible()
    page.wait_for_load_state("networkidle")
    lead = _box(_lead(page))
    toggle = _box(page.locator(".feed-toggle"))
    cards = _card_boxes(page)
    first = _list_cards(page).first
    assert (  # AC-magazine-home-009/1
        lead["y"] >= _bottom(toggle) - EPSILON and all(_bottom(lead) <= card["y"] + EPSILON for card in cards)
    )
    tops = [card["y"] for card in cards]
    ordered = sorted(cards, key=lambda card: card["x"])
    apart = all(left["x"] + left["width"] <= right["x"] + EPSILON for left, right in zip(ordered, ordered[1:]))
    assert max(tops) - min(tops) <= 1 and apart, cards  # AC-magazine-home-009/2
    assert _box(first)["y"] >= max(_bottom(card) for card in cards) - EPSILON  # AC-magazine-home-009/3
    assert _font_size(_headings(_lead(page))) > _font_size(_headings(first))  # AC-magazine-home-009/4


def test_layout_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-magazine-home-010")
    _create_articles(api, 5)
    page.set_viewport_size({"width": 375, "height": 812})
    page.goto("/")
    expect(_previews(page).nth(4)).to_be_visible()
    page.wait_for_load_state("networkidle")
    cards = _card_boxes(page)
    assert all(_bottom(upper) <= lower["y"] + EPSILON for upper, lower in zip(cards, cards[1:]))  # AC-magazine-home-010/1
    boxes = [_box(_lead(page)), *cards]
    assert all(box["x"] + box["width"] <= 375 + EPSILON for box in boxes), boxes  # AC-magazine-home-010/2


def test_home_page_has_no_banner(page, api, record_property):
    record_property("wi", "AC-magazine-home-011")
    _create_articles(api, 1)
    page.goto("/")
    expect(_previews(page).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.locator(".home-page .banner")).to_have_count(0)  # AC-magazine-home-011/1


def test_lead_opens_article(page, api, base_url, record_property):
    record_property("wi", "AC-magazine-home-012")
    _create_articles(api, 5)
    lead = _expected_lead(api)
    page.goto("/")
    link = _lead(page).locator(".preview-link")
    expect(link).to_be_visible()
    link.click()
    expect(page).to_have_url(base_url.rstrip("/") + f"/article/{lead['slug']}")  # AC-magazine-home-012/1


# Manşet sayfadaki en çok beğenilen makaledir


def test_most_favorited_is_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-013")
    _open_following(page, api, ["A", "B", "C", "D", "E"], favorites={"B": 2, "D": 1})
    expect(_headings(_lead(page))).to_have_text("B")  # AC-magazine-home-013/1
    expect(_headings(_cards(page))).to_have_text(["E", "D", "C"])  # AC-magazine-home-013/2
    expect(_headings(_list_cards(page))).to_have_text(["A"])  # AC-magazine-home-013/3


def test_newer_wins_a_tie(page, api, record_property):
    record_property("wi", "AC-magazine-home-014")
    _open_following(page, api, ["A", "B", "C", "D", "E"], favorites={"B": 1, "D": 1})
    expect(_headings(_lead(page))).to_have_text("D")  # AC-magazine-home-014/1
    expect(_headings(_cards(page))).to_have_text(["E", "C", "B"])  # AC-magazine-home-014/2


def test_lead_comes_from_first_page_only(page, api, record_property):
    record_property("wi", "AC-magazine-home-015")
    prefix = _unique("Makale")
    titles = [f"{prefix}-{index:02d}" for index in range(51)]
    _open_following(page, api, titles, favorites={titles[0]: 1})
    expect(_headings(_lead(page))).to_have_text(titles[-1])  # AC-magazine-home-015/1
    expect(_card_by_title(page, titles[0])).to_have_count(0)  # AC-magazine-home-015/2


def test_favoriting_does_not_move_lead(page, api, record_property):
    record_property("wi", "AC-magazine-home-016")
    _open_following(page, api, ["A", "B", "C", "D", "E"])
    button = _card_by_title(page, "A").locator("button.btn-primary, button.btn-outline-primary")
    expect(button).to_be_visible()
    button.click()
    expect(button).to_have_text(re.compile(r"(?<!\d)1(?!\d)"))  # AC-magazine-home-016/1
    page.wait_for_load_state("networkidle")
    expect(_headings(_lead(page))).to_have_text("E")  # AC-magazine-home-016/2
    page.reload()
    expect(_headings(_lead(page))).to_have_text("A")  # AC-magazine-home-016/3


def _long_word():
    """Boşluksuz, benzersiz, tam 80 karakterlik metin."""
    return "".join(uuid.uuid4().hex for _ in range(3))[:80]


def test_long_texts_fit_phone(page, api, record_property):
    record_property("wi", "AC-magazine-home-018")
    author, author_token = _register(api)
    reader, reader_token = _register(api)
    status, body = api.post(f"/api/profiles/{author}/follow", token=reader_token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    for _ in range(3):
        _create_article(api, author_token)
    long_texts = []
    for _ in range(2):
        title, description, tag = _long_word(), _long_word(), _long_word()
        _create_article(api, author_token, title=title, description=description, tagList=[tag])
        long_texts.append((title, description, tag))
    # Oturum geniş ekranda açılır: 900 px'ten dar ekranda menüde username yerine `Profil` yazar.
    _open_as(page, reader, reader_token, "/")
    page.set_viewport_size({"width": 360, "height": 740})
    page.goto("/?feed=following")
    expect(_previews(page)).to_have_count(5)
    page.wait_for_load_state("networkidle")
    scroll, client = page.evaluate(
        "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"
    )
    assert scroll <= client  # AC-magazine-home-018/1
    # En yeni makale manşet, ondan önceki ilk karttır.
    (card_texts, lead_texts), outside = long_texts, []
    for name, container, texts in (("manşet", _lead(page), lead_texts), ("kart", _cards(page).first, card_texts)):
        for text in texts:
            box = _box(container.get_by_text(text, exact=True))
            if box["x"] < -EPSILON or box["x"] + box["width"] > client + EPSILON:
                outside.append((name, text[:8], box))
    assert outside == []  # AC-magazine-home-018/2


# Manşet kendi kapak rengini taşır


def test_lead_has_cover_color_in_both_themes(page, api, record_property):
    record_property("wi", "AC-magazine-home-017")
    _create_articles(api, 1, tagList=[_unique("t")])
    description = _expected_lead(api)["description"]
    color_problems, text_problems = [], []
    for theme in THEMES:
        page.goto("/")
        page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
        page.goto("/")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        lead = _lead(page)
        cover = lead.locator(".cover")
        expect(cover).to_be_visible()
        page.wait_for_load_state("networkidle")

        def read():
            color = cover.evaluate(_COVER_COLOR_JS)
            expected = [int(float(v)) for v in re.findall(r"[\d.]+", color or "")[:3]]
            seen = lead.evaluate_all(_PAINT_JS, False)[0]["background"]
            return [] if seen == expected else [f"{theme}: manşet {seen}, kapak {color}"]

        color_problems += _eventually(page, read, lambda problems: not problems)
        texts = {
            f"{theme} başlık": _headings(lead),
            f"{theme} açıklama": lead.get_by_text(description, exact=True),
            f"{theme} yazar adı": lead.locator(".author"),
        }
        text_problems += _low_contrast(page, texts)
    assert color_problems == []  # AC-magazine-home-017/1
    assert text_problems == []  # AC-magazine-home-017/2


# Üç kartın üstünde çizgi yoktur


def test_wide_cards_have_no_top_line(page, api, record_property):
    record_property("wi", "AC-magazine-home-019")
    _create_articles(api, 5)
    page.set_viewport_size({"width": 1280, "height": 720})
    page.goto("/")
    expect(_cards(page)).to_have_count(3)
    page.wait_for_load_state("networkidle")

    def read():
        return _cards(page).evaluate_all(
            """cards => cards.map(card => {
                const style = getComputedStyle(card);
                const color = style.borderTopColor;
                const parts = color.match(/[\\d.]+/g) ?? [];
                const transparent = color === 'transparent'
                    || (color.startsWith('rgba') && Number(parts[3]) === 0);
                return parseFloat(style.borderTopWidth) > 0
                    && !['none', 'hidden'].includes(style.borderTopStyle) && !transparent;
            })"""
        )

    lines = _eventually(page, read, lambda values: values == [False] * 3)
    assert lines == [False] * 3  # AC-magazine-home-019/1
