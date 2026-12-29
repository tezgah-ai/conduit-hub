"""image-zoom capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir. Gövde resimleri, boyutu bilinen SVG'ler olarak
`page.route` ile sunulur; böylece test dış bir resim adresine dayanmaz.
"""
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PARAGRAPH = "Kanallar birbirine bağlanır ve su yolunu bulur. " * 12
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}

# Resmin ekranda çizilen alanı (px): kenarlık, iç boşluk ve `object-fit` hesaba katılır.
_DRAWN_RECT_JS = """
img => {
    const box = img.getBoundingClientRect();
    const style = getComputedStyle(img);
    const px = name => parseFloat(style[name]) || 0;
    let x = box.x + px('borderLeftWidth') + px('paddingLeft');
    let y = box.y + px('borderTopWidth') + px('paddingTop');
    let width = box.width - px('borderLeftWidth') - px('borderRightWidth') - px('paddingLeft') - px('paddingRight');
    let height = box.height - px('borderTopWidth') - px('borderBottomWidth') - px('paddingTop') - px('paddingBottom');
    const fit = style.objectFit;
    if (['contain', 'scale-down', 'none'].includes(fit)) {
        let scale = Math.min(width / img.naturalWidth, height / img.naturalHeight);
        if (fit === 'none') scale = 1;
        if (fit === 'scale-down') scale = Math.min(1, scale);
        const drawnWidth = img.naturalWidth * scale;
        const drawnHeight = img.naturalHeight * scale;
        const [left, top] = style.objectPosition.split(' ');
        const offset = (value, free) => value.endsWith('%') ? free * parseFloat(value) / 100 : parseFloat(value);
        x += offset(left, width - drawnWidth);
        y += offset(top, height - drawnHeight);
        width = drawnWidth;
        height = drawnHeight;
    }
    return { x, y, width, height };
}
"""


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, body):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": body}
    status, response = api.post("/api/articles", {"article": fields}, token=_register(api))
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {response})"
    return response["article"]


def _image(page, width, height):
    """Verilen boyutta bir resim sunar -> resmin adresi."""
    path = f"/{_unique('resim')}.svg"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="#2a7"/></svg>'
    )
    page.route(f"**{path}", lambda route: route.fulfill(status=200, content_type="image/svg+xml", body=svg))
    return path


def _body_image(page, index=0):
    return page.locator(".article-content img").nth(index)


def _open_article(page, article, width, index=0):
    """Makale sayfasını açar ve gövde resmi yüklenene kadar bekler -> resim."""
    page.goto(f"/article/{article['slug']}")
    image = _body_image(page, index)
    expect(image).to_be_visible()
    expect(image).to_have_js_property("naturalWidth", width)
    page.wait_for_load_state("networkidle")
    return image


def _open_simple_article(page, api, width=800, height=400, alt="Harita"):
    """Tek resimli bir makale oluşturup açar -> (makale, resim)."""
    page.set_viewport_size(DESKTOP)
    article = _create_article(api, f"{PARAGRAPH}\n\n![{alt}]({_image(page, width, height)})\n\n{PARAGRAPH}")
    return article, _open_article(page, article, width)


def _dialog(page):
    return page.get_by_role("dialog")


def _close_button(page):
    return _dialog(page).get_by_role("button", name="Kapat", exact=True)


def _image_button(page, name):
    return page.locator(".article-content").get_by_role("button", name=name, exact=True)


def _open_dialog(page, image):
    """Resme tıklar ve pencere açılana kadar bekler."""
    image.click()
    expect(_dialog(page)).to_be_visible()


def _drawn_rect(page, width):
    """Penceredeki resim yüklenip yerleştikten sonra ekranda çizilen alanı."""
    image = _dialog(page).locator("img")
    expect(image).to_be_visible()
    expect(image).to_have_js_property("naturalWidth", width)
    page.wait_for_timeout(500)
    return image.evaluate(_DRAWN_RECT_JS)


def _inside(rect, viewport):
    return (
        rect["x"] >= -0.5
        and rect["y"] >= -0.5
        and rect["x"] + rect["width"] <= viewport["width"] + 0.5
        and rect["y"] + rect["height"] <= viewport["height"] + 0.5
    )


def _contains(rect, x, y):
    return rect["x"] <= x <= rect["x"] + rect["width"] and rect["y"] <= y <= rect["y"] + rect["height"]


def _point_outside(page, image_rect, viewport):
    """Ekranda, resmin ve `Kapat` butonunun dışında kalan bir nokta."""
    close = _close_button(page)
    taken = [image_rect] + ([close.bounding_box()] if close.is_visible() else [])
    middle_x, middle_y = viewport["width"] / 2, viewport["height"] / 2
    candidates = [
        (image_rect["x"] / 2, middle_y),
        (middle_x, (image_rect["y"] + image_rect["height"] + viewport["height"]) / 2),
        (middle_x, image_rect["y"] / 2),
        (10, viewport["height"] - 10),
    ]
    for x, y in candidates:
        inside_screen = 1 <= x < viewport["width"] and 1 <= y < viewport["height"]
        if inside_screen and not any(_contains(rect, x, y) for rect in taken):
            return x, y
    raise AssertionError(f"resmin dışında boş bir nokta yok: {taken}")


def _scroll_y(page):
    return page.evaluate("() => window.scrollY")


def test_click_opens_full_screen_dialog(page, api, record_property):
    record_property("wi", "AC-image-zoom-001")
    _, image = _open_simple_article(page, api, 1600, 1200)
    source = image.evaluate("img => img.src")
    image.click()
    dialog = _dialog(page)
    expect(dialog).to_be_visible()
    page.wait_for_timeout(500)
    box = dialog.bounding_box()
    assert box["x"] <= 0.5 and box["y"] <= 0.5 and box["x"] + box["width"] >= DESKTOP["width"] - 0.5 and box["y"] + box["height"] >= DESKTOP["height"] - 0.5, box  # AC-image-zoom-001/1
    large = dialog.locator("img")
    assert large.evaluate("img => img.src") == source  # AC-image-zoom-001/2
    expect(large).to_have_attribute("alt", "Harita")  # AC-image-zoom-001/3


def test_large_image_fits_screen(page, api, record_property):
    record_property("wi", "AC-image-zoom-002")
    _, image = _open_simple_article(page, api, 1600, 1200)
    _open_dialog(page, image)
    rect = _drawn_rect(page, 1600)
    assert _inside(rect, DESKTOP), rect  # AC-image-zoom-002/1
    assert rect["height"] >= 599.5, rect  # AC-image-zoom-002/2
    assert abs(rect["width"] / rect["height"] - 4 / 3) < 0.01, rect  # AC-image-zoom-002/3


def test_small_image_keeps_natural_size(page, api, record_property):
    record_property("wi", "AC-image-zoom-012")
    _, image = _open_simple_article(page, api, 200, 100)
    _open_dialog(page, image)
    rect = _drawn_rect(page, 200)
    assert abs(rect["width"] - 200) <= 0.5 and abs(rect["height"] - 100) <= 0.5, rect  # AC-image-zoom-012/1


def test_escape_closes_and_returns_focus(page, api, record_property):
    record_property("wi", "AC-image-zoom-003")
    page.set_viewport_size(DESKTOP)
    first, second = _image(page, 800, 400), _image(page, 600, 300)
    article = _create_article(api, f"![Kanal]({first})\n\n{PARAGRAPH}\n\n![Harita]({second})\n\n{PARAGRAPH}")
    image = _open_article(page, article, 600, index=1)
    _open_dialog(page, image)
    page.keyboard.press("Escape")
    expect(_dialog(page)).to_be_hidden()  # AC-image-zoom-003/1
    expect(_image_button(page, "Resmi büyüt: Harita")).to_be_focused()  # AC-image-zoom-003/2


def test_click_outside_image_closes(page, api, record_property):
    record_property("wi", "AC-image-zoom-004")
    article, image = _open_simple_article(page, api, 200, 100)
    address = page.url.split("/article/")[0] + f"/article/{article['slug']}"
    _open_dialog(page, image)
    page.mouse.click(*_point_outside(page, _drawn_rect(page, 200), DESKTOP))
    expect(_dialog(page)).to_be_hidden()  # AC-image-zoom-004/1
    page.wait_for_timeout(500)
    expect(page).to_have_url(address)  # AC-image-zoom-004/2


def test_click_on_image_keeps_dialog(page, api, record_property):
    record_property("wi", "AC-image-zoom-005")
    _, image = _open_simple_article(page, api)
    _open_dialog(page, image)
    rect = _drawn_rect(page, 800)
    page.mouse.click(rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2)
    page.wait_for_timeout(500)
    expect(_dialog(page)).to_be_visible()  # AC-image-zoom-005/1


def test_close_button_closes(page, api, record_property):
    record_property("wi", "AC-image-zoom-006")
    _, image = _open_simple_article(page, api)
    _open_dialog(page, image)
    _close_button(page).click()
    expect(_dialog(page)).to_be_hidden()  # AC-image-zoom-006/1


def test_background_page_does_not_scroll(page, api, record_property):
    record_property("wi", "AC-image-zoom-010")
    page.set_viewport_size(DESKTOP)
    half = "\n\n".join([PARAGRAPH] * 20)
    article = _create_article(api, f"{half}\n\n![Harita]({_image(page, 800, 400)})\n\n{half}")
    image = _open_article(page, article, 800)
    image.evaluate("img => img.scrollIntoView({ block: 'center', behavior: 'instant' })")
    page.wait_for_timeout(500)
    before = _scroll_y(page)
    assert before > 0, "ön koşul: sayfa resme kaydırılamadı"
    _open_dialog(page, image)
    page.mouse.move(DESKTOP["width"] / 2, DESKTOP["height"] / 2)
    page.mouse.wheel(0, 600)
    page.wait_for_timeout(500)
    page.keyboard.press("Escape")
    expect(_dialog(page)).to_be_hidden()
    page.wait_for_timeout(500)
    assert _scroll_y(page) == before  # AC-image-zoom-010/1


def test_enter_opens_dialog(page, api, record_property):
    record_property("wi", "AC-image-zoom-007")
    _open_simple_article(page, api)
    button = _image_button(page, "Resmi büyüt: Harita")
    expect(button).to_be_visible()
    for _ in range(100):
        page.keyboard.press("Tab")
        if button.evaluate("element => element === document.activeElement"):
            break
    expect(button).to_be_focused()
    page.keyboard.press("Enter")
    expect(_dialog(page)).to_be_visible()  # AC-image-zoom-007/1
    expect(_close_button(page)).to_be_focused()  # AC-image-zoom-007/2


def test_space_opens_dialog_without_scrolling(page, api, record_property):
    record_property("wi", "AC-image-zoom-008")
    page.set_viewport_size(DESKTOP)
    rest = "\n\n".join([PARAGRAPH] * 20)
    article = _create_article(api, f"{PARAGRAPH}\n\n![Harita]({_image(page, 800, 400)})\n\n{rest}")
    _open_article(page, article, 800)
    button = _image_button(page, "Resmi büyüt: Harita")
    button.focus()
    expect(button).to_be_focused()
    page.wait_for_timeout(500)
    before = _scroll_y(page)
    page.keyboard.press("Space")
    expect(_dialog(page)).to_be_visible()  # AC-image-zoom-008/1
    page.wait_for_timeout(500)
    assert _scroll_y(page) == before  # AC-image-zoom-008/2


def test_image_without_alt_is_button(page, api, record_property):
    record_property("wi", "AC-image-zoom-013")
    _open_simple_article(page, api, alt="")
    # Düğme resmin kendisi ya da resmi saran bir öğe olabilir.
    image_buttons = page.locator(".article-content").locator("img, :has(img)").and_(
        page.get_by_role("button", name="Resmi büyüt", exact=True)
    )
    expect(image_buttons).to_have_count(1)  # AC-image-zoom-013/1


def test_tap_opens_and_closes_on_phone(page, api, base_url, record_property):
    record_property("wi", "AC-image-zoom-009")
    context = page.context.browser.new_context(base_url=base_url, viewport=PHONE, has_touch=True, is_mobile=True)
    try:
        phone = context.new_page()
        article = _create_article(api, f"{PARAGRAPH}\n\n![Harita]({_image(phone, 1200, 600)})\n\n{PARAGRAPH}")
        image = _open_article(phone, article, 1200)
        image.tap()
        expect(_dialog(phone)).to_be_visible()
        rect = _drawn_rect(phone, 1200)
        assert abs(rect["width"] - PHONE["width"]) <= 1 and _inside(rect, PHONE), rect  # AC-image-zoom-009/1
        close = _close_button(phone)
        expect(close).to_be_visible()
        assert _inside(close.bounding_box(), PHONE), close.bounding_box()  # AC-image-zoom-009/2
        phone.touchscreen.tap(*_point_outside(phone, rect, PHONE))
        expect(_dialog(phone)).to_be_hidden()  # AC-image-zoom-009/3
    finally:
        context.close()


def test_linked_image_follows_link(page, api, base_url, record_property):
    record_property("wi", "AC-image-zoom-011")
    page.set_viewport_size(DESKTOP)
    article = _create_article(api, f"{PARAGRAPH}\n\n[![Harita]({_image(page, 800, 400)})](/)\n\n{PARAGRAPH}")
    _open_article(page, article, 800).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/")  # AC-image-zoom-011/1
    page.wait_for_load_state("networkidle")
    expect(_dialog(page)).to_have_count(0)  # AC-image-zoom-011/2
