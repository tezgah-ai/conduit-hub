"""article-covers capability acceptance test'leri (black-box).

Kullanıcılar, etiketler ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
WHITE_PIXEL = [255, 255, 255]
DARK_LIMIT = 0.2
MIN_CONTRAST = 4.5
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5
FAR_PUBLISH_AT = "2099-01-15T12:30:00Z"
THEMES = ("light", "dark")
# `docs/design/kanal.html`'deki `PAL` listesinin zemin renkleri.
GROUNDS = ["#0d5c3a", "#1d3bc1", "#e8502f", "#571b45", "#f3b62a", "#0a4a57"]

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

# Öğenin içeriğinin (metninin) kapladığı kutu; blok öğenin kendi genişliği değil.
_TEXT_BOX_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const box = range.getBoundingClientRect();
    return { x: box.x, y: box.y, width: box.width, height: box.height };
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


def _save_for_later(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _set_theme(page, theme):
    """Temayı saklar; sonraki `goto` bu temayla açılır."""
    page.goto("/")
    page.evaluate("theme => localStorage.setItem('theme', theme)", theme)


def _card(page, title):
    return page.locator(".article-preview").filter(has_text=title)


def _banner(page):
    return page.locator(".article-page .banner")


def _cover_art(cover):
    """Kapağın `svg` iç işaretlemesi."""
    expect(cover.locator("svg")).to_have_count(1)
    return cover.locator("svg").evaluate("el => el.innerHTML")


def _cover_color(cover):
    """Kapağın hesaplanan zemin rengi (`rgb(...)`)."""
    expect(cover).to_be_visible()
    return cover.evaluate(_COVER_COLOR_JS)


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _text_box(locator):
    expect(locator).to_be_visible()
    return locator.evaluate(_TEXT_BOX_JS)


def _gap(first, second):
    """İki kutu arasındaki boşluk (yatay ya da dikey); üst üste biniyorlarsa negatif."""
    horizontal = max(second["x"] - first["x"] - first["width"], first["x"] - second["x"] - second["width"])
    vertical = max(second["y"] - first["y"] - first["height"], first["y"] - second["y"] - second["height"])
    return max(horizontal, vertical)


def _client_width(page):
    return page.evaluate("() => document.documentElement.clientWidth")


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


def _visible_background(locator):
    return locator.evaluate_all(_PAINT_JS, False)[0]["background"]


def _banner_color_problems(page):
    """Bandın görünen zemini kapak zemininden farklıysa sorun listesi; aynıysa boş liste."""
    banner = _banner(page)
    cover = banner.locator(".cover")
    expect(cover).to_be_visible()

    def read():
        color = cover.evaluate(_COVER_COLOR_JS)
        expected = [int(float(v)) for v in re.findall(r"[\d.]+", color or "")[:3]]
        seen = _visible_background(banner)
        return [] if seen == expected else [f"bant {seen}, kapak {color}"]

    return _eventually(page, read, lambda problems: not problems)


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


def _follow_button(page, username):
    # `Takibi bırak:` ile eşleşmez. Düğmedeki ikon karakteri ada karışabilir.
    return _banner(page).get_by_role("button", name=re.compile(rf"Takip et: {re.escape(username)}\s*$"))


def _edit_link(page):
    return _banner(page).get_by_role("link", name="Makaleyi Düzenle")


def _tab_to(page, locator):
    """Klavyeyle (`Tab`) öğeye odaklanır."""
    for _ in range(80):
        page.keyboard.press("Tab")
        if locator.evaluate("el => el === document.activeElement"):
            return
    raise AssertionError("ön koşul: öğeye klavyeyle odaklanılamadı")


# Listelerde ve makale sayfasında kapak


def test_card_has_cover(page, api, record_property):
    record_property("wi", "AC-article-covers-001")
    username, token = _register(api)
    article = _create_article(api, token, tagList=[_unique("t")])
    page.goto(f"/profile/{username}")
    card = _card(page, article["title"])
    expect(card).to_be_visible()
    cover = card.locator(".cover")
    expect(card.locator(".cover:visible svg")).to_have_count(1)  # AC-article-covers-001/1
    expect(cover).to_have_attribute("aria-hidden", "true")  # AC-article-covers-001/2
    assert (cover.text_content() or "").strip() == ""  # AC-article-covers-001/3


def test_same_article_has_same_cover_everywhere(page, api, record_property):
    record_property("wi", "AC-article-covers-002")
    author, author_token = _register(api)
    reader, reader_token = _register(api)
    _follow(api, reader_token, author)
    article = _create_article(api, author_token, tagList=[_unique("t")])
    _open_as(page, reader, reader_token, "/?feed=following")
    arts, colors = [], []
    for path in ("/?feed=following", f"/profile/{author}"):
        page.goto(path)
        cover = _card(page, article["title"]).locator(".cover")
        arts.append(_cover_art(cover))
        colors.append(_cover_color(cover))
    page.goto(f"/article/{article['slug']}")
    cover = page.locator(".banner .cover")
    arts.append(_cover_art(cover))
    colors.append(_cover_color(cover))
    assert len(set(arts)) == 1 and arts[0].strip()  # AC-article-covers-002/1
    assert colors[0] is not None and len(set(colors)) == 1  # AC-article-covers-002/2
    expect(page.locator(".article-page .banner .cover")).to_have_count(1)  # AC-article-covers-002/3


def test_every_list_has_covers(page, api, record_property):
    record_property("wi", "AC-article-covers-003")
    username, token = _register(api)
    tag = _unique("t")
    article = _create_article(api, token, tagList=[tag])
    _save_for_later(api, token, article["slug"])
    draft = _create_article(api, token, tagList=[tag], draft=True)
    _open_as(page, username, token, "/")
    lists = {
        "/reading-list": article["title"],
        f"/tag/{tag}": article["title"],
        f"/?q={quote(article['title'])}": article["title"],
        f"/profile/{username}/drafts": draft["title"],
    }
    counts = {}
    for path, title in lists.items():
        page.goto(path)
        expect(_card(page, title)).to_be_visible()
        page.wait_for_load_state("networkidle")
        counts[path] = [card.locator(".cover svg").count() for card in page.locator(".article-preview").all()]
    assert all(found and set(found) == {1} for found in counts.values()), counts  # AC-article-covers-003/1


# Desen başlıktan, renk ilk etiketten


def _tag_page_covers(page, tag, count):
    """`/tag/<tag>` sayfasındaki kartların -> (desenler, zemin renkleri)."""
    page.goto(f"/tag/{tag}")
    cards = page.locator(".article-preview")
    expect(cards).to_have_count(count)
    covers = [card.locator(".cover") for card in cards.all()]
    return [_cover_art(cover) for cover in covers], [_cover_color(cover) for cover in covers]


def test_same_title_and_first_tag_give_same_cover(page, api, record_property):
    record_property("wi", "AC-article-covers-004")
    _, token = _register(api)
    tag, title = _unique("t"), _unique("Makale")
    for _ in range(2):
        _create_article(api, token, title=title, tagList=[tag, _unique("ikinci")])
    arts, colors = _tag_page_covers(page, tag, 2)
    assert arts[0] == arts[1]  # AC-article-covers-004/1
    assert colors[0] is not None and colors[0] == colors[1]  # AC-article-covers-004/2


def test_same_tag_different_titles(page, api, record_property):
    record_property("wi", "AC-article-covers-005")
    _, token = _register(api)
    tag = _unique("t")
    for _ in range(2):
        _create_article(api, token, tagList=[tag])
    arts, colors = _tag_page_covers(page, tag, 2)
    assert arts[0] != arts[1]  # AC-article-covers-005/1
    assert colors[0] is not None and colors[0] == colors[1]  # AC-article-covers-005/2


def test_first_tag_decides_color(page, api, record_property):
    record_property("wi", "AC-article-covers-006")
    username, token = _register(api)
    title = _unique("Makale")
    for _ in range(12):
        _create_article(api, token, title=title, tagList=[_unique("t")])
    page.goto(f"/profile/{username}")
    cards = page.locator(".article-preview")
    expect(cards).to_have_count(12)
    covers = [card.locator(".cover") for card in cards.all()]
    arts = [_cover_art(cover) for cover in covers]
    colors = [_cover_color(cover) for cover in covers]
    allowed = {"rgb({}, {}, {})".format(*(int(c[i:i + 2], 16) for i in (1, 3, 5))) for c in GROUNDS}
    assert len(set(arts)) == 1  # AC-article-covers-006/1
    assert len(set(colors)) >= 2  # AC-article-covers-006/2
    assert set(colors) <= allowed  # AC-article-covers-006/3


def test_untagged_articles(page, api, record_property):
    record_property("wi", "AC-article-covers-007")
    username, token = _register(api)
    articles = [_create_article(api, token) for _ in range(2)]
    page.goto(f"/profile/{username}")
    covers = [_card(page, article["title"]).locator(".cover") for article in articles]
    for article in articles:
        expect(_card(page, article["title"])).to_be_visible()
    for cover in covers:
        expect(cover.locator("svg")).to_have_count(1)  # AC-article-covers-007/1
    assert [_cover_color(cover) for cover in covers] == ["rgb(13, 92, 58)"] * 2  # AC-article-covers-007/2


def test_title_change_changes_art(page, api, record_property):
    record_property("wi", "AC-article-covers-008")
    username, token = _register(api)
    article = _create_article(api, token, tagList=[_unique("t")])
    _open_as(page, username, token, f"/article/{article['slug']}")
    cover = page.locator(".article-page .banner .cover")
    art, color = _cover_art(cover), _cover_color(cover)
    title = _unique("Yeni başlık")
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"title": title}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/article/{body['article']['slug']}")
    expect(_banner(page)).to_contain_text(title)
    assert _cover_art(cover) != art  # AC-article-covers-008/1
    assert color is not None and _cover_color(cover) == color  # AC-article-covers-008/2


# Makale sayfasında kapak bandın içine sığar


def test_cover_does_not_collide_with_banner_content(page, api, record_property):
    record_property("wi", "AC-article-covers-009")
    username, token = _register(api)
    title = f"Uzun ömürlü servislerde sürüm yükseltme stratejileri ve geriye dönük uyumluluk {uuid.uuid4().hex[:8]}"
    description = "Kesintisiz geçiş için uzun bir kontrol listesi ve işe yaramayan üç denememiz."
    article = _create_article(
        api, token, title=title, description=description, tagList=[_unique("t"), _unique("t")]
    )
    _open_as(page, username, token, f"/article/{article['slug']}")
    outside, collisions = [], []
    for width, height in ((360, 740), (1280, 720)):
        page.set_viewport_size({"width": width, "height": height})
        banner = _banner(page)
        cover = _box(banner.locator(".cover"))
        if cover["x"] < -EPSILON or cover["x"] + cover["width"] > _client_width(page) + EPSILON:
            outside.append((width, cover))
        others = {
            "h1": banner.locator("h1"),
            "açıklama": banner.get_by_text(description, exact=True),
            "article-meta": banner.locator(".article-meta"),
            "Makaleyi Düzenle": _edit_link(page),
        }
        for name, locator in others.items():
            if _gap(cover, _box(locator)) < -EPSILON:
                collisions.append((width, name))
    assert outside == []  # AC-article-covers-009/1
    assert collisions == []  # AC-article-covers-009/2


# Profil ve okuma listesi satırlarında küçük kare kapak


def _row_layouts(page, api, title, viewport):
    """Kendi profilindeki ve okuma listesindeki satırın kutuları."""
    username, token = _register(api)
    article = _create_article(api, token, title=title, tagList=[_unique("t")])
    _save_for_later(api, token, article["slug"])
    # Oturum geniş ekranda açılır: 900 px'ten dar ekranda menüde username yerine `Profil` yazar.
    _open_as(page, username, token, "/")
    page.set_viewport_size(viewport)
    layouts = []
    for path in (f"/profile/{username}", "/reading-list"):
        page.goto(path)
        row = _card(page, article["title"])
        expect(row).to_be_visible()
        page.wait_for_load_state("networkidle")
        layouts.append(
            {
                "cover": _box(row.locator(".cover")),
                "title": _text_box(row.get_by_text(article["title"], exact=True)),
                "description": _text_box(row.get_by_text(article["description"], exact=True)),
                "author": _text_box(row.locator(".author")),
                "button": _box(row.locator(".btn-outline-primary")),
                "width": _client_width(page),
            }
        )
    return layouts


def _is_square(box, side):
    return abs(box["width"] - side) <= EPSILON and abs(box["height"] - side) <= EPSILON


def _is_ordered(layout):
    title, description, author = layout["title"], layout["description"], layout["author"]
    return (
        title["y"] + title["height"] <= description["y"] + EPSILON
        and description["y"] + description["height"] <= author["y"] + EPSILON
    )


def test_cover_is_on_the_left_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-article-covers-010")
    layouts = _row_layouts(page, api, _unique("Makale"), {"width": 1280, "height": 720})
    assert all(_is_square(row["cover"], 148) for row in layouts), layouts  # AC-article-covers-010/1
    assert all(row["cover"]["x"] + row["cover"]["width"] <= row["title"]["x"] + EPSILON for row in layouts)  # AC-article-covers-010/2
    assert all(_is_ordered(row) for row in layouts)  # AC-article-covers-010/3


def test_cover_is_on_the_right_on_phone(page, api, record_property):
    record_property("wi", "AC-article-covers-011")
    title = f"Uzun ömürlü servislerde sürüm yükseltme stratejileri ve geriye dönük uyumluluk {uuid.uuid4().hex[:8]}"
    layouts = _row_layouts(page, api, title, {"width": 360, "height": 740})
    assert all(_is_square(row["cover"], 92) for row in layouts), layouts  # AC-article-covers-011/1
    assert all(row["cover"]["x"] >= row["title"]["x"] + row["title"]["width"] - EPSILON for row in layouts)  # AC-article-covers-011/2
    fits = [
        row["cover"]["x"] >= -EPSILON
        and row["cover"]["x"] + row["cover"]["width"] <= row["width"] + EPSILON
        and all(_gap(row["cover"], row[name]) >= -EPSILON for name in ("title", "author", "button"))
        for row in layouts
    ]
    assert fits == [True, True], layouts  # AC-article-covers-011/3
    assert all(_is_ordered(row) for row in layouts)  # AC-article-covers-011/4


# Makale sayfasının başlık bandı kapak rengindedir


def test_banner_has_cover_color_in_both_themes(page, api, record_property):
    record_property("wi", "AC-article-covers-012")
    author, token = _register(api)
    description = _unique("Açıklama")
    article = _create_article(api, token, description=description, tagList=[_unique("t")])
    color_problems, text_problems, body_backgrounds = [], [], {}
    for theme in THEMES:
        _set_theme(page, theme)
        page.goto(f"/article/{article['slug']}")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        paragraph = page.locator(".article-content p").first
        expect(paragraph).to_be_visible()
        page.wait_for_load_state("networkidle")
        color_problems += [f"{theme}: {problem}" for problem in _banner_color_problems(page)]
        banner = _banner(page)
        texts = {
            "başlık": banner.locator("h1"),
            "açıklama": banner.get_by_text(description, exact=True),
            "yazar adı": banner.locator(".article-meta .author"),
            "tarih": banner.locator(".article-meta .date"),
            "okuma süresi": banner.locator(".article-meta .reading-time"),
            "Takip et": _follow_button(page, author),
        }
        text_problems += [f"{theme}: {problem}" for problem in _low_contrast(page, texts)]
        body_backgrounds[theme] = _eventually(
            page,
            lambda: _visible_background(paragraph),
            lambda v: v == WHITE_PIXEL if theme == "light" else _luminance(v) < DARK_LIMIT,
        )
    assert color_problems == []  # AC-article-covers-012/1
    assert text_problems == []  # AC-article-covers-012/2
    assert body_backgrounds["light"] == WHITE_PIXEL  # AC-article-covers-012/3
    assert _luminance(body_backgrounds["dark"]) < DARK_LIMIT  # AC-article-covers-012/4


def test_author_banner_texts_are_readable(page, api, record_property):
    record_property("wi", "AC-article-covers-013")
    username, token = _register(api)
    published = _create_article(api, token, tagList=[_unique("t")])
    draft = _create_article(api, token, tagList=[_unique("t")], publishAt=FAR_PUBLISH_AT)
    assert draft.get("draft") is True, f"ön koşul: makale zamanlanmadı ({draft})"
    _open_as(page, username, token, "/")
    color_problems, edit_problems, reader_problems, draft_problems = [], [], [], []
    for theme in THEMES:
        _set_theme(page, theme)
        for article in (published, draft):
            page.goto(f"/article/{article['slug']}")
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            expect(_edit_link(page)).to_be_visible()
            page.wait_for_load_state("networkidle")
            color_problems += [f"{theme}: {problem}" for problem in _banner_color_problems(page)]
            edit_problems += _low_contrast(page, {f"{theme} düzenle": _edit_link(page)})
            if article is published:
                count = _banner(page).locator(".article-meta .read-count")
                reader_problems += _low_contrast(page, {f"{theme} okuyucu sayısı": count})
            else:
                texts = {
                    f"{theme} Taslak": _banner(page).get_by_text("Taslak", exact=True).first,
                    f"{theme} yayın zamanı": _banner(page).get_by_text(re.compile(r"Zamanlandı:")).first,
                }
                draft_problems += _low_contrast(page, texts)
    assert color_problems == []  # AC-article-covers-013/1
    assert edit_problems == []  # AC-article-covers-013/2
    assert reader_problems == []  # AC-article-covers-013/3
    assert draft_problems == []  # AC-article-covers-013/4


def test_banner_buttons_are_readable_on_hover_and_focus(page, api, record_property):
    record_property("wi", "AC-article-covers-014")
    author, author_token = _register(api)
    reader, reader_token = _register(api)
    article = _create_article(api, author_token, tagList=[_unique("t")])
    path = f"/article/{article['slug']}"
    visits = [
        (reader, reader_token, "Takip et", lambda: _follow_button(page, author)),
        (author, author_token, "Makaleyi Düzenle", lambda: _edit_link(page)),
    ]
    problems = []
    for username, token, name, button_of in visits:
        _open_as(page, username, token, "/")
        for theme in THEMES:
            _set_theme(page, theme)
            for state in ("hover", "focus"):
                page.mouse.move(0, 0)
                page.goto(path)
                expect(page.locator("html")).to_have_attribute("data-theme", theme)
                button = button_of()
                expect(button).to_be_visible()
                page.wait_for_load_state("networkidle")
                if state == "hover":
                    button.hover()
                else:
                    _tab_to(page, button)
                # Renk geçişi bitmeden okunan değer yanıltır.
                page.wait_for_timeout(600)
                problems += _low_contrast(page, {f"{theme} {state} {name}": button})
    assert problems == []  # AC-article-covers-014/1


def test_resume_button_in_banner(page, api, record_property):
    record_property("wi", "AC-article-covers-015")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    body = "\n\n".join(f"Ara paragraf {number}. It takes a Jacobian." for number in range(200))
    article = _create_article(api, author_token, body=body, tagList=[_unique("t")])
    status, response = api.put(f"/api/articles/{article['slug']}/progress", {"progress": 50}, token=reader_token)
    assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {response})"
    _open_as(page, reader, reader_token, "/")
    misplaced, collisions, unreadable = [], [], []
    for width, height in ((360, 740), (1280, 720)):
        page.set_viewport_size({"width": width, "height": height})
        for theme in THEMES:
            _set_theme(page, theme)
            page.mouse.move(0, 0)
            page.goto(f"/article/{article['slug']}")
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            # Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
            button = page.get_by_role("button", name=re.compile(r"Kaldığın yerden devam et\s*$"))
            expect(button).to_be_visible()
            page.wait_for_load_state("networkidle")
            case = f"{width}x{height} {theme}"
            box, title = _box(button), _box(_banner(page).locator("h1"))
            if not (
                page.evaluate("() => window.scrollY") == 0
                and box["y"] >= -EPSILON
                and box["y"] + box["height"] <= height + EPSILON
                and box["y"] + box["height"] <= title["y"] + EPSILON
            ):
                misplaced.append((case, box, title))
            cover = _box(_banner(page).locator(".cover"))
            if _gap(box, cover) < -EPSILON:
                collisions.append((case, box, cover))
            unreadable += _low_contrast(page, {f"{case} normal": button})
            button.hover()
            # Renk geçişi bitmeden okunan değer yanıltır.
            page.wait_for_timeout(600)
            unreadable += _low_contrast(page, {f"{case} hover": button})
            page.mouse.move(0, 0)
            _tab_to(page, button)
            page.wait_for_timeout(600)
            unreadable += _low_contrast(page, {f"{case} focus": button})
    assert misplaced == []  # AC-article-covers-015/1
    assert collisions == []  # AC-article-covers-015/2
    assert unreadable == []  # AC-article-covers-015/3


def test_print_has_no_cover_or_cover_color(page, api, record_property):
    record_property("wi", "AC-article-covers-017")
    author, token = _register(api)
    article = _create_article(api, token, tagList=[_unique("t")])
    shown_covers, not_white, unreadable = [], [], []
    for theme in THEMES:
        page.emulate_media(media="screen")
        _set_theme(page, theme)
        page.goto(f"/article/{article['slug']}")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        banner = _banner(page)
        # Ön koşul: kapak ekranda görünür; yoksa "görünmez" satırı boş yere geçerdi.
        expect(banner.locator(".cover")).to_be_visible()
        page.wait_for_load_state("networkidle")
        page.emulate_media(media="print")
        covers = page.locator(".article-page .cover:visible")
        count = _eventually(page, covers.count, lambda v: v == 0)
        if count:
            shown_covers.append((theme, count))
        expect(banner).to_be_visible()
        background = _eventually(page, lambda: _visible_background(banner), lambda v: v == WHITE_PIXEL)
        if background != WHITE_PIXEL:
            not_white.append((theme, background))
        texts = {
            f"{theme} başlık": banner.locator("h1"),
            f"{theme} yazar adı": banner.locator(".article-meta .author"),
        }
        unreadable += _low_contrast(page, texts)
    assert shown_covers == []  # AC-article-covers-017/1
    assert not_white == []  # AC-article-covers-017/2
    assert unreadable == []  # AC-article-covers-017/3


# Kapak ilerleme yazısına binmez


def test_cover_does_not_cover_reading_progress(page, api, record_property):
    record_property("wi", "AC-article-covers-016")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    articles = []
    for progress in (40, 100):
        title = f"Uzun ömürlü servislerde sürüm yükseltme stratejileri ve geriye dönük uyumluluk {uuid.uuid4().hex[:8]}"
        article = _create_article(api, author_token, title=title, tagList=[_unique("t")])
        _save_for_later(api, reader_token, article["slug"])
        status, response = api.put(
            f"/api/articles/{article['slug']}/progress", {"progress": progress}, token=reader_token
        )
        assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {response})"
        articles.append(article)
    _open_as(page, reader, reader_token, "/")
    outside, collisions = [], []
    for width, height in ((360, 740), (1280, 720)):
        page.set_viewport_size({"width": width, "height": height})
        page.goto("/reading-list")
        for article in articles:
            expect(_card(page, article["title"])).to_be_visible()
        page.wait_for_load_state("networkidle")
        for article in articles:
            card = _card(page, article["title"])
            progress_box = _box(card.locator(".reading-progress"))
            if progress_box["x"] < -EPSILON or progress_box["x"] + progress_box["width"] > _client_width(page) + EPSILON:
                outside.append((width, progress_box))
            cover_box = _box(card.locator(".cover"))
            if _gap(cover_box, progress_box) < -EPSILON:
                collisions.append((width, cover_box, progress_box))
    assert outside == []  # AC-article-covers-016/1
    assert collisions == []  # AC-article-covers-016/2
