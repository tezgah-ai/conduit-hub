"""reading-line capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import math
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WIDTH = 1280
HEIGHT = 720

PARAGRAPH = "Ilerleme cizgisini deneyen govde paragrafi."
LONG_BODY = "\n\n".join(f"{PARAGRAPH} {number}" for number in range(1, 81))
# 400 px'lik ekrana sığmayan, 2000 px'lik ekrana sığan gövde.
MEDIUM_BODY = "\n\n".join(f"{PARAGRAPH} {number}" for number in range(1, 11))
SHORT_BODY = "Kisa bir cumle."

COMMENT = "Makaleye birakilan uzun yorum metni. " * 12
COMMENT_COUNT = 12


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, body_text, comments=0):
    """Verilen gövdeyle, istenen sayıda yorumu olan yayımlanmış makale -> slug."""
    token = _register(api)
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": body_text}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    slug = body["article"]["slug"]
    for _ in range(comments):
        status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": COMMENT}}, token=token)
        assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return slug


def _open_article(page, slug):
    page.goto(f"/article/{slug}")
    expect(page.locator(".article-content p").first).to_be_visible()
    page.evaluate("async () => { await document.fonts.ready; }")


def _progressbar(page):
    return page.get_by_role("progressbar", name="Okuma ilerlemesi", exact=True)


def _line(page):
    return page.locator(".reading-line")


def _fill(page):
    return page.locator(".reading-line-fill")


def _rect(locator):
    return locator.evaluate(
        "el => { const r = el.getBoundingClientRect(); return { top: r.top, width: r.width, height: r.height }; }"
    )


def _screen_width(page):
    return page.evaluate("() => document.documentElement.clientWidth")


def _body_bottom(page):
    """Gövdenin alt kenarının sayfadaki konumu."""
    return page.locator(".article-content").evaluate("el => el.getBoundingClientRect().bottom + window.scrollY")


def _body_end_distance(page):
    """Gövdenin sonunu ekranın alt kenarına getiren kaydırma mesafesi."""
    return _body_bottom(page) - page.evaluate("() => window.innerHeight")


def _scroll_to(page, top):
    page.evaluate("top => window.scrollTo({ top, behavior: 'instant' })", top)
    page.wait_for_function(
        """top => {
            const max = document.documentElement.scrollHeight - window.innerHeight;
            return Math.abs(window.scrollY - Math.min(top, max)) <= 1;
        }""",
        arg=top,
    )


def _scroll_to_page_end(page):
    _scroll_to(page, page.evaluate("() => document.documentElement.scrollHeight"))


def _eventually(page, read, done):
    """Geçişler ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


# Makale sayfasında ilerleme çizgisi


def test_line_is_empty_on_open(page, api, record_property):
    record_property("wi", "AC-reading-line-001")
    slug = _create_article(api, LONG_BODY)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    assert _body_end_distance(page) > HEIGHT, "ön koşul: gövde ekranın birkaç katı uzunluğunda olmalı"
    expect(_progressbar(page)).to_have_attribute("aria-valuenow", "0")  # AC-reading-line-001/1
    assert abs(_rect(_line(page))["top"]) < 0.5  # AC-reading-line-001/2
    assert abs(_rect(_line(page))["height"] - 3) < 0.5  # AC-reading-line-001/3
    assert _eventually(page, lambda: _rect(_fill(page))["width"], lambda w: w == 0) == 0  # AC-reading-line-001/4


# Çizgi gövdedeki ilerlemeyi gösterir


def test_middle_of_the_body(page, api, record_property):
    record_property("wi", "AC-reading-line-002")
    slug = _create_article(api, LONG_BODY)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    distance = _body_end_distance(page)
    assert distance > HEIGHT, "ön koşul: gövde ekranın birkaç katı uzunluğunda olmalı"
    _scroll_to(page, distance / 2)
    value = _eventually(
        page,
        lambda: int(_progressbar(page).get_attribute("aria-valuenow")),
        lambda v: 45 <= v <= 55,
    )
    assert 45 <= value <= 55  # AC-reading-line-002/1
    screen = _screen_width(page)
    width = _eventually(page, lambda: _rect(_fill(page))["width"], lambda w: 0.45 * screen <= w <= 0.55 * screen)
    assert 0.45 * screen <= width <= 0.55 * screen  # AC-reading-line-002/2
    assert abs(_rect(_line(page))["top"]) < 0.5  # AC-reading-line-002/3


def test_comments_do_not_count(page, api, record_property):
    record_property("wi", "AC-reading-line-003")
    slug = _create_article(api, LONG_BODY, comments=COMMENT_COUNT)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    cards = page.locator(".card:not(.comment-form)")
    expect(cards).to_have_count(COMMENT_COUNT)
    below_body = page.evaluate("() => document.documentElement.scrollHeight") - _body_bottom(page)
    assert below_body > HEIGHT, "ön koşul: yorumlar ekrandan uzun olmalı"
    body_end = math.ceil(_body_end_distance(page))
    _scroll_to(page, body_end)
    expect(_progressbar(page)).to_have_attribute("aria-valuenow", "100")  # AC-reading-line-003/1
    screen = _screen_width(page)
    width = _eventually(page, lambda: _rect(_fill(page))["width"], lambda w: abs(w - screen) <= 1)
    assert abs(width - screen) <= 1  # AC-reading-line-003/2
    _scroll_to_page_end(page)
    assert page.evaluate("() => window.scrollY") > body_end, "ön koşul: sayfa gövdenin sonundan öteye kaymalı"
    page.wait_for_timeout(500)
    expect(_progressbar(page)).to_have_attribute("aria-valuenow", "100")  # AC-reading-line-003/3


def test_line_goes_back_when_scrolling_up(page, api, record_property):
    record_property("wi", "AC-reading-line-004")
    slug = _create_article(api, LONG_BODY)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    _scroll_to(page, math.ceil(_body_end_distance(page)))
    expect(_progressbar(page)).to_have_attribute("aria-valuenow", "100")
    _scroll_to(page, 0)
    expect(_progressbar(page)).to_have_attribute("aria-valuenow", "0")  # AC-reading-line-004/1


# Çizgi yalnızca kaydırılacak gövde varken görünür


def test_no_line_when_body_fits_screen(page, api, record_property):
    record_property("wi", "AC-reading-line-005")
    slug = _create_article(api, SHORT_BODY, comments=COMMENT_COUNT)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    expect(page.locator(".card:not(.comment-form)")).to_have_count(COMMENT_COUNT)
    assert _body_end_distance(page) <= 0, "ön koşul: gövde ekrana sığmalı"
    below_body = page.evaluate("() => document.documentElement.scrollHeight") - _body_bottom(page)
    assert below_body > HEIGHT, "ön koşul: yorumlar ekrandan uzun olmalı"
    _scroll_to_page_end(page)
    page.wait_for_timeout(500)
    expect(_line(page)).to_have_count(0)  # AC-reading-line-005/1


def test_line_appears_when_screen_shrinks(page, api, record_property):
    record_property("wi", "AC-reading-line-006")
    slug = _create_article(api, MEDIUM_BODY)
    page.set_viewport_size({"width": WIDTH, "height": 2000})
    _open_article(page, slug)
    assert 400 < _body_bottom(page) <= 2000, "ön koşul: gövde 2000 px'e sığmalı, 400 px'e sığmamalı"
    expect(_line(page)).to_have_count(0)
    page.set_viewport_size({"width": WIDTH, "height": 400})
    expect(page.locator('.reading-line[aria-valuenow="0"]')).to_have_count(1)  # AC-reading-line-006/1


def test_line_is_removed_on_other_page(page, api, record_property):
    record_property("wi", "AC-reading-line-007")
    slug = _create_article(api, LONG_BODY)
    page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
    _open_article(page, slug)
    expect(_line(page)).to_have_count(1)
    page.locator(".navbar-brand").click()
    expect(page.locator(".home-page")).to_be_visible()
    expect(_line(page)).to_have_count(0)  # AC-reading-line-007/1
