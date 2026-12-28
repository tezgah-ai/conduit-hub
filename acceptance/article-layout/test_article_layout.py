"""article-layout capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import itertools
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PARAGRAPH = "Kanallar birbirine bağlanır ve su yolunu bulur. " * 12
# Her iki yönde kaydırma gerektirecek kadar uzun gövde.
LONG_BODY = "\n\n".join([PARAGRAPH] * 30)
WHITE_PIXEL = [255, 255, 255]

# Öğenin zeminini ata zeminleri ve saydamlıkla birlikte canvas'ta üst üste boyayıp rengi okur.
_BACKGROUND_JS = """
element => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const chain = [];
    for (let node = element; node; node = node.parentElement) chain.unshift(node);
    context.fillStyle = '#ffffff';
    context.fillRect(0, 0, 1, 1);
    let opacity = 1;
    for (const node of chain) {
        const style = getComputedStyle(node);
        opacity *= Number(style.opacity);
        context.globalAlpha = opacity;
        context.fillStyle = style.backgroundColor;
        context.fillRect(0, 0, 1, 1);
    }
    return Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
}
"""

# Görünen butonların kutusu ve en küçük köşe yarıçapı (px).
_BUTTONS_JS = """
elements => elements
    .filter(e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden')
    .map(e => {
        const rect = e.getBoundingClientRect();
        const style = getComputedStyle(e);
        const radius = value => {
            const first = value.split(' ')[0];
            return first.endsWith('%') ? parseFloat(first) * rect.height / 100 : parseFloat(first);
        };
        return {
            label: e.getAttribute('aria-label') || e.textContent.trim().slice(0, 30),
            x: rect.x, y: rect.y, width: rect.width, height: rect.height,
            radius: Math.min(...[style.borderTopLeftRadius, style.borderTopRightRadius,
                style.borderBottomRightRadius, style.borderBottomLeftRadius].map(radius)),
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


def _published_article(api, **overrides):
    """-> (yazar, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token, **overrides)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # 900 px altında linkte username yerine `Profil` yazar; adres her genişlikte aynıdır.
    # Makale sayfasında alt çubuk gizli olduğu için görünürlük değil varlık beklenir.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(_paragraph(page)).to_be_visible()
    page.wait_for_load_state("networkidle")


def _set_width(page, width, height=800):
    page.set_viewport_size({"width": width, "height": height})


def _content(page):
    return page.locator(".article-content").first


def _paragraph(page):
    return page.locator(".article-content p").first


def _toolbar(page):
    return page.get_by_role("toolbar", name="İşlemler")


def _menu_button(page):
    return page.get_by_role("button", name="Diğer işlemler")


def _pin_button(page):
    return page.get_by_role("button", name="Makaleyi Sabitle")


def _close_comments_button(page):
    return page.get_by_role("button", name="Yorumları Kapat")


def _delete_button(page):
    """Menüdeki `Makaleyi Sil`; onay penceresi kapalıyken penceredeki düğme sayılmaz."""
    return page.get_by_role("button", name="Makaleyi Sil")


def _dialog(page):
    return page.get_by_role("dialog", name="Makale silinsin mi?")


def _scroll_to(page, ratio):
    """Sayfayı yüksekliğinin `ratio` oranına, animasyonsuz kaydırır."""
    page.evaluate(
        "ratio => window.scrollTo({top: document.documentElement.scrollHeight * ratio, behavior: 'instant'})",
        ratio,
    )


def _overlaps(first, second):
    return (
        first["x"] < second["x"] + second["width"]
        and second["x"] < first["x"] + first["width"]
        and first["y"] < second["y"] + second["height"]
        and second["y"] < first["y"] + first["height"]
    )


def _too_low(buttons):
    return [(b["label"], b["height"]) for b in buttons if b["height"] < 43.99]


def _not_pill(buttons):
    return [(b["label"], b["radius"], b["height"]) for b in buttons if b["radius"] < b["height"] / 2 - 0.5]


def _too_close(buttons):
    """Yatayda da dikeyde de 8 px'ten az boşluk bırakan (ya da kesişen) buton çiftleri."""
    close = []
    for first, second in itertools.combinations(buttons, 2):
        horizontal = max(second["x"] - first["x"] - first["width"], first["x"] - second["x"] - second["width"])
        vertical = max(second["y"] - first["y"] - first["height"], first["y"] - second["y"] - second["height"])
        if horizontal < 7.5 and vertical < 7.5:
            close.append((first["label"], second["label"], horizontal, vertical))
    return close


def _settled_background(page, locator):
    """Öğenin görünen zemini (ata zeminleriyle üst üste); renk geçişi için beyazsa en çok 5 sn bekler."""
    color = locator.evaluate(_BACKGROUND_JS)
    for _ in range(50):
        if color != WHITE_PIXEL:
            break
        page.wait_for_timeout(100)
        color = locator.evaluate(_BACKGROUND_JS)
    return color


def _open_delete_dialog(page, api):
    """Yazar kendi makalesinde menüden `Makaleyi Sil` seçer -> slug."""
    username, token, article = _published_article(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _menu_button(page).click()
    _delete_button(page).click()
    expect(_dialog(page)).to_be_visible()
    return article["slug"]


# Okuma kolonu ve metin ölçüsü


def test_reading_column_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-001")
    description = _unique("Açıklama")
    _, _, article = _published_article(api, description=description, body=LONG_BODY)
    _set_width(page, 1280)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    assert _content(page).bounding_box()["width"] <= 660  # AC-article-layout-001/1
    expect(_paragraph(page)).to_have_css("font-size", "20px")  # AC-article-layout-001/2
    expect(_paragraph(page)).to_have_css("line-height", "32.4px")  # AC-article-layout-001/3
    expect(page.locator(".banner")).to_contain_text(description)  # AC-article-layout-001/4


def test_text_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-article-layout-002")
    title = (uuid.uuid4().hex * 4)[:100]
    body = f"{'w' * 300}\n\n```\n{'c' * 300}\n```"
    _, _, article = _published_article(api, title=title, body=body)
    _set_width(page, 390, 844)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(_paragraph(page)).to_have_css("font-size", "18px")  # AC-article-layout-002/1
    assert page.locator(".article-page").evaluate("el => el.scrollWidth") <= 390  # AC-article-layout-002/2


# İşlem çubuğu


def test_actions_on_the_right_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-003")
    _, _, article = _published_article(api, body=LONG_BODY)
    _set_width(page, 1280)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _scroll_to(page, 0.5)
    expect(_toolbar(page)).to_be_in_viewport(ratio=0.99)  # AC-article-layout-003/1
    content = _content(page).bounding_box()
    assert _toolbar(page).bounding_box()["x"] > content["x"] + content["width"]  # AC-article-layout-003/2


def test_actions_at_the_bottom_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-004")
    _, _, article = _published_article(api, body=LONG_BODY)
    _set_width(page, 390, 844)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _scroll_to(page, 0.5)
    expect(_toolbar(page)).to_be_visible()
    box = _toolbar(page).bounding_box()
    assert abs(box["y"] + box["height"] - 844) <= 1  # AC-article-layout-004/1
    for name in ("Favorilere Ekle", "Sonra Oku", "Linki Kopyala", "Okuma ayarları"):
        expect(_toolbar(page).get_by_role("button", name=name)).to_be_visible()  # AC-article-layout-004/2


def test_bottom_bar_does_not_cover_content(page, api, record_property):
    record_property("wi", "AC-article-layout-005")
    _, _, article = _published_article(api, body=LONG_BODY)
    _set_width(page, 390, 844)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _scroll_to(page, 1)
    expect(_toolbar(page)).to_be_visible()
    footer = page.locator("footer").last.bounding_box()
    assert footer["y"] + footer["height"] <= _toolbar(page).bounding_box()["y"] + 1  # AC-article-layout-005/1


def test_buttons_do_not_touch(page, api, record_property):
    record_property("wi", "AC-article-layout-006")
    username, token, article = _published_article(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    elements = {
        "Makaleyi Düzenle": page.locator(".banner").get_by_role("link", name="Makaleyi Düzenle"),
        "Linki Kopyala": _toolbar(page).get_by_role("button", name="Linki Kopyala"),
        "Okuma ayarları": _toolbar(page).get_by_role("button", name="Okuma ayarları"),
        "Diğer işlemler": _toolbar(page).get_by_role("button", name="Diğer işlemler"),
    }
    overlapping, short = [], []
    for width in (360, 1280):
        _set_width(page, width)
        boxes = {}
        for name, element in elements.items():
            expect(element).to_be_visible()
            boxes[name] = element.bounding_box()
        for first, second in itertools.combinations(boxes, 2):
            if _overlaps(boxes[first], boxes[second]):
                overlapping.append((width, first, second))
        short += [(width, name, box["height"]) for name, box in boxes.items() if box["height"] < 43.99]
    assert overlapping == []  # AC-article-layout-006/1
    assert short == []  # AC-article-layout-006/2


def test_reading_settings_panel_fits_on_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-016")
    _, _, article = _published_article(api, body=LONG_BODY)
    groups = {
        "Yazı boyutu": ("Küçük", "Normal", "Büyük", "En büyük"),
        "Yazı tipi": ("Tırnaklı", "Düz"),
        "Zemin": ("Beyaz", "Kâğıt", "Gece"),
    }
    for width, height in ((360, 740), (1280, 720)):
        _set_width(page, width, height)
        page.goto(f"/article/{article['slug']}")
        _wait_for_article(page)
        page.get_by_role("button", name="Okuma ayarları", exact=True).click()
        for group, names in groups.items():
            for name in names:
                button = page.get_by_role("group", name=group, exact=True).get_by_role(
                    "button", name=name, exact=True
                )
                expect(button).to_be_in_viewport(ratio=0.99)  # AC-article-layout-016/1


def test_toolbar_and_panel_are_not_white_on_paper(page, api, record_property):
    record_property("wi", "AC-article-layout-017")
    _, _, article = _published_article(api, body=LONG_BODY)
    page.emulate_media(color_scheme="light")
    _set_width(page, 390, 844)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    page.get_by_role("button", name="Okuma ayarları", exact=True).click()
    paper = page.get_by_role("button", name="Kâğıt", exact=True)
    paper.click()
    expect(paper).to_have_attribute("aria-pressed", "true")
    expect(_toolbar(page)).to_be_visible()
    assert _settled_background(page, _toolbar(page)) != WHITE_PIXEL  # AC-article-layout-017/1
    # Panelin görünen zemini, içindeki grupların arkasında görünen renktir.
    groups = [page.get_by_role("group", name=name, exact=True) for name in ("Yazı boyutu", "Yazı tipi", "Zemin")]
    for group in groups:
        expect(group).to_be_visible()
    assert WHITE_PIXEL not in [_settled_background(page, group) for group in groups]  # AC-article-layout-017/2


# Çubuk ve onay penceresi butonlarının biçimi


def test_toolbar_buttons_shape(page, api, record_property):
    record_property("wi", "AC-article-layout-018")
    username, token, article = _published_article(api)
    path = f"/article/{article['slug']}"
    low, square, close = [], [], []
    # Önce oturumsuz ziyaretçi, sonra yazar.
    for role in ("ziyaretçi", "yazar"):
        if role == "yazar":
            _open_as(page, username, token, path)
        for width, height in ((360, 740), (1280, 720)):
            _set_width(page, width, height)
            page.goto(path)
            _wait_for_article(page)
            names = ["Linki Kopyala", "Okuma ayarları"] + (["Diğer işlemler"] if role == "yazar" else [])
            for name in names:
                expect(_toolbar(page).get_by_role("button", name=name)).to_be_visible()
            buttons = _toolbar(page).locator("button, .btn").evaluate_all(_BUTTONS_JS)
            low += [(role, width, *problem) for problem in _too_low(buttons)]
            square += [(role, width, *problem) for problem in _not_pill(buttons)]
            close += [(role, width, *problem) for problem in _too_close(buttons)]
    assert low == []  # AC-article-layout-018/1
    assert square == []  # AC-article-layout-018/2
    assert close == []  # AC-article-layout-018/3


def test_delete_dialog_buttons_shape(page, api, record_property):
    record_property("wi", "AC-article-layout-019")
    _set_width(page, 360, 740)
    _open_delete_dialog(page, api)
    buttons = []
    for name in ("Vazgeç", "Makaleyi Sil"):
        button = _dialog(page).get_by_role("button", name=name)
        expect(button).to_be_visible()
        buttons += button.evaluate_all(_BUTTONS_JS)
    assert _too_low(buttons) == []  # AC-article-layout-019/1
    assert _not_pill(buttons) == []  # AC-article-layout-019/2
    assert _too_close(buttons) == []  # AC-article-layout-019/3


# Yazar menüsü


def test_author_opens_menu(page, api, record_property):
    record_property("wi", "AC-article-layout-007")
    username, token, article = _published_article(api)
    _set_width(page, 360, 740)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _menu_button(page).click()
    buttons = (_pin_button(page), _close_comments_button(page), _delete_button(page))
    for button in buttons:
        expect(button).to_be_visible()  # AC-article-layout-007/1
    for button in buttons:
        expect(button).to_be_in_viewport(ratio=0.99)  # AC-article-layout-007/2


def test_menu_closes(page, api, record_property):
    record_property("wi", "AC-article-layout-008")
    username, token, article = _published_article(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    title = page.locator(".article-page h1").first
    for close in (lambda: page.keyboard.press("Escape"), title.click):
        _menu_button(page).click()
        expect(_delete_button(page)).to_be_visible()
        close()
        expect(_delete_button(page)).to_be_hidden()  # AC-article-layout-008/1


def test_others_see_no_menu(page, api, record_property):
    record_property("wi", "AC-article-layout-009")
    author, author_token, article = _published_article(api)
    username, token = _register(api)
    path = f"/article/{article['slug']}"
    counts = []
    # Oturumsuz ziyaretçi: sayfa yüklenmeden sayılırsa "bulunmaz" satırı boş yere geçerdi.
    page.goto(path)
    _wait_for_article(page)
    counts.append(_menu_button(page).count())
    _open_as(page, username, token, path)
    _wait_for_article(page)
    counts.append(_menu_button(page).count())
    # Kontrol adımı: aynı makalede yazar düğmeyi görür.
    _open_as(page, author, author_token, path)
    expect(_menu_button(page)).to_be_visible()
    assert counts == [0, 0]  # AC-article-layout-009/1


def test_draft_menu(page, api, record_property):
    record_property("wi", "AC-article-layout-010")
    username, token, draft = _published_article(api, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _open_as(page, username, token, f"/article/{draft['slug']}")
    _menu_button(page).click()
    expect(_delete_button(page)).to_be_visible()  # AC-article-layout-010/1
    for button in (_pin_button(page), _close_comments_button(page)):
        expect(button).to_have_count(0)  # AC-article-layout-010/2


# Silme onayı


def test_cancel_delete(page, api, record_property):
    record_property("wi", "AC-article-layout-011")
    slug = _open_delete_dialog(page, api)
    _dialog(page).get_by_role("button", name="Vazgeç").click()
    expect(_dialog(page)).to_be_hidden()  # AC-article-layout-011/1
    page.wait_for_load_state("networkidle")
    assert api.get(f"/api/articles/{slug}")[0] == 200  # AC-article-layout-011/2


def test_cancel_delete_with_escape(page, api, record_property):
    record_property("wi", "AC-article-layout-012")
    slug = _open_delete_dialog(page, api)
    page.keyboard.press("Escape")
    expect(_dialog(page)).to_be_hidden()  # AC-article-layout-012/1
    page.wait_for_load_state("networkidle")
    assert api.get(f"/api/articles/{slug}")[0] == 200  # AC-article-layout-012/2


def test_delete_dialog_says_it_can_be_undone(page, api, record_property):
    record_property("wi", "AC-article-layout-020")
    _open_delete_dialog(page, api)
    message = _dialog(page).get_by_text("Yazı 30 gün saklanır, bu sürede geri alabilirsiniz.")
    expect(message).to_be_visible()  # AC-article-layout-020/1
    assert "kalıcı" not in _dialog(page).inner_text().lower()  # AC-article-layout-020/2


# İçindekiler


def test_go_to_heading_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-013")
    filler = "\n\n".join([PARAGRAPH] * 12)
    body = f"## Sonuç\n\n{filler}\n\n## Sonuç\n\n{filler}"
    _, _, article = _published_article(api, body=body)
    _set_width(page, 1280)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    links = page.get_by_role("link", name="Sonuç", exact=True)
    expect(links).to_have_count(2)
    heading = page.locator(".article-content h2").nth(1)
    expect(heading).not_to_be_in_viewport()
    address = page.url
    links.nth(1).click()
    expect(heading).to_be_in_viewport()  # AC-article-layout-013/1
    expect(page).to_have_url(address)  # AC-article-layout-013/2


def test_contents_closed_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-014")
    _, _, article = _published_article(api, body=f"## Giriş\n\n{PARAGRAPH}")
    _set_width(page, 390, 844)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    contents = page.get_by_text("İçindekiler", exact=True)
    expect(contents).to_be_visible()
    link = page.get_by_role("link", name="Giriş", exact=True)
    expect(link).to_be_hidden()
    contents.click()
    expect(link).to_be_visible()  # AC-article-layout-014/1


def test_article_without_headings(page, api, record_property):
    record_property("wi", "AC-article-layout-015")
    _, _, article = _published_article(api, body=f"{PARAGRAPH}\n\n### Ara not\n\n{PARAGRAPH}")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(page.get_by_text("İçindekiler")).to_have_count(0)  # AC-article-layout-015/1


def _settled_top(page, locator):
    """Kaydırma bitince öğenin üst kenarı: art arda 5 okuma aynı kalana kadar en çok 10 sn bekler."""
    top, same = locator.bounding_box()["y"], 0
    for _ in range(100):
        page.wait_for_timeout(100)
        current = locator.bounding_box()["y"]
        same = same + 1 if current == top else 0
        top = current
        if same == 5:
            break
    return top


def test_heading_does_not_stick_to_the_top(page, api, record_property):
    record_property("wi", "AC-article-layout-021")
    filler = "\n\n".join([PARAGRAPH] * 12)
    body = f"## Birinci bölüm\n\n{filler}\n\n## İkinci bölüm\n\n{filler}"
    _, _, article = _published_article(api, body=body)
    tops = {}
    for width, height in ((390, 844), (1280, 800)):
        _set_width(page, width, height)
        page.goto(f"/article/{article['slug']}")
        _wait_for_article(page)
        link = page.get_by_role("link", name="İkinci bölüm", exact=True)
        # Dar ekranda İçindekiler kapalı açılır.
        if width == 390:
            page.get_by_text("İçindekiler", exact=True).click()
        heading = page.locator(".article-content h2").nth(1)
        expect(heading).not_to_be_in_viewport()
        link.click()
        expect(heading).to_be_in_viewport()
        tops[width] = _settled_top(page, heading)
    assert all(top >= 20 for top in tops.values()), f"başlığın üst kenarı: {tops}"  # AC-article-layout-021/1
    assert all(top <= 32 for top in tops.values()), f"başlığın üst kenarı: {tops}"  # AC-article-layout-021/2


# Favori ve okuma listesi hatası görünür


def _settled_scroll(page):
    """Kaydırma bitince `scrollY`: art arda 5 okuma aynı kalana kadar en çok 10 sn bekler."""
    position, same = page.evaluate("() => window.scrollY"), 0
    for _ in range(100):
        page.wait_for_timeout(100)
        current = page.evaluate("() => window.scrollY")
        same = same + 1 if current == position else 0
        position = current
        if same == 5:
            break
    return position


def _open_long_article_as_reader(page, api, width, height):
    """Yazar olmayan oturumlu kullanıcı uzun gövdeli makaleyi açar -> slug."""
    _, _, article = _published_article(api, body=LONG_BODY)
    reader, token = _register(api)
    _set_width(page, width, height)
    _open_as(page, reader, token, f"/article/{article['slug']}")
    _wait_for_article(page)
    return article["slug"]


def _fail_with_500(page, path):
    page.route(f"**{path}", lambda route: route.fulfill(status=500, body="error"))


def _request_error(page):
    return page.locator(".error-messages", has_text="İstek tamamlanamadı")


def _scroll_near_the_end(page, button):
    _scroll_to(page, 0.7)
    # Ön koşul: düğme ekrandadır (tıklama sayfayı kaydırmaz), metnin başı ekranda değildir.
    expect(button).to_be_in_viewport()
    expect(_paragraph(page)).not_to_be_in_viewport()


def _click_and_wait_for_response(page, button, path):
    with page.expect_response(lambda r: r.url.endswith(path) and r.request.method == "POST"):
        button.click()


def test_favorite_error_is_brought_into_view_on_phone(page, api, record_property):
    record_property("wi", "AC-article-layout-022")
    slug = _open_long_article_as_reader(page, api, 360, 740)
    path = f"/api/articles/{slug}/favorite"
    _fail_with_500(page, path)
    button = _toolbar(page).get_by_role("button", name="Favorilere Ekle")
    _scroll_near_the_end(page, button)
    _click_and_wait_for_response(page, button, path)
    expect(_request_error(page)).to_be_in_viewport(ratio=0.99)  # AC-article-layout-022/1


def test_read_later_error_is_brought_into_view_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-article-layout-023")
    slug = _open_long_article_as_reader(page, api, 1280, 720)
    path = f"/api/articles/{slug}/read-later"
    _fail_with_500(page, path)
    button = _toolbar(page).get_by_role("button", name="Sonra Oku")
    _scroll_near_the_end(page, button)
    _click_and_wait_for_response(page, button, path)
    expect(_request_error(page)).to_be_in_viewport(ratio=0.99)  # AC-article-layout-023/1


def test_same_error_is_brought_into_view_again(page, api, record_property):
    record_property("wi", "AC-article-layout-024")
    slug = _open_long_article_as_reader(page, api, 360, 740)
    path = f"/api/articles/{slug}/favorite"
    _fail_with_500(page, path)
    button = _toolbar(page).get_by_role("button", name="Favorilere Ekle")
    _scroll_near_the_end(page, button)
    _click_and_wait_for_response(page, button, path)
    expect(_request_error(page)).to_be_visible()
    # İlk hatanın başlattığı kaydırma bitmeden yeniden kaydırılmaz.
    _settled_scroll(page)
    _scroll_near_the_end(page, button)
    expect(_request_error(page)).not_to_be_in_viewport()
    _click_and_wait_for_response(page, button, path)
    expect(_request_error(page)).to_be_in_viewport(ratio=0.99)  # AC-article-layout-024/1


def test_successful_action_does_not_scroll(page, api, record_property):
    record_property("wi", "AC-article-layout-025")
    slug = _open_long_article_as_reader(page, api, 1280, 720)
    path = f"/api/articles/{slug}/favorite"
    button = _toolbar(page).get_by_role("button", name="Favorilere Ekle")
    _scroll_to(page, 0.5)
    expect(button).to_be_in_viewport()
    before = _settled_scroll(page)
    assert before > 0, "ön koşul: sayfa ortasına kaydırılamadı"
    _click_and_wait_for_response(page, button, path)
    changed = _toolbar(page).get_by_role("button", name="Favorilerden Çıkar")
    expect(changed).to_have_accessible_name("Favorilerden Çıkar (1)")  # AC-article-layout-025/1
    assert _settled_scroll(page) == before  # AC-article-layout-025/2
