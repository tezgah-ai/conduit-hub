"""author-top-articles capability acceptance test'leri (black-box).

Kullanıcılar ve başlıklar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Yıl, `createdAt` değerinin Türkiye saatindeki (UTC+3) yılıdır.
"""
import re
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect

PASSWORD = "jakejake"
TURKEY = timezone(timedelta(hours=3))
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
HEADING = "En Sevilen Yazıları"
PHONE_WIDTH = 360
DESKTOP_WIDTH = 1280
ITEM_GAP = 8
# `bounding_box` kesirli piksel döndürebilir.
PIXEL_TOLERANCE = 0.5
# Alanın yanlışlıkla çizilmesine yetecek bekleme: sayfa içi geçişte `networkidle` yeniden beklenemez.
WAIT_MS = 3000


# API yardımcıları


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
        "description": _unique("aciklama"),
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_articles(api, token, count):
    """Sırayla `count` yazı yayımlar; liste eskiden yeniye sıralıdır."""
    return [_create_article(api, token) for _ in range(count)]


def _create_draft(api, token):
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    return draft


def _delete_article(api, token, article):
    status, body = api.delete(f"/api/articles/{article['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _favorite(api, article, times=1):
    """Yazıyı `times` ayrı yeni okuyucuya favorilettirir."""
    for _ in range(times):
        _, token = _register(api)
        status, body = api.post(f"/api/articles/{article['slug']}/favorite", token=token)
        assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _year(article):
    created = datetime.fromisoformat(article["createdAt"].replace("Z", "+00:00"))
    return created.astimezone(TURKEY).year


def _author_with_articles_in_one_year(api, count):
    """Aynı yılda `count` yazısı olan yeni yazar -> (username, yazılar, yıl).

    Yazılar oluşturulurken yıl dönerse yeni bir yazarla bir kez daha denenir.
    """
    for _ in range(2):
        username, token = _register(api)
        articles = _create_articles(api, token, count)
        years = {_year(article) for article in articles}
        if len(years) == 1:
            return username, articles, years.pop()
    raise AssertionError("ön koşul: yazılar aynı yılda oluşturulamadı")


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _top(page):
    return page.locator(".top-articles")


def _top_links(page):
    return _top(page).get_by_role("link")


def _item(page, article):
    """Alanda yazının başlık linkini içeren ve başka yazıya link içermeyen en dıştaki eleman."""
    href = f"/article/{article['slug']}"
    return _top_links(page).filter(has_text=article["title"]).locator(
        f"xpath=ancestor::*[not(.//a[starts-with(@href, '/article/') and @href != '{href}'])][last()]"
    )


def _titles(articles):
    """`to_have_text` için: her link sırasıyla ilgili yazının başlığını içerir, fazla link yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _cards(page):
    return page.locator(".article-preview:visible")


def _is_top_request(url):
    parts = urlsplit(url)
    return parts.path.endswith("/api/articles") and parse_qs(parts.query).get("sort") == ["favorites"]


# Profilde en sevilen üç yazı


def test_three_most_favorited_in_order(page, api, record_property):
    record_property("wi", "AC-author-top-articles-001")
    username, token = _register(api)
    a, b, c, d = _create_articles(api, token, 4)
    _favorite(api, a, times=2)
    _favorite(api, b)
    page.goto(f"/profile/{username}")
    expect(_top(page).get_by_text(HEADING, exact=True)).to_be_visible()  # AC-author-top-articles-001/1
    expect(_top_links(page)).to_have_text(_titles([a, b, d]))  # AC-author-top-articles-001/2
    for article, count in ((a, 2), (b, 1), (d, 0)):
        expect(_item(page, article).get_by_text(f"{count} favori")).to_be_visible()  # AC-author-top-articles-001/3
    expect(_cards(page)).to_have_count(4)  # AC-author-top-articles-001/5
    page.wait_for_load_state("networkidle")
    area = _top(page).bounding_box()
    first_card = _cards(page).first.bounding_box()
    assert area["y"] + area["height"] <= first_card["y"] + 1  # AC-author-top-articles-001/4


def test_without_favorites_newest_first(page, api, record_property):
    record_property("wi", "AC-author-top-articles-002")
    username, token = _register(api)
    a, b, c = _create_articles(api, token, 3)
    page.goto(f"/profile/{username}")
    expect(_top_links(page)).to_have_text(_titles([c, b, a]))  # AC-author-top-articles-002/1


def test_two_articles_have_no_area(page, api, record_property):
    record_property("wi", "AC-author-top-articles-003")
    username, token = _register(api)
    for article in _create_articles(api, token, 2):
        _favorite(api, article)
    page.goto(f"/profile/{username}")
    expect(_cards(page)).to_have_count(2)  # AC-author-top-articles-003/1
    page.wait_for_load_state("networkidle")
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-003/2


def test_draft_and_deleted_do_not_complete_three(page, api, record_property):
    record_property("wi", "AC-author-top-articles-004")
    username, token = _register(api)
    _create_articles(api, token, 2)
    _create_draft(api, token)
    _delete_article(api, token, _create_article(api, token))
    _open_as(page, username, token, f"/profile/{username}")
    expect(_cards(page)).to_have_count(2)  # AC-author-top-articles-004/1
    page.wait_for_load_state("networkidle")
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-004/2


def test_deleted_article_is_not_listed(page, api, record_property):
    record_property("wi", "AC-author-top-articles-005")
    username, token = _register(api)
    a, b, c, d = _create_articles(api, token, 4)
    _favorite(api, d)
    _delete_article(api, token, d)
    _create_draft(api, token)
    _open_as(page, username, token, f"/profile/{username}")
    expect(_top_links(page)).to_have_text(_titles([c, b, a]))  # AC-author-top-articles-005/1


def test_title_opens_article(page, api, base_url, record_property):
    record_property("wi", "AC-author-top-articles-006")
    username, token = _register(api)
    _, article, _ = _create_articles(api, token, 3)
    page.goto(f"/profile/{username}")
    _top_links(page).filter(has_text=article["title"]).click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-author-top-articles-006/1


# Alanın göründüğü yer


def test_hidden_with_year_and_on_favorites_tab(page, api, record_property):
    record_property("wi", "AC-author-top-articles-007")
    username, _, year = _author_with_articles_in_one_year(api, 3)
    page.goto(f"/profile/{username}")
    expect(_top(page)).to_be_visible()
    year_link = page.locator(".year-filter").get_by_role("link", name=f"{year} (3)", exact=True)
    year_link.click()
    expect(year_link).to_have_class(ACTIVE)
    expect(_cards(page)).to_have_count(3)
    page.wait_for_timeout(WAIT_MS)
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-007/1
    tab = page.locator(".profile-page").get_by_role("link", name="Favori Makaleler", exact=True)
    tab.click()
    expect(tab).to_have_class(ACTIVE)
    # Yazar hiçbir yazıyı favorilemedi: sekmenin listesi boş gelir.
    expect(page.get_by_text("Henüz makale yok.")).to_be_visible()
    page.wait_for_timeout(WAIT_MS)
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-007/2


def test_hidden_on_second_page(page, api, record_property):
    record_property("wi", "AC-author-top-articles-008")
    username, token = _register(api)
    articles = _create_articles(api, token, 21)
    page.goto(f"/profile/{username}")
    expect(_top(page)).to_be_visible()
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(_cards(page)).to_have_text(_titles([articles[0]]))  # AC-author-top-articles-008/1
    page.wait_for_timeout(WAIT_MS)
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-008/2


def test_top_request_fails(page, api, record_property):
    record_property("wi", "AC-author-top-articles-009")
    username, token = _register(api)
    _create_articles(api, token, 3)
    page.route(_is_top_request, lambda route: route.fulfill(status=500, body="error"))
    # Ön koşul: sayfa en sevilenleri ister ve 500 alır.
    with page.expect_response(lambda response: _is_top_request(response.url)):
        page.goto(f"/profile/{username}")
    expect(_cards(page)).to_have_count(3)  # AC-author-top-articles-009/1
    page.wait_for_load_state("networkidle")
    expect(_top(page)).to_have_count(0)  # AC-author-top-articles-009/2


# En sevilen yazılarda uyarı ve dar ekran


def test_warned_article_has_label(page, api, record_property):
    record_property("wi", "AC-author-top-articles-010")
    username, token = _register(api)
    warning = _unique("uyari")
    _create_article(api, token)
    warned = _create_article(api, token, contentWarning=warning)
    assert warned.get("contentWarning") == warning, f"ön koşul: uyarı kaydedilmedi ({warned})"
    _create_article(api, token)
    page.goto(f"/profile/{username}")
    label = _item(page, warned).locator(".content-warning-label")
    expect(label.filter(has_text=f"İçerik uyarısı: {warning}")).to_be_visible()  # AC-author-top-articles-010/1
    expect(_top(page).locator(".content-warning-label")).to_have_count(1)  # AC-author-top-articles-010/2


def test_long_title_on_phone(page, api, record_property):
    record_property("wi", "AC-author-top-articles-011")
    username, token = _register(api)
    long_title = uuid.uuid4().hex.ljust(100, "u")
    _create_article(api, token)
    _create_article(api, token, title=long_title)
    _create_article(api, token)
    page.set_viewport_size({"width": PHONE_WIDTH, "height": 800})
    page.goto(f"/profile/{username}")
    expect(_top_links(page)).to_have_count(3)  # AC-author-top-articles-011/1
    expect(_cards(page)).to_have_count(3)
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-author-top-articles-011/2


# Ayırıcı çizgi ve boşluklar


def _border(locator, side):
    """Öğenin `side` (`Top` | `Bottom`) kenar çizgisi -> {"width": px, "visible": bool}."""
    return locator.evaluate(
        """(element, side) => {
            const style = getComputedStyle(element);
            const width = parseFloat(style[`border${side}Width`]);
            const lineStyle = style[`border${side}Style`];
            const color = style[`border${side}Color`];
            const transparent = color === 'transparent' || /^rgba\\(.*,\\s*0\\)$|\\/\\s*0\\)$/.test(color);
            return {width, visible: width > 0 && !['none', 'hidden'].includes(lineStyle) && !transparent};
        }""",
        side,
    )


def _open_profile_with_area(page, username, articles):
    """Profili açar; alan ve kartlar yerleşene kadar bekler. `articles` eskiden yeniye sıralıdır."""
    page.goto(f"/profile/{username}")
    # Favorisiz yazılar alanda yeniden eskiye sıralanır.
    expect(_top_links(page)).to_have_text(_titles(articles[::-1]))
    expect(_cards(page)).to_have_count(len(articles))
    page.wait_for_load_state("networkidle")


def _space_between(upper, lower):
    """Üstteki öğenin alt kenarı ile alttaki öğenin üst kenarı arasındaki dikey mesafe."""
    upper_box = upper.bounding_box()
    lower_box = lower.bounding_box()
    return lower_box["y"] - (upper_box["y"] + upper_box["height"])


def test_single_line_below_area(page, api, record_property):
    record_property("wi", "AC-author-top-articles-012")
    username, token = _register(api)
    _create_articles(api, token, 3)
    area_lines, card_lines = {}, {}
    for width in (DESKTOP_WIDTH, PHONE_WIDTH):
        page.set_viewport_size({"width": width, "height": 800})
        page.goto(f"/profile/{username}")
        expect(_top(page)).to_be_visible()
        expect(_cards(page)).to_have_count(3)
        page.wait_for_load_state("networkidle")
        area_lines[width] = _border(_top(page), "Bottom")["visible"]
        card_lines[width] = _border(_cards(page).first, "Top")
    assert area_lines == {DESKTOP_WIDTH: False, PHONE_WIDTH: False}  # AC-author-top-articles-012/1
    one_pixel = {"width": 1, "visible": True}
    assert card_lines == {DESKTOP_WIDTH: one_pixel, PHONE_WIDTH: one_pixel}  # AC-author-top-articles-012/2


def test_space_below_warned_item_in_the_middle(page, api, record_property):
    record_property("wi", "AC-author-top-articles-013")
    username, token = _register(api)
    oldest = _create_article(api, token)
    warned = _create_article(api, token, contentWarning=_unique("uyari"))
    newest = _create_article(api, token)
    _open_profile_with_area(page, username, [oldest, warned, newest])
    expect(_item(page, warned).locator(".content-warning-label")).to_be_visible()
    first, second, third = (_item(page, article) for article in (newest, warned, oldest))
    gap = pytest.approx(ITEM_GAP, abs=PIXEL_TOLERANCE)
    assert _space_between(first, second) == gap  # AC-author-top-articles-013/1
    assert _space_between(second, third) == gap  # AC-author-top-articles-013/2


def test_space_below_warned_last_item(page, api, record_property):
    record_property("wi", "AC-author-top-articles-014")
    distances = []
    for warning in (_unique("uyari"), None):
        username, token = _register(api)
        # En eski yazı alanın son öğesidir.
        last = _create_article(api, token, **({"contentWarning": warning} if warning else {}))
        articles = [last, *_create_articles(api, token, 2)]
        _open_profile_with_area(page, username, articles)
        expect(_item(page, last).locator(".content-warning-label")).to_have_count(1 if warning else 0)
        distances.append(_space_between(_item(page, last), _cards(page).first))
    warned_distance, plain_distance = distances
    assert warned_distance == pytest.approx(plain_distance, abs=PIXEL_TOLERANCE)  # AC-author-top-articles-014/1
