"""responsive-layout capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PHONE = 360
HEIGHT = 740
BREAKPOINT = 900
# "Ekranın alt kenarına bitişik" ve "ekranın üst kısmında" için px sınırları.
EDGE_GAP = 12
TOP_AREA = 150

# Öğe ekranda görünüyor mu (görünür, saydam değil ve ekranla kesişiyor) ve ekrandaki kutusu.
_BOX_JS = """
el => {
    const rect = el.getBoundingClientRect();
    let opacity = 1;
    for (let node = el; node; node = node.parentElement) opacity *= Number(getComputedStyle(node).opacity);
    const shown = el.getClientRects().length > 0 && rect.width > 1 && rect.height > 1
        && getComputedStyle(el).visibility !== 'hidden' && opacity > 0.05;
    return {
        onScreen: shown && rect.bottom > 1 && rect.top < innerHeight - 1 && rect.right > 1 && rect.left < innerWidth - 1,
        shown,
        left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom, height: rect.height,
        vw: document.documentElement.clientWidth, vh: innerHeight,
    };
}
"""

# Linkte `name` yazısı görünür mü ve yazının üstünde metinsiz bir simge ya da avatar var mı.
_LABEL_JS = """
(link, name) => {
    const walker = document.createTreeWalker(link, NodeFilter.SHOW_TEXT);
    let textTop = null;
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.includes(name)) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        const rect = range.getBoundingClientRect();
        const box = node.parentElement.getBoundingClientRect();
        const style = getComputedStyle(node.parentElement);
        if (rect.width > 1 && rect.height > 1 && box.width > 1 && box.height > 1
            && style.visibility !== 'hidden' && parseFloat(style.fontSize) > 0) textTop = rect.top;
    }
    const icon = textTop !== null && [...link.querySelectorAll('*')].some(el => {
        const rect = el.getBoundingClientRect();
        return !el.textContent.includes(name) && rect.width >= 12 && rect.height >= 12
            && getComputedStyle(el).visibility !== 'hidden' && rect.bottom <= textTop + 2;
    });
    return { written: textTop !== null, icon };
}
"""

# Öğenin kutusu ve içindeki metin parçaları yatayda ekranın içinde mi.
_INSIDE_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [el.getBoundingClientRect(), ...range.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    const width = document.documentElement.clientWidth;
    return rects.length > 0 && rects.every(r => r.left >= -0.5 && r.right <= width + 0.5);
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _long_word(length):
    """Boşluksuz, benzersiz, tam `length` karakterlik metin."""
    return "".join(uuid.uuid4().hex for _ in range(length // 32 + 1))[:length]


def _register(api, username=None):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = username or f"u-{uuid.uuid4().hex[:8]}"
    user = {"username": username, "email": f"{_unique('jake')}@jake.jake", "password": PASSWORD}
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


def _comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"


def _long_body():
    return "\n\n".join(f"Paragraf {number}: It takes a Jacobian." for number in range(60))


# Tarayıcı yardımcıları


def _size(page, width=PHONE, height=HEIGHT):
    page.set_viewport_size({"width": width, "height": height})


def _log_in(page, token):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _open(page, path):
    """Oturumlu sayfayı açar ve oturum yüklenene kadar bekler (`Ayarlar` linki her sayfada üsttedir)."""
    page.goto(path)
    expect(_settings_link(page)).to_be_visible()


def _eventually(page, read, done):
    """Geçişler ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _link(page, href):
    return page.locator(f'.navbar a[href="{href}"]:not(.navbar-brand)')


def _home_link(page):
    return _link(page, "/")


def _settings_link(page):
    return page.locator(".navbar").get_by_role("link", name="Ayarlar")


def _toggle(page):
    return page.locator(".navbar").get_by_role("button", name="Koyu tema", exact=True)


def _brand(page):
    return page.locator(".navbar-brand")


def _page_links(username):
    """Oturumlu kullanıcının dar ekrandaki sayfa linkleri: ad -> href."""
    return {
        "Ana Sayfa": "/",
        "Listem": "/reading-list",
        "Yeni Makale": "/editor",
        "Bildirimler": "/notifications",
        "Profil": f"/profile/{username}",
    }


def _box(locator):
    """Tek öğenin kutusu; öğe yoksa `None`."""
    boxes = [locator.nth(index).evaluate(_BOX_JS) for index in range(locator.count())]
    return boxes[0] if len(boxes) == 1 else None


def _fully_on_screen(box):
    return bool(
        box
        and box["onScreen"]
        and box["left"] >= -0.5
        and box["right"] <= box["vw"] + 0.5
        and box["top"] >= -0.5
        and box["bottom"] <= box["vh"] + 0.5
    )


def _at_bottom(box):
    return _fully_on_screen(box) and box["vh"] - box["bottom"] <= EDGE_GAP


def _at_top(box):
    return _fully_on_screen(box) and box["bottom"] <= TOP_AREA


def _in_bottom_bar(page, locator):
    return _at_bottom(_eventually(page, lambda: _box(locator), _at_bottom))


def _in_top_area(page, locator):
    return _at_top(_eventually(page, lambda: _box(locator), _at_top))


def _off_screen(page, locator):
    def read():
        return any(locator.nth(index).evaluate(_BOX_JS)["onScreen"] for index in range(locator.count()))

    return not _eventually(page, read, lambda on_screen: not on_screen)


def _single_bottom_row(page, hrefs):
    """Linkler alt kenara bitişik tek sırada ve tamamen ekranda değilse sorunlar; uygunsa boş liste."""

    def read():
        boxes = {href: _box(_link(page, href)) for href in hrefs}
        problems = [f"{href}: alt kenarda tamamen görünmüyor" for href, box in boxes.items() if not _at_bottom(box)]
        if problems:
            return problems
        ordered = sorted(boxes.values(), key=lambda box: box["left"])
        if max(box["top"] for box in ordered) - min(box["top"] for box in ordered) > 2:
            problems.append("linkler tek sırada değil")
        if any(first["right"] > second["left"] + 0.5 for first, second in zip(ordered, ordered[1:])):
            problems.append("linkler üst üste biniyor")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _scroll(page, delta):
    page.evaluate("delta => window.scrollBy(0, delta)", delta)
    page.wait_for_timeout(500)


def _scroll_to_end(page):
    page.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_timeout(500)


def _home_with_long_list(page, api):
    """Telefonda ekrandan uzun listeli ana sayfayı açar."""
    _, token = _register(api)
    for _ in range(8):
        _create_article(api, token)
    _size(page)
    page.goto("/")
    expect(page.locator(".article-preview").nth(7)).to_be_visible()


def _home_scrolled_with_hidden_bar(page, api):
    _home_with_long_list(page, api)
    assert _in_bottom_bar(page, _home_link(page)), "ön koşul: alt menü açılışta altta değil"
    _scroll(page, 600)
    assert _off_screen(page, _home_link(page)), "ön koşul: alt menü aşağı kaydırınca gizlenmedi"


def _overflow(page):
    """Sayfanın yana taşan px sayısı; taşma yoksa 0."""

    def read():
        return page.evaluate(
            "() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)"
        )

    return _eventually(page, read, lambda value: value == 0)


def _overlapping(locators):
    """Kutuları üst üste binen öğe çiftleri; hiçbiri binmiyorsa boş liste."""
    boxes = [
        (name, locator.nth(index).bounding_box())
        for name, locator in locators.items()
        for index in range(locator.count())
    ]
    return [
        (first, second)
        for position, (first, a) in enumerate(boxes)
        for second, b in boxes[position + 1 :]
        if min(a["x"] + a["width"], b["x"] + b["width"]) - max(a["x"], b["x"]) > 0.5
        and min(a["y"] + a["height"], b["y"] + b["height"]) - max(a["y"], b["y"]) > 0.5
    ]


def _outside(locators):
    """Yatayda ekrandan taşan ya da sayfada bulunamayan öğeler; hepsi içerideyse boş liste."""
    problems = []
    for name, locator in locators.items():
        if locator.count() == 0:
            problems.append(f"{name}: öğe yok")
        problems += [
            f"{name}[{index}]: taşıyor"
            for index in range(locator.count())
            if not locator.nth(index).evaluate(_INSIDE_JS)
        ]
    return problems


# Dar ekranda sayfa linkleri alttaki menüdedir


def test_phone_menu_of_logged_in_user(page, api, record_property):
    record_property("wi", "AC-responsive-layout-001")
    username, token = _register(api)
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    links = _page_links(username)
    expect(_link(page, f"/profile/{username}")).to_have_count(1)
    assert _single_bottom_row(page, links.values()) == []  # AC-responsive-layout-001/1
    labels = {name: _link(page, href).evaluate(_LABEL_JS, name) for name, href in links.items()}
    assert labels == {name: {"written": True, "icon": True} for name in links}  # AC-responsive-layout-001/2
    heights = {name: _box(_link(page, href))["height"] for name, href in links.items()}
    assert {name: height for name, height in heights.items() if height < 44} == {}  # AC-responsive-layout-001/3
    top = {"marka": _brand(page), "Ayarlar": _settings_link(page), "Koyu tema": _toggle(page)}
    assert [name for name, item in top.items() if not _in_top_area(page, item)] == []  # AC-responsive-layout-001/4


def test_phone_menu_of_visitor(page, record_property):
    record_property("wi", "AC-responsive-layout-002")
    _size(page)
    page.goto("/")
    assert page.evaluate("() => localStorage.getItem('jwtToken')") is None, "ön koşul: oturum açık"
    expect(_link(page, "/register")).to_have_count(1)
    assert _single_bottom_row(page, ["/", "/login", "/register"]) == []  # AC-responsive-layout-002/1
    top = {"marka": _brand(page), "Koyu tema": _toggle(page)}
    assert [name for name, item in top.items() if not _in_top_area(page, item)] == []  # AC-responsive-layout-002/2


def test_menu_moves_at_900px(page, api, record_property):
    record_property("wi", "AC-responsive-layout-004")
    _, token = _register(api)
    _size(page, BREAKPOINT - 1)
    _log_in(page, token)
    _open(page, "/")

    def home_hrefs():
        named = page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True, include_hidden=True)
        return named.evaluate_all("links => links.map(link => link.getAttribute('href'))")

    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-004/1
    narrow = home_hrefs()
    _size(page, BREAKPOINT)
    assert _in_top_area(page, _home_link(page))  # AC-responsive-layout-004/2
    assert [narrow, home_hrefs()] == [["/"], ["/"]]  # AC-responsive-layout-004/3


def test_unread_count_in_bottom_menu(page, api, record_property):
    record_property("wi", "AC-responsive-layout-005")
    _, token = _register(api)
    _, other = _register(api)
    slug = _create_article(api, token)["slug"]
    _comment(api, other, slug, "birinci")
    _comment(api, other, slug, "ikinci")
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    link = _link(page, "/notifications")
    count = link.locator(".notification-count")
    expect(count).to_have_text("2")
    in_bar = _in_bottom_bar(page, link)
    shown = _fully_on_screen(_eventually(page, lambda: _box(count), _fully_on_screen))
    assert (in_bar, shown, count.inner_text().strip()) == (True, True, "2")  # AC-responsive-layout-005/1


def test_very_long_username_does_not_overflow(page, api, record_property):
    record_property("wi", "AC-responsive-layout-006")
    username, token = _register(api, _long_word(100))
    _size(page)
    _log_in(page, token)
    overflow, outside = {}, {}
    for width in (PHONE, BREAKPOINT):
        _size(page, width)
        _open(page, "/")
        expect(_link(page, f"/profile/{username}")).to_have_count(1)
        overflow[width] = _overflow(page)
        items = page.locator(".navbar a").all() + [_toggle(page)]

        def read():
            boxes = [item.evaluate(_BOX_JS) for item in items]
            return [
                (box["left"], box["right"])
                for box in boxes
                if not (box["shown"] and box["left"] >= -0.5 and box["right"] <= box["vw"] + 0.5)
            ]

        outside[width] = _eventually(page, read, lambda problems: not problems)
    assert overflow == {PHONE: 0, BREAKPOINT: 0}  # AC-responsive-layout-006/1
    assert outside == {PHONE: [], BREAKPOINT: []}  # AC-responsive-layout-006/2


# Alt menüde profil linkinin adı Profil'dir


def test_phone_profile_link_says_profil(page, api, base_url, record_property):
    record_property("wi", "AC-responsive-layout-020")
    username, token = _register(api, f"uzunkullaniciadi{uuid.uuid4().hex[:8]}")
    href = f"/profile/{username}"
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    expect(_link(page, href)).to_have_count(1)

    def written(locator, text):
        return locator.evaluate(_LABEL_JS, text)["written"]

    navbar = page.locator(".navbar")
    assert not _eventually(page, lambda: written(navbar, username), lambda shown: not shown)  # AC-responsive-layout-020/1
    navbar.get_by_role("link", name="Profil", exact=True).click()
    expect(page).to_have_url(base_url.rstrip("/") + href)  # AC-responsive-layout-020/2
    _size(page, BREAKPOINT)
    wide = _eventually(
        page,
        lambda: (written(_link(page, href), username), written(_link(page, href), "Profil")),
        lambda value: value == (True, False),
    )
    assert wide == (True, False)  # AC-responsive-layout-020/3


# Makale ve editör sayfalarında alt menü yoktur


def _visible_page_links(page, username):
    """Ekranda görünen sayfa linklerinin adları; hepsi birlikte en çok 5 sn beklenir."""

    def read():
        return [
            name
            for name, href in _page_links(username).items()
            if any(box["onScreen"] for box in _link(page, href).evaluate_all(f"links => links.map({_BOX_JS})"))
        ]

    return _eventually(page, read, lambda names: not names)


def test_no_bottom_menu_while_reading(page, api, record_property):
    record_property("wi", "AC-responsive-layout-013")
    username, token = _register(api)
    article = _create_article(api, token, body=_long_body())
    _size(page)
    _log_in(page, token)
    _open(page, f"/article/{article['slug']}")
    expect(page.locator(".article-content p").last).to_be_attached()
    page.wait_for_load_state("networkidle")
    seen = [_visible_page_links(page, username)]
    _scroll(page, 600)
    seen.append(_visible_page_links(page, username))
    _scroll(page, -100)
    seen.append(_visible_page_links(page, username))
    assert seen == [[], [], []]  # AC-responsive-layout-013/1
    page.evaluate("() => window.scrollTo(0, 0)")
    top = {"marka": _brand(page), "Ayarlar": _settings_link(page), "Koyu tema": _toggle(page)}
    assert [name for name, item in top.items() if not _in_top_area(page, item)] == []  # AC-responsive-layout-013/2


def test_no_bottom_menu_while_writing(page, api, record_property):
    record_property("wi", "AC-responsive-layout-014")
    username, token = _register(api)
    article = _create_article(api, token, body=_long_body())
    _size(page)
    _log_in(page, token)
    seen = []
    for path, title in (("/editor", ""), (f"/editor/{article['slug']}", article["title"])):
        _open(page, path)
        expect(page.locator('input[name="title"]')).to_have_value(title)
        page.wait_for_load_state("networkidle")
        seen.append(_visible_page_links(page, username))
        _scroll_to_end(page)
        seen.append(_visible_page_links(page, username))
        _scroll(page, -100)
        seen.append(_visible_page_links(page, username))
    assert seen == [[]] * 6  # AC-responsive-layout-014/1


def test_wide_article_and_editor_keep_top_menu(page, api, record_property):
    record_property("wi", "AC-responsive-layout-015")
    _, token = _register(api)
    article = _create_article(api, token)
    _size(page, BREAKPOINT)
    _log_in(page, token)
    seen = {}
    for path in (f"/article/{article['slug']}", "/editor"):
        _open(page, path)
        seen[path] = _in_top_area(page, _home_link(page))
    assert seen == {f"/article/{article['slug']}": True, "/editor": True}  # AC-responsive-layout-015/1


def test_brand_leads_home_from_article(page, api, base_url, record_property):
    record_property("wi", "AC-responsive-layout-016")
    _, token = _register(api)
    article = _create_article(api, token)
    _size(page)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content")).to_be_visible()
    _brand(page).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/")  # AC-responsive-layout-016/1
    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-016/2


# Alt menü aşağı kaydırınca gizlenir


def test_menu_hides_on_scroll_down(page, api, record_property):
    record_property("wi", "AC-responsive-layout-003")
    _home_with_long_list(page, api)
    # Kontrol adımı: menü açılışta altta değilse "görünmez" satırı boş yere geçerdi.
    assert _in_bottom_bar(page, _home_link(page)), "ön koşul: alt menü açılışta altta değil"
    _scroll(page, 600)
    assert _off_screen(page, _home_link(page))  # AC-responsive-layout-003/1


def test_menu_returns_on_scroll_up(page, api, record_property):
    record_property("wi", "AC-responsive-layout-012")
    _home_scrolled_with_hidden_bar(page, api)
    _scroll(page, -100)
    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-012/1


def test_menu_is_visible_on_new_page(page, api, record_property):
    record_property("wi", "AC-responsive-layout-017")
    _home_scrolled_with_hidden_bar(page, api)
    # Tıklamanın sayfayı kaydırmaması için ekranda zaten görünen bir yazar adı seçilir.
    authors = page.locator(".article-preview .author")
    index = authors.evaluate_all(
        """links => links.findIndex(link => {
            const rect = link.getBoundingClientRect();
            return rect.top >= 0 && rect.bottom <= innerHeight;
        })"""
    )
    assert index >= 0, "ön koşul: ekranda yazar adı yok"
    authors.nth(index).click()
    expect(page).to_have_url(re.compile(r"/profile/[^/]+$"))
    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-017/1


def test_keyboard_focus_brings_menu_back(page, api, record_property):
    record_property("wi", "AC-responsive-layout-018")
    _home_scrolled_with_hidden_bar(page, api)
    _home_link(page).evaluate("link => link.focus({ preventScroll: true })")
    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-018/1


def test_menu_does_not_cover_short_page(page, api, record_property):
    record_property("wi", "AC-responsive-layout-019")
    _, token = _register(api)
    _size(page)
    _log_in(page, token)
    _open(page, "/notifications")
    expect(page.locator("footer")).to_contain_text(re.compile(r"API \d"))
    page.wait_for_load_state("networkidle")
    assert _in_bottom_bar(page, _home_link(page))  # AC-responsive-layout-019/1
    # Alt menünün üst kenarı: linki taşıyan sabit (fixed) çubuk, yoksa linkin kendisi.
    bar_top = _home_link(page).evaluate(
        """link => {
            for (let node = link; node; node = node.parentElement) {
                if (getComputedStyle(node).position === 'fixed') return node.getBoundingClientRect().top;
            }
            return link.getBoundingClientRect().top;
        }"""
    )
    api_bottom = page.locator("footer").evaluate(
        """footer => {
            const walker = document.createTreeWalker(footer, NodeFilter.SHOW_TEXT);
            for (let node = walker.nextNode(); node; node = walker.nextNode()) {
                if (!node.textContent.includes('API')) continue;
                const range = document.createRange();
                range.selectNodeContents(node);
                return range.getBoundingClientRect().bottom;
            }
            return null;
        }"""
    )
    assert api_bottom is not None and api_bottom <= bar_top + 0.5  # AC-responsive-layout-019/2


# Sayfalar yana kaymadan ekrana oturur


def test_long_words_on_home_and_tag_page(page, api, record_property):
    record_property("wi", "AC-responsive-layout-007")
    _, token = _register(api)
    title, description, tag = _long_word(80), _long_word(80), _long_word(80)
    _create_article(api, token, title=title, description=description, tagList=[tag])
    _size(page)
    overflow, outside = {}, {}
    for path in ("/", f"/tag/{tag}"):
        page.goto(path)
        card = page.locator(".article-preview").filter(has_text=title)
        expect(card).to_be_visible()
        page.wait_for_load_state("networkidle")
        overflow[path] = _overflow(page)
        outside[path] = _outside(
            {
                "başlık": card.get_by_text(title, exact=True),
                "açıklama": card.get_by_text(description, exact=True),
                "etiket": card.locator(".tag-list").get_by_text(tag, exact=True),
            }
        )
    assert overflow == {"/": 0, f"/tag/{tag}": 0}  # AC-responsive-layout-007/1
    assert outside == {"/": [], f"/tag/{tag}": []}  # AC-responsive-layout-007/2


def test_long_content_on_article_page(page, api, record_property):
    record_property("wi", "AC-responsive-layout-008")
    _, token = _register(api)
    title, tag, comment = _long_word(80), _long_word(80), _long_word(200)
    address = ("https://example.com/" + _long_word(200))[:200]
    code = ("const jacobian = 1; " * 10)[:200]
    image_path = f"/{_unique('genis')}.svg"
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300"><rect width="1200" height="300"/></svg>'
    body = f"{address}\n\n```\n{code}\n```\n\n![geniş resim]({image_path})\n"
    article = _create_article(api, token, title=title, body=body, tagList=[tag])
    _comment(api, token, article["slug"], comment)
    page.route(f"**{image_path}", lambda route: route.fulfill(status=200, content_type="image/svg+xml", body=svg))
    _size(page)
    page.goto(f"/article/{article['slug']}")
    content = page.locator(".article-content")
    image = content.get_by_role("img", name="geniş resim")
    block = content.locator("pre")
    comment_text = page.get_by_text(comment, exact=True)
    expect(block).to_be_visible()
    expect(comment_text).to_be_visible()
    loaded = _eventually(page, lambda: image.evaluate("img => img.naturalWidth"), lambda width: width == 1200)
    assert loaded == 1200, f"ön koşul: resim yüklenmedi ({loaded})"
    assert _overflow(page) == 0  # AC-responsive-layout-008/1
    items = {
        "başlık": page.get_by_role("heading", name=title).first,
        "adres": content.get_by_text(address, exact=True),
        "resim": image,
        "etiket": page.locator(".article-page .tag-list").get_by_text(tag, exact=True).first,
        "yorum": comment_text,
    }
    assert _outside(items) == []  # AC-responsive-layout-008/2
    # Bloğun kutusu ekranda olmalı; kendisi ya da içindeki bir öğe yana kaydırılabilmeli.
    state = block.evaluate(
        """pre => {
            const rect = pre.getBoundingClientRect();
            const scrolls = [pre, ...pre.querySelectorAll('*')].some(el => {
                if (!['auto', 'scroll'].includes(getComputedStyle(el).overflowX)) return false;
                el.scrollLeft = 50;
                return el.scrollLeft > 0;
            });
            return { inside: rect.left >= -0.5 && rect.right <= document.documentElement.clientWidth + 0.5, scrolls };
        }"""
    )
    assert state == {"inside": True, "scrolls": True}  # AC-responsive-layout-008/3


def test_author_buttons_fit_phone(page, api, record_property):
    record_property("wi", "AC-responsive-layout-009")
    _, token = _register(api)
    article = _create_article(api, token)
    _size(page)
    _log_in(page, token)
    _open(page, f"/article/{article['slug']}")
    # Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
    buttons = {
        "Makaleyi Düzenle": page.locator(".article-page").get_by_role(
            "link", name=re.compile(r"Makaleyi Düzenle\s*$")
        ),
        "Linki Kopyala": page.get_by_role("button", name=re.compile(r"Linki Kopyala\s*$")),
        "Diğer işlemler": page.get_by_role("button", name=re.compile(r"Diğer işlemler\s*$")),
    }
    for locator in buttons.values():
        expect(locator.first).to_be_visible()
    page.wait_for_load_state("networkidle")
    assert _outside(buttons) == []  # AC-responsive-layout-009/1
    assert _overlapping(buttons) == []  # AC-responsive-layout-009/2
    buttons["Diğer işlemler"].click()
    menu = {
        name: page.get_by_role("button", name=re.compile(rf"{name}\s*$"))
        for name in ("Makaleyi Sabitle", "Yorumları Kapat", "Makaleyi Sil")
    }
    for locator in menu.values():
        expect(locator).to_be_visible()

    def not_fully_on_screen():
        return [name for name, locator in menu.items() if not _fully_on_screen(_box(locator))]

    assert _eventually(page, not_fully_on_screen, lambda names: not names) == []  # AC-responsive-layout-009/3
    assert _overlapping(menu) == []  # AC-responsive-layout-009/4


def test_other_pages_fit_phone(page, api, record_property):
    record_property("wi", "AC-responsive-layout-010")
    username, token = _register(api)
    author, author_token = _register(api)
    status, body = api.put("/api/user", {"user": {"bio": _long_word(200)}}, token=token)
    assert status == 200, f"ön koşul: bio kaydedilemedi ({status}, {body})"
    status, body = api.post(f"/api/profiles/{author}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    title = _long_word(80)
    slug = _create_article(api, author_token, title=title)["slug"]
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"
    _size(page)
    overflow, outside = {}, {}

    def measure(path, ready):
        page.goto(path)
        expect(ready.first).to_be_visible()
        page.wait_for_load_state("networkidle")
        overflow[path] = _overflow(page)
        # Ekran okuyucu için gizlenmiş (1 px) öğeler görünen sayılmaz.
        outside[path] = page.locator("input, textarea, select, button").evaluate_all(
            """elements => elements.filter(el => {
                const rect = el.getBoundingClientRect();
                const shown = rect.width > 1 && rect.height > 1 && getComputedStyle(el).visibility !== 'hidden';
                return shown && (rect.left < -0.5 || rect.right > document.documentElement.clientWidth + 0.5);
            }).map(el => el.outerHTML.slice(0, 80))"""
        )

    _log_in(page, token)
    measure("/editor", page.locator('input[name="title"]'))
    measure("/settings", page.locator('input[name="username"]'))
    measure(f"/profile/{username}", page.locator(".user-img"))
    measure("/reading-list", page.locator(".article-preview").filter(has_text=title))
    measure("/notifications", page.get_by_text(title))
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    measure("/login", page.locator('input[name="email"]'))
    measure("/register", page.locator('input[name="username"]'))
    measure("/forgot-password", page.locator('input[name="email"]'))
    measure("/reset-password?token=abc", page.locator('input[name="password"]'))
    assert {path: value for path, value in overflow.items() if value} == {}  # AC-responsive-layout-010/1
    assert {path: items for path, items in outside.items() if items} == {}  # AC-responsive-layout-010/2


def test_buttons_at_page_end_are_not_covered(page, api, record_property):
    record_property("wi", "AC-responsive-layout-011")
    _, token = _register(api)
    _size(page)
    _log_in(page, token)

    def clickable(path, name):
        """Sayfanın en altında butonun ortasındaki en üst öğe butonun kendisi mi."""
        _open(page, path)
        button = page.get_by_role("button", name=name)
        expect(button).to_be_visible()
        page.wait_for_load_state("networkidle")
        _scroll_to_end(page)
        return _eventually(
            page,
            lambda: button.evaluate(
                """button => {
                    const rect = button.getBoundingClientRect();
                    const top = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
                    return top !== null && button.contains(top);
                }"""
            ),
            bool,
        )

    assert clickable("/editor", "Makaleyi Yayımla")  # AC-responsive-layout-011/1
    assert clickable("/settings", "Hesabı Sil")  # AC-responsive-layout-011/2


# Alt menüde okuma listesi linkinin adı Listem'dir


def test_phone_listem_opens_reading_list(page, api, base_url, record_property):
    record_property("wi", "AC-responsive-layout-021")
    _, token = _register(api)
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    page.locator(".navbar").get_by_role("link", name="Listem", exact=True).click()
    expect(page).to_have_url(base_url.rstrip("/") + "/reading-list")  # AC-responsive-layout-021/1
    expect(page.get_by_role("heading", name="Okuma Listesi", exact=True)).to_be_visible()  # AC-responsive-layout-021/2
    _size(page, BREAKPOINT)

    def written():
        link = _link(page, "/reading-list")
        return tuple(link.evaluate(_LABEL_JS, name)["written"] for name in ("Okuma Listesi", "Listem"))

    wide = _eventually(page, written, lambda value: value == (True, False))
    assert wide == (True, False)  # AC-responsive-layout-021/3


# Alt menüdeki yazılar ve simgeler aynı hizadadır

# `root` içinde `name` içeren görünür yazının satır sayısı ve üst kenarı.
_TEXT_LINES_JS = """
(root, name) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const tops = [];
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (name !== null && !node.textContent.includes(name)) continue;
        if (!node.textContent.trim() || getComputedStyle(node.parentElement).visibility === 'hidden') continue;
        const box = node.parentElement.getBoundingClientRect();
        if (box.width <= 1 || box.height <= 1) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        tops.push(...[...range.getClientRects()].filter(r => r.width > 1 && r.height > 1).map(r => r.top));
    }
    tops.sort((a, b) => a - b);
    const lines = tops.filter((top, index) => index === 0 || top - tops[index - 1] > 4).length;
    return { lines, top: tops.length ? tops[0] : null };
}
"""

# Linkin simgesinin ya da avatarının dikey orta noktası; yoksa `null`.
_ICON_MIDDLE_JS = """
link => {
    const shown = el => {
        const rect = el.getBoundingClientRect();
        return rect.width >= 12 && rect.height >= 12 && getComputedStyle(el).visibility !== 'hidden';
    };
    const icon = [...link.querySelectorAll('svg, img')].find(shown)
        ?? [...link.querySelectorAll('*')].find(el => !el.textContent.trim() && shown(el));
    if (!icon) return null;
    const rect = icon.getBoundingClientRect();
    return rect.top + rect.height / 2;
}
"""


def _spread(values):
    """En büyük ile en küçük arasındaki fark; eksik değer varsa sonsuz."""
    values = list(values)
    return float("inf") if None in values else max(values) - min(values)


def _add_unread_notifications(api, token, count):
    """`token` kullanıcısının makalesine başka bir kullanıcıya `count` yorum yaptırır."""
    _, other = _register(api)
    slug = _create_article(api, token)["slug"]
    for number in range(count):
        _comment(api, other, slug, f"yorum {number}")


def test_phone_bottom_menu_is_aligned(page, api, record_property):
    record_property("wi", "AC-responsive-layout-022")
    username, token = _register(api)
    _add_unread_notifications(api, token, 1)
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    links = _page_links(username)
    expect(_link(page, "/notifications").locator(".notification-count")).to_be_visible()
    expect(_link(page, f"/profile/{username}")).to_have_count(1)
    page.wait_for_load_state("networkidle")

    def read():
        texts = {name: _link(page, href).evaluate(_TEXT_LINES_JS, name) for name, href in links.items()}
        icons = [_link(page, href).evaluate(_ICON_MIDDLE_JS) for href in links.values()]
        lines = {name: text["lines"] for name, text in texts.items()}
        return lines, _spread(text["top"] for text in texts.values()), _spread(icons)

    lines, tops, middles = _eventually(
        page, read, lambda v: set(v[0].values()) == {1} and v[1] <= 1 and v[2] <= 1
    )
    assert lines == {name: 1 for name in links}  # AC-responsive-layout-022/1
    assert tops <= 1  # AC-responsive-layout-022/2
    assert middles <= 1  # AC-responsive-layout-022/3


# Bildirim sayısı menü hizasını bozmaz


def test_unread_count_does_not_shift_menu_text(page, api, record_property):
    record_property("wi", "AC-responsive-layout-023")
    _, token = _register(api)
    _add_unread_notifications(api, token, 2)
    _size(page)
    _log_in(page, token)
    counts, offsets = {}, {}
    for width in (PHONE, 1280):
        _size(page, width)
        _open(page, "/")
        count = _link(page, "/notifications").locator(".notification-count")
        expect(count).to_be_visible()
        page.wait_for_load_state("networkidle")
        counts[width] = count.inner_text().strip()

        def read():
            return _spread(
                _link(page, href).evaluate(_TEXT_LINES_JS, name)["top"]
                for name, href in (("Bildirimler", "/notifications"), ("Ana Sayfa", "/"))
            )

        offsets[width] = _eventually(page, read, lambda value: value <= 1)
    assert counts == {PHONE: "2", 1280: "2"}  # AC-responsive-layout-023/1
    assert {width: value for width, value in offsets.items() if value > 1} == {}  # AC-responsive-layout-023/2


# Ana sayfa sekmeleri telefonda tek satırdadır

FEED_TABS = ("Akışım", "Genel Akış", "En Beğenilenler")

# Yazının en soldaki kenarı.
_TEXT_LEFT_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    return Math.min(...[...range.getClientRects()].filter(r => r.width > 1 && r.height > 1).map(r => r.left));
}
"""


def _feed_tab(page, name):
    return page.locator(".feed-toggle").get_by_role("link", name=name)


def test_phone_feed_tabs_are_on_one_line(page, api, record_property):
    record_property("wi", "AC-responsive-layout-024")
    _, token = _register(api)
    _size(page)
    _log_in(page, token)
    _open(page, "/")
    for name in FEED_TABS:
        expect(_feed_tab(page, name)).to_be_visible()
    page.wait_for_load_state("networkidle")

    def read():
        return {name: _feed_tab(page, name).evaluate(_TEXT_LINES_JS, None) for name in FEED_TABS}

    texts = _eventually(
        page,
        read,
        lambda v: all(text["lines"] == 1 for text in v.values()) and _spread(text["top"] for text in v.values()) <= 1,
    )
    assert _spread(text["top"] for text in texts.values()) <= 1  # AC-responsive-layout-024/1
    assert {name: text["lines"] for name, text in texts.items()} == {name: 1 for name in FEED_TABS}  # AC-responsive-layout-024/2

    def offset():
        return abs(_feed_tab(page, "Akışım").evaluate(_TEXT_LEFT_JS) - _brand(page).bounding_box()["x"])

    assert _eventually(page, offset, lambda value: value <= 1) <= 1  # AC-responsive-layout-024/3
    assert _overflow(page) == 0  # AC-responsive-layout-024/4


def test_long_tag_tab_scrolls_only_the_tab_row(page, api, record_property):
    record_property("wi", "AC-responsive-layout-025")
    tag = _long_word(80)
    _, token = _register(api)
    _create_article(api, token, tagList=[tag])
    _size(page)
    _log_in(page, token)
    _open(page, f"/tag/{tag}")
    tabs = page.locator(".feed-toggle a")
    selected = tabs.filter(has_text=tag)
    expect(tabs).to_have_count(4)
    expect(selected).to_be_attached()
    page.wait_for_load_state("networkidle")

    def read():
        texts = [tabs.nth(index).evaluate(_TEXT_LINES_JS, None) for index in range(4)]
        return [text["lines"] for text in texts], _spread(text["top"] for text in texts)

    lines, tops = _eventually(page, read, lambda v: v[0] == [1] * 4 and v[1] <= 1)
    assert lines == [1] * 4 and tops <= 1  # AC-responsive-layout-025/1
    # Sekmenin ekranda kalan kısmının ortasındaki en üst öğe sekmenin kendisi olmalı (satır tarafından kırpılmamalı).
    seen = _eventually(
        page,
        lambda: selected.evaluate(
            """tab => {
                const rect = tab.getBoundingClientRect();
                const left = Math.max(rect.left, 0);
                const right = Math.min(rect.right, document.documentElement.clientWidth);
                if (right - left <= 1) return false;
                const top = document.elementFromPoint((left + right) / 2, rect.top + rect.height / 2);
                return top !== null && tab.contains(top);
            }"""
        ),
        bool,
    )
    assert seen  # AC-responsive-layout-025/2
    scrollable = selected.evaluate(
        """tab => {
            for (let node = tab.parentElement; node && node !== document.body; node = node.parentElement) {
                if (!['auto', 'scroll'].includes(getComputedStyle(node).overflowX)) continue;
                if (node.scrollWidth <= node.clientWidth) continue;
                const start = node.scrollLeft;
                node.scrollTo({ left: 0, behavior: 'instant' });
                const first = node.scrollLeft;
                node.scrollTo({ left: node.scrollWidth, behavior: 'instant' });
                const last = node.scrollLeft;
                node.scrollTo({ left: start, behavior: 'instant' });
                if (first !== last) return true;
            }
            return false;
        }"""
    )
    assert scrollable  # AC-responsive-layout-025/3
    assert _overflow(page) == 0  # AC-responsive-layout-025/4
