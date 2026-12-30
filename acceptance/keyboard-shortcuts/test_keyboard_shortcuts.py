"""keyboard-shortcuts capability acceptance test'leri (black-box).

Kullanıcılar, makaleler, etiketler ve aranan kelimeler her testte benzersiz üretilir; testler birbirinin verisine
dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
COMMENT_INPUT = 'textarea[placeholder="Yorum yazın..."]'
HOME_PATH = re.compile(r"^https?://[^/]+/(?:[?#].*)?$")

# Odak bir yazı kartının (kartın kendisi ya da içindeki bir öğe) üstünde mi.
_FOCUS_IN_CARD_JS = "() => !!(document.activeElement && document.activeElement.closest('.article-preview'))"

# Odaktaki öğenin `outline` çerçevesi çiziliyor mu (stil, kalınlık ve saydam olmayan renk).
_HAS_OUTLINE_JS = """
el => {
    const style = getComputedStyle(el);
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    context.fillStyle = style.outlineColor;
    context.fillRect(0, 0, 1, 1);
    const alpha = context.getImageData(0, 0, 1, 1).data[3];
    return style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0 && alpha > 0;
}
"""

# Penceredeki her tuş için: tuş tek başına bir metin olarak yazılı mı ve kendi açıklaması var mı. Açıklama, yalnızca
# o tuşu içeren kapsayıcıda ya da (`dt`/`dd` gibi çiftlerde) başka tuş içermeyen hemen sonraki kardeşte aranır;
# başlık ve `Kapat` butonu açıklama sayılmaz. Sorunlu tuşları döner.
_UNDESCRIBED_KEYS_JS = """
(dialog, keys) => {
    const textNodes = root => {
        if (root.nodeType === Node.TEXT_NODE) return [root];
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        const nodes = [];
        while (walker.nextNode()) nodes.push(walker.currentNode);
        return nodes;
    };
    const texts = root => textNodes(root).map(node => node.textContent.trim()).filter(Boolean);
    const described = node => texts(node).some(text => !keys.includes(text) && /\\p{L}{2,}/u.test(text));
    const isRow = node => node !== dialog
        && !node.textContent.includes('Klavye kısayolları')
        && !texts(node).includes('Kapat');
    const hasOtherKey = (node, key) => texts(node).some(text => text !== key && keys.includes(text));
    const nextSibling = node => {
        let sibling = node.nextSibling;
        while (sibling && (sibling.nodeType === Node.COMMENT_NODE || !sibling.textContent.trim())) {
            sibling = sibling.nextSibling;
        }
        return sibling;
    };
    const belongsTo = (node, key) => isRow(node) && !hasOtherKey(node, key) && described(node);
    return keys.filter(key => !textNodes(dialog)
        .filter(node => node.textContent.trim() === key)
        .some(node => {
            let element = node.parentElement;
            while (element && isRow(element) && !hasOtherKey(element, key)) {
                const sibling = nextSibling(element);
                if (described(element) || (sibling && belongsTo(sibling, key))) return true;
                element = element.parentElement;
            }
            return false;
        }));
}
"""


# Öğenin metninin kaç ayrı satıra yayıldığı.
_TEXT_LINES_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [...range.getClientRects()].filter(r => r.width > 0.5 && r.height > 0.5);
    return new Set(rects.map(r => Math.round(r.top))).size;
}
"""

# Tuş çerçevesinin parçalarından biri açıklama metninin üstüne biniyor mu (yarım pikselden fazla kesişme).
_OVERLAPS_TEXT_JS = """
(key, description) => {
    const range = document.createRange();
    range.selectNodeContents(description);
    const texts = [...range.getClientRects()];
    return [...key.getClientRects()].some(a => texts.some(b =>
        Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0.5
        && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.5));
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
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_articles(api, count):
    """Yeni bir yazar ve makaleleri -> (username, profildeki sırayla (en yeni önce) makaleler)."""
    username, token = _register(api)
    articles = [_create_article(api, token) for _ in range(count)]
    return username, articles[::-1]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _cards(page):
    return page.locator(".article-preview")


def _link(page, index):
    return _cards(page).nth(index).locator(".preview-link")


def _search_box(page):
    return page.get_by_placeholder("Makale ara", exact=True)


def _shortcuts(page):
    return page.get_by_role("dialog", name="Klavye kısayolları")


def _delete_dialog(page):
    return page.get_by_role("dialog", name="Makale silinsin mi?")


def _focus_in_card(page):
    return page.evaluate(_FOCUS_IN_CARD_JS)


def _open_home(page, path="/"):
    page.goto(path)
    expect(_search_box(page)).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_profile(page, username, count):
    """Profil sayfasını açar ve bütün kartlar çizilene kadar bekler."""
    page.goto(f"/profile/{username}")
    expect(_cards(page)).to_have_count(count)
    page.wait_for_load_state("networkidle")


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _select_card(page, number):
    """`j` tuşuyla `number` numaralı kartı (1'den başlar) seçer."""
    for _ in range(number):
        page.keyboard.press("j")
    expect(_link(page, number - 1)).to_be_focused()


def _open_shortcuts(page):
    page.keyboard.press("?")
    expect(_shortcuts(page)).to_be_visible()


# Arama kısayolu


def test_slash_focuses_search_on_home(page, record_property):
    record_property("wi", "AC-keyboard-shortcuts-001")
    _open_home(page)
    page.keyboard.press("/")
    expect(_search_box(page)).to_be_focused()  # AC-keyboard-shortcuts-001/1
    page.wait_for_timeout(500)
    expect(_search_box(page)).to_have_value("")  # AC-keyboard-shortcuts-001/2


def test_slash_from_article_page(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-002")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")
    page.keyboard.press("/")
    expect(page).to_have_url(HOME_PATH)  # AC-keyboard-shortcuts-002/1
    expect(_search_box(page)).to_be_focused()  # AC-keyboard-shortcuts-002/2


def test_slash_from_tag_page(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-003")
    _, token = _register(api)
    tag = _unique("etiket")
    article = _create_article(api, token, tagList=[tag])
    page.goto(f"/tag/{tag}")
    expect(_cards(page).filter(has_text=article["title"])).to_be_visible()
    page.wait_for_load_state("networkidle")
    page.keyboard.press("/")
    expect(page).to_have_url(HOME_PATH)  # AC-keyboard-shortcuts-003/1
    expect(_search_box(page)).to_be_focused()  # AC-keyboard-shortcuts-003/2


def test_slash_keeps_search_text(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-004")
    word = f"kelime{uuid.uuid4().hex[:12]}"
    _, token = _register(api)
    _create_article(api, token, title=f"Baslik {word}")
    _open_home(page, f"/?q={word}")
    expect(_search_box(page)).to_have_value(word)
    expect(_search_box(page)).not_to_be_focused()
    page.keyboard.press("/")
    expect(_search_box(page)).to_be_focused()  # AC-keyboard-shortcuts-004/1
    page.wait_for_timeout(500)
    expect(_search_box(page)).to_have_value(word)  # AC-keyboard-shortcuts-004/2


# Listede yazıdan yazıya geçme


def test_j_moves_forward(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-005")
    username, _ = _author_with_articles(api, 3)
    _open_profile(page, username, 3)
    page.keyboard.press("j")
    page.keyboard.press("j")
    expect(_link(page, 1)).to_be_focused()  # AC-keyboard-shortcuts-005/1


def test_shift_k_moves_back(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-006")
    username, _ = _author_with_articles(api, 3)
    _open_profile(page, username, 3)
    _select_card(page, 2)
    page.keyboard.press("Shift+K")
    expect(_link(page, 0)).to_be_focused()  # AC-keyboard-shortcuts-006/1


def test_selection_stays_at_list_ends(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-007")
    username, _ = _author_with_articles(api, 2)
    _open_profile(page, username, 2)
    _select_card(page, 1)
    page.keyboard.press("k")
    page.wait_for_timeout(500)
    expect(_link(page, 0)).to_be_focused()  # AC-keyboard-shortcuts-007/2
    page.keyboard.press("j")
    page.keyboard.press("j")
    page.wait_for_timeout(500)
    expect(_link(page, 1)).to_be_focused()  # AC-keyboard-shortcuts-007/1


def test_j_continues_from_button_in_card(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-008")
    author, _ = _author_with_articles(api, 3)
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{author}")
    expect(_cards(page)).to_have_count(3)
    page.wait_for_load_state("networkidle")
    button = _cards(page).nth(1).locator("button.btn-primary, button.btn-outline-primary")
    button.focus()
    expect(button).to_be_focused()
    page.keyboard.press("j")
    expect(_link(page, 2)).to_be_focused()  # AC-keyboard-shortcuts-008/1


def test_selected_card_scrolls_into_view(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-009")
    page.set_viewport_size({"width": 1280, "height": 600})
    username, articles = _author_with_articles(api, 8)
    _open_profile(page, username, 8)
    title = _cards(page).nth(7).get_by_text(articles[7]["title"], exact=True)
    expect(title).not_to_be_in_viewport()
    for _ in range(8):
        page.keyboard.press("j")
    expect(title).to_be_in_viewport()  # AC-keyboard-shortcuts-009/1
    expect(_link(page, 7)).to_be_focused()
    assert _link(page, 7).evaluate(_HAS_OUTLINE_JS)  # AC-keyboard-shortcuts-009/2


# Seçili yazıyı açma


def test_enter_opens_selected_article(page, api, base_url, record_property):
    record_property("wi", "AC-keyboard-shortcuts-010")
    username, articles = _author_with_articles(api, 3)
    _open_profile(page, username, 3)
    _select_card(page, 2)
    page.keyboard.press("Enter")
    expect(page).to_have_url(_url(base_url, f"/article/{articles[1]['slug']}"))  # AC-keyboard-shortcuts-010/1


# Kısayolların listesi


def test_question_mark_shows_shortcut_list(page, record_property):
    record_property("wi", "AC-keyboard-shortcuts-011")
    _open_home(page)
    page.keyboard.press("?")
    expect(_shortcuts(page)).to_be_visible()  # AC-keyboard-shortcuts-011/1
    keys = ["/", "j", "k", "Enter", "?", "Esc"]
    assert _shortcuts(page).evaluate(_UNDESCRIBED_KEYS_JS, keys) == []  # AC-keyboard-shortcuts-011/2


def test_escape_closes_list_and_keeps_selection(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-012")
    username, _ = _author_with_articles(api, 2)
    _open_profile(page, username, 2)
    _select_card(page, 1)
    _open_shortcuts(page)
    page.keyboard.press("Escape")
    expect(_shortcuts(page)).to_be_hidden()  # AC-keyboard-shortcuts-012/1
    expect(_link(page, 0)).to_be_focused()  # AC-keyboard-shortcuts-012/2


def test_close_button_closes_list(page, record_property):
    record_property("wi", "AC-keyboard-shortcuts-013")
    _open_home(page)
    _open_shortcuts(page)
    _shortcuts(page).get_by_role("button", name="Kapat", exact=True).click()
    expect(_shortcuts(page)).to_be_hidden()  # AC-keyboard-shortcuts-013/1


def test_other_shortcuts_ignored_while_list_is_open(page, api, base_url, record_property):
    record_property("wi", "AC-keyboard-shortcuts-014")
    username, _ = _author_with_articles(api, 2)
    _open_profile(page, username, 2)
    _open_shortcuts(page)
    page.keyboard.press("j")
    page.keyboard.press("/")
    page.wait_for_timeout(1000)
    expect(page).to_have_url(_url(base_url, f"/profile/{username}"))  # AC-keyboard-shortcuts-014/1
    expect(_shortcuts(page)).to_be_visible()  # AC-keyboard-shortcuts-014/2
    page.keyboard.press("Escape")
    expect(_shortcuts(page)).to_be_hidden()
    page.wait_for_timeout(500)
    assert not _focus_in_card(page)  # AC-keyboard-shortcuts-014/3


def test_enter_key_name_is_not_split(page, record_property):
    record_property("wi", "AC-keyboard-shortcuts-019")
    lines, pieces, overlaps = {}, {}, {}
    for width, height in ((1280, 720), (360, 740)):
        page.set_viewport_size({"width": width, "height": height})
        _open_home(page)
        _open_shortcuts(page)
        key = _shortcuts(page).get_by_text("Enter", exact=True)
        description = _shortcuts(page).get_by_text("Seçili yazıyı aç", exact=True)
        expect(key).to_be_visible()
        expect(description).to_be_visible()
        lines[width] = key.evaluate(_TEXT_LINES_JS)
        pieces[width] = key.evaluate("el => el.getClientRects().length")
        overlaps[width] = key.evaluate(_OVERLAPS_TEXT_JS, description.element_handle())
    assert lines == {1280: 1, 360: 1}  # AC-keyboard-shortcuts-019/1
    assert pieces == {1280: 1, 360: 1}  # AC-keyboard-shortcuts-019/2
    assert overlaps == {1280: False, 360: False}  # AC-keyboard-shortcuts-019/3


# Yazı yazarken kısayollar çalışmaz


def test_keys_are_typed_in_search_box(page, record_property):
    record_property("wi", "AC-keyboard-shortcuts-015")
    _open_home(page)
    _search_box(page).click()
    expect(_search_box(page)).to_be_focused()
    expect(_search_box(page)).to_have_value("")
    for key in ("j", "k", "/", "?"):
        page.keyboard.press(key)
    page.wait_for_timeout(1000)
    expect(_search_box(page)).to_have_value("jk/?")  # AC-keyboard-shortcuts-015/1
    expect(_shortcuts(page)).to_be_hidden()  # AC-keyboard-shortcuts-015/2
    expect(_search_box(page)).to_be_focused()  # AC-keyboard-shortcuts-015/3


def test_keys_are_typed_in_comment_box(page, api, base_url, record_property):
    record_property("wi", "AC-keyboard-shortcuts-016")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    comment = page.locator(COMMENT_INPUT)
    comment.click()
    expect(comment).to_be_focused()
    for key in ("/", "?", "j", "k"):
        page.keyboard.press(key)
    page.wait_for_timeout(1000)
    expect(comment).to_have_value("/?jk")  # AC-keyboard-shortcuts-016/1
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-keyboard-shortcuts-016/2
    expect(_shortcuts(page)).to_be_hidden()  # AC-keyboard-shortcuts-016/3


def test_control_j_is_not_a_shortcut(page, api, record_property):
    record_property("wi", "AC-keyboard-shortcuts-017")
    username, _ = _author_with_articles(api, 2)
    _open_profile(page, username, 2)
    assert not _focus_in_card(page), "ön koşul: odak bir kartta"
    page.keyboard.press("Control+j")
    page.wait_for_timeout(500)
    assert not _focus_in_card(page)  # AC-keyboard-shortcuts-017/1


# Açık pencerede kısayollar çalışmaz


def test_shortcuts_ignored_while_delete_dialog_is_open(page, api, base_url, record_property):
    record_property("wi", "AC-keyboard-shortcuts-018")
    username, token = _register(api)
    article = _create_article(api, token)
    _open_as(page, username, token, f"/article/{article['slug']}")
    page.get_by_role("button", name="Diğer işlemler").click()
    page.get_by_role("button", name="Makaleyi Sil").click()
    expect(_delete_dialog(page)).to_be_visible()
    page.keyboard.press("/")
    page.keyboard.press("?")
    page.wait_for_timeout(1000)
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-keyboard-shortcuts-018/1
    expect(_delete_dialog(page)).to_be_visible()  # AC-keyboard-shortcuts-018/2
    expect(_shortcuts(page)).to_be_hidden()  # AC-keyboard-shortcuts-018/3
