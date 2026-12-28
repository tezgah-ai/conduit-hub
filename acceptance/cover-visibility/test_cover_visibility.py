"""cover-visibility capability acceptance test'leri (black-box).

Kullanıcılar, etiketler ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
CHECKBOX_NAME = "Kapakları gizle"
SAVE_NAME = "Ayarları Kaydet"
PAPER_PIXEL = [246, 239, 223]  # #f6efdf
MIN_CONTRAST = 4.5
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5
WIDE = {"width": 1280, "height": 720}
NARROW = {"width": 360, "height": 740}
VISIBLE_CARD_COVERS = ".article-preview .cover:visible"

# Eşleşen her görünür öğenin görünen zeminini (ata zeminleriyle birlikte, saydamlık dahil) canvas'ta
# üst üste boyar. `text` istenirse öğenin ve alt öğelerinin kendi metni olanlar için metin rengini de boyar.
_PAINT_JS = """
(elements, text) => {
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
    const targets = text
        ? elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText)
        : elements;
    return targets.filter(visible).map(el => {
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
        if (text) paint(getComputedStyle(el).color, opacity);
        return {
            label: el.textContent.trim().slice(0, 30),
            background,
            color: text ? pixel() : null,
        };
    });
}
"""

# Öğenin kenarlık ve iç boşluk hariç genişliği.
_CONTENT_WIDTH_JS = """
el => {
    const style = getComputedStyle(el);
    return el.getBoundingClientRect().width
        - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight)
        - parseFloat(style.borderLeftWidth) - parseFloat(style.borderRightWidth);
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _new_user():
    username = _unique("jake")
    return {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    user = _new_user()
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": _unique("Açıklama"), "body": _unique("Gövde")}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _save_for_later(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


def _hide_covers(api, token):
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200 and body["user"].get("hideCovers") is True, f"ön koşul: kapaklar gizlenemedi ({status}, {body})"


def _current_user(api, token):
    status, body = api.get("/api/user", token=token)
    assert status == 200, f"GET /api/user başarısız ({status}, {body})"
    return body["user"]


def _expected_lead(api):
    """`Genel Akış` ilk sayfasının manşeti: en çok beğenilen, eşitlikte en yeni makale."""
    status, body = api.get("/api/articles?limit=50&offset=0")
    assert status == 200, f"ön koşul: makale listesi alınamadı ({status}, {body})"
    return max(body["articles"], key=lambda a: (a["favoritesCount"], a["createdAt"]))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _visit(page, username, path):
    """Adresi açar ve oturum yüklenene kadar bekler (geniş ekranda)."""
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    _visit(page, username, path)


def _checkbox(page):
    by_name = page.get_by_role("checkbox", name=CHECKBOX_NAME, exact=True)
    return by_name.and_(page.locator('input[name="hideCovers"]'))


def _open_settings(page, user, token):
    """`/settings` sayfasını açar ve form kullanıcının bilgileriyle dolana kadar bekler."""
    _open_as(page, user["username"], token, "/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])


def _save(page):
    """`Ayarları Kaydet` butonuna basar ve `PUT /api/user` cevabını bekler."""
    with page.expect_response(lambda r: r.url.endswith("/api/user") and r.request.method == "PUT"):
        page.get_by_role("button", name=SAVE_NAME).click()


def _profile_link(page, username):
    return page.locator(f'.navbar a[href="/profile/{username}"]')


def _card(page, title):
    return page.locator(".article-preview").filter(has_text=title)


def _loaded_card(page, title):
    """Makalenin kartı görünene ve istekler bitene kadar bekler."""
    card = _card(page, title)
    expect(card).to_be_visible()
    page.wait_for_load_state("networkidle")
    return card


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


def _visible_background(locator):
    return locator.evaluate_all(_PAINT_JS, False)[0]["background"]


def _background_difference(page, locator):
    """Öğenin görünen zemini `body` zemininden farklıysa sorun listesi; aynıysa boş liste."""
    expect(locator).to_be_visible()

    def read():
        seen, body = _visible_background(locator), _visible_background(page.locator("body"))
        return [] if seen == body else [f"zemin {seen}, body {body}"]

    return _eventually(page, read, lambda problems: not problems)


def _low_contrast(page, locators):
    """`{ad: locator}` içindeki kontrastı yetersiz ya da görünmeyen metinler; hepsi okunursa boş liste."""
    for locator in locators.values():
        expect(locator).to_be_visible()

    def read():
        problems = []
        for name, locator in locators.items():
            items = locator.evaluate_all(_PAINT_JS, True)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: '{item['label']}' kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _content_width(locator):
    expect(locator).to_be_visible()
    return locator.evaluate(_CONTENT_WIDTH_JS)


def _width(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()["width"]


def _center(locator):
    expect(locator).to_be_visible()
    box = locator.bounding_box()
    return box["x"] + box["width"] / 2


# Kapak tercihinin hesapta saklanması


def test_new_account_shows_covers(api, record_property):
    record_property("wi", "AC-cover-visibility-001")
    status, body = api.post("/api/users", {"user": _new_user()})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    assert body["user"].get("hideCovers") is False  # AC-cover-visibility-001/1
    assert _current_user(api, body["user"]["token"]).get("hideCovers") is False  # AC-cover-visibility-001/2


def test_preference_is_saved_on_account(api, record_property):
    record_property("wi", "AC-cover-visibility-002")
    user, token = _register(api)
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200  # AC-cover-visibility-002/1
    assert body["user"].get("hideCovers") is True  # AC-cover-visibility-002/2
    status, body = api.post("/api/users/login", {"user": {"email": user["email"], "password": PASSWORD}})
    assert status == 200 and body["user"].get("hideCovers") is True  # AC-cover-visibility-002/3


def test_preference_not_sent_is_kept(api, record_property):
    record_property("wi", "AC-cover-visibility-003")
    _, token = _register(api)
    _hide_covers(api, token)
    status, body = api.put("/api/user", {"user": {"bio": "yeni"}}, token=token)
    assert status == 200  # AC-cover-visibility-003/1
    assert body["user"].get("hideCovers") is True  # AC-cover-visibility-003/2


def test_non_boolean_preference_is_rejected(api, record_property):
    record_property("wi", "AC-cover-visibility-004")
    _, token = _register(api)
    responses = [
        api.put("/api/user", {"user": {"hideCovers": value, "bio": "yeni"}}, token=token) for value in ("true", None)
    ]
    assert [status for status, _ in responses] == [422, 422]  # AC-cover-visibility-004/1
    assert [body for _, body in responses] == [{"errors": {"hideCovers": ["is invalid"]}}] * 2  # AC-cover-visibility-004/2
    current = _current_user(api, token)
    assert current["bio"] is None and current.get("hideCovers") is False  # AC-cover-visibility-004/3


# Ayarlar sayfasında kapak tercihi


def test_settings_checkbox(page, api, record_property):
    record_property("wi", "AC-cover-visibility-005")
    user, token = _register(api)
    _open_settings(page, user, token)
    checkbox = _checkbox(page)
    expect(checkbox).to_be_visible()
    expect(checkbox).not_to_be_checked()  # AC-cover-visibility-005/1
    heading = page.get_by_role("heading", name="Profil", exact=True).element_handle()
    button = page.get_by_role("button", name=SAVE_NAME, exact=True).element_handle()
    ordered = checkbox.evaluate(
        """(box, [heading, button]) => Boolean(heading.compareDocumentPosition(box) & Node.DOCUMENT_POSITION_FOLLOWING)
            && Boolean(box.compareDocumentPosition(button) & Node.DOCUMENT_POSITION_FOLLOWING)""",
        [heading, button],
    )
    assert ordered  # AC-cover-visibility-005/2
    navbar = page.locator(".navbar")
    found = [
        navbar.get_by_text(CHECKBOX_NAME),
        navbar.get_by_label(CHECKBOX_NAME),
        navbar.get_by_title(CHECKBOX_NAME),
        *(navbar.get_by_role(role, name=CHECKBOX_NAME) for role in ("link", "button", "checkbox")),
    ]
    assert [locator.count() for locator in found] == [0] * len(found)  # AC-cover-visibility-005/3


def test_hide_covers_from_form(page, api, base_url, record_property):
    record_property("wi", "AC-cover-visibility-006")
    user, token = _register(api)
    _open_settings(page, user, token)
    expect(_checkbox(page)).to_be_visible()
    _checkbox(page).check()
    _save(page)
    page.wait_for_load_state("networkidle")
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-cover-visibility-006/1
    assert _current_user(api, token).get("hideCovers") is True  # AC-cover-visibility-006/2
    page.reload()
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])
    expect(_checkbox(page)).to_be_checked()  # AC-cover-visibility-006/3


def test_show_covers_again_from_form(page, api, record_property):
    record_property("wi", "AC-cover-visibility-007")
    user, token = _register(api)
    article = _create_article(api, token)
    _hide_covers(api, token)
    _open_settings(page, user, token)
    expect(_checkbox(page)).to_be_checked()
    _checkbox(page).uncheck()
    _save(page)
    # Sayfa yenilenmeden, navbar'daki linkle geçilir.
    _profile_link(page, user["username"]).click()
    card = _card(page, article["title"])
    expect(card.locator(".cover")).to_be_visible()  # AC-cover-visibility-007/1
    assert _current_user(api, token).get("hideCovers") is False  # AC-cover-visibility-007/2


# Gizlenen kapaklar okuma sayfalarında görünmez


def test_no_covers_on_profile_and_article_page(page, api, record_property):
    record_property("wi", "AC-cover-visibility-008")
    user, token = _register(api)
    tag = _unique("t")
    article = _create_article(api, token, tagList=[tag])
    _hide_covers(api, token)
    _open_as(page, user["username"], token, f"/profile/{user['username']}")
    card = _loaded_card(page, article["title"])
    contents = [
        card.get_by_text(article["title"], exact=True),
        card.get_by_text(article["description"], exact=True),
        card.locator(".author").filter(has_text=user["username"]),
        card.get_by_text(tag, exact=True),
    ]
    for content in contents:
        expect(content).to_be_visible()  # AC-cover-visibility-008/1
    expect(card.locator(".cover:visible")).to_have_count(0)  # AC-cover-visibility-008/2
    _visit(page, user["username"], f"/article/{article['slug']}")
    page.wait_for_load_state("networkidle")
    banner = page.locator(".article-page .banner")
    texts = [banner.locator("h1").filter(has_text=article["title"]), page.locator(".article-content").get_by_text(article["body"])]
    for text in texts:
        expect(text).to_be_visible()  # AC-cover-visibility-008/3
    expect(banner.locator(".cover:visible")).to_have_count(0)  # AC-cover-visibility-008/4


def test_no_covers_on_home_tag_and_search(page, api, record_property):
    record_property("wi", "AC-cover-visibility-009")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    tag = _unique("t")
    article = _create_article(api, author_token, tagList=[tag])
    _hide_covers(api, reader_token)
    _open_as(page, reader["username"], reader_token, "/")
    cards, covers = {}, {}
    for path in ("/", f"/tag/{tag}", f"/?q={quote(article['title'])}"):
        _visit(page, reader["username"], path)
        expect(page.locator(".article-preview").first).to_be_visible()
        page.wait_for_load_state("networkidle")
        cards[path] = page.locator(".article-preview:visible").count()
        covers[path] = _eventually(page, page.locator(VISIBLE_CARD_COVERS).count, lambda v: v == 0)
    assert all(cards.values()), cards  # AC-cover-visibility-009/1
    assert not any(covers.values()), covers  # AC-cover-visibility-009/2


def test_no_covers_on_reading_list_and_drafts(page, api, record_property):
    record_property("wi", "AC-cover-visibility-010")
    user, token = _register(api)
    saved = _create_article(api, token, tagList=[_unique("t")])
    _save_for_later(api, token, saved["slug"])
    draft = _create_article(api, token, tagList=[_unique("t")], draft=True)
    _hide_covers(api, token)
    _open_as(page, user["username"], token, "/")
    covers = {}
    for path, article in (("/reading-list", saved), (f"/profile/{user['username']}/drafts", draft)):
        _visit(page, user["username"], path)
        card = _card(page, article["title"])
        expect(card.get_by_text(article["title"], exact=True)).to_be_visible()  # AC-cover-visibility-010/1
        page.wait_for_load_state("networkidle")
        covers[path] = _eventually(page, page.locator(VISIBLE_CARD_COVERS).count, lambda v: v == 0)
    assert not any(covers.values()), covers  # AC-cover-visibility-010/2


def test_profile_art_and_editor_preview_stay(page, api, record_property):
    record_property("wi", "AC-cover-visibility-015")
    user, token = _register(api)
    _hide_covers(api, token)
    _open_as(page, user["username"], token, f"/profile/{user['username']}")
    page.wait_for_load_state("networkidle")
    expect(page.locator(".user-info .cover")).to_be_visible()  # AC-cover-visibility-015/1
    _visit(page, user["username"], "/editor")
    page.wait_for_load_state("networkidle")
    expect(page.locator(".editor-page .cover")).to_be_visible()  # AC-cover-visibility-015/2


# Gizlenen kapağın rengi ve yeri kalmaz


def test_lead_is_on_plain_background(page, api, record_property):
    record_property("wi", "AC-cover-visibility-016")
    _, author_token = _register(api)
    reader, reader_token = _register(api)
    _create_article(api, author_token, tagList=[_unique("t")])
    description = _expected_lead(api)["description"]
    _hide_covers(api, reader_token)
    page.set_viewport_size(WIDE)
    _open_as(page, reader["username"], reader_token, "/")
    background_problems, text_problems, widths = [], [], []
    for theme in ("light", "dark"):
        page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
        _visit(page, reader["username"], "/")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        lead = page.locator(".lead-article")
        expect(lead).to_be_visible()
        page.wait_for_load_state("networkidle")
        background_problems += [f"{theme}: {problem}" for problem in _background_difference(page, lead)]
        texts = {
            f"{theme} başlık": lead.get_by_role("heading"),
            f"{theme} açıklama": lead.get_by_text(description, exact=True),
            f"{theme} yazar adı": lead.locator(".author"),
        }
        text_problems += _low_contrast(page, texts)
        widths.append((_width(lead.locator(".preview-body")), _content_width(lead)))
    assert background_problems == []  # AC-cover-visibility-016/1
    assert text_problems == []  # AC-cover-visibility-016/2
    assert all(abs(body - content) <= EPSILON for body, content in widths), widths  # AC-cover-visibility-016/3


def test_article_banner_is_on_plain_background(page, api, record_property):
    record_property("wi", "AC-cover-visibility-017")
    author, author_token = _register(api)
    reader, reader_token = _register(api)
    article = _create_article(api, author_token, tagList=[_unique("t")])
    _hide_covers(api, reader_token)
    page.set_viewport_size(WIDE)
    _open_as(page, reader["username"], reader_token, "/")
    background_problems, text_problems, offsets = [], [], []
    for view, theme, paper in (("açık", "light", None), ("koyu", "dark", None), ("kâğıt", "light", "on")):
        page.evaluate(
            """([theme, paper]) => {
                localStorage.setItem('theme', theme);
                if (paper) localStorage.setItem('paper', paper);
                else localStorage.removeItem('paper');
            }""",
            [theme, paper],
        )
        _visit(page, reader["username"], f"/article/{article['slug']}")
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
        expect(page.locator(".article-content p").first).to_be_visible()
        page.wait_for_load_state("networkidle")
        if paper:
            seen = _eventually(
                page, lambda: _visible_background(page.locator("body")), lambda v: v == PAPER_PIXEL
            )
            assert seen == PAPER_PIXEL, f"ön koşul: kâğıt görünümü açılmadı ({seen})"
        banner = page.locator(".article-page .banner")
        background_problems += [f"{view}: {problem}" for problem in _background_difference(page, banner)]
        texts = {
            f"{view} başlık": banner.locator("h1"),
            f"{view} açıklama": banner.get_by_text(article["description"], exact=True),
            f"{view} yazar adı": banner.locator(".article-meta .author"),
        }
        text_problems += _low_contrast(page, texts)
        offsets.append((view, abs(_center(banner.locator("> .container")) - _center(banner))))
    assert background_problems == []  # AC-cover-visibility-017/1
    assert text_problems == []  # AC-cover-visibility-017/2
    assert all(offset <= 1 for _, offset in offsets), offsets  # AC-cover-visibility-017/3


def test_list_rows_leave_no_room_for_cover(page, api, record_property):
    record_property("wi", "AC-cover-visibility-018")
    user, token = _register(api)
    article = _create_article(api, token, tagList=[_unique("t")])
    _save_for_later(api, token, article["slug"])
    _hide_covers(api, token)
    # Oturum geniş ekranda açılır: 900 px'ten dar ekranda menüde username yerine `Profil` yazar.
    _open_as(page, user["username"], token, "/")
    widths = []
    for viewport in (NARROW, WIDE):
        page.set_viewport_size(viewport)
        for path in (f"/profile/{user['username']}", "/reading-list"):
            page.goto(path)
            row = _loaded_card(page, article["title"])
            body, content = _eventually(
                page,
                lambda: (_width(row.locator(".preview-body")), _content_width(row)),
                lambda v: abs(v[0] - v[1]) <= EPSILON,
            )
            widths.append((viewport["width"], path, body, content))
    assert all(abs(body - content) <= EPSILON for *_, body, content in widths), widths  # AC-cover-visibility-018/1


# Kapak tercihi hesabı izler


def test_preference_applies_on_another_device(page, api, base_url, record_property):
    record_property("wi", "AC-cover-visibility-011")
    user, token = _register(api)
    article = _create_article(api, token)
    profile = f"/profile/{user['username']}"
    second_context = page.context.browser.new_context(base_url=base_url)
    try:
        second = second_context.new_page()
        for device in (page, second):
            _open_as(device, user["username"], token, profile)
            expect(_card(device, article["title"]).locator(".cover")).to_be_visible()
        _visit(page, user["username"], "/settings")
        expect(page.locator('input[name="username"]')).to_have_value(user["username"])
        expect(_checkbox(page)).to_be_visible()
        _checkbox(page).check()
        _save(page)
        second.reload()
        expect(second.locator(".navbar")).to_contain_text(user["username"])
        card = _loaded_card(second, article["title"])
        expect(card.locator(".cover:visible")).to_have_count(0)  # AC-cover-visibility-011/1
    finally:
        second_context.close()


def test_preference_applies_after_login(page, api, record_property):
    record_property("wi", "AC-cover-visibility-012")
    user, token = _register(api)
    article = _create_article(api, token)
    _hide_covers(api, token)
    page.goto("/login")
    page.fill('input[name="email"]', user["email"])
    page.fill('input[name="password"]', PASSWORD)
    page.get_by_role("button", name="Giriş Yap", exact=True).click()
    # Sayfa yenilenmeden, navbar'daki linkle geçilir.
    _profile_link(page, user["username"]).click()
    card = _loaded_card(page, article["title"])
    expect(card.locator(".cover:visible")).to_have_count(0)  # AC-cover-visibility-012/1


def test_preference_does_not_affect_others(page, api, record_property):
    record_property("wi", "AC-cover-visibility-013")
    author, author_token = _register(api)
    other, other_token = _register(api)
    article = _create_article(api, author_token)
    _hide_covers(api, author_token)
    profile = f"/profile/{author['username']}"
    for viewer in ("ziyaretçi", "başka kullanıcı"):
        if viewer == "ziyaretçi":
            page.goto(profile)
        else:
            _open_as(page, other["username"], other_token, profile)
        card = _loaded_card(page, article["title"])
        expect(card.locator(".cover")).to_be_visible()  # AC-cover-visibility-013/1


def test_covers_return_after_logout(page, api, base_url, record_property):
    record_property("wi", "AC-cover-visibility-014")
    user, token = _register(api)
    article = _create_article(api, token)
    _hide_covers(api, token)
    _open_settings(page, user, token)
    page.get_by_role("button", name="Çıkış Yap").click()
    expect(page).to_have_url(_url(base_url, "/"))
    expect(page.locator(".navbar").get_by_role("link", name=re.compile("Giriş Yap"))).to_be_visible()
    page.goto(f"/profile/{user['username']}")
    card = _loaded_card(page, article["title"])
    expect(card.locator(".cover")).to_be_visible()  # AC-cover-visibility-014/1
