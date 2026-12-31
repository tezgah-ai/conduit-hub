"""author-muting capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli`, `x`, `y`, `a` ve `b` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
MUTED_PATH = "/api/user/muted-authors"
FEED_PATH = "/api/articles/feed"
MUTE_URL = re.compile(r"/api/profiles/[^/]+/mute$")
MUTED_URL = re.compile(r"/api/user/muted-authors$")
YOUR_FEED = "/?feed=following"
PHONE = {"width": 360, "height": 740}
EMPTY_TEXT = "Sessize aldığınız yazar yok"
ERROR_TEXT = "İstek tamamlanamadı"
# Kendisinden önceki son `h2` başlığı `Sessize alınan yazarlar` olan öğe, o bölümün içindedir.
SECTION_ERROR = (
    "xpath=//*[preceding::h2[1][normalize-space()='Sessize alınan yazarlar']]"
    f"[text()[contains(., '{ERROR_TEXT}')]]"
)


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register_named(api, username, email=None):
    """Verilen username ile kullanıcı kaydeder -> token."""
    user = {"username": username, "email": email or f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    return username, _register_named(api, username)


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _mute_path(username):
    return f"/api/profiles/{username}/mute"


def _mute_author(api, token, username):
    status, body = api.post(_mute_path(username), token=token)
    assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"


def _follow_author(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: yazar takip edilemedi ({status}, {body})"


def _follow_tag(api, token, tag):
    status, body = api.post(f"/api/tags/{tag}/follow", token=token)
    assert status == 200, f"ön koşul: etiket takip edilemedi ({status}, {body})"


def _get(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _profile(api, username, token=None):
    return _get(api, f"/api/profiles/{username}", token)["profile"]


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # Dar ekranda menüde username yerine `Profil` yazar; linkin adresi her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _named_button(page, label, username):
    # Düğmedeki ikon karakteri ada karışabilir.
    return page.get_by_role("button", name=re.compile(rf"{label}: {re.escape(username)}\s*$"))


def _mute_button(page, username):
    return _named_button(page, "Sessize al", username)


def _unmute_button(page, username):
    return _named_button(page, "Sessizden çıkar", username)


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


def _mark_no_reload(page):
    page.evaluate("() => { window.__noReload = 1 }")


def _not_reloaded(page):
    return page.evaluate("() => window.__noReload") == 1


# Yazarı sessize alma ve geri açma


def test_mute_author(api, record_property):
    record_property("wi", "AC-author-muting-001")
    _, token = _register(api, "ali")
    a, _ = _register(api, "a")
    b, _ = _register(api, "b")
    responses = [api.post(_mute_path(b), token=token), api.post(_mute_path(a), token=token)]
    assert [status for status, _body in responses] == [200, 200]  # AC-author-muting-001/1
    assert [body["profile"].get("muted") for _status, body in responses] == [True, True]  # AC-author-muting-001/2
    assert _get(api, MUTED_PATH, token) == {"authors": [a, b]}  # AC-author-muting-001/3
    assert _profile(api, a, token).get("muted") is True  # AC-author-muting-001/4


def test_unmute_author(api, record_property):
    record_property("wi", "AC-author-muting-002")
    _, token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow_author(api, token, veli)
    _create_article(api, veli_token)
    _mute_author(api, token, veli)
    status, body = api.delete(_mute_path(veli), token=token)
    assert status == 200  # AC-author-muting-002/1
    assert body["profile"].get("muted") is False  # AC-author-muting-002/2
    assert _get(api, MUTED_PATH, token) == {"authors": []}  # AC-author-muting-002/3
    assert _get(api, FEED_PATH, token)["articlesCount"] == 1  # AC-author-muting-002/4


def test_repeated_and_self_mute_requests(api, record_property):
    record_property("wi", "AC-author-muting-003")
    ali, token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    path = _mute_path(veli)
    responses = [api.post(path, token=token), api.post(path, token=token)]
    responses += [api.delete(path, token=token), api.delete(path, token=token)]
    responses.append(api.post(_mute_path(ali), token=token))
    assert [status for status, _body in responses] == [200] * 5  # AC-author-muting-003/1
    muted = [body["profile"].get("muted") for _status, body in responses]
    assert muted == [True, True, False, False, False]  # AC-author-muting-003/2
    assert _get(api, MUTED_PATH, token) == {"authors": []}  # AC-author-muting-003/3


# Sessize alma isteği kontrolleri


def test_mute_requests_without_token(api, record_property):
    record_property("wi", "AC-author-muting-004")
    path = _mute_path("nobody")
    responses = [api.post(path), api.delete(path), api.get(MUTED_PATH)]
    assert [status for status, _body in responses] == [401] * 3  # AC-author-muting-004/1
    assert [body for _status, body in responses] == [{"errors": {"token": ["is missing"]}}] * 3  # AC-author-muting-004/2


def test_mute_unknown_user(api, record_property):
    record_property("wi", "AC-author-muting-005")
    _, token = _register(api, "ali")
    path = _mute_path(_unique("nobody"))
    responses = [api.post(path, token=token), api.delete(path, token=token)]
    assert [status for status, _body in responses] == [404, 404]  # AC-author-muting-005/1
    assert [body for _status, body in responses] == [{"errors": {"profile": ["not found"]}}] * 2  # AC-author-muting-005/2


# Sessize alma gizlidir ve ilişkileri değiştirmez


def test_muted_author_cannot_see_it(api, record_property):
    record_property("wi", "AC-author-muting-006")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow_author(api, ali_token, veli)
    _follow_author(api, veli_token, ali)
    _mute_author(api, ali_token, veli)
    ali_seen_by_veli = _profile(api, ali, veli_token)
    veli_seen_by_visitor = _profile(api, veli)
    assert [ali_seen_by_veli.get("muted"), veli_seen_by_visitor.get("muted")] == [False, False]  # AC-author-muting-006/1
    assert ali_seen_by_veli["following"] is True  # AC-author-muting-006/2
    assert _profile(api, veli, ali_token)["following"] is True  # AC-author-muting-006/3
    assert _get(api, "/api/notifications", veli_token)["notificationsCount"] == 1  # AC-author-muting-006/4


# Listelerde ve akışta sessize alınan yazarlar


def test_hide_muted_removes_author_from_list(api, record_property):
    record_property("wi", "AC-author-muting-007")
    _, token = _register(api, "ali")
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _, other_token = _register(api)
    _mute_author(api, token, x)
    _create_article(api, x_token, title="A", tagList=[tag])
    _create_article(api, other_token, title="B", tagList=[tag])
    path = f"/api/articles?tag={tag}&hideMuted=true"
    bodies = [_get(api, path, token), _get(api, f"{path}&sort=favorites", token)]
    titles = [[article["title"] for article in body["articles"]] for body in bodies]
    assert titles == [["B"], ["B"]]  # AC-author-muting-007/1
    assert [body["articlesCount"] for body in bodies] == [1, 1]  # AC-author-muting-007/2


def test_feed_hides_muted_author(api, record_property):
    record_property("wi", "AC-author-muting-008")
    _, token = _register(api, "ali")
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _follow_author(api, token, x)
    _follow_tag(api, token, tag)
    _mute_author(api, token, x)
    _create_article(api, x_token, title="A", tagList=[tag])
    body = _get(api, FEED_PATH, token)
    assert body["articles"] == []  # AC-author-muting-008/1
    assert body["articlesCount"] == 0  # AC-author-muting-008/2


def test_slug_and_unfiltered_list_still_show_muted_author(api, record_property):
    record_property("wi", "AC-author-muting-009")
    _, token = _register(api, "ali")
    x, x_token = _register(api, "x")
    article = _create_article(api, x_token)
    _mute_author(api, token, x)
    single_status, _single = api.get(f"/api/articles/{article['slug']}", token=token)
    list_status, listed = api.get(f"/api/articles?author={x}", token=token)
    assert (single_status, list_status) == (200, 200)  # AC-author-muting-009/1
    assert listed["articlesCount"] == 1  # AC-author-muting-009/2


def test_deleted_account_leaves_muted_list(api, record_property):
    record_property("wi", "AC-author-muting-010")
    _, token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _mute_author(api, token, veli)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, veli_token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    status, body = api.get(MUTED_PATH, token=token)
    assert status == 200  # AC-author-muting-010/1
    assert body == {"authors": []}  # AC-author-muting-010/2


# Ana sayfada sessize alınan yazarlar


def test_home_and_your_feed_hide_muted_author(page, api, record_property):
    record_property("wi", "AC-author-muting-011")
    username, token = _register(api, "ali")
    x, x_token = _register(api, "x")
    y, y_token = _register(api, "y")
    _follow_author(api, token, x)
    _follow_author(api, token, y)
    _mute_author(api, token, x)
    a = _create_article(api, x_token, title=_unique("A"))
    b = _create_article(api, y_token, title=_unique("B"))
    _open_as(page, username, token, "/")
    for path in ("/", YOUR_FEED):
        page.goto(path)
        expect(_card(page, b)).to_be_visible()  # AC-author-muting-011/1
        _settle(page)
        expect(_card(page, a)).to_have_count(0)  # AC-author-muting-011/2


def test_search_and_article_page_show_muted_author(page, api, record_property):
    record_property("wi", "AC-author-muting-012")
    username, token = _register(api, "ali")
    u = f"kelime{uuid.uuid4().hex[:12]}"
    x, x_token = _register(api, "x")
    a = _create_article(api, x_token, title=f"A {u}")
    _mute_author(api, token, x)
    _open_as(page, username, token, f"/?q={u}")
    expect(_card(page, a)).to_be_visible()  # AC-author-muting-012/1
    page.goto(f"/article/{a['slug']}")
    expect(page.get_by_role("heading", level=1, name=a["title"])).to_be_visible()  # AC-author-muting-012/2


# Profil sayfasında sessize alma butonu


def test_mute_from_profile(page, api, record_property):
    record_property("wi", "AC-author-muting-013")
    username, token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    article = _create_article(api, veli_token)
    _follow_author(api, token, veli)
    _open_as(page, username, token, f"/profile/{veli}")
    expect(_card(page, article)).to_be_visible()
    _mark_no_reload(page)
    _mute_button(page, veli).click()
    expect(_unmute_button(page, veli)).to_be_visible()  # AC-author-muting-013/1
    assert _not_reloaded(page), "sayfa yenilendi"
    _settle(page)
    expect(_named_button(page, "Takibi bırak", veli)).to_be_visible()  # AC-author-muting-013/2
    expect(_card(page, article)).to_be_visible()  # AC-author-muting-013/3
    page.reload()
    expect(_unmute_button(page, veli)).to_be_visible()  # AC-author-muting-013/4


def test_unmute_from_profile(page, api, record_property):
    record_property("wi", "AC-author-muting-014")
    username, token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    _mute_author(api, token, veli)
    _open_as(page, username, token, f"/profile/{veli}")
    expect(_unmute_button(page, veli)).to_be_visible()
    _mark_no_reload(page)
    _unmute_button(page, veli).click()
    expect(_mute_button(page, veli)).to_be_visible()  # AC-author-muting-014/1
    assert _not_reloaded(page), "sayfa yenilendi"


def test_mute_button_is_hidden_on_own_profile_and_for_visitor(page, api, record_property):
    record_property("wi", "AC-author-muting-015")
    ali, token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    any_mute_button = page.get_by_role("button", name=re.compile(r"^\W*Sessize al:"))
    # Kontrol adımı: düğme hiç yokken de "bulunmaz"; önce başkasının profilinde göründüğü doğrulanır.
    _open_as(page, ali, token, f"/profile/{veli}")
    expect(_mute_button(page, veli)).to_be_visible()

    page.goto(f"/profile/{ali}")
    expect(page.get_by_role("link", name="Profil Ayarlarını Düzenle")).to_be_visible()
    _settle(page)
    own_count = any_mute_button.count()

    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/profile/{veli}")
    expect(page.locator(".navbar")).to_contain_text("Giriş Yap")
    expect(_named_button(page, "Takip et", veli)).to_be_visible()
    _settle(page)
    visitor_count = any_mute_button.count()

    assert [own_count, visitor_count] == [0, 0]  # AC-author-muting-015/1


def test_mute_request_fails(page, api, record_property):
    record_property("wi", "AC-author-muting-016")
    username, token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    page.route(MUTE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/profile/{veli}")
    _mute_button(page, veli).click()
    expect(page.get_by_text(ERROR_TEXT).first).to_be_visible()  # AC-author-muting-016/1
    expect(_mute_button(page, veli)).to_be_visible()  # AC-author-muting-016/2


# Ayarlarda sessize alınan yazarlar


def test_unmute_from_settings(page, api, record_property):
    record_property("wi", "AC-author-muting-017")
    username, token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    article = _create_article(api, veli_token, title=_unique("A"))
    _mute_author(api, token, veli)
    _open_as(page, username, token, "/settings")
    expect(page.locator(".muted-author").get_by_role("link").filter(has_text=veli)).to_be_visible()
    _mark_no_reload(page)
    _unmute_button(page, veli).click()
    expect(page.get_by_text(EMPTY_TEXT)).to_be_visible()  # AC-author-muting-017/1
    assert _not_reloaded(page), "sayfa yenilendi"
    page.goto("/")
    expect(_card(page, article)).to_be_visible()  # AC-author-muting-017/2


def test_muted_list_request_fails(page, api, record_property):
    record_property("wi", "AC-author-muting-018")
    username, token = _register(api, "ali")
    page.route(MUTED_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, "/settings")
    expect(page.locator(SECTION_ERROR).first).to_be_visible()  # AC-author-muting-018/1
    _settle(page)
    expect(page.get_by_text(EMPTY_TEXT)).to_have_count(0)  # AC-author-muting-018/2


def test_unmute_request_fails(page, api, record_property):
    record_property("wi", "AC-author-muting-019")
    username, token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    _mute_author(api, token, veli)
    page.route(MUTE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, "/settings")
    _unmute_button(page, veli).click()
    expect(page.locator(SECTION_ERROR).first).to_be_visible()  # AC-author-muting-019/1
    expect(_unmute_button(page, veli)).to_be_visible()  # AC-author-muting-019/2


def test_long_muted_username_on_phone(page, api, record_property):
    record_property("wi", "AC-author-muting-020")
    page.set_viewport_size(PHONE)
    username, token = _register(api, "ali")
    long_name = f"u{uuid.uuid4().hex}".ljust(100, "x")
    # E-postanın local part'ı en çok 64 karakterdir; username'den ayrı üretilir.
    _register_named(api, long_name, email=f"{_unique('uzun')}@jake.jake")
    _mute_author(api, token, long_name)
    _open_as(page, username, token, "/settings")
    for path in ("/settings", f"/profile/{long_name}"):
        page.goto(path)
        expect(_unmute_button(page, long_name)).to_be_visible()  # AC-author-muting-020/1
        if path == "/settings":
            _settle(page)
            overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            assert overflow <= 0, f"{path} sayfası {overflow}px yatay kayıyor"  # AC-author-muting-020/2
