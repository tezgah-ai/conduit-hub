"""member-pages capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
TRANSPARENT = "rgba(0, 0, 0, 0)"
MIN_CONTRAST = 4.5
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5
LIST_URL = re.compile(r"/api/notifications(\?[^/]*)?$")
READ_URL = re.compile(r"/api/notifications/read$")
FOLLOW_URL = re.compile(r"/api/profiles/[^/?]+/follow$")

# `docs/design/kanal.html`'deki `PAL` listesi: (zemin, kanal, öne çıkan kanal, yazı).
PAL = [
    ("#0d5c3a", "#1b7850", "#f6d64a", "#ffffff"),
    ("#1d3bc1", "#3454dc", "#ffa98a", "#ffffff"),
    ("#e8502f", "#f27153", "#fff0cf", "#240800"),
    ("#571b45", "#75305f", "#ffb3c7", "#ffffff"),
    ("#f3b62a", "#ffcb58", "#1d3bc1", "#2b1d00"),
    ("#0a4a57", "#17687a", "#9ff0d4", "#ffffff"),
]

# Eşleşen her görünür öğenin (ve kendi metni olan alt öğelerinin) görünen zeminini ve metin rengini,
# ata zeminleri ve saydamlık dahil canvas'ta üst üste boyayarak bulur.
_PAINT_JS = """
(elements) => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha = 1) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const visible = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
    const hasOwnText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    return elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText).filter(visible).map(el => {
        const chain = [];
        for (let node = el; node; node = node.parentElement) chain.unshift(node);
        paint('#ffffff');
        let opacity = 1;
        for (const node of chain) {
            const style = getComputedStyle(node);
            opacity *= Number(style.opacity);
            paint(style.backgroundColor, opacity);
        }
        const background = pixel();
        paint(getComputedStyle(el).color, opacity);
        return { label: el.textContent.trim().slice(0, 30), background, color: pixel() };
    });
}
"""

# Öğenin ata zeminleriyle birlikte görünen zemin rengi.
_BACKGROUND_JS = """
el => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const chain = [];
    for (let node = el; node; node = node.parentElement) chain.unshift(node);
    for (const color of ['#ffffff', ...chain.map(node => getComputedStyle(node).backgroundColor)]) {
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    }
    return Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
}
"""

# Öğenin içeriğinin (metninin) kapladığı kutu; blok öğenin kendi genişliği değil.
_TEXT_BOX_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const box = range.getBoundingClientRect();
    return { x: box.x, y: box.y, width: box.width, height: box.height };
}
"""

# Öğenin içindeki her görünür metin parçasının yatay sınırları.
_TEXT_EDGES_JS = """
el => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const edges = [];
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        for (const box of range.getClientRects()) edges.push([box.left, box.right]);
    }
    return edges;
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake", username=None):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = username or _unique(prefix)
    user = {"username": username, "email": f"{_unique('uye')}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _set_bio(api, token, bio):
    status, body = api.put("/api/user", {"user": {"bio": bio}}, token=token)
    assert status == 200, f"ön koşul: bio yazılamadı ({status}, {body})"


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": _unique("Açıklama"), "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _save_for_later(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


# `docs/design/kanal.html`'deki renk kuralı


def _hash(text):
    value = 2166136261
    for char in text:
        value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
    value ^= value >> 15
    value = (value * 2246822519) & 0xFFFFFFFF
    return value ^ (value >> 13)


def _pal_index(username):
    return _hash(username) % 6


def _username_for_pal(index):
    """`PAL` sırası `index` olan yeni, benzersiz bir username."""
    while True:
        username = _unique("jake")
        if _pal_index(username) == index:
            return username


def _rgb(color):
    return "rgb({}, {}, {})".format(*(int(color[i:i + 2], 16) for i in (1, 3, 5)))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # 900 px altında linkte username yerine `Profil` yazar; adres her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _set_theme(page, theme):
    """Temayı saklar; sonraki `goto` bu temayla açılır."""
    page.goto("/")
    page.evaluate("theme => localStorage.setItem('theme', theme)", theme)


def _user_info(page):
    return page.locator(".user-info")


def _username_text(page, username):
    return _user_info(page).get_by_text(username, exact=True).first


def _wait_profile(page, username):
    expect(_username_text(page, username)).to_be_visible()
    page.wait_for_load_state("networkidle")


def _named_button(page, label, username):
    # Düğmedeki ikon karakteri ada karışabilir.
    return _user_info(page).get_by_role("button", name=re.compile(rf"{label}: {re.escape(username)}\s*$"))


def _settings_link(page):
    return _user_info(page).get_by_role("link", name="Profil Ayarlarını Düzenle")


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _text_box(locator):
    expect(locator).to_be_visible()
    return locator.evaluate(_TEXT_BOX_JS)


def _gap(first, second):
    """İki kutu arasındaki boşluk (yatay ya da dikey); üst üste biniyorlarsa negatif."""
    horizontal = max(second["x"] - first["x"] - first["width"], first["x"] - second["x"] - second["width"])
    vertical = max(second["y"] - first["y"] - first["height"], first["y"] - second["y"] - second["height"])
    return max(horizontal, vertical)


def _is_pill(locator):
    """Dört köşenin `border-radius` değeri de yüksekliğin yarısından küçük değil mi."""
    return locator.evaluate(
        """el => {
            const height = el.getBoundingClientRect().height;
            const style = getComputedStyle(el);
            return ['TopLeft', 'TopRight', 'BottomLeft', 'BottomRight'].every(corner => {
                const value = style[`border${corner}Radius`].split(' ')[0];
                const radius = value.endsWith('%') ? parseFloat(value) * height / 100 : parseFloat(value);
                return radius >= height / 2 - 0.5;
            });
        }"""
    )


def _scroll_and_client_width(page):
    return page.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")


def _client_width(page):
    return page.evaluate("() => document.documentElement.clientWidth")


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _low_contrast(page, locators):
    """`{ad: locator}` içindeki kontrastı yetersiz ya da görünmeyen metinler; hepsi okunursa boş liste."""
    for locator in locators.values():
        expect(locator).to_be_visible()

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: '{item['label']}' kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _is_read_response(response):
    return response.request.method == "POST" and bool(READ_URL.search(response.url))


def _items(page):
    return page.locator(".notification-item")


def _open_notifications_and_wait_read(page, username, token):
    """`/notifications` adresini açar; okunmuş yapılıp navbar'daki sayı kaybolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    with page.expect_response(_is_read_response):
        page.goto("/notifications")
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(_items(page).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.locator(".notification-count")).to_have_count(0)


def _unread_mark(row):
    return row.get_by_role("img", name="Okunmadı", exact=True).and_(row.locator(".unread-mark"))


# Profilin renkli başlık bandı


def test_band_color_comes_from_username(page, api, record_property):
    record_property("wi", "AC-member-pages-001")
    username, _ = _register(api)
    color = _rgb(PAL[_pal_index(username)][0])
    for theme in ("light", "dark"):
        _set_theme(page, theme)
        page.goto(f"/profile/{username}")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        _wait_profile(page, username)
        expect(_user_info(page)).to_have_css("background-color", color)  # AC-member-pages-001/1
    art = page.locator('.user-info .cover[aria-hidden="true"] svg')
    expect(art).to_have_count(1)  # AC-member-pages-001/2
    width = _user_info(page).evaluate("el => el.getBoundingClientRect().width")
    assert abs(width - _client_width(page)) <= EPSILON  # AC-member-pages-001/3


def test_same_user_gets_same_art(page, api, record_property):
    record_property("wi", "AC-member-pages-002")
    first, _ = _register(api)
    second, _ = _register(api)

    def paths(username):
        page.goto(f"/profile/{username}")
        _wait_profile(page, username)
        locator = page.locator(".user-info .cover path")
        expect(locator.first).to_be_attached()
        return locator.evaluate_all("elements => elements.map(el => el.getAttribute('d'))")

    opened, other, reopened = paths(first), paths(second), paths(first)
    assert opened == reopened  # AC-member-pages-002/1
    assert other != opened  # AC-member-pages-002/2


# Profil bandının yerleşimi


def test_art_is_on_the_right_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-member-pages-003")
    username, token = _register(api)
    bio = _unique("bio")
    _set_bio(api, token, bio)
    page.set_viewport_size({"width": 1280, "height": 720})
    page.goto(f"/profile/{username}")
    _wait_profile(page, username)
    name = _text_box(_username_text(page, username))
    about = _text_box(_user_info(page).get_by_text(bio))
    followers = _text_box(page.locator(".user-info .followers-count"))
    cover = _box(page.locator(".user-info .cover"))
    assert all(cover["x"] > text["x"] + text["width"] for text in (name, about, followers))  # AC-member-pages-003/1
    avatar = _box(page.locator(".user-img"))
    lefts = [avatar["x"], name["x"], followers["x"]]
    assert max(lefts) - min(lefts) <= 2  # AC-member-pages-003/2


def test_art_is_on_top_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-member-pages-004")
    username, _ = _register(api)
    page.set_viewport_size({"width": 360, "height": 740})
    page.goto(f"/profile/{username}")
    _wait_profile(page, username)
    cover = _box(page.locator(".user-info .cover"))
    avatar = _box(page.locator(".user-img"))
    assert cover["y"] + cover["height"] <= avatar["y"] + EPSILON  # AC-member-pages-004/1
    assert abs(cover["height"] - 110) <= EPSILON  # AC-member-pages-004/2


# Profil bandındaki yazılar okunur


def test_band_texts_are_readable_on_all_colors(page, api, record_property):
    record_property("wi", "AC-member-pages-005")
    profiles = []
    for index in range(len(PAL)):
        username, token = _register(api, username=_username_for_pal(index))
        bio = _unique("bio")
        _set_bio(api, token, bio)
        profiles.append((username, bio))
    viewer, viewer_token = _register(api)
    _open_as(page, viewer, viewer_token, "/")
    problems = []
    for theme in ("light", "dark"):
        _set_theme(page, theme)
        for index, (username, bio) in enumerate(profiles):
            page.goto(f"/profile/{username}")
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            _wait_profile(page, username)
            texts = {
                "username": _username_text(page, username),
                "bio": _user_info(page).get_by_text(bio),
                "takipçi sayısı": page.locator(".user-info .followers-count"),
                "Takip et": _named_button(page, "Takip et", username),
                "Engelle": _named_button(page, "Engelle", username),
            }
            problems += [f"{theme} PAL {index}: {problem}" for problem in _low_contrast(page, texts)]
    assert problems == []  # AC-member-pages-005/1


def test_band_error_text_is_readable(page, api, record_property):
    record_property("wi", "AC-member-pages-006")
    username, _ = _register(api, username=_username_for_pal(2))
    viewer, token = _register(api)
    page.route(FOLLOW_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, viewer, token, f"/profile/{username}")
    _named_button(page, "Takip et", username).click()
    error = _user_info(page).get_by_text("İstek tamamlanamadı").first
    expect(error).to_be_visible()  # AC-member-pages-006/1
    assert _low_contrast(page, {"hata metni": error}) == []  # AC-member-pages-006/2


# Profil butonları birbirine değmez


def test_follow_and_block_buttons_are_separate(page, api, record_property):
    record_property("wi", "AC-member-pages-007")
    username, _ = _register(api)
    viewer, token = _register(api)
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_as(page, viewer, token, f"/profile/{username}")
    page.wait_for_load_state("networkidle")
    follow = _named_button(page, "Takip et", username)
    block = _named_button(page, "Engelle", username)
    follow_box, block_box = _box(follow), _box(block)
    assert _gap(follow_box, block_box) >= 8 - EPSILON  # AC-member-pages-007/1
    assert min(follow_box["height"], block_box["height"]) >= 44 - EPSILON  # AC-member-pages-007/2
    assert [_is_pill(follow), _is_pill(block)] == [True, True]  # AC-member-pages-007/3


def test_long_username_buttons_fit_on_phone(page, api, record_property):
    record_property("wi", "AC-member-pages-008")
    username, _ = _register(api, username=("jake" + uuid.uuid4().hex * 3)[:100])
    viewer, token = _register(api)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, viewer, token, f"/profile/{username}")
    page.wait_for_load_state("networkidle")
    boxes = [_box(_named_button(page, label, username)) for label in ("Takip et", "Engelle")]
    width = _client_width(page)
    assert all(box["x"] >= 0 and box["x"] + box["width"] <= width + EPSILON for box in boxes)  # AC-member-pages-008/1
    assert _gap(*boxes) >= 8 - EPSILON  # AC-member-pages-008/2
    scroll_width, client_width = _scroll_and_client_width(page)
    assert scroll_width <= client_width  # AC-member-pages-008/3


def test_own_profile_settings_link_is_pill(page, api, record_property):
    record_property("wi", "AC-member-pages-009")
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{username}")
    page.wait_for_load_state("networkidle")
    link = _settings_link(page)
    assert _box(link)["height"] >= 44 - EPSILON  # AC-member-pages-009/1
    assert _is_pill(link)  # AC-member-pages-009/2


# Profil sekmeleri hap biçimindedir


def test_active_tab_has_background(page, api, record_property):
    record_property("wi", "AC-member-pages-010")
    username, _ = _register(api)
    page.goto(f"/profile/{username}")
    _wait_profile(page, username)
    profile = page.locator(".profile-page")
    favorites = profile.get_by_role("link", name="Favori Makaleler")
    articles = profile.get_by_role("link", name="Makaleler", exact=True)
    favorites.click()
    expect(page).to_have_url(re.compile(r"/favorites$"))
    page.wait_for_load_state("networkidle")
    # Fare sekmenin üzerinde kalırsa `hover` zemini etkin sekme zemini sanılabilir.
    page.mouse.move(0, 0)

    def backgrounds():
        own = favorites.evaluate("el => getComputedStyle(el).backgroundColor")
        return own, favorites.evaluate(_BACKGROUND_JS), page.locator("body").evaluate(_BACKGROUND_JS)

    own, seen, page_color = _eventually(page, backgrounds, lambda v: v[0] != TRANSPARENT and v[1] != v[2])
    assert own != TRANSPARENT and seen != page_color  # AC-member-pages-010/1
    expect(articles).to_have_css("background-color", TRANSPARENT)  # AC-member-pages-010/2
    shapes = [
        (_box(tab)["height"] >= 44 - EPSILON, tab.evaluate("el => getComputedStyle(el).borderBottomWidth"))
        for tab in (favorites, articles)
    ]
    assert shapes == [(True, "0px"), (True, "0px")]  # AC-member-pages-010/3


def test_three_tabs_on_phone(page, api, base_url, record_property):
    record_property("wi", "AC-member-pages-011")
    username, token = _register(api)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, username, token, f"/profile/{username}")
    page.locator(".profile-page").get_by_role("link", name="Taslaklar", exact=True).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/drafts"))  # AC-member-pages-011/1
    page.wait_for_load_state("networkidle")
    scroll_width, client_width = _scroll_and_client_width(page)
    assert scroll_width <= client_width  # AC-member-pages-011/2


# Profil ve okuma listesi satırları


def test_row_title_is_above_author(page, api, record_property):
    record_property("wi", "AC-member-pages-012")
    username, token = _register(api)
    article = _create_article(api, token)
    _save_for_later(api, token, article["slug"])
    _open_as(page, username, token, "/")
    ordered, heights, gaps = [], [], []
    for path in (f"/profile/{username}", "/reading-list"):
        page.goto(path)
        row = page.locator(".article-preview").filter(has_text=article["title"])
        expect(row).to_be_visible()
        page.wait_for_load_state("networkidle")
        title = _text_box(row.get_by_text(article["title"], exact=True))
        description = _text_box(row.get_by_text(article["description"], exact=True))
        author = _text_box(row.locator(".author"))
        button = _box(row.locator(".btn-outline-primary"))
        ordered.append(
            title["y"] + title["height"] <= description["y"] + EPSILON
            and description["y"] + description["height"] <= author["y"] + EPSILON
        )
        heights.append(button["height"])
        gaps += [_gap(button, text) for text in (title, description, author)]
    assert ordered == [True, True]  # AC-member-pages-012/1
    assert min(heights) >= 44 - EPSILON  # AC-member-pages-012/2
    assert min(gaps) >= -EPSILON  # AC-member-pages-012/3


def test_row_width_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-member-pages-013")
    username, token = _register(api)
    article = _create_article(api, token)
    _save_for_later(api, token, article["slug"])
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_as(page, username, token, "/reading-list")
    row = page.locator(".article-preview").filter(has_text=article["title"])
    widths = [_box(row)["width"]]
    heading = page.get_by_role("heading", name="Okuma Listesi", exact=True)
    expect(heading).to_have_css("font-size", "48px")  # AC-member-pages-013/2
    page.goto(f"/profile/{username}")
    _wait_profile(page, username)
    widths.append(_box(row)["width"])
    assert max(widths) <= 800 + EPSILON  # AC-member-pages-013/1


# Bildirim satırları


def test_notification_row_has_avatar_and_bold_name(page, api, record_property):
    record_property("wi", "AC-member-pages-014")
    author, author_token = _register(api, "yazar")
    ali, ali_token = _register(api, "ali")
    _follow(api, ali_token, author)
    page.set_viewport_size({"width": 1280, "height": 720})
    _open_as(page, author, author_token, "/notifications")
    item = _items(page)
    avatar = _box(item.locator("img"))
    assert (round(avatar["width"]), round(avatar["height"])) == (40, 40)  # AC-member-pages-014/1
    name = item.get_by_text(ali, exact=True)
    expect(name).to_be_visible()
    assert int(name.evaluate("el => getComputedStyle(el).fontWeight")) >= 700  # AC-member-pages-014/2
    expect(item).to_have_text(f"{ali} sizi takip etmeye başladı")  # AC-member-pages-014/3
    row = _box(item)
    assert row["height"] >= 72 - EPSILON and row["width"] <= 660 + EPSILON  # AC-member-pages-014/4


def test_empty_part_of_row_is_link(page, api, base_url, record_property):
    record_property("wi", "AC-member-pages-015")
    username, token = _register(api)
    follower, follower_token = _register(api, "ali")
    _follow(api, follower_token, username)
    _open_as(page, username, token, "/notifications")
    expect(_items(page)).to_contain_text(follower)
    page.wait_for_load_state("networkidle")
    row = _box(_items(page))
    # Sağ uçtaki okunmadı noktasının solunda kalan boş nokta.
    page.mouse.click(row["x"] + row["width"] - 30, row["y"] + row["height"] / 2)
    expect(page).to_have_url(_url(base_url, f"/profile/{follower}"))  # AC-member-pages-015/1


def test_long_title_notification_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-member-pages-016")
    username, token = _register(api)
    article = _create_article(api, token, title=(uuid.uuid4().hex * 3)[:80])
    _, commenter_token = _register(api)
    path = f"/api/articles/{article['slug']}/comments"
    status, body = api.post(path, {"comment": {"body": "It takes a Jacobian"}}, token=commenter_token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, username, token, "/notifications")
    item = _items(page)
    expect(item).to_contain_text(article["title"])
    avatar = _box(item.locator("img"))
    mark = _box(item.locator(".unread-mark"))
    page.wait_for_load_state("networkidle")
    edges = item.evaluate(_TEXT_EDGES_JS)
    edges += [[box["x"], box["x"] + box["width"]] for box in (avatar, mark)]
    width = _client_width(page)
    assert all(left >= 0 and right <= width + EPSILON for left, right in edges)  # AC-member-pages-016/1
    scroll_width, client_width = _scroll_and_client_width(page)
    assert scroll_width <= client_width  # AC-member-pages-016/2


# Okunmamış bildirim işareti


def test_only_new_notification_is_marked(page, api, record_property):
    record_property("wi", "AC-member-pages-017")
    username, token = _register(api)
    ali, ali_token = _register(api, "ali")
    _follow(api, ali_token, username)
    status, body = api.post("/api/notifications/read", token=token)
    assert status == 200, f"ön koşul: bildirimler okunmuş yapılamadı ({status}, {body})"
    ayse, ayse_token = _register(api, "ayse")
    _follow(api, ayse_token, username)
    _open_notifications_and_wait_read(page, username, token)
    new_row = _items(page).filter(has_text=ayse)
    old_row = _items(page).filter(has_text=ali)
    expect(old_row).to_be_visible()
    expect(_unread_mark(new_row)).to_be_visible()  # AC-member-pages-017/1
    expect(old_row.locator(".unread-mark")).to_have_count(0)  # AC-member-pages-017/2


def test_reopening_removes_mark(page, api, record_property):
    record_property("wi", "AC-member-pages-018")
    username, token = _register(api)
    _, follower_token = _register(api, "ali")
    _follow(api, follower_token, username)
    _open_notifications_and_wait_read(page, username, token)
    # Kontrol adımı: işaret hiç yokken "bulunmaz" satırı boş yere geçerdi.
    expect(_unread_mark(_items(page))).to_be_visible()
    with page.expect_response(lambda r: r.request.method == "GET" and bool(LIST_URL.search(r.url))):
        page.reload()
    expect(_items(page)).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.locator(".unread-mark")).to_have_count(0)  # AC-member-pages-018/1


# Telefonda profil sekmeleri


# Öğenin metninin kaç satıra yayıldığı: dikeyde üst üste binen metin kutuları aynı satır sayılır.
_LINE_COUNT_JS = """
el => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const boxes = [];
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        boxes.push(...[...range.getClientRects()].filter(box => box.width > 0));
    }
    let lines = 0;
    let bottom = -Infinity;
    for (const box of boxes.sort((a, b) => a.top - b.top)) {
        if (box.top + box.height / 2 > bottom) {
            lines += 1;
            bottom = box.bottom;
        }
    }
    return lines;
}
"""


def test_three_tabs_stay_on_one_line_on_phone(page, api, base_url, record_property):
    record_property("wi", "AC-member-pages-019")
    username, token = _register(api)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, username, token, f"/profile/{username}")
    profile = page.locator(".profile-page")
    names = ("Makaleler", "Favori Makaleler", "Taslaklar")
    tabs = {name: profile.get_by_role("link", name=name, exact=True) for name in names}
    paths = ("", "/favorites", "/drafts")
    spreads, outside, lines, heights = {}, {}, {}, {}
    for step, path in zip(names, paths):
        tabs[step].click()
        expect(page).to_have_url(_url(base_url, f"/profile/{username}{path}"))
        page.wait_for_load_state("networkidle")
        page.evaluate("() => document.fonts.ready.then(() => true)")
        boxes = {name: _box(tab) for name, tab in tabs.items()}
        width = _client_width(page)
        tops = [box["y"] for box in boxes.values()]
        spreads[step] = max(tops) - min(tops)
        for name, box in boxes.items():
            if box["x"] < -EPSILON or box["x"] + box["width"] > width + EPSILON:
                outside[step, name] = (box["x"], box["x"] + box["width"])
            lines[step, name] = tabs[name].evaluate(_LINE_COUNT_JS)
            heights[step, name] = box["height"]
    assert {step: value for step, value in spreads.items() if value > 1} == {}  # AC-member-pages-019/1
    assert outside == {}  # AC-member-pages-019/2
    assert {key: value for key, value in lines.items() if value != 1} == {}  # AC-member-pages-019/3
    assert {key: value for key, value in heights.items() if value < 44 - EPSILON} == {}  # AC-member-pages-019/4
