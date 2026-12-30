"""section-links capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Pano, tarayıcının gerçek Clipboard API'siyle okunur. Gövde resimleri `page.route` ile sunulur.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PARAGRAPH = "Kanallar birbirine bağlanır ve su yolunu bulur. " * 12
# Ekrandan uzun metin.
FILLER = "\n\n".join([PARAGRAPH] * 12)
# Kopyalamadan önce panoya yazılır; böylece panonun gerçekten değiştiği anlaşılır.
SENTINEL = "pano-henuz-degismedi"
COPIED_TEXT = "Link Kopyalandı"
PHONE = {"width": 390, "height": 844}
DESKTOP = {"width": 1280, "height": 800}
SMALL_PHONE = {"width": 360, "height": 740}

# Tarayıcının panoya yazmaya izin vermediği durum: iki kopyalama yolu da reddedilir.
_DENY_CLIPBOARD_JS = """
(() => {
    const deny = () => Promise.reject(new DOMException('Write permission denied.', 'NotAllowedError'));
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: deny, write: deny } });
    document.execCommand = () => false;
})();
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


def _new_article(api, **overrides):
    """Yeni bir yazarın makalesi."""
    _, token = _register(api)
    return _create_article(api, token, **overrides)


def _two_heading_body():
    return f"## Birinci bölüm\n\n{FILLER}\n\n## İkinci bölüm\n\n{FILLER}"


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_article(page, article, fragment=""):
    page.goto(f"/article/{article['slug']}{fragment}")
    _wait_for_article(page)


def _heading(page, index=0):
    return page.locator(".article-content h2").nth(index)


def _section_button(page, heading_text):
    return page.get_by_role("button", name=f"{heading_text} bölümünün linkini kopyala", exact=True)


def _copied_notice(page):
    """Görünen `Link Kopyalandı` yazıları."""
    return page.get_by_text(COPIED_TEXT).locator("visible=true")


def _opacity(page, locator):
    """`to_be_visible` saydam öğede de geçer; saydamlık ayrıca ölçülür.

    Öğenin kendisi ve bütün atalarının `opacity` çarpımıdır (birden çok eşleşmede en büyüğü).
    Geçiş animasyonu olabileceği için 0'dan büyük olması en çok 5 sn beklenir.
    """
    value = 0
    for _ in range(50):
        value = locator.evaluate_all(
            """elements => Math.max(0, ...elements.map(element => {
                let product = 1;
                for (let node = element; node; node = node.parentElement) product *= Number(getComputedStyle(node).opacity);
                return product;
            }))"""
        )
        if value > 0:
            break
        page.wait_for_timeout(100)
    return value


def _origin(page):
    return page.evaluate("() => window.location.origin")


def _scroll_y(page):
    return page.evaluate("() => window.scrollY")


def _click_with_clipboard(page, button):
    """Panoya izin verir, panoya işaret metni yazar ve düğmeye basar."""
    expect(button).to_be_visible()
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("text => navigator.clipboard.writeText(text)", SENTINEL)
    button.click()


def _clipboard_text(page):
    """Pano değişene kadar en çok 5 saniye bekler ve panodaki metni döndürür."""
    text = SENTINEL
    for _ in range(50):
        text = page.evaluate("() => navigator.clipboard.readText()")
        if text != SENTINEL:
            break
        page.wait_for_timeout(100)
    return text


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


# Ara başlıkta bölüm linki düğmesi


def test_section_button_is_next_to_heading(page, api, record_property):
    record_property("wi", "AC-section-links-001")
    article = _new_article(api, body=f"## Kurulum\n\n{PARAGRAPH}\n\n### Ayrıntı\n\n{PARAGRAPH}")
    page.set_viewport_size(DESKTOP)
    _open_article(page, article)
    button, heading = _section_button(page, "Kurulum"), _heading(page)
    expect(button).to_be_visible()
    button_box, heading_box = button.bounding_box(), heading.bounding_box()
    same_row = (
        button_box["y"] < heading_box["y"] + heading_box["height"]
        and heading_box["y"] < button_box["y"] + button_box["height"]
    )
    opacity = _opacity(page, button)  # fare düğmenin ve başlığın üzerine götürülmeden
    assert same_row and opacity > 0, f"saydamlık: {opacity}, düğme: {button_box}, başlık: {heading_box}"  # AC-section-links-001/1
    expect(_section_button(page, "Ayrıntı")).to_have_count(0)  # AC-section-links-001/2
    expect(heading).to_have_text("Kurulum")  # AC-section-links-001/3
    expect(page.get_by_role("link", name="Kurulum", exact=True)).to_have_text("Kurulum")  # AC-section-links-001/4


def test_draft_page_has_no_section_button(page, api, record_property):
    record_property("wi", "AC-section-links-002")
    username, token = _register(api)
    body = f"## Kurulum\n\n{PARAGRAPH}"
    published = _create_article(api, token, body=body)
    draft = _create_article(api, token, body=body, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    # Kontrol adımı: düğme yayımlanmış makalede görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, f"/article/{published['slug']}")
    expect(_section_button(page, "Kurulum")).to_be_visible()
    _open_article(page, draft)
    expect(page.locator(".article-page").get_by_text(draft["title"], exact=True).first).to_be_visible()
    expect(_heading(page)).to_be_visible()
    expect(_section_button(page, "Kurulum")).to_have_count(0)  # AC-section-links-002/1


def test_section_button_can_be_tapped_on_phone(page, api, record_property):
    record_property("wi", "AC-section-links-003")
    title = "a" * 100
    article = _new_article(api, body=f"## {title}\n\n{PARAGRAPH}")
    page.set_viewport_size(SMALL_PHONE)
    _open_article(page, article)
    button = _section_button(page, title)
    expect(button).to_be_visible()
    opacity = _opacity(page, button)
    box = button.bounding_box()
    on_screen = box["x"] >= 0 and box["x"] + box["width"] <= SMALL_PHONE["width"] + 0.5
    assert opacity > 0 and on_screen, f"saydamlık: {opacity}, kutu: {box}"  # AC-section-links-003/1
    assert box["width"] >= 44 and box["height"] >= 44, f"düğme: {box}"  # AC-section-links-003/2
    width = page.locator(".article-page").evaluate("element => element.scrollWidth")
    assert width <= SMALL_PHONE["width"]  # AC-section-links-003/3


# Bölüm adresini kopyalama


def test_section_address_is_copied(page, api, record_property):
    record_property("wi", "AC-section-links-004")
    title = "İlk Kurulum: Ağ ve Şifre!"
    article = _new_article(api, body=f"{FILLER}\n\n## {title}\n\n{FILLER}")
    page.set_viewport_size(DESKTOP)
    _open_article(page, article)
    # Sayfa en üstte değilken basılır; böylece kaydırma konumunun korunduğu anlaşılır.
    _heading(page).evaluate("element => element.scrollIntoView({block: 'center', behavior: 'instant'})")
    address, position = page.url, _scroll_y(page)
    assert position > 0, f"ön koşul: sayfa kaydırılmadı ({position})"
    _click_with_clipboard(page, _section_button(page, title))
    expected = f"{_origin(page)}/article/{article['slug']}#ilk-kurulum-ag-ve-sifre"
    assert _clipboard_text(page) == expected  # AC-section-links-004/1
    page.wait_for_timeout(500)  # yumuşak kaydırma başladıysa fark görünsün
    assert page.url == address  # AC-section-links-004/2
    assert _scroll_y(page) == position  # AC-section-links-004/3
    expect(_copied_notice(page).first).to_be_visible()
    assert _opacity(page, _copied_notice(page)) > 0, "`Link Kopyalandı` yazısı saydam"  # AC-section-links-004/4


def test_repeated_headings_have_distinct_addresses(page, api, record_property):
    record_property("wi", "AC-section-links-005")
    article = _new_article(api, body=f"## Sonuç\n\n{PARAGRAPH}\n\n## Sonuç\n\n{PARAGRAPH}")
    _open_article(page, article)
    buttons = _section_button(page, "Sonuç")
    expect(buttons).to_have_count(2)
    _click_with_clipboard(page, buttons.nth(1))
    text = _clipboard_text(page)
    assert text.endswith("#sonuc-2"), f"pano: {text}"  # AC-section-links-005/1


def test_address_is_shown_when_clipboard_is_denied(page, api, record_property):
    record_property("wi", "AC-section-links-006")
    article = _new_article(api, body=f"## Kurulum\n\n{PARAGRAPH}")
    page.add_init_script(_DENY_CLIPBOARD_JS)
    _open_article(page, article)
    _section_button(page, "Kurulum").click()
    field = page.get_by_role("textbox", name="Bölüm linki", exact=True)
    expect(field).to_be_visible()
    expect(field).to_have_js_property("readOnly", True)
    expect(field).to_have_value(f"{_origin(page)}/article/{article['slug']}#kurulum")
    assert _opacity(page, field) > 0, "`Bölüm linki` alanı saydam"  # AC-section-links-006/1
    expect(_copied_notice(page)).to_have_count(0)  # AC-section-links-006/2


# Bölüm adresi başlığa götürür


def test_section_address_goes_to_heading(page, api, record_property):
    record_property("wi", "AC-section-links-007")
    article = _new_article(api, body=_two_heading_body())
    tops = {}
    for viewport in (PHONE, DESKTOP):
        page.set_viewport_size(viewport)
        page.goto("about:blank")  # adres her genişlikte baştan açılsın
        _open_article(page, article, "#ikinci-bolum")
        tops[viewport["width"]] = _settled_top(page, _heading(page, 1))
    assert all(top >= 20 for top in tops.values()), f"başlığın üst kenarı: {tops}"  # AC-section-links-007/1
    assert all(top <= 32 for top in tops.values()), f"başlığın üst kenarı: {tops}"  # AC-section-links-007/2


def test_late_content_does_not_push_heading_away(page, api, record_property):
    record_property("wi", "AC-section-links-008")
    _, token = _register(api)
    series = _unique("Seri")
    _create_article(api, token, series=series)
    paths = [f"/{_unique('resim')}.svg" for _ in range(3)]
    images = "\n\n".join(f"![Harita]({path})" for path in paths)
    article = _create_article(api, token, series=series, body=f"{images}\n\n## Kurulum\n\n{FILLER}")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1200" viewBox="0 0 800 1200">'
        '<rect width="800" height="1200" fill="#2a7"/></svg>'
    )
    # Resim istekleri başlık çizilene kadar bekletilir; böylece resimler kesin olarak sonradan yüklenir.
    held, released = [], []

    def fulfill(route):
        route.fulfill(status=200, content_type="image/svg+xml", body=svg)

    def hold(route):
        if released:
            fulfill(route)
        else:
            held.append(route)

    for path in paths:
        page.route(f"**{path}", hold)
    page.set_viewport_size(DESKTOP)
    page.goto(f"/article/{article['slug']}#kurulum", wait_until="domcontentloaded")
    expect(_heading(page)).to_be_visible()
    page.wait_for_timeout(1000)
    assert held, "ön koşul: gövde resimleri istenmedi"
    released.append(True)
    for route in held:
        fulfill(route)
    page.wait_for_timeout(3000)
    expect(_heading(page)).to_be_in_viewport(timeout=1000)  # AC-section-links-008/1


def test_fragment_added_on_open_page(page, api, record_property):
    record_property("wi", "AC-section-links-009")
    article = _new_article(api, body=_two_heading_body())
    _open_article(page, article)
    heading = _heading(page, 1)
    assert _scroll_y(page) == 0, "ön koşul: sayfa en üstte değil"
    expect(heading).not_to_be_in_viewport()
    page.evaluate("() => { window.__ayniSayfa = true; }")
    page.goto(f"{page.url}#ikinci-bolum")
    assert page.evaluate("() => window.__ayniSayfa === true"), "ön koşul: sayfa yeniden yüklendi"
    expect(heading).to_be_in_viewport()  # AC-section-links-009/1


def test_old_address_goes_to_section(page, api, record_property):
    record_property("wi", "AC-section-links-010")
    _, token = _register(api)
    before = _create_article(api, token, body=f"{FILLER}\n\n## Kurulum\n\n{FILLER}")
    status, body = api.put(f"/api/articles/{before['slug']}", {"article": {"title": _unique("Yeni Makale")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    slug = body["article"]["slug"]
    assert slug != before["slug"], f"ön koşul: slug yenilenmedi ({slug})"
    _open_article(page, before, "#kurulum")
    expect(_heading(page)).to_be_in_viewport()  # AC-section-links-010/1
    expect(page).to_have_url(re.compile(re.escape(f"/article/{slug}#kurulum") + "$"))  # AC-section-links-010/2


def test_unknown_section_stays_at_top(page, api, record_property):
    record_property("wi", "AC-section-links-011")
    article = _new_article(api, body=f"{FILLER}\n\n## Kurulum\n\n{FILLER}")
    positions = {}
    for fragment in ("#yok", "#%E0%A4%A"):
        page.goto("about:blank")  # her adres baştan açılsın
        _open_article(page, article, fragment)
        title = page.locator(".article-page h1").filter(has_text=article["title"]).first
        expect(title).to_be_visible()
        assert _opacity(page, title) > 0, f"{fragment}: makale başlığı saydam"  # AC-section-links-011/1
        page.wait_for_timeout(1000)  # gecikmeli bir kaydırma varsa görünsün
        positions[fragment] = _scroll_y(page)
    assert positions == {"#yok": 0, "#%E0%A4%A": 0}  # AC-section-links-011/2


# Okuyan kaydırma çubuğuyla uzaklaşır


def _open_section_with_held_image(page, api):
    """Başlığın üstündeki resim bekletilirken bölüm adresini açar -> resmi yükleten fonksiyon."""
    path = f"/{_unique('resim')}.svg"
    article = _new_article(api, body=f"![Harita]({path})\n\n## Kurulum\n\n{FILLER}")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1200" viewBox="0 0 800 1200">'
        '<rect width="800" height="1200" fill="#2a7"/></svg>'
    )
    held = []
    page.route(f"**{path}", lambda route: held.append(route))
    page.set_viewport_size(DESKTOP)
    page.goto(f"/article/{article['slug']}#kurulum", wait_until="domcontentloaded")
    heading = _heading(page)
    expect(heading).to_be_in_viewport()
    page.wait_for_timeout(1000)  # resim dışındaki içerik ve ilk hizalama tamamlansın
    _settled_top(page, heading)
    expect(heading).to_be_in_viewport()
    assert _scroll_y(page) > 0, "ön koşul: sayfa başlığa kaydırılmadı"
    assert held, "ön koşul: gövde resmi istenmedi"

    def load_image():
        height = page.evaluate("() => document.documentElement.scrollHeight")
        for route in held:
            route.fulfill(status=200, content_type="image/svg+xml", body=svg)
        page.wait_for_function(
            "before => document.documentElement.scrollHeight > before + 400", arg=height
        )

    return load_image


def _drag_scrollbar_to(page, top):
    """Kaydırma çubuğu gibi kaydırır: sayfaya tekerlek, dokunma, fare ya da tuş olayı gitmez, yalnızca `scroll`.

    Headless tarayıcıda sürüklenebilen bir kaydırma çubuğu yoktur.
    """
    page.evaluate("top => window.scrollTo({top, behavior: 'instant'})", top)


def test_reader_scrolled_up_is_not_pulled_back(page, api, record_property):
    record_property("wi", "AC-section-links-012")
    load_image = _open_section_with_held_image(page, api)
    _drag_scrollbar_to(page, 0)
    page.wait_for_timeout(500)
    assert _scroll_y(page) == 0, "ön koşul: sayfa en üste gitmedi"
    load_image()
    page.wait_for_timeout(1000)
    assert _scroll_y(page) == 0  # AC-section-links-012/1


def test_reader_scrolled_down_is_not_pulled_back(page, api, record_property):
    record_property("wi", "AC-section-links-013")
    load_image = _open_section_with_held_image(page, api)
    last = page.locator(".article-content p").last
    target = last.evaluate("element => element.getBoundingClientRect().top + window.scrollY - window.innerHeight / 3")
    _drag_scrollbar_to(page, target)
    page.wait_for_timeout(500)
    expect(last).to_be_in_viewport()
    expect(_heading(page)).not_to_be_in_viewport()
    load_image()
    page.wait_for_timeout(1000)
    expect(last).to_be_in_viewport(timeout=1000)  # AC-section-links-013/1
    expect(_heading(page)).not_to_be_in_viewport(timeout=1000)  # AC-section-links-013/2
