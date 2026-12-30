"""article-reactions capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
TYPES = ("funny", "thought", "surprised", "moved")
NAMES = ("Güldürdü", "Düşündürdü", "Şaşırttı", "Duygulandırdı")
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
FORBIDDEN = {"errors": {"reaction": ["forbidden"]}}
BLOCKED = {"errors": {"reaction": ["blocked"]}}
TYPE_BLANK = {"errors": {"type": ["can't be blank"]}}
TYPE_INVALID = {"errors": {"type": ["is invalid"]}}
BLOCKED_MESSAGE = "Engellediğiniz yazarın yazısına tepki veremezsiniz"
FAILED_MESSAGE = "İstek tamamlanamadı"
MIN_CONTRAST = 4.5
PHONE = {"width": 360, "height": 740}

# Öğedeki her görünen metnin rengini ve arkasındaki zemini, ata zeminleriyle boyayarak okur.
_TEXT_COLORS_JS = """
element => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = color => {
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const results = [];
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const parent = node.parentElement;
        if (!node.textContent.trim() || parent.getClientRects().length === 0) continue;
        const chain = [];
        for (let current = parent; current; current = current.parentElement) chain.unshift(current);
        paint('#ffffff');
        for (const current of chain) paint(getComputedStyle(current).backgroundColor);
        const background = pixel();
        paint(getComputedStyle(parent).color);
        results.push({ background, color: pixel() });
    }
    return results;
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="veli"):
    """Yeni bir kullanıcı kaydeder -> (kullanıcı adı, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Yazının gövdesi."}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_article(api):
    """-> (yazarın kullanıcı adı, yazarın token'ı, makale)"""
    username, token = _register(api, "ali")
    return username, token, _create_article(api, token)


def _path(slug):
    return f"/api/articles/{slug}/reactions"


def _payload(reaction_type):
    return {"reaction": {"type": reaction_type}}


def _react(api, token, slug, reaction_type):
    """Ön koşul: tepki verilir."""
    status, body = api.put(_path(slug), _payload(reaction_type), token=token)
    assert status == 200, f"ön koşul: tepki verilemedi ({status}, {body})"


def _read(api, slug, token=None):
    """Ön koşul: tepkiler 200 ile okunur -> `reactions`."""
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"tepkiler okunamadı ({status}, {body})"
    return body["reactions"]


def _reacted(api, reaction_type):
    """-> (tepki verenin token'ı, makale)"""
    _, _, article = _published_article(api)
    _, token = _register(api)
    _react(api, token, article["slug"], reaction_type)
    return token, article


def _counts(**values):
    return {**{reaction_type: 0 for reaction_type in TYPES}, **values}


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _set_token(page, token):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _open_as(page, token, slug):
    """Token'ı localStorage'a yazıp makale sayfasını açar ve oturum yüklenene kadar bekler."""
    _set_token(page, token)
    page.goto(f"/article/{slug}")
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()
    _wait_for_article(page)


def _area(page):
    return page.locator(".article-reactions")


def _button(page, name, count):
    return _area(page).get_by_role("button", name=f"{name} ({count})", exact=True)


def _click_and_wait(page, button, method):
    """Butona basar ve tepki isteğinin cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: r.request.method == method and r.url.endswith("/reactions")):
        button.click()


def _error(page, text):
    return _area(page).locator(".error-messages").get_by_text(text, exact=True)


def _eventually(page, read, done):
    """Renk geçişleri için: `done` sağlanana kadar en çok 5 sn okur."""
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


def _lowest_contrast(button):
    """Butondaki görünen metinlerin en düşük kontrast oranı; metin yoksa 0."""
    ratios = []
    for item in button.evaluate(_TEXT_COLORS_JS):
        low, high = sorted((_luminance(item["color"]), _luminance(item["background"])))
        ratios.append((high + 0.05) / (low + 0.05))
    return min(ratios, default=0)


# Tepki verme, değiştirme ve geri alma


def test_react_to_article(api, record_property):
    record_property("wi", "AC-article-reactions-001")
    _, _, article = _published_article(api)
    _, token = _register(api)
    status, body = api.put(_path(article["slug"]), _payload("funny"), token=token)
    assert status == 200  # AC-article-reactions-001/1
    assert body["reactions"]["counts"] == _counts(funny=1)  # AC-article-reactions-001/2
    assert body["reactions"]["mine"] == "funny"  # AC-article-reactions-001/3


def test_same_reaction_twice(api, record_property):
    record_property("wi", "AC-article-reactions-002")
    token, article = _reacted(api, "funny")
    status, body = api.put(_path(article["slug"]), _payload("funny"), token=token)
    assert status == 200  # AC-article-reactions-002/1
    assert body["reactions"]["counts"]["funny"] == 1  # AC-article-reactions-002/2


def test_change_reaction(api, record_property):
    record_property("wi", "AC-article-reactions-003")
    token, article = _reacted(api, "funny")
    status, body = api.put(_path(article["slug"]), _payload("moved"), token=token)
    assert status == 200  # AC-article-reactions-003/1
    counts = body["reactions"]["counts"]
    assert (counts["funny"], counts["moved"]) == (0, 1)  # AC-article-reactions-003/2
    assert body["reactions"]["mine"] == "moved"  # AC-article-reactions-003/3


def test_remove_reaction_twice(api, record_property):
    record_property("wi", "AC-article-reactions-004")
    token, article = _reacted(api, "thought")
    responses = [api.delete(_path(article["slug"]), token=token) for _number in range(2)]
    assert [status for status, _body in responses] == [200, 200]  # AC-article-reactions-004/1
    assert [body["reactions"]["counts"]["thought"] for _status, body in responses] == [0, 0]  # AC-article-reactions-004/2
    assert [body["reactions"]["mine"] for _status, body in responses] == [None, None]  # AC-article-reactions-004/3


# Tepki sayılarını okuma


def test_counts_are_public_and_mine_is_personal(api, record_property):
    record_property("wi", "AC-article-reactions-005")
    veli_token, article = _reacted(api, "surprised")
    _, ayse_token = _register(api, "ayse")
    _react(api, ayse_token, article["slug"], "surprised")
    _, other_token = _register(api, "okur")
    responses = [api.get(_path(article["slug"]), token=token) for token in (veli_token, other_token, None)]
    assert [status for status, _body in responses] == [200, 200, 200]  # AC-article-reactions-005/1
    reactions = [body["reactions"] for _status, body in responses]
    assert [item["counts"]["surprised"] for item in reactions] == [2, 2, 2]  # AC-article-reactions-005/2
    assert reactions[0]["mine"] == "surprised"  # AC-article-reactions-005/3
    assert [item["mine"] for item in reactions[1:]] == [None, None]  # AC-article-reactions-005/4


# Kimlik, hedef ve sahiplik kontrolü


def test_reaction_requires_token(api, record_property):
    record_property("wi", "AC-article-reactions-006")
    _, _, article = _published_article(api)
    path = _path(article["slug"])
    responses = [api.put(path, _payload("funny")), api.delete(path)]
    assert [status for status, _body in responses] == [401, 401]  # AC-article-reactions-006/1
    assert [body for _status, body in responses] == [TOKEN_MISSING] * 2  # AC-article-reactions-006/2


def test_author_cannot_react_to_own_article(api, record_property):
    record_property("wi", "AC-article-reactions-007")
    _, token, article = _published_article(api)
    path = _path(article["slug"])
    responses = [api.put(path, _payload("funny"), token=token), api.delete(path, token=token)]
    assert [status for status, _body in responses] == [403, 403]  # AC-article-reactions-007/1
    assert [body for _status, body in responses] == [FORBIDDEN] * 2  # AC-article-reactions-007/2
    assert _read(api, article["slug"])["counts"] == _counts()  # AC-article-reactions-007/3


def test_draft_and_missing_article_are_not_found(api, record_property):
    record_property("wi", "AC-article-reactions-008")
    _, token = _register(api, "ali")
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    responses = []
    for slug in (draft["slug"], _unique("olmayan")):
        path = _path(slug)
        responses += [
            api.get(path, token=token),
            api.put(path, _payload("funny"), token=token),
            api.delete(path, token=token),
        ]
    assert [status for status, _body in responses] == [404] * 6  # AC-article-reactions-008/1
    assert [body for _status, body in responses] == [ARTICLE_NOT_FOUND] * 6  # AC-article-reactions-008/2


# Tepki türünün doğrulanması


def test_missing_and_invalid_type(api, record_property):
    record_property("wi", "AC-article-reactions-009")
    token, article = _reacted(api, "funny")
    path = _path(article["slug"])
    responses = [api.put(path, payload, token=token) for payload in ({}, _payload("like"), _payload(5))]
    assert [status for status, _body in responses] == [422, 422, 422]  # AC-article-reactions-009/1
    assert [body for _status, body in responses] == [TYPE_BLANK, TYPE_INVALID, TYPE_INVALID]  # AC-article-reactions-009/2
    assert _read(api, article["slug"], token)["mine"] == "funny"  # AC-article-reactions-009/3


# Engellenen yazarın yazısına tepki


def test_cannot_react_to_blocked_author(api, record_property):
    record_property("wi", "AC-article-reactions-010")
    author, _, article = _published_article(api)
    _, token = _register(api)
    _block(api, token, author)
    status, body = api.put(_path(article["slug"]), _payload("funny"), token=token)
    assert status == 403  # AC-article-reactions-010/1
    assert body == BLOCKED  # AC-article-reactions-010/2
    assert _read(api, article["slug"])["counts"]["funny"] == 0  # AC-article-reactions-010/3


def test_reaction_before_block_can_only_be_removed(api, record_property):
    record_property("wi", "AC-article-reactions-011")
    author, _, article = _published_article(api)
    _, token = _register(api)
    _react(api, token, article["slug"], "funny")
    _block(api, token, author)
    path = _path(article["slug"])
    put = api.put(path, _payload("moved"), token=token)
    delete_status, delete_body = api.delete(path, token=token)
    assert put == (403, BLOCKED)  # AC-article-reactions-011/1
    assert delete_status == 200  # AC-article-reactions-011/2
    assert delete_body["reactions"]["counts"]["funny"] == 0  # AC-article-reactions-011/3


def test_user_blocked_by_author_can_react(api, record_property):
    record_property("wi", "AC-article-reactions-012")
    _, author_token, article = _published_article(api)
    username, token = _register(api)
    _block(api, author_token, username)
    status, body = api.put(_path(article["slug"]), _payload("thought"), token=token)
    assert status == 200  # AC-article-reactions-012/1
    assert body["reactions"]["counts"]["thought"] == 1  # AC-article-reactions-012/2


# Tepkinin bildirim ve hesap etkisi


def test_reaction_creates_no_notification(api, record_property):
    record_property("wi", "AC-article-reactions-013")
    _, author_token, article = _published_article(api)
    _, token = _register(api)
    _react(api, token, article["slug"], "funny")
    status, body = api.get("/api/notifications", token=author_token)
    assert (status, body.get("notificationsCount")) == (200, 0)  # AC-article-reactions-013/1


def test_deleted_account_reaction_is_not_counted(api, record_property):
    record_property("wi", "AC-article-reactions-014")
    token, article = _reacted(api, "moved")
    assert _read(api, article["slug"])["counts"]["moved"] == 1, "ön koşul: tepki sayılmadı"
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _read(api, article["slug"])["counts"]["moved"] == 0  # AC-article-reactions-014/1


# Yazının altında tepki düğmeleri


def test_react_on_page(page, api, record_property):
    record_property("wi", "AC-article-reactions-015")
    _, _, article = _published_article(api)
    _, token = _register(api)
    _open_as(page, token, article["slug"])
    page.evaluate("() => { window.__notReloaded = true; }")
    _click_and_wait(page, _button(page, "Güldürdü", 0), "PUT")
    expect(_button(page, "Güldürdü", 1)).to_have_attribute("aria-pressed", "true")  # AC-article-reactions-015/1
    assert page.evaluate("() => window.__notReloaded === true"), "sayfa yenilendi"
    others = [_button(page, name, 0).get_attribute("aria-pressed") for name in NAMES[1:]]
    assert others == ["false"] * 3  # AC-article-reactions-015/2
    page.reload()
    expect(_button(page, "Güldürdü", 1)).to_have_attribute("aria-pressed", "true")  # AC-article-reactions-015/3


def test_change_and_remove_on_page(page, api, record_property):
    record_property("wi", "AC-article-reactions-016")
    token, article = _reacted(api, "funny")
    _open_as(page, token, article["slug"])
    _click_and_wait(page, _button(page, "Şaşırttı", 0), "PUT")
    expect(_button(page, "Güldürdü", 0)).to_be_visible()
    expect(_button(page, "Şaşırttı", 1)).to_be_visible()  # AC-article-reactions-016/1
    _click_and_wait(page, _button(page, "Şaşırttı", 1), "DELETE")
    expect(_button(page, "Şaşırttı", 0)).to_have_attribute("aria-pressed", "false")  # AC-article-reactions-016/2


def test_visitor_is_sent_to_login(page, api, record_property):
    record_property("wi", "AC-article-reactions-017")
    _, article = _reacted(api, "moved")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    button = _button(page, "Duygulandırdı", 1)
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(re.compile(r"/login$"))  # AC-article-reactions-017/1


# Yazarın ve taslağın tepki alanı


def test_author_sees_counts_only_and_draft_has_no_area(page, api, record_property):
    record_property("wi", "AC-article-reactions-018")
    _, author_token, article = _published_article(api)
    _, token = _register(api)
    _react(api, token, article["slug"], "funny")
    draft = _create_article(api, author_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _open_as(page, author_token, article["slug"])
    expect(_area(page)).to_be_visible()
    count_next_to_name = re.compile(r"Güldürdü\W*1(?!\d)|(?<!\d)1\W*Güldürdü")
    expect(_area(page)).to_contain_text(count_next_to_name, use_inner_text=True)  # AC-article-reactions-018/1
    expect(_area(page).get_by_role("button")).to_have_count(0)  # AC-article-reactions-018/2
    page.goto(f"/article/{draft['slug']}")
    expect(page.locator(".article-page h1")).to_contain_text(draft["title"])
    _wait_for_article(page)
    expect(_area(page)).to_have_count(0)  # AC-article-reactions-018/3


# Tepki hataları


def test_blocked_reaction_on_page(page, api, record_property):
    record_property("wi", "AC-article-reactions-019")
    author, _, article = _published_article(api)
    _, token = _register(api)
    _block(api, token, author)
    _open_as(page, token, article["slug"])
    _click_and_wait(page, _button(page, "Güldürdü", 0), "PUT")
    message = _error(page, BLOCKED_MESSAGE)
    expect(message).to_be_visible()
    expect(message).to_be_in_viewport()  # AC-article-reactions-019/1
    expect(_button(page, "Güldürdü", 0)).to_have_attribute("aria-pressed", "false")  # AC-article-reactions-019/2


def test_failed_reaction_on_page(page, api, record_property):
    record_property("wi", "AC-article-reactions-020")
    _, _, article = _published_article(api)
    _, token = _register(api)
    page.route(
        re.compile(rf"/api/articles/{re.escape(article['slug'])}/reactions(\?.*)?$"),
        lambda route: route.continue_() if route.request.method == "GET" else route.fulfill(status=500, body="error"),
    )
    _open_as(page, token, article["slug"])
    _click_and_wait(page, _button(page, "Düşündürdü", 0), "PUT")
    expect(_error(page, FAILED_MESSAGE)).to_be_visible()  # AC-article-reactions-020/1
    expect(_button(page, "Düşündürdü", 0)).to_be_visible()  # AC-article-reactions-020/2


# Tepki alanının görünümü


def test_reactions_on_phone(page, api, record_property):
    record_property("wi", "AC-article-reactions-021")
    _, _, article = _published_article(api)
    _, token = _register(api)
    page.set_viewport_size(PHONE)
    _set_token(page, token)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    buttons = [_button(page, name, 0) for name in NAMES]
    for button in buttons:
        expect(button).to_be_visible()
    _area(page).scroll_into_view_if_needed()
    boxes = [button.bounding_box() for button in buttons]
    assert all(box["x"] >= 0 and box["x"] + box["width"] <= PHONE["width"] for box in boxes), boxes  # AC-article-reactions-021/1
    assert page.evaluate("() => document.scrollingElement.scrollWidth <= document.documentElement.clientWidth")  # AC-article-reactions-021/2


def test_reactions_are_readable_in_dark_theme(page, api, record_property):
    record_property("wi", "AC-article-reactions-022")
    token, article = _reacted(api, "funny")
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    _open_as(page, token, article["slug"])
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    buttons = [_button(page, name, 1 if name == "Güldürdü" else 0) for name in NAMES]
    for button in buttons:
        expect(button).to_be_visible()
    ratios = _eventually(
        page,
        lambda: [_lowest_contrast(button) for button in buttons],
        lambda values: min(values) >= MIN_CONTRAST,
    )
    assert min(ratios) >= MIN_CONTRAST, ratios  # AC-article-reactions-022/1


def test_reactions_are_not_printed(page, api, record_property):
    record_property("wi", "AC-article-reactions-023")
    _, _, article = _published_article(api)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(_area(page)).to_be_visible()
    page.emulate_media(media="print")
    expect(_area(page)).to_be_hidden()  # AC-article-reactions-023/1
