"""article-print capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Yazdırma görünümü, tarayıcının `print` medya türü taklit edilerek açılır.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WHITE_PIXEL = [255, 255, 255]
MIN_CONTRAST = 4.5
PARAGRAPH = "Kagida basilan govde paragrafi."
LAST_PARAGRAPH = "Govdenin son paragrafi burada biter."

# Eşleşen her görünür öğenin (ve kendi metni olan alt öğelerinin) görünen zeminini ata zeminleriyle birlikte,
# saydamlık dahil, canvas'ta üst üste boyar; sonra metin rengini o zeminin üstüne boyar.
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
    const targets = elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText);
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
        paint(getComputedStyle(el).color, opacity);
        return {
            label: `${el.tagName.toLowerCase()}.${el.className} "${el.textContent.trim().slice(0, 30)}"`,
            background,
            color: pixel(),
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
        "description": _unique("Açıklama"),
        "body": PARAGRAPH,
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_article(api, **overrides):
    """-> (yazar, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token, **overrides)


def _create_comment(api, token, slug, text):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _print_view(page):
    page.emulate_media(media="print")


def _article_url(page, slug):
    """Sitenin kökü ve `/article/<slug>` yolundan oluşan tam adres."""
    return f"{page.evaluate('() => window.location.origin')}/article/{slug}"


def _visible(locator):
    return locator.locator("visible=true")


def _text(page, text):
    """Makale sayfasında metni tam olarak `text` olan görünür öğeler."""
    return _visible(page.locator(".article-page").get_by_text(text, exact=True))


def _paragraph(page, text):
    return _visible(page.locator(".article-content p", has_text=text))


def _address(page, url):
    return _visible(page.get_by_text(url))


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _shown(locators):
    """En az bir görünür eşleşmesi olan öğelerin adları."""
    return [name for name, locator in locators.items() if _visible(locator).count() > 0]


def _still_shown(page, locators):
    """Gizlenmesi beklenen öğelerden hâlâ görünenler; hepsi gizliyse boş liste."""
    return _eventually(page, lambda: _shown(locators), lambda shown: not shown)


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _color_problems(page, locators):
    """-> (zemini beyaz olmayan ya da bulunamayan metinler, kontrastı yetersiz ya da bulunamayan metinler)."""

    def read():
        not_white, low_contrast = [], []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS)
            if not items:
                not_white.append(f"{name}: görünür metin yok")
                low_contrast.append(f"{name}: görünür metin yok")
            for item in items:
                if item["background"] != WHITE_PIXEL:
                    not_white.append(f"{name}: {item['label']} zemin {item['background']}")
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    low_contrast.append(f"{name}: {item['label']} kontrast {value:.2f}")
        return not_white, low_contrast

    return _eventually(page, read, lambda problems: not any(problems))


# Çıktıda yalnızca yazı vardır


def test_visitor_prints_only_the_text(page, api, record_property):
    record_property("wi", "AC-article-print-001")
    tag = _unique("etiket")
    heading = "Govdedeki ara baslik"
    comment = _unique("Yorum")
    # `Sıradaki yazı` için aynı etiketli, başka yazara ait daha eski bir makale.
    _, _, older = _published_article(api, tagList=[tag])
    description = _unique("Açıklama")
    author, _, article = _published_article(
        api, description=description, tagList=[tag], body=f"{PARAGRAPH}\n\n## {heading}\n\n{LAST_PARAGRAPH}"
    )
    _, reader_token = _register(api)
    _create_comment(api, reader_token, article["slug"], comment)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)

    chrome = {".navbar": page.locator(".navbar"), "footer": page.locator("footer")}
    actions = {
        "İşlemler": page.get_by_role("toolbar", name="İşlemler"),
        "Takip et": page.get_by_role("button", name=re.compile("Takip et")),
    }
    sections = {
        "İçindekiler": page.get_by_text("İçindekiler", exact=True),
        "etiketler": page.get_by_text(tag, exact=True),
        "Sıradaki yazı": page.get_by_text("Sıradaki yazı", exact=True),
        "yorum": page.get_by_text(comment, exact=True),
    }
    details = {
        "açıklama": page.get_by_text(description, exact=True),
        "tarih": page.locator(".article-page .article-meta .date"),
        "okuma süresi": page.locator(".article-page .article-meta .reading-time"),
        "avatar": page.locator(".article-page .article-meta img"),
    }
    expect(page.locator(".next-article")).to_contain_text(older["title"])
    # Ön koşul: hepsi ekranda görünür; yoksa "görünmez" satırları boş yere geçerdi.
    for group in (chrome, actions, sections, details):
        expect(_visible(next(iter(group.values()))).first).to_be_visible()
        assert _shown(group) == list(group), f"ön koşul: ekranda görünmeyen öğe var ({_shown(group)})"

    _print_view(page)

    texts = {
        "başlık": _text(page, article["title"]),
        "yazar": _text(page, author),
        "gövde": _paragraph(page, PARAGRAPH),
    }
    assert _eventually(page, lambda: _shown(texts), lambda shown: len(shown) == 3) == list(texts)  # AC-article-print-001/1
    assert _still_shown(page, chrome) == []  # AC-article-print-001/2
    assert _still_shown(page, actions) == []  # AC-article-print-001/3
    assert _still_shown(page, sections) == []  # AC-article-print-001/4
    assert _still_shown(page, details) == []  # AC-article-print-001/5


def test_author_prints_own_article(page, api, record_property):
    record_property("wi", "AC-article-print-002")
    author, token, article = _published_article(api)
    _open_as(page, author, token, f"/article/{article['slug']}")
    _wait_for_article(page)
    page.get_by_role("button", name="Diğer işlemler").click()

    controls = {
        "Makaleyi Düzenle": page.get_by_role("link", name="Makaleyi Düzenle"),
        "Makaleyi Sil": page.get_by_role("button", name="Makaleyi Sil"),
        "yorum yazma kutusu": page.locator('textarea[placeholder="Yorum yazın..."]'),
    }
    read_count = {"okuyucu sayısı": page.locator(".read-count")}
    # Ön koşul: hepsi ekranda görünür; yoksa "görünmez" satırları boş yere geçerdi.
    for locator in (*controls.values(), *read_count.values()):
        expect(_visible(locator).first).to_be_visible()

    _print_view(page)

    texts = {"başlık": _text(page, article["title"]), "gövde": _paragraph(page, PARAGRAPH)}
    assert _eventually(page, lambda: _shown(texts), lambda shown: len(shown) == 2) == list(texts)  # AC-article-print-002/1
    assert _still_shown(page, controls) == []  # AC-article-print-002/2
    assert _still_shown(page, read_count) == []  # AC-article-print-002/3


def test_resume_button_is_not_printed(page, api, record_property):
    record_property("wi", "AC-article-print-008")
    # Çok uzun makale: kaydedilen nokta açılışta ekranın altında kalır, buton çıkar.
    first_paragraph = "Uzun govdenin ilk paragrafi."
    body = "\n\n".join([first_paragraph, *(f"Ara paragraf {number}." for number in range(200))])
    _, _, article = _published_article(api, body=body)
    reader, reader_token = _register(api)
    status, response = api.put(f"/api/articles/{article['slug']}/progress", {"progress": 50}, token=reader_token)
    assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {response})"
    _open_as(page, reader, reader_token, f"/article/{article['slug']}")
    _wait_for_article(page)
    # Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
    resume = {
        "Kaldığın yerden devam et": page.get_by_role("button", name=re.compile(r"Kaldığın yerden devam et\s*$"))
    }
    # Ön koşul: buton ekranda görünür; yoksa "görünmez" satırı boş yere geçerdi.
    expect(resume["Kaldığın yerden devam et"]).to_be_visible()

    _print_view(page)

    assert _still_shown(page, resume) == []  # AC-article-print-008/1
    texts = {"başlık": _text(page, article["title"]), "gövde": _paragraph(page, first_paragraph)}
    assert _eventually(page, lambda: _shown(texts), lambda shown: len(shown) == 2) == list(texts)  # AC-article-print-008/2


def test_missing_article_message_is_printed(page, record_property):
    record_property("wi", "AC-article-print-010")
    page.goto("/article/no-such-article")
    message = page.get_by_text("Sayfa bulunamadı", exact=True)
    expect(_visible(message).first).to_be_visible()

    _print_view(page)

    expect(_visible(message).first).to_be_visible()  # AC-article-print-010/1


def test_load_error_message_is_printed(page, api, record_property):
    record_property("wi", "AC-article-print-011")
    _, _, article = _published_article(api)
    page.route(
        re.compile(rf"/api/articles/{re.escape(article['slug'])}(\?.*)?$"),
        lambda route: route.fulfill(status=500, body="error"),
    )
    page.goto(f"/article/{article['slug']}")
    message = _visible(page.get_by_text("İstek tamamlanamadı"))
    chrome = {".navbar": page.locator(".navbar"), "footer": page.locator("footer")}
    # Ön koşul: hepsi ekranda görünür; yoksa "görünmez" satırı boş yere geçerdi.
    expect(message.first).to_be_visible()
    for locator in chrome.values():
        expect(_visible(locator).first).to_be_visible()

    _print_view(page)

    expect(message.first).to_be_visible()  # AC-article-print-011/1
    assert _still_shown(page, chrome) == []  # AC-article-print-011/2


# Çıktının altında yazının adresi


def test_address_is_below_the_body(page, api, record_property):
    record_property("wi", "AC-article-print-003")
    _, _, article = _published_article(api, body=f"{PARAGRAPH}\n\n{LAST_PARAGRAPH}")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _print_view(page)
    address = _address(page, _article_url(page, article["slug"])).first
    expect(address).to_be_visible()  # AC-article-print-003/1
    last = _paragraph(page, LAST_PARAGRAPH).first.bounding_box()
    # 1 px: alt piksel yuvarlaması.
    assert address.bounding_box()["y"] >= last["y"] + last["height"] - 1  # AC-article-print-003/2


def test_address_is_not_on_screen(page, api, record_property):
    record_property("wi", "AC-article-print-004")
    _, _, article = _published_article(api)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    page.emulate_media(media="screen")
    expect(_address(page, _article_url(page, article["slug"]))).to_have_count(0)  # AC-article-print-004/1


# Çıktı beyaz zemine basılır


def test_dark_theme_prints_on_white(page, api, record_property):
    record_property("wi", "AC-article-print-005")
    link = "Govdedeki baglanti"
    code = "govde_kodu = 1"
    body = f"{PARAGRAPH}\n\n[{link}](https://example.com)\n\n```\n{code}\n```"
    author, _, article = _published_article(api, body=body)
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    _print_view(page)
    texts = {
        "başlık": _text(page, article["title"]),
        "yazar adı": _text(page, author),
        "paragraf": _paragraph(page, PARAGRAPH),
        "bağlantı": _visible(page.locator(".article-content a", has_text=link)),
        "kod": _visible(page.locator(".article-content pre", has_text=code)),
        "adres": _address(page, _article_url(page, article["slug"])),
    }
    not_white, low_contrast = _color_problems(page, texts)
    assert not_white == []  # AC-article-print-005/1
    assert low_contrast == []  # AC-article-print-005/2


def test_paper_background_prints_on_white(page, api, record_property):
    record_property("wi", "AC-article-print-006")
    _, _, article = _published_article(api)
    page.emulate_media(color_scheme="light")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    page.get_by_role("button", name="Okuma ayarları", exact=True).click()
    paper = page.get_by_role("group", name="Zemin", exact=True).get_by_role("button", name="Kâğıt", exact=True)
    paper.click()
    expect(paper).to_have_attribute("aria-pressed", "true")
    _print_view(page)
    texts = {"başlık": _text(page, article["title"]), "paragraf": _paragraph(page, PARAGRAPH)}
    not_white, _ = _color_problems(page, texts)
    assert not_white == []  # AC-article-print-006/1


# Uzun satırlar kâğıttan taşmaz


def test_long_lines_wrap_on_paper(page, api, record_property):
    record_property("wi", "AC-article-print-007")
    title = (uuid.uuid4().hex * 4)[:100]
    body = f"{'w' * 300}\n\n```\n{'c' * 300}\n```"
    _, _, article = _published_article(api, title=title, body=body)
    page.set_viewport_size({"width": 794, "height": 1123})
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _print_view(page)
    code = page.locator(".article-content pre")
    expect(code).to_be_visible()
    scroll, client = code.evaluate("el => [el.scrollWidth, el.clientWidth]")
    assert scroll <= client  # AC-article-print-007/1
    assert page.locator(".article-page").evaluate("el => el.scrollWidth") <= 794  # AC-article-print-007/2


# Tablo kâğıttan taşmaz


def test_wide_table_fits_on_paper(page, api, record_property):
    record_property("wi", "AC-article-print-009")
    line = "|" + "abcdefghijkl|" * 8
    body = "\n".join([line, "|" + "---|" * 8, line, line])
    _, _, article = _published_article(api, body=body)
    page.set_viewport_size({"width": 794, "height": 1123})
    page.goto(f"/article/{article['slug']}")
    scroller = page.locator(".article-content .table-scroll")
    expect(scroller.locator("table")).to_be_visible()
    page.wait_for_load_state("networkidle")
    _print_view(page)
    rights = scroller.locator("th, td").evaluate_all("cells => cells.map(c => c.getBoundingClientRect().right)")
    assert len(rights) == 24 and max(rights) <= 794, rights  # AC-article-print-009/1
    scroll, client = scroller.evaluate("el => [el.scrollWidth, el.clientWidth]")
    assert scroll <= client  # AC-article-print-009/2
