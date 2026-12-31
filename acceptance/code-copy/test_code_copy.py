"""code-copy capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Pano, tarayıcının gerçek Clipboard API'siyle okunur.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
# Kopyalamadan önce panoya yazılır; böylece panonun gerçekten değiştiği anlaşılır.
SENTINEL = "pano-henuz-degismedi"
# Düğmenin yazısı değiştiğinde de aynı öğeyi bulur.
BUTTON_TEXTS = re.compile(r"^\s*(Kopyala|Kopyalandı|Kopyalanamadı)\s*$")
COPY_TEXT = re.compile(r"^\s*Kopyala\s*$")
MIN_CONTRAST = 4.5
PHONE = {"width": 360, "height": 740}
CORNER_DISTANCE = 24  # düğmenin kutunun üst ve sağ kenarına en çok uzaklığı (px)

FIRST_CODE = "echo birinci"
SECOND_CODE = "echo ikinci\n    echo girintili"
TWO_BLOCKS = f"İlk paragraf.\n\n```\n{FIRST_CODE}\n```\n\nAra paragraf.\n\n```\n{SECOND_CODE}\n```"
ONE_BLOCK = f"İlk paragraf.\n\n```\n{FIRST_CODE}\n```"
LONG_LINE = "const jacobian = 1; " * 15  # 300 karakter
LONG_BLOCK = f"```\n{LONG_LINE}\nconst kisa = 2;\n```"

# Metnin rengini ve öğenin görünen zeminini, ata zeminlerini sırayla boyayarak okur.
_COLORS_JS = """
element => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = color => {
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    // Yazıyı taşıyan en içteki öğe.
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node && !node.textContent.trim()) node = walker.nextNode();
    const label = node ? node.parentElement : element;
    const chain = [];
    for (let item = label; item; item = item.parentElement) chain.unshift(item);
    paint('#ffffff');
    for (const item of chain) paint(getComputedStyle(item).backgroundColor);
    const background = pixel();
    paint(getComputedStyle(label).color);
    return { background, color: pixel() };
}
"""

# `pre code` yazısının, `pre` kutusunun içinde kalan (görünen) satır dikdörtgenleri.
_VISIBLE_CODE_RECTS_JS = """
pre => {
    const box = pre.getBoundingClientRect();
    const range = document.createRange();
    range.selectNodeContents(pre.querySelector('code'));
    return Array.from(range.getClientRects())
        .map(r => ({
            left: Math.max(r.left, box.left), right: Math.min(r.right, box.right),
            top: Math.max(r.top, box.top), bottom: Math.min(r.bottom, box.bottom),
        }))
        .filter(r => r.right - r.left > 0.5 && r.bottom - r.top > 0.5);
}
"""

# `root` içinde yazısı tam olarak `text` olan bir metin düğümü ekranda gerçekten çiziliyor mu.
# Yalnızca ekran okuyucuya ayrılmış (1 px'e kırpılmış, `clip`li, saydam) yazı çizilmiş sayılmaz.
_TEXT_DRAWN_JS = """
(root, text) => {
    const hides = element => {
        const style = getComputedStyle(element);
        const box = element.getBoundingClientRect();
        const clipsContent = style.display !== 'contents' && style.overflow !== 'visible';
        return (clipsContent && (box.width <= 1 || box.height <= 1))
            || style.clip !== 'auto' || style.clipPath !== 'none' || Number(style.opacity) === 0;
    };
    const drawn = node => {
        const holder = node.parentElement;
        if (getComputedStyle(holder).visibility !== 'visible') return false;
        for (let item = holder; item; item = item.parentElement) {
            if (hides(item)) return false;
        }
        const range = document.createRange();
        range.selectNodeContents(node);
        const rects = Array.from(range.getClientRects()).filter(r => r.width > 1 && r.height > 1);
        // Yazı, `root` bir düğmeyse düğmenin, değilse kendisini taşıyan öğenin kutusunda kalmalı.
        const box = (root.matches('button') ? root : holder).getBoundingClientRect();
        const slack = 2;  // satır yüksekliği yazı yüksekliğinden küçük olabilir
        return rects.length > 0 && rects.every(r =>
            r.left >= box.left - slack && r.right <= box.right + slack
            && r.top >= box.top - slack && r.bottom <= box.bottom + slack
            && r.right > 0 && r.left < document.documentElement.clientWidth
            && r.bottom + window.scrollY > 0);
    };
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (node.textContent.trim() === text && drawn(node)) return true;
    }
    return false;
}
"""

# Panoya yazmayı reddeden tarayıcı.
_REJECT_CLIPBOARD_JS = """
(() => {
    const reject = () => Promise.reject(new DOMException('Write permission denied.', 'NotAllowedError'));
    Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: { writeText: reject, write: reject },
    });
    document.execCommand = () => false;
})();
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, body, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": body}
    fields.update(overrides)
    status, response = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {response})"
    return response["article"]


# Tarayıcı yardımcıları


def _eventually(page, read, done):
    """Gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_article(page, api, body):
    """Yayımlanmış bir makale oluşturur ve sayfasını oturumsuz açar."""
    article = _create_article(api, _register(api), body)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    return article


def _open_as(page, token, slug):
    """Token'ı localStorage'a yazıp makale sayfasını açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()
    _wait_for_article(page)


def _buttons(page):
    """Gövdedeki kopyalama düğmeleri, sayfadaki sırayla."""
    return page.locator(".article-content button").filter(has_text=BUTTON_TEXTS)


def _is_drawn(page, root, text):
    """`root` içinde `text` yazısı ekranda çizilene kadar en çok 5 sn bekler."""
    return _eventually(page, lambda: root.evaluate(_TEXT_DRAWN_JS, text), bool)


def _prepare_clipboard(page):
    """Panoya izin verir ve işaret metni yazar."""
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("text => navigator.clipboard.writeText(text)", SENTINEL)


def _clipboard_text(page):
    """Pano değişene kadar en çok 5 saniye bekler ve panodaki metni döndürür."""
    return _eventually(
        page,
        lambda: page.evaluate("() => navigator.clipboard.readText()"),
        lambda text: text != SENTINEL,
    )


def _tab_to(page, locator):
    """Klavyeyle (`Tab`) öğeye odaklanır."""
    for _ in range(80):
        page.keyboard.press("Tab")
        if _is_focused(locator):
            return
    raise AssertionError("ön koşul: düğmeye klavyeyle odaklanılamadı")


def _is_focused(locator):
    return locator.evaluate("el => el === document.activeElement")


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(button):
    colors = button.evaluate(_COLORS_JS)
    low, high = sorted((_luminance(colors["color"]), _luminance(colors["background"])))
    return (high + 0.05) / (low + 0.05)


def _in_top_right_corner(button, block):
    """Düğme kutusu, kod bloğu kutusunun içinde ve sağ üst köşesine yakın mı."""
    top = button["y"] - block["y"]
    right = (block["x"] + block["width"]) - (button["x"] + button["width"])
    in_right_half = button["x"] >= block["x"] + block["width"] / 2
    return -1 <= top <= CORNER_DISTANCE and -1 <= right <= CORNER_DISTANCE and in_right_half


def _overlaps(box, rect):
    horizontal = min(box["x"] + box["width"], rect["right"]) - max(box["x"], rect["left"])
    vertical = min(box["y"] + box["height"], rect["bottom"]) - max(box["y"], rect["top"])
    return horizontal > 0.5 and vertical > 0.5


# Kod bloğunda Kopyala düğmesi


def test_every_code_block_has_button_in_corner(page, api, record_property):
    record_property("wi", "AC-code-copy-001")
    _open_article(page, api, TWO_BLOCKS)
    content = page.locator(".article-content")
    buttons = content.get_by_role("button", name="Kopyala", exact=True).filter(has_text=COPY_TEXT)
    expect(buttons).to_have_count(2)
    drawn = [_is_drawn(page, buttons.nth(index), "Kopyala") for index in range(2)]
    assert drawn == [True, True]  # AC-code-copy-001/1
    blocks = content.locator("pre")
    expect(blocks).to_have_count(2)
    corners = [
        _in_top_right_corner(buttons.nth(index).bounding_box(), blocks.nth(index).bounding_box())
        for index in range(2)
    ]
    assert corners == [True, True]  # AC-code-copy-001/2


def test_no_button_for_inline_code_or_empty_block(page, api, record_property):
    record_property("wi", "AC-code-copy-002")
    _open_article(page, api, "Paragrafta `satır içi` kod vardır.\n\n```\n```")
    expect(page.locator(".article-content p code")).to_be_visible()
    expect(page.locator(".article-content pre")).to_have_count(1)
    page.wait_for_timeout(500)  # geç eklenen bir düğme de yakalansın
    expect(page.get_by_role("button", name="Kopyala", exact=True)).to_have_count(0)  # AC-code-copy-002/1


def test_author_copies_from_own_draft(page, api, record_property):
    record_property("wi", "AC-code-copy-003")
    token = _register(api)
    draft = _create_article(api, token, "```\necho taslak\n```", draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _open_as(page, token, draft["slug"])
    button = _buttons(page)
    expect(button).to_be_visible()
    _prepare_clipboard(page)
    button.click()
    assert _clipboard_text(page) == "echo taslak"  # AC-code-copy-003/1


# Kodun tamamı kopyalanır


def test_multiline_code_is_copied_verbatim(page, api, record_property):
    record_property("wi", "AC-code-copy-004")
    code = "\n".join(
        [
            "def jacobian(x):",
            "    if x:",
            "        return x",
            "",
            "a" * 300,
            '<b> && "x"',
        ]
    )
    _open_article(page, api, f"```\n{FIRST_CODE}\n```\n\n```\n{code}\n```")
    expect(_buttons(page)).to_have_count(2)
    _prepare_clipboard(page)
    _buttons(page).nth(1).click()
    copied = _clipboard_text(page)
    assert copied == code  # AC-code-copy-004/1
    assert not copied.endswith("\n")  # AC-code-copy-004/2


# Kopyalandığı belli olur


def test_pressed_button_shows_copied(page, api, record_property):
    record_property("wi", "AC-code-copy-005")
    _open_article(page, api, TWO_BLOCKS)
    expect(_buttons(page)).to_have_count(2)
    first, second = _buttons(page).nth(0), _buttons(page).nth(1)
    _prepare_clipboard(page)
    first.click()
    expect(first).to_have_text("Kopyalandı")
    assert _is_drawn(page, first, "Kopyalandı")  # AC-code-copy-005/1
    expect(second).to_have_text("Kopyala")
    assert _is_drawn(page, second, "Kopyala")  # AC-code-copy-005/2
    expect(first).to_have_text("Kopyala", timeout=5000)
    assert _is_drawn(page, first, "Kopyala")  # AC-code-copy-005/3


def test_button_text_is_readable_in_both_themes(page, api, record_property):
    record_property("wi", "AC-code-copy-006")
    article = _create_article(api, _register(api), ONE_BLOCK)
    page.goto("/")
    contrasts = {}
    for theme in ("light", "dark"):
        page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
        page.goto(f"/article/{article['slug']}")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        _wait_for_article(page)
        button = _buttons(page)
        expect(button).to_be_visible()
        contrasts[theme] = _eventually(page, lambda: _contrast(button), lambda value: value >= MIN_CONTRAST)
    assert all(value >= MIN_CONTRAST for value in contrasts.values()), contrasts  # AC-code-copy-006/1


# Panoya yazılamazsa kod seçilir


def test_code_is_selected_when_clipboard_rejects(page, api, record_property):
    record_property("wi", "AC-code-copy-007")
    code = "echo bir\n    echo iki\n\necho dört"
    page.add_init_script(_REJECT_CLIPBOARD_JS)
    _open_article(page, api, f"Önceki paragraf.\n\n```\n{code}\n```\n\nSonraki paragraf.")
    button = _buttons(page)
    expect(button).to_be_visible()
    button.click()
    assert _is_drawn(page, page.locator("body"), "Kopyalanamadı")  # AC-code-copy-007/1
    selected = _eventually(
        page,
        lambda: re.sub(r"\n$", "", page.evaluate("() => window.getSelection().toString()")),
        lambda text: text == code,
    )
    assert selected == code  # AC-code-copy-007/2
    expect(page.get_by_text("Kopyalandı", exact=True).locator("visible=true")).to_have_count(0)  # AC-code-copy-007/3


# Düğme klavyeyle basılır


def test_enter_and_space_copy(page, api, record_property):
    record_property("wi", "AC-code-copy-008")
    _open_article(page, api, TWO_BLOCKS)
    expect(_buttons(page)).to_have_count(2)
    first, second = _buttons(page).nth(0), _buttons(page).nth(1)
    _prepare_clipboard(page)
    _tab_to(page, first)
    page.keyboard.press("Enter")
    assert _clipboard_text(page) == FIRST_CODE  # AC-code-copy-008/1
    _tab_to(page, second)
    _prepare_clipboard(page)
    page.keyboard.press("Space")
    assert _clipboard_text(page) == SECOND_CODE  # AC-code-copy-008/2
    expect(second).to_have_text("Kopyalandı")
    assert _is_focused(second)  # AC-code-copy-008/3


# Düğme kodu örtmez


def test_button_does_not_cover_code_on_phone(page, api, record_property):
    record_property("wi", "AC-code-copy-009")
    page.set_viewport_size(PHONE)
    _open_article(page, api, LONG_BLOCK)
    button = _buttons(page)
    expect(button).to_be_visible()
    box = button.bounding_box()
    rects = page.locator(".article-content pre").evaluate(_VISIBLE_CODE_RECTS_JS)
    assert rects, "ön koşul: görünen kod yazısı bulunamadı"
    assert not [rect for rect in rects if _overlaps(box, rect)]  # AC-code-copy-009/1
    assert box["x"] >= 0 and box["x"] + box["width"] <= PHONE["width"]  # AC-code-copy-009/2
    assert page.evaluate("() => document.documentElement.scrollWidth") <= PHONE["width"]  # AC-code-copy-009/3


def test_button_stays_when_code_scrolls(page, api, record_property):
    record_property("wi", "AC-code-copy-010")
    page.set_viewport_size(PHONE)
    _open_article(page, api, LONG_BLOCK)
    button = _buttons(page)
    expect(button).to_be_visible()
    before = button.bounding_box()
    scrolled = page.locator(".article-content pre").evaluate(
        """el => new Promise(resolve => {
            el.scrollLeft = el.scrollWidth;
            requestAnimationFrame(() => requestAnimationFrame(() => resolve(el.scrollLeft)));
        })"""
    )
    assert scrolled > 0, "ön koşul: kod bloğu yana kaymadı"
    after = button.bounding_box()
    assert (after["x"], after["y"]) == (before["x"], before["y"])  # AC-code-copy-010/1


# Düğme gövde metnine karışmaz


def test_saved_sentence_has_code_without_button_text(page, api, record_property):
    record_property("wi", "AC-code-copy-011")
    first, last = "Kurulum komutu aşağıdadır.", "Ardından sayfayı yenileyin."
    article = _create_article(api, _register(api), f"{first}\n\n```\nnpm run build\n```\n\n{last}")
    _open_as(page, _register(api), article["slug"])
    # Ön koşul: düğme sayfaya eklenmiş olmalı; yoksa "içermez" satırı boş yere geçerdi.
    expect(_buttons(page)).to_be_visible()
    paragraphs = page.locator(".article-content p")
    start = paragraphs.filter(has_text=first).element_handle()
    end = paragraphs.filter(has_text=last).element_handle()
    page.evaluate(
        """([start, end]) => {
            window.getSelection().removeAllRanges();
            window.getSelection().setBaseAndExtent(start, 0, end, end.childNodes.length);
            end.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
            end.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
        }""",
        [start, end],
    )
    save = page.get_by_role("button", name="Sakla", exact=True)
    expect(save).to_be_visible()
    with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/highlights")):
        save.click()
    item = page.locator(".article-highlights").get_by_role("listitem").filter(has_text=first)
    expect(item).to_be_visible()
    expect(item).to_contain_text("npm run build")  # AC-code-copy-011/1
    expect(item).not_to_contain_text("Kopyala")  # AC-code-copy-011/2


def test_button_is_not_printed(page, api, record_property):
    record_property("wi", "AC-code-copy-012")
    _open_article(page, api, ONE_BLOCK)
    button = _buttons(page)
    expect(button).to_be_visible()
    page.emulate_media(media="print")
    expect(button).to_be_hidden()  # AC-code-copy-012/1
    expect(page.locator(".article-content pre code")).to_be_visible()  # AC-code-copy-012/2
