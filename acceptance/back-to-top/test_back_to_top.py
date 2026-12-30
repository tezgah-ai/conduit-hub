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


def _open_long_article_as_reader(page, api):
    """Yazar olmayan oturumlu kullanıcı uzun makaleyi 360x740 px görünümde açar."""
    slug = _create_article(api, LONG_BODY)
    username, token = _register(api)
    page.set_viewport_size({"width": 360, "height": 740})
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
