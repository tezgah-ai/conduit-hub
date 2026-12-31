"""back-to-top capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import itertools
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
NAME = "Başa dön"
PARAGRAPH = "Kanallar birbirine bağlanır ve su yolunu bulur. " * 12
FILLER = "\n\n".join([PARAGRAPH] * 12)
LONG_BODY = "\n\n".join([PARAGRAPH] * 30)
SHORT_BODY = "Kisa bir cumle."

# Görünen butonların adı ve kutusu (px).
_BUTTONS_JS = """
elements => elements
    .filter(e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden')
    .map(e => {
        const rect = e.getBoundingClientRect();
        return {
            label: e.getAttribute('aria-label') || e.textContent.trim().slice(0, 40),
            x: rect.x, y: rect.y, width: rect.width, height: rect.height,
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


def _create_article(api, body_text):
    """Yeni bir yazarın yayımlanmış, yorumsuz makalesi -> slug."""
    _, token = _register(api)
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": body_text}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]["slug"]


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")
    page.evaluate("async () => { await document.fonts.ready; }")


def _open_article(page, slug, width=1280, height=720, fragment=""):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(f"/article/{slug}{fragment}")
    _wait_for_article(page)


def _open_long_article_as_reader(page, api, width=360, height=740):
    """Yazar olmayan oturumlu kullanıcı uzun makaleyi verilen görünümde (varsayılan 360x740 px) açar."""
    slug = _create_article(api, LONG_BODY)
    username, token = _register(api)
    page.set_viewport_size({"width": width, "height": height})
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)
    _wait_for_article(page)
    for name in ("Favorilere Ekle", "Sonra Oku"):
        expect(_toolbar(page).get_by_role("button", name=name)).to_be_visible()


def _button(page):
    return page.get_by_role("button", name=NAME, exact=True)


def _toolbar(page):
    return page.get_by_role("toolbar", name="İşlemler")


def _toolbar_buttons(page):
    return _toolbar(page).locator("button, .btn").evaluate_all(_BUTTONS_JS)


def _scroll_y(page):
    return page.evaluate("() => window.scrollY")


def _scroll_to(page, top):
    """Animasyonsuz kaydırır ve kaydırmanın işlendiği iki kare bekler."""
    page.evaluate("top => window.scrollTo({ top, behavior: 'instant' })", top)
    page.wait_for_function(
        """top => {
            const max = document.documentElement.scrollHeight - window.innerHeight;
            return Math.abs(window.scrollY - Math.max(0, Math.min(top, max))) <= 1;
        }""",
        arg=top,
    )
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")


def _scroll_to_page_end(page):
    _scroll_to(page, page.evaluate("() => document.documentElement.scrollHeight"))


def _scroll_down_until_button(page):
    _scroll_to(page, 1500)
    assert _scroll_y(page) >= 1499, "ön koşul: sayfa 1500 px aşağı kaydırılamadı"
    expect(_button(page)).to_be_visible()


def _settled_scroll(page):
    """Kaydırma bitince `scrollY`: art arda 5 okuma aynı kalana kadar en çok 10 sn bekler."""
    position, same = _scroll_y(page), 0
    for _ in range(100):
        page.wait_for_timeout(100)
        current = _scroll_y(page)
        same = same + 1 if current == position else 0
        position = current
        if same == 5:
            break
    return position


def _has_focus(locator):
    """Beklemeyen tek okuma: öğe o anda yoksa (örnek: kaydırma yüzünden gizlenen düğme) `False` döner."""
    return locator.evaluate_all("elements => elements.length === 1 && elements[0] === document.activeElement")


def _tab_to_button(page):
    """`Tab` ile düğmeye gelir.

    Odak sayfanın başındaki öğelere gidince tarayıcı yukarı kaydırır; okuyucunun aşağıda kaldığı durum
    için her basıştan önce sayfa yeniden 1500 px'e getirilir.
    """
    for _ in range(200):
        page.keyboard.press("Tab")
        if _has_focus(_button(page)):
            break
        _scroll_down_until_button(page)
    expect(_button(page)).to_be_focused()
    assert _scroll_y(page) > page.viewport_size["height"], "ön koşul: sayfa aşağıda olmalı"


def _overlaps(first, second):
    return (
        first["x"] < second["x"] + second["width"]
        and second["x"] < first["x"] + first["width"]
        and first["y"] < second["y"] + second["height"]
        and second["y"] < first["y"] + first["height"]
    )


def _inside(inner, outer):
    return (
        inner["x"] >= outer["x"] - 0.5
        and inner["y"] >= outer["y"] - 0.5
        and inner["x"] + inner["width"] <= outer["x"] + outer["width"] + 0.5
        and inner["y"] + inner["height"] <= outer["y"] + outer["height"] + 0.5
    )


def _too_close(buttons):
    """Yatayda da dikeyde de 8 px'ten az boşluk bırakan (ya da kesişen) buton çiftleri."""
    close = []
    for first, second in itertools.combinations(buttons, 2):
        horizontal = max(second["x"] - first["x"] - first["width"], first["x"] - second["x"] - second["width"])
        vertical = max(second["y"] - first["y"] - first["height"], first["y"] - second["y"] - second["height"])
        if horizontal < 7.5 and vertical < 7.5:
            close.append((first["label"], second["label"], horizontal, vertical))
    return close


# Başa dön düğmesi


def test_hidden_near_the_top(page, api, record_property):
    record_property("wi", "AC-back-to-top-001")
    _open_article(page, _create_article(api, LONG_BODY))
    page.wait_for_timeout(500)
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-001/1
    _scroll_to(page, 600)
    assert abs(_scroll_y(page) - 600) <= 1, "ön koşul: sayfa 600 px aşağı kaydırılamadı"
    page.wait_for_timeout(500)
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-001/2


def test_appears_at_the_bottom_right(page, api, record_property):
    record_property("wi", "AC-back-to-top-002")
    _open_article(page, _create_article(api, LONG_BODY))
    _scroll_down_until_button(page)
    box = _button(page).bounding_box()
    screen = {"x": 640, "y": 360, "width": 640, "height": 360}
    assert _inside(box, screen), f"düğmenin kutusu: {box}"  # AC-back-to-top-002/1
    others = [page.locator(".article-content").first.bounding_box(), _toolbar(page).bounding_box()]
    assert [other for other in others if _overlaps(box, other)] == []  # AC-back-to-top-002/2


def test_click_goes_back_to_the_top(page, api, record_property):
    record_property("wi", "AC-back-to-top-003")
    slug = _create_article(api, f"{FILLER}\n\n## Kurulum\n\n{FILLER}")
    _open_article(page, slug, fragment="#kurulum")
    expect(page.locator(".article-content h2")).to_be_in_viewport()
    _scroll_to_page_end(page)
    expect(_button(page)).to_be_visible()
    address = page.url
    assert address.endswith("#kurulum"), f"ön koşul: adres bölüm parçasıyla bitmeli ({address})"
    _button(page).click()
    assert _settled_scroll(page) == 0  # AC-back-to-top-003/1
    expect(page).to_have_url(address)  # AC-back-to-top-003/2
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-003/3


def test_hides_when_reader_scrolls_up(page, api, record_property):
    record_property("wi", "AC-back-to-top-004")
    _open_article(page, _create_article(api, LONG_BODY))
    _scroll_down_until_button(page)
    _scroll_to(page, 0)
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-004/1


def test_hidden_on_page_with_little_to_scroll(page, api, record_property):
    record_property("wi", "AC-back-to-top-005")
    _open_article(page, _create_article(api, SHORT_BODY))
    scrollable = page.evaluate("() => document.documentElement.scrollHeight - window.innerHeight")
    assert scrollable < 720, f"ön koşul: sayfa bir görünümden az kaydırılabilmeli ({scrollable})"
    _scroll_to_page_end(page)
    page.wait_for_timeout(500)
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-005/1


def test_hidden_in_print_view(page, api, record_property):
    record_property("wi", "AC-back-to-top-006")
    _open_article(page, _create_article(api, LONG_BODY))
    _scroll_down_until_button(page)
    page.emulate_media(media="print")
    expect(_button(page)).to_be_hidden()  # AC-back-to-top-006/1


# Başa dön klavyeyle kullanılır


def test_enter_goes_back_and_focuses_title(page, api, record_property):
    record_property("wi", "AC-back-to-top-007")
    _open_article(page, _create_article(api, LONG_BODY))
    _scroll_down_until_button(page)
    _tab_to_button(page)
    page.keyboard.press("Enter")
    assert _settled_scroll(page) == 0  # AC-back-to-top-007/1
    expect(page.locator(".banner h1")).to_be_focused()  # AC-back-to-top-007/2


def test_space_goes_back(page, api, record_property):
    record_property("wi", "AC-back-to-top-008")
    _open_article(page, _create_article(api, LONG_BODY))
    _scroll_down_until_button(page)
    _tab_to_button(page)
    page.keyboard.press("Space")
    assert _settled_scroll(page) == 0  # AC-back-to-top-008/1


def test_hidden_button_is_never_focused(page, api, record_property):
    record_property("wi", "AC-back-to-top-009")
    _open_article(page, _create_article(api, LONG_BODY))
    visited, focused_back_to_top, cycled = 0, 0, False
    for _ in range(500):
        page.keyboard.press("Tab")
        # Odaktaki öğe işaretlenir; işaretli bir öğeye yeniden gelinmesi turun bittiğini gösterir.
        state = page.evaluate(
            """name => {
                const element = document.activeElement;
                if (!element || element === document.body) return null;
                const seen = element.hasAttribute('data-tab-seen');
                element.setAttribute('data-tab-seen', '');
                const label = (element.getAttribute('aria-label') || element.textContent).trim();
                return { seen, backToTop: label === name };
            }""",
            NAME,
        )
        if state is not None:
            if state["seen"]:
                cycled = True
                break
            visited += 1
            focused_back_to_top += state["backToTop"]
        _scroll_to(page, 0)
        expect(_button(page)).to_be_hidden()
    assert cycled and visited > 0, f"ön koşul: bütün öğeler dolaşılamadı ({visited})"
    assert focused_back_to_top == 0  # AC-back-to-top-009/1


# Telefonda Başa dön alt çubuktadır


def test_button_is_in_the_bottom_bar_on_phone(page, api, record_property):
    record_property("wi", "AC-back-to-top-010")
    _open_long_article_as_reader(page, api)
    _scroll_down_until_button(page)
    box = _button(page).bounding_box()
    assert _inside(box, _toolbar(page).bounding_box())  # AC-back-to-top-010/1
    buttons = _toolbar_buttons(page)
    screen = {"x": 0, "y": 0, "width": 360, "height": 740}
    assert [button for button in buttons if not _inside(button, screen)] == []  # AC-back-to-top-010/2
    assert box["height"] >= 43.99  # AC-back-to-top-010/3
    assert _too_close(buttons) == []  # AC-back-to-top-010/4
    right = box["x"] + box["width"]
    assert [button for button in buttons if button["x"] + button["width"] > right + 0.5] == []  # AC-back-to-top-010/5


def test_bottom_bar_does_not_move(page, api, record_property):
    record_property("wi", "AC-back-to-top-011")
    _open_long_article_as_reader(page, api)

    def others():
        return {
            button["label"]: [button[key] for key in ("x", "y", "width", "height")]
            for button in _toolbar_buttons(page)
            if NAME not in button["label"]
        }

    height = _toolbar(page).bounding_box()["height"]
    before = others()
    _scroll_down_until_button(page)
    assert abs(_toolbar(page).bounding_box()["height"] - height) <= 0.5  # AC-back-to-top-011/1
    after = others()
    moved = [
        (label, before.get(label), after.get(label))
        for label in before.keys() | after.keys()
        if label not in before
        or label not in after
        or any(abs(a - b) > 0.5 for a, b in zip(before[label], after[label]))
    ]
    assert moved == []  # AC-back-to-top-011/2


def test_page_end_is_not_covered(page, api, record_property):
    record_property("wi", "AC-back-to-top-012")
    _open_long_article_as_reader(page, api)
    _scroll_to_page_end(page)
    page.wait_for_timeout(500)
    expect(_toolbar(page)).to_be_visible()
    footer = page.locator("footer").last.bounding_box()
    assert footer["y"] + footer["height"] <= _toolbar(page).bounding_box()["y"] + 1  # AC-back-to-top-012/1


# Tek satırlık alt çubuk


def _settled(page, read):
    """Yerleşim oturunca `read()` sonucu: art arda 5 okuma aynı kalana kadar en çok 10 sn bekler."""
    value, same = read(), 0
    for _ in range(100):
        page.wait_for_timeout(100)
        current = read()
        same = same + 1 if current == value else 0
        value = current
        if same == 5:
            break
    return value


def _row_count(page):
    """Çubuktaki satır sayısı; gizli `Başa dön` de yer kapladığı için sayılır."""
    boxes = _toolbar(page).locator("button, .btn").evaluate_all(
        """elements => elements
            .filter(e => e.getClientRects().length > 0)
            .map(e => e.getBoundingClientRect())
            .map(r => [r.top, r.bottom])"""
    )
    rows, bottom = 0, None
    for top, end in sorted(boxes):
        if bottom is None or top >= bottom - 0.5:
            rows, bottom = rows + 1, end
        else:
            bottom = max(bottom, end)
    return rows


def _settled_row_count(page):
    expect(_toolbar(page)).to_be_visible()
    return _settled(page, lambda: _row_count(page))


def _on_one_row(buttons):
    """Bütün butonlar dikeyde ortak bir şeridi paylaşır."""
    return max(b["y"] for b in buttons) < min(b["y"] + b["height"] for b in buttons)


def _horizontal_gaps(buttons):
    """Soldan sağa yan yana butonların arasındaki boşluklar."""
    ordered = sorted(buttons, key=lambda button: button["x"])
    return [second["x"] - first["x"] - first["width"] for first, second in zip(ordered, ordered[1:])]


def _edge_distances(page, buttons):
    """(ilk butonun çubuğun sol kenarına, `Başa dön` düğmesinin sağ kenara uzaklığı)."""
    bar = _toolbar(page).bounding_box()
    box = _button(page).bounding_box()
    left = min(button["x"] for button in buttons) - bar["x"]
    return left, bar["x"] + bar["width"] - box["x"] - box["width"]


def _other_boxes(page):
    return {
        button["label"]: [button[key] for key in ("x", "y", "width", "height")]
        for button in _toolbar_buttons(page)
        if NAME not in button["label"]
    }


def _gap_at_page_end(page):
    """Sayfanın en sonunda `footer` alt kenarı ile çubuğun üst kenarı arasındaki boşluk (px)."""
    _scroll_to_page_end(page)
    page.wait_for_timeout(500)
    # Yerleşim sayfanın boyunu değiştirmiş olabilir; en sona yeniden kaydırılır.
    _scroll_to_page_end(page)
    expect(_toolbar(page)).to_be_visible()

    def read():
        footer = page.locator("footer").last.bounding_box()
        return _toolbar(page).bounding_box()["y"] - footer["y"] - footer["height"]

    return _settled(page, read)


def test_reader_buttons_spread_on_tablet(page, api, record_property):
    record_property("wi", "AC-back-to-top-013")
    _open_long_article_as_reader(page, api, width=834, height=1112)
    before = _settled(page, lambda: _other_boxes(page))
    _scroll_down_until_button(page)
    buttons = _settled(page, lambda: _toolbar_buttons(page))
    assert len(buttons) >= 3, f"ön koşul: çubukta en az üç buton olmalı ({buttons})"
    assert _on_one_row(buttons), f"butonlar: {buttons}"  # AC-back-to-top-013/1
    gaps = _horizontal_gaps(buttons)
    assert max(gaps) - min(gaps) <= 1, f"boşluklar: {gaps}"  # AC-back-to-top-013/2
    left, right = _edge_distances(page, buttons)
    assert abs(left - right) <= 1, f"sol: {left}, sağ: {right}"  # AC-back-to-top-013/3
    box = _button(page).bounding_box()
    further = [b for b in buttons if NAME not in b["label"] and b["x"] + b["width"] > box["x"] + 0.5]
    assert further == []  # AC-back-to-top-013/4
    after = _other_boxes(page)
    moved = [
        (label, before.get(label), after.get(label))
        for label in before.keys() | after.keys()
        if label not in before
        or label not in after
        or any(abs(a - b) > 0.5 for a, b in zip(before[label], after[label]))
    ]
    assert moved == []  # AC-back-to-top-013/5


def test_visitor_buttons_spread_on_tablet(page, api, record_property):
    record_property("wi", "AC-back-to-top-014")
    _open_article(page, _create_article(api, LONG_BODY), width=768, height=1024)
    _scroll_down_until_button(page)
    buttons = _settled(page, lambda: _toolbar_buttons(page))
    assert len(buttons) >= 3, f"ön koşul: çubukta en az üç buton olmalı ({buttons})"
    assert _on_one_row(buttons), f"butonlar: {buttons}"  # AC-back-to-top-014/1
    gaps = _horizontal_gaps(buttons)
    assert max(gaps) - min(gaps) <= 1, f"boşluklar: {gaps}"  # AC-back-to-top-014/2
    left, right = _edge_distances(page, buttons)
    assert abs(left - right) <= 1, f"sol: {left}, sağ: {right}"  # AC-back-to-top-014/3


def test_button_stays_at_the_right_end_on_two_rows(page, api, record_property):
    record_property("wi", "AC-back-to-top-015")
    _open_long_article_as_reader(page, api)
    assert _settled_row_count(page) == 2, "ön koşul: çubuk iki satır olmalı"
    _scroll_down_until_button(page)
    buttons = _settled(page, lambda: _toolbar_buttons(page))
    _, right = _edge_distances(page, buttons)
    assert -0.5 <= right <= 16.5, f"sağ kenara uzaklık: {right}"  # AC-back-to-top-015/1


def test_buttons_spread_after_screen_gets_wider(page, api, record_property):
    record_property("wi", "AC-back-to-top-016")
    _open_long_article_as_reader(page, api)
    assert _settled_row_count(page) == 2, "ön koşul: çubuk iki satır olmalı"
    page.set_viewport_size({"width": 834, "height": 1112})
    _scroll_down_until_button(page)
    buttons = _settled(page, lambda: _toolbar_buttons(page))
    assert _on_one_row(buttons), f"butonlar: {buttons}"  # AC-back-to-top-016/1
    left, right = _edge_distances(page, buttons)
    assert abs(left - right) <= 1, f"sol: {left}, sağ: {right}"  # AC-back-to-top-016/2
    gap = _gap_at_page_end(page)
    assert -1 <= gap <= 2.5, f"footer ile çubuk arası: {gap}"  # AC-back-to-top-016/3


# Tek satırlık alt çubuğun üstünde fazla boşluk kalmaz

# Tarayıcının panoya yazmaya izin vermediği durum: iki kopyalama yolu da reddedilir.
_DENY_CLIPBOARD_JS = """
(() => {
    const deny = () => Promise.reject(new DOMException('Write permission denied.', 'NotAllowedError'));
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: deny, write: deny } });
    document.execCommand = () => false;
})();
"""

# `Link Kopyalandı` bildirimi: butonların dışındaki görünür yazı. Butonun kendi metni de aynıdır.
_NOTICE_JS = """
elements => elements
    .filter(e => !e.closest('button, .btn') && getComputedStyle(e).visibility !== 'hidden')
    .map(e => e.getBoundingClientRect())
    .filter(r => r.width > 2 && r.height > 2)
    .map(r => ({ y: r.y, height: r.height }))
"""


def test_page_end_touches_the_single_row_bar(page, api, record_property):
    record_property("wi", "AC-back-to-top-017")
    _open_long_article_as_reader(page, api, width=834, height=1112)
    assert _settled_row_count(page) == 1, "ön koşul: çubuk tek satır olmalı"
    gap = _gap_at_page_end(page)
    assert gap >= -1, f"footer ile çubuk arası: {gap}"  # AC-back-to-top-017/1
    assert gap <= 2.5, f"footer ile çubuk arası: {gap}"  # AC-back-to-top-017/2


def test_copy_notice_is_just_above_the_bar(page, api, record_property):
    record_property("wi", "AC-back-to-top-018")
    _open_article(page, _create_article(api, LONG_BODY), width=768, height=1024)
    assert _settled_row_count(page) == 1, "ön koşul: çubuk tek satır olmalı"
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    _toolbar(page).get_by_role("button", name="Linki Kopyala").click()

    def read():
        return page.get_by_text("Link Kopyalandı").evaluate_all(_NOTICE_JS)

    for _ in range(50):
        if read():
            break
        page.wait_for_timeout(100)
    notices = _settled(page, read)
    assert len(notices) == 1, f"ön koşul: tek bir `Link Kopyalandı` bildirimi görünmeli ({notices})"
    bottom = notices[0]["y"] + notices[0]["height"]
    top = _toolbar(page).bounding_box()["y"]
    assert bottom <= top + 0.5, f"bildirim altı: {bottom}, çubuk üstü: {top}"  # AC-back-to-top-018/1
    assert top - bottom <= 32.5, f"boşluk: {top - bottom}"  # AC-back-to-top-018/2


def test_section_link_field_is_just_above_the_bar(page, api, record_property):
    record_property("wi", "AC-back-to-top-019")
    slug = _create_article(api, f"## Kurulum\n\n{LONG_BODY}")
    page.add_init_script(_DENY_CLIPBOARD_JS)
    _open_article(page, slug, width=768, height=1024)
    assert _settled_row_count(page) == 1, "ön koşul: çubuk tek satır olmalı"
    page.get_by_role("button", name="Kurulum bölümünün linkini kopyala", exact=True).click()
    field = page.get_by_role("textbox", name="Bölüm linki", exact=True)
    expect(field).to_be_visible()
    box = _settled(page, field.bounding_box)
    bottom = box["y"] + box["height"]
    top = _toolbar(page).bounding_box()["y"]
    assert bottom <= top + 0.5, f"alanın altı: {bottom}, çubuk üstü: {top}"  # AC-back-to-top-019/1
    assert top - bottom <= 32.5, f"boşluk: {top - bottom}"  # AC-back-to-top-019/2
