"""next-article capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"En yeni yazı" senaryoları sitedeki bütün makalelere bakar; bu yüzden her test adaylarını çağrıdan
hemen önce kendisi yayımlar.
"""
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
HEADING = "Sıradaki yazı"
NOT_FOUND = {"errors": {"article": ["not found"]}}
# Ekrandan uzun gövde.
LONG_BODY = "\n\n".join(f"Paragraf {number}: It takes a Jacobian." for number in range(1, 81))
WHITE_PIXEL = [255, 255, 255]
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


def _create_article(api, token, *tags, **overrides):
    """Verilen etiketlerle makale oluşturur; etiket verilmezse makale etiketsizdir."""
    fields = {
        "title": _unique("Makale"),
        "description": _unique("Açıklama"),
        "body": "It takes a Jacobian",
        "tagList": list(tags),
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_draft(api, token, *tags):
    draft = _create_article(api, token, *tags, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    return draft


def _next_path(slug):
    return f"/api/articles/{slug}/next"


def _next(api, slug, query="", token=None):
    """200 dönen `next` cevabındaki `article` alanı."""
    status, body = api.get(_next_path(slug) + query, token=token)
    assert status == 200, f"sıradaki makale okunamadı ({status}, {body})"
    return body["article"]


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _next_section(page):
    return page.locator(".next-article")


def _next_link(page, article):
    """`.next-article` içindeki, verilen makalenin başlık bağlantısı."""
    return _next_section(page).get_by_role("link", name=article["title"])


def _banner_title(page):
    return page.locator(".article-page .banner h1")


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


def _white_surfaces(page, locators):
    """Görünen zemini beyaz olan ya da bulunamayan öğeler; sorun yoksa boş liste."""

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS, False)
            if not items:
                problems.append(f"{name}: görünür öğe yok")
            for item in items:
                if item["background"] == WHITE_PIXEL:
                    problems.append(f"{name}: {item['label']} zemin beyaz")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _low_contrast_texts(page, locators):
    """Kontrastı yetersiz ya da bulunamayan metinler; hepsi okunursa boş liste."""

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


# Aynı etiketten sıradaki yazı


def test_older_article_with_same_tag(api, record_property):
    record_property("wi", "AC-next-article-001")
    tag, other_tag = _unique("x"), _unique("z")
    _, token = _register(api)
    _create_article(api, token, tag)  # A
    expected = _create_article(api, token, tag)  # B
    current = _create_article(api, token, tag)  # R
    _create_article(api, token, tag)  # C
    _create_article(api, token, other_tag)  # N
    status, body = api.get(_next_path(current["slug"]))
    assert status == 200  # AC-next-article-001/1
    article = body["article"]
    assert article["slug"] == expected["slug"]  # AC-next-article-001/2
    actual = (article["title"], article["description"], article["author"]["username"])
    assert actual == (expected["title"], expected["description"], expected["author"]["username"])  # AC-next-article-001/3


def test_one_common_tag_is_enough(api, record_property):
    record_property("wi", "AC-next-article-002")
    first_tag, second_tag, other_tag = _unique("x"), _unique("y"), _unique("z")
    _, token = _register(api)
    expected = _create_article(api, token, second_tag)  # A
    _create_article(api, token, other_tag)  # C
    current = _create_article(api, token, first_tag, second_tag)  # R
    assert _next(api, current["slug"])["slug"] == expected["slug"]  # AC-next-article-002/1


def test_draft_is_not_selected(api, record_property):
    record_property("wi", "AC-next-article-003")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    _create_draft(api, token, tag)
    current = _create_article(api, token, tag)  # R
    assert _next(api, current["slug"])["slug"] == expected["slug"]  # AC-next-article-003/1


def test_request_with_old_slug(api, record_property):
    record_property("wi", "AC-next-article-004")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    current = _create_article(api, token, tag)  # R
    status, body = api.put(f"/api/articles/{current['slug']}", {"article": {"title": _unique("Yeni")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    assert body["article"]["slug"] != current["slug"], f"ön koşul: slug yenilenmedi ({body})"
    assert _next(api, current["slug"])["slug"] == expected["slug"]  # AC-next-article-004/1


def test_goes_to_older_articles_in_order(api, record_property):
    record_property("wi", "AC-next-article-015")
    tag = _unique("x")
    _, token = _register(api)
    first = _create_article(api, token, tag)  # A
    second = _create_article(api, token, tag)  # B
    third = _create_article(api, token, tag)  # C
    after_third = _next(api, third["slug"])
    after_second = _next(api, second["slug"], f"?previous={third['slug']}")
    assert after_third["slug"] == second["slug"]  # AC-next-article-015/1
    assert after_second["slug"] == first["slug"]  # AC-next-article-015/2


# Etikette eski yazı kalmayınca en yeni yazı


def test_newest_article_when_tag_is_exhausted(api, record_property):
    record_property("wi", "AC-next-article-016")
    tag = _unique("x")
    _, token = _register(api)
    current = _create_article(api, token, tag)  # A
    _create_article(api, token, tag)  # R
    _create_article(api, token, _unique("m"))  # M
    newest = _create_article(api, token, _unique("n"))  # N
    assert _next(api, current["slug"])["slug"] == newest["slug"]  # AC-next-article-016/1


def test_newest_article_when_no_article_shares_tag(api, record_property):
    record_property("wi", "AC-next-article-005")
    _, token = _register(api)
    current = _create_article(api, token, _unique("x"))  # R
    _create_article(api, token, _unique("a"))  # A
    newest = _create_article(api, token, _unique("b"))  # B
    assert _next(api, current["slug"])["slug"] == newest["slug"]  # AC-next-article-005/1


def test_newest_article_has_no_tags(api, record_property):
    record_property("wi", "AC-next-article-006")
    _, token = _register(api)
    expected = _create_article(api, token)  # A
    current = _create_article(api, token)  # R, etiketsiz
    assert current["tagList"] == [], f"ön koşul: makale etiketsiz olmalı ({current})"
    assert _next(api, current["slug"])["slug"] == expected["slug"]  # AC-next-article-006/1


def test_own_article_with_same_tag_is_not_suggested(api, record_property):
    record_property("wi", "AC-next-article-007")
    tag = _unique("x")
    _, author_token = _register(api)
    _, reader_token = _register(api)
    other = _create_article(api, author_token, tag)  # A
    own = _create_article(api, reader_token, tag)  # O
    current = _create_article(api, author_token, tag)  # R
    with_token = _next(api, current["slug"], token=reader_token)
    without_token = _next(api, current["slug"])
    assert with_token["slug"] == other["slug"]  # AC-next-article-007/1
    assert without_token["slug"] == own["slug"]  # AC-next-article-007/2


def test_own_newest_article_is_skipped(api, record_property):
    record_property("wi", "AC-next-article-008")
    _, author_token = _register(api)
    _, reader_token = _register(api)
    current = _create_article(api, author_token, _unique("x"))  # R
    expected = _create_article(api, author_token)  # A
    _create_article(api, reader_token)  # O
    assert _next(api, current["slug"], token=reader_token)["slug"] == expected["slug"]  # AC-next-article-008/1


# Gelinen yazı önerilmez


def test_previous_newest_article_is_skipped(api, record_property):
    record_property("wi", "AC-next-article-017")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, _unique("n"))  # N
    current = _create_article(api, token, tag)  # A
    previous = _create_article(api, token, tag)  # B
    article = _next(api, current["slug"], f"?previous={previous['slug']}")
    assert article["slug"] == expected["slug"]  # AC-next-article-017/1


def test_previous_article_with_same_tag_is_skipped(api, record_property):
    record_property("wi", "AC-next-article-018")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    previous = _create_article(api, token, tag)  # B
    current = _create_article(api, token, tag)  # R
    article = _next(api, current["slug"], f"?previous={previous['slug']}")
    assert article["slug"] == expected["slug"]  # AC-next-article-018/1


def test_unknown_previous_is_ignored(api, record_property):
    record_property("wi", "AC-next-article-019")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    current = _create_article(api, token, tag)  # R
    responses = [
        api.get(_next_path(current["slug"]) + query) for query in ("?previous=no-such-article", "?previous=")
    ]
    assert [status for status, _ in responses] == [200, 200]  # AC-next-article-019/1
    assert [body["article"]["slug"] for _, body in responses] == [expected["slug"]] * 2  # AC-next-article-019/2


# Sıradaki makale isteğinin hataları


def test_missing_article_and_draft(api, record_property):
    record_property("wi", "AC-next-article-009")
    _, token = _register(api)
    draft = _create_draft(api, token)
    responses = [api.get(_next_path(slug), token=token) for slug in (draft["slug"], "no-such-article")]
    assert [status for status, _ in responses] == [404, 404]  # AC-next-article-009/1
    assert [body for _, body in responses] == [NOT_FOUND, NOT_FOUND]  # AC-next-article-009/2


# Makale sayfasında sıradaki yazı


def test_suggestion_below_article(page, api, record_property):
    record_property("wi", "AC-next-article-010")
    tag = _unique("x")
    author, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    current = _create_article(api, token, tag)  # R
    # Yorum alanının yeri ölçülebilsin diye makaleye bir yorum eklenir.
    status, body = api.post(f"/api/articles/{current['slug']}/comments", {"comment": {"body": "Güzel"}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    page.goto(f"/article/{current['slug']}")
    section = _next_section(page)
    expect(section).to_contain_text(HEADING)
    expect(section).to_contain_text(expected["title"])
    expect(section).to_contain_text(expected["description"])
    expect(section).to_contain_text(author)  # AC-next-article-010/1
    content = page.locator(".article-content")
    comment = page.locator(".card:not(.comment-form)").first
    # Oturumsuz ziyaretçiye yorum formu yerine gösterilen giriş bağlantısı da yorum alanındadır.
    login_link = page.locator('.article-page a[href="/login"]').last
    expect(content).to_be_visible()
    expect(comment).to_be_visible()
    expect(login_link).to_be_visible()
    page.wait_for_load_state("networkidle")
    content_box, section_box = content.bounding_box(), section.bounding_box()
    comments_top = min(comment.bounding_box()["y"], login_link.bounding_box()["y"])
    # 1 px: alt piksel yuvarlaması.
    assert (
        content_box["y"] + content_box["height"] <= section_box["y"] + 1
        and section_box["y"] + section_box["height"] <= comments_top + 1
    ), f"yerleşim: gövde {content_box}, öneri {section_box}, yorum alanı {comments_top}"  # AC-next-article-010/2


def test_own_article_is_not_suggested_on_page(page, api, record_property):
    record_property("wi", "AC-next-article-011")
    tag = _unique("x")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    other = _create_article(api, author_token, tag)  # A
    _create_article(api, reader_token, tag)  # O
    current = _create_article(api, author_token, tag)  # R
    _open_as(page, reader, reader_token, f"/article/{current['slug']}")
    expect(_next_section(page)).to_contain_text(other["title"])  # AC-next-article-011/1


def test_draft_page_has_no_suggestion(page, api, record_property):
    record_property("wi", "AC-next-article-012")
    tag = _unique("x")
    author, token = _register(api)
    _create_article(api, token, tag)
    published = _create_article(api, token, tag)
    draft = _create_draft(api, token, tag)
    # Kontrol adımı: bölüm yayımlanmış makalede görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, author, token, f"/article/{published['slug']}")
    expect(_next_section(page)).to_contain_text(HEADING)
    page.goto(f"/article/{draft['slug']}")
    expect(_banner_title(page)).to_have_text(draft["title"])
    expect(page.locator(".navbar")).to_contain_text(author)
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(page.get_by_text(HEADING)).to_have_count(0)  # AC-next-article-012/1


def test_long_title_fits_phone(page, api, record_property):
    record_property("wi", "AC-next-article-013")
    tag = _unique("x")
    _, token = _register(api)
    word = "".join(uuid.uuid4().hex for _ in range(4))[:100]
    long_titled = _create_article(api, token, tag, title=word)  # A
    current = _create_article(api, token, tag)  # R
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"/article/{current['slug']}")
    link = _next_link(page, long_titled)
    expect(link).to_be_visible()
    page.wait_for_load_state("networkidle")
    # Blok bağlantıdan taşan metin de sağ kenara sayılır.
    right = link.evaluate(
        """element => {
            const box = element.getBoundingClientRect();
            const overflows = getComputedStyle(element).overflowX === 'visible' && element.clientWidth > 0;
            return overflows ? Math.max(box.right, box.left + element.scrollWidth) : box.right;
        }"""
    )
    assert right <= 390  # AC-next-article-013/1


# Sıradaki yazı kâğıt zemine uyar


def test_suggestion_on_paper_background(page, api, record_property):
    record_property("wi", "AC-next-article-021")
    tag = _unique("x")
    author, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    current = _create_article(api, token, tag)  # R
    page.emulate_media(color_scheme="light")
    page.goto(f"/article/{current['slug']}")
    section = _next_section(page)
    texts = {
        "başlık": _next_link(page, expected),
        "açıklama": section.get_by_text(expected["description"]),
        "yazar adı": section.get_by_text(author),
    }
    for locator in texts.values():
        expect(locator.first).to_be_visible()
    settings = page.get_by_role("button", name="Okuma ayarları", exact=True)
    settings.click()
    paper = page.get_by_role("group", name="Zemin", exact=True).get_by_role("button", name="Kâğıt", exact=True)
    paper.click()
    assert _white_surfaces(page, {"bölüm": section, **texts}) == []  # AC-next-article-021/1
    assert _low_contrast_texts(page, texts) == []  # AC-next-article-021/2


# Sıradaki yazıya geçiş


def test_next_article_opens_at_top(page, api, record_property):
    record_property("wi", "AC-next-article-014")
    tag = _unique("x")
    _, token = _register(api)
    first = _create_article(api, token, tag, body=LONG_BODY)  # A
    second = _create_article(api, token, tag, body=LONG_BODY)  # B
    third = _create_article(api, token, tag, body=LONG_BODY)  # C
    page.goto(f"/article/{third['slug']}")
    link = _next_link(page, second)
    link.scroll_into_view_if_needed()
    assert page.evaluate("() => window.scrollY") > 0, "ön koşul: gövde ekrandan uzun olmalı"
    link.click()
    expect(page).to_have_url(f"{page.evaluate('() => window.location.origin')}/article/{second['slug']}")  # AC-next-article-014/1
    expect(_banner_title(page)).to_have_text(second["title"])
    expect(_next_section(page)).to_contain_text(first["title"])  # AC-next-article-014/3
    page.wait_for_load_state("networkidle")
    assert page.evaluate("() => window.scrollY") == 0  # AC-next-article-014/2


def test_no_back_and_forth_between_two_articles(page, api, record_property):
    record_property("wi", "AC-next-article-020")
    tag = _unique("x")
    _, token = _register(api)
    other = _create_article(api, token, _unique("n"))  # N
    first = _create_article(api, token, tag)  # A
    second = _create_article(api, token, tag)  # B
    page.goto(f"/article/{second['slug']}")
    _next_link(page, first).click()
    expect(_banner_title(page)).to_have_text(first["title"])
    expect(_next_section(page)).to_contain_text(other["title"])  # AC-next-article-020/1


# Sıradaki yazı okuma sütununda


def test_suggestion_is_aligned_with_text_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-next-article-022")
    tag = _unique("x")
    _, token = _register(api)
    expected = _create_article(api, token, tag)  # A
    current = _create_article(api, token, tag)  # R
    left, right = {}, {}
    for width in (1000, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        page.goto(f"/article/{current['slug']}")
        content = page.locator(".article-content")
        expect(content).to_be_visible()
        expect(_next_link(page, expected)).to_be_visible()
        page.wait_for_load_state("networkidle")
        content_box, section_box = content.bounding_box(), _next_section(page).bounding_box()
        left[width] = abs(section_box["x"] - content_box["x"])
        right[width] = abs(section_box["x"] + section_box["width"] - content_box["x"] - content_box["width"])
    assert all(difference <= 1 for difference in left.values()), f"sol kenar farkı: {left}"  # AC-next-article-022/1
    assert all(difference <= 1 for difference in right.values()), f"sağ kenar farkı: {right}"  # AC-next-article-022/2
