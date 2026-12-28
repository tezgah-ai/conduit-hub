"""page-alignment capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Yazılarda yazının, kutu ve resimlerde öğenin sol kenarı ölçülür.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
# Senaryolardaki "en çok 1 px" sınırı.
TOLERANCE = 1
WIDE_SIZES = ((900, 720), (1280, 720), (1920, 1080))
# Manşet de kart da olmayan `.article-preview` öğeleri.
LIST_CARDS = ".article-preview:not(.lead-article):not(.card-article)"
API_TEXT = re.compile(r"API \d")

_BOX_LEFT_JS = "el => el.getBoundingClientRect().left"

# Öğenin içindeki yazı parçalarının en soldaki kenarı; yazı yoksa `null`.
_TEXT_LEFT_JS = """
el => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const lefts = [];
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        lefts.push(...[...range.getClientRects()].filter(r => r.width > 1 && r.height > 1).map(r => r.left));
    }
    return lefts.length ? Math.min(...lefts) : null;
}
"""

# `API` ile başlayan sürüm yazısının sol kenarı; yazı yoksa `null`.
_API_LEFT_JS = """
footer => {
    const walker = document.createTreeWalker(footer, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const start = node.textContent.indexOf('API');
        if (start < 0) continue;
        const range = document.createRange();
        range.setStart(node, start);
        range.setEnd(node, start + 3);
        return range.getBoundingClientRect().left;
    }
    return null;
}
"""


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
    fields = {"title": _unique("Makale"), "description": _unique("Açıklama"), "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


# Tarayıcı yardımcıları


def _log_in(page, username, token):
    """Token'ı localStorage'a yazar ve oturumun yüklendiğini doğrular."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/")
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _size(page, width, height):
    page.set_viewport_size({"width": width, "height": height})


def _ready(page, *locators):
    for locator in locators:
        expect(locator).to_be_visible()
    page.wait_for_load_state("networkidle")


def _brand(page):
    return page.locator(".navbar-brand")


def _box_left(locator):
    return locator.evaluate(_BOX_LEFT_JS)


def _text_left(locator):
    return locator.evaluate(_TEXT_LEFT_JS)


def _misaligned(page, reference, targets):
    """`targets` = {ad: sol kenarı okuyan fonksiyon}. `reference()` ile farkı 1 px'i aşanlar -> {ad: fark}.

    Gecikmeli yerleşim için hepsi hizalanana kadar en çok 5 sn okur.
    """

    def read():
        base = reference()
        problems = {}
        for name, left in targets.items():
            value = left()
            if value is None or base is None:
                problems[name] = "yazı bulunamadı"
            elif abs(value - base) > TOLERANCE:
                problems[name] = round(value - base, 2)
        return problems

    problems = read()
    for _ in range(50):
        if not problems:
            break
        page.wait_for_timeout(100)
        problems = read()
    return problems


def _off_brand(page, targets):
    return _misaligned(page, lambda: _box_left(_brand(page)), targets)


def _article_band(page, article):
    """Makale bandının başlığı, açıklaması ve yazar avatarı."""
    banner = page.locator(".article-page .banner")
    return (
        banner.locator("h1"),
        banner.get_by_text(article["description"], exact=True),
        banner.locator(".article-meta img").first,
    )


def _measure_article_band(page, article, ready):
    """Her geniş genişlikte bandı ölçer -> (logodan kayan başlıklar, başlıktan kayan açıklama ve avatarlar)."""
    off_title, off_rest = {}, {}
    for width, height in WIDE_SIZES:
        _size(page, width, height)
        page.goto(f"/article/{article['slug']}")
        title, description, avatar = _article_band(page, article)
        _ready(page, title, description, avatar)
        ready()
        problems = _off_brand(page, {"başlık": lambda: _text_left(title)})
        off_title.update({(width, name): value for name, value in problems.items()})
        problems = _misaligned(
            page,
            lambda: _text_left(title),
            {"açıklama": lambda: _text_left(description), "avatar": lambda: _box_left(avatar)},
        )
        off_rest.update({(width, name): value for name, value in problems.items()})
    return off_title, off_rest


# Telefonda logo sayfa içeriğiyle aynı hizadadır


def test_phone_home_page_is_aligned_with_brand(page, api, record_property):
    record_property("wi", "AC-page-alignment-001")
    _, token = _register(api)
    for _ in range(5):
        _create_article(api, token)
    _size(page, 360, 740)
    page.goto("/")
    search = page.locator('.search-form input[name="q"]')
    lead = page.locator(".lead-article").get_by_role("heading")
    first = page.locator(LIST_CARDS).first.get_by_role("heading")
    _ready(page, search, lead, first)
    assert _off_brand(page, {"arama kutusu": lambda: _box_left(search)}) == {}  # AC-page-alignment-001/1
    assert _off_brand(page, {"manşet başlığı": lambda: _text_left(lead)}) == {}  # AC-page-alignment-001/2
    assert _off_brand(page, {"ilk kart başlığı": lambda: _text_left(first)}) == {}  # AC-page-alignment-001/3


def test_phone_article_and_settings_are_aligned_with_brand(page, api, record_property):
    record_property("wi", "AC-page-alignment-002")
    username, token = _register(api)
    article = _create_article(api, token)
    _size(page, 390, 844)
    _log_in(page, username, token)
    page.goto(f"/article/{article['slug']}")
    title = page.locator(".article-page .banner h1")
    _ready(page, title)
    assert _off_brand(page, {"makale başlığı": lambda: _text_left(title)}) == {}  # AC-page-alignment-002/1
    page.goto("/settings")
    heading = page.get_by_role("heading", name="Ayarlarınız", exact=True)
    _ready(page, heading)
    expect(page.locator('input[name="username"]')).to_have_value(username)
    assert _off_brand(page, {"Ayarlar başlığı": lambda: _text_left(heading)}) == {}  # AC-page-alignment-002/2


# Geniş ekranda band yazıları logoyla aynı hizadadır


def test_wide_article_band_is_aligned_with_brand(page, api, record_property):
    record_property("wi", "AC-page-alignment-003")
    _, token = _register(api)
    article = _create_article(api, token)
    off_title, off_rest = _measure_article_band(page, article, lambda: None)
    assert off_title == {}  # AC-page-alignment-003/1
    assert off_rest == {}  # AC-page-alignment-003/2


def test_wide_profile_band_is_aligned_with_brand(page, api, record_property):
    record_property("wi", "AC-page-alignment-004")
    username, token = _register(api)
    bio = _unique("bio")
    status, body = api.put("/api/user", {"user": {"bio": bio}}, token=token)
    assert status == 200, f"ön koşul: bio kaydedilemedi ({status}, {body})"
    off_name, off_rest = {}, {}
    for width, height in WIDE_SIZES:
        _size(page, width, height)
        page.goto(f"/profile/{username}")
        info = page.locator(".user-info")
        name = info.get_by_text(username, exact=True).first
        avatar = info.locator(".user-img")
        about = info.get_by_text(bio, exact=True)
        followers = info.locator(".followers-count")
        follow = info.get_by_role("button", name=re.compile(rf"Takip et: {re.escape(username)}\s*$"))
        _ready(page, name, avatar, about, followers, follow)
        problems = _off_brand(page, {"username": lambda: _text_left(name)})
        off_name.update({(width, key): value for key, value in problems.items()})
        problems = _misaligned(
            page,
            lambda: _text_left(name),
            {
                "avatar": lambda: _box_left(avatar),
                "bio": lambda: _text_left(about),
                "takipçi sayısı": lambda: _text_left(followers),
                "takip butonu": lambda: _box_left(follow),
            },
        )
        off_rest.update({(width, key): value for key, value in problems.items()})
    assert off_name == {}  # AC-page-alignment-004/1
    assert off_rest == {}  # AC-page-alignment-004/2


def test_wide_article_band_without_covers_is_aligned_with_brand(page, api, record_property):
    record_property("wi", "AC-page-alignment-006")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    reader, token = _register(api)
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200, f"ön koşul: kapaklar gizlenemedi ({status}, {body})"
    _size(page, 1280, 720)
    _log_in(page, reader, token)

    def covers_hidden():
        expect(page.locator(f'.navbar a[href="/profile/{reader}"]')).to_have_count(1)
        expect(page.locator(".article-page .banner .cover:visible")).to_have_count(0)

    off_title, off_rest = _measure_article_band(page, article, covers_hidden)
    assert off_title == {}  # AC-page-alignment-006/1
    assert off_rest == {}  # AC-page-alignment-006/2


# Footer yazısı logoyla aynı hizadadır


def test_footer_version_is_aligned_with_brand(page, record_property):
    record_property("wi", "AC-page-alignment-005")
    off = {}
    for width, height in ((360, 740), (900, 720), (1280, 720)):
        _size(page, width, height)
        page.goto("/")
        footer = page.locator("footer")
        expect(footer).to_contain_text(API_TEXT)
        page.wait_for_load_state("networkidle")
        problems = _off_brand(page, {"sürüm yazısı": lambda: footer.evaluate(_API_LEFT_JS)})
        off.update({(width, name): value for name, value in problems.items()})
    assert off == {}  # AC-page-alignment-005/1
