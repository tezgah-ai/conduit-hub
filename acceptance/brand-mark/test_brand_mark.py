"""brand-mark capability acceptance test'leri (black-box)."""
from playwright.sync_api import expect

DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}
LIGHT_STROKE = "rgb(13, 92, 58)"
DARK_STROKE = "rgb(127, 220, 169)"
SHORT_STROKE = "rgb(232, 80, 47)"
EPS = 0.5

# Linkteki `conduit` metninin satır kutuları (svg içindeki metinler hariç).
_TEXT_RECTS_JS = """
(brand) => {
    const walker = document.createTreeWalker(brand, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
        const start = node.textContent.indexOf('conduit');
        if (start < 0 || node.parentElement.closest('svg')) continue;
        const range = document.createRange();
        range.setStart(node, start);
        range.setEnd(node, start + 'conduit'.length);
        return [...range.getClientRects()].map(r => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom }));
    }
    return [];
}
"""


def _brand(page):
    return page.locator(".navbar-brand")


def _mark(page):
    return page.locator(".navbar-brand svg")


def _inside(left, top, right, bottom, viewport):
    return left >= -EPS and top >= -EPS and right <= viewport["width"] + EPS and bottom <= viewport["height"] + EPS


def _stroke(path):
    return path.evaluate("e => getComputedStyle(e).stroke")


def test_mark_is_left_of_text(page, record_property):
    record_property("wi", "AC-brand-mark-001")
    page.set_viewport_size(DESKTOP)
    page.goto("/")
    expect(_brand(page)).to_be_visible()
    mark = _mark(page)
    expect(mark).to_be_visible()
    box = mark.bounding_box()
    assert (round(box["width"]), round(box["height"]), mark.get_attribute("aria-hidden")) == (30, 30, "true")  # AC-brand-mark-001/1
    rects = _brand(page).evaluate(_TEXT_RECTS_JS)
    assert rects and box["x"] + box["width"] <= rects[0]["left"] + EPS  # AC-brand-mark-001/2
    named = page.get_by_role("link", name="conduit", exact=True).and_(_brand(page))
    expect(named).to_be_visible()  # AC-brand-mark-001/3
    weight = _brand(page).evaluate("e => getComputedStyle(e).fontWeight")
    assert weight == "800" and _brand(page).bounding_box()["height"] >= 44  # AC-brand-mark-001/4


def test_clicking_mark_opens_home(page, base_url, record_property):
    record_property("wi", "AC-brand-mark-002")
    page.goto("/login")
    expect(_mark(page)).to_be_visible()
    _mark(page).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/")  # AC-brand-mark-002/1


def test_mark_is_visible_on_phone(page, record_property):
    record_property("wi", "AC-brand-mark-003")
    page.set_viewport_size(PHONE)
    page.goto("/")
    expect(_brand(page)).to_be_visible()
    expect(_mark(page)).to_be_visible()
    box = _mark(page).bounding_box()
    right, bottom = box["x"] + box["width"], box["y"] + box["height"]
    size = (round(box["width"]), round(box["height"]))
    assert size == (30, 30) and _inside(box["x"], box["y"], right, bottom, PHONE)  # AC-brand-mark-003/1
    rects = _brand(page).evaluate(_TEXT_RECTS_JS)
    assert len(rects) == 1 and _inside(rects[0]["left"], rects[0]["top"], rects[0]["right"], rects[0]["bottom"], PHONE)  # AC-brand-mark-003/2


def test_mark_colors_in_both_themes(page, record_property):
    record_property("wi", "AC-brand-mark-004")
    page.emulate_media(color_scheme="light")
    page.goto("/")
    expect(_brand(page)).to_be_visible()
    paths = page.locator(".navbar-brand svg path")
    expect(paths.nth(0)).to_have_css("stroke", LIGHT_STROKE)  # AC-brand-mark-004/1
    expect(paths.nth(1)).to_be_attached()
    light_short = _stroke(paths.nth(1))
    page.locator(".navbar").get_by_role("button", name="Koyu tema", exact=True).click()
    expect(paths.nth(0)).to_have_css("stroke", DARK_STROKE)  # AC-brand-mark-004/2
    assert (light_short, _stroke(paths.nth(1))) == (SHORT_STROKE, SHORT_STROKE)  # AC-brand-mark-004/3
