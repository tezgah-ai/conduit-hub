"""tag-muting capability acceptance test'leri (black-box).

Senaryolardaki `t`, `u` etiketleri, `x` yazarı ve kullanıcılar her testte benzersiz üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import parse_qs, quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
MUTED_PATH = "/api/tags/muted"
FOLLOWED_PATH = "/api/tags/followed"
FEED_PATH = "/api/articles/feed"
MUTE_URL = re.compile(r"/api/tags/[^/]+/mute$")
MUTED_URL = re.compile(r"/api/tags/muted$")
YOUR_FEED = "/?feed=following"
PHONE = {"width": 360, "height": 740}
EMPTY_TEXT = "Susturduğunuz etiket yok"
ERROR_TEXT = "İstek tamamlanamadı"
# Kendisinden önceki son `h2` başlığı `Susturulan etiketler` olan öğe, o bölümün içindedir.
SECTION_ERROR = (
    "xpath=//*[preceding::h2[1][normalize-space()='Susturulan etiketler']]"
    f"[text()[contains(., '{ERROR_TEXT}')]]"
)


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _mute_path(tag):
    return f"/api/tags/{quote(tag, safe='')}/mute"


def _follow_path(tag):
    return f"/api/tags/{quote(tag, safe='')}/follow"


def _mute_tag(api, token, tag):
    status, body = api.post(_mute_path(tag), token=token)
    assert status == 200, f"ön koşul: etiket susturulamadı ({status}, {body})"


def _follow_tag(api, token, tag):
    status, body = api.post(_follow_path(tag), token=token)
    assert status == 200, f"ön koşul: etiket takip edilemedi ({status}, {body})"


def _follow_author(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: yazar takip edilemedi ({status}, {body})"


def _get(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _titles(articles):
    return [article["title"] for article in articles]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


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


def _button(page, label, tag):
    return page.get_by_role("button", name=re.compile(rf"{label}: {re.escape(tag)}\s*$"))


def _mute_button(page, tag):
    return _button(page, "Sustur", tag)


def _unmute_button(page, tag):
    return _button(page, "Susturmayı kaldır", tag)


def _follow_button(page, tag):
    return _button(page, "Takip et", tag)


def _unfollow_button(page, tag):
    return _button(page, "Takibi bırak", tag)


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


def _mark_no_reload(page):
    page.evaluate("() => { window.__noReload = 1 }")


def _not_reloaded(page):
    return page.evaluate("() => window.__noReload") == 1


# Etiketi susturma ve susturmayı kaldırma


def test_mute_tag(api, record_property):
    record_property("wi", "AC-tag-muting-001")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    a, b = f"a-{suffix}", f"b-{suffix}"
    first_status, first_body = api.post(_mute_path(b), token=token)
    second_status, _second_body = api.post(_mute_path(a), token=token)
    assert (first_status, second_status) == (200, 200)  # AC-tag-muting-001/1
    assert first_body == {"tag": {"name": b, "muted": True}}  # AC-tag-muting-001/2
    assert _get(api, MUTED_PATH, token) == {"tags": [a, b]}  # AC-tag-muting-001/3
    _, other_token = _register(api)
    assert _get(api, MUTED_PATH, other_token) == {"tags": []}  # AC-tag-muting-001/4


def test_unmute_tag(api, record_property):
    record_property("wi", "AC-tag-muting-002")
    _, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _follow_author(api, token, x)
    _create_article(api, x_token, tagList=[tag])
    _mute_tag(api, token, tag)
    status, body = api.delete(_mute_path(tag), token=token)
    assert status == 200  # AC-tag-muting-002/1
    assert body["tag"]["muted"] is False  # AC-tag-muting-002/2
    assert _get(api, MUTED_PATH, token) == {"tags": []}  # AC-tag-muting-002/3
    assert _get(api, FEED_PATH, token)["articlesCount"] == 1  # AC-tag-muting-002/4


def test_repeated_mute_requests(api, record_property):
    record_property("wi", "AC-tag-muting-003")
    _, token = _register(api)
    path = _mute_path(_unique("t"))
    responses = [api.post(path, token=token), api.post(path, token=token)]
    responses += [api.delete(path, token=token), api.delete(path, token=token)]
    assert [status for status, _body in responses] == [200] * 4  # AC-tag-muting-003/1
    assert [body["tag"]["muted"] for _status, body in responses] == [True, True, False, False]  # AC-tag-muting-003/2


# Susturma isteği kontrolleri


def test_mute_requests_without_token(api, record_property):
    record_property("wi", "AC-tag-muting-004")
    responses = [api.post("/api/tags/x/mute"), api.delete("/api/tags/x/mute"), api.get(MUTED_PATH)]
    assert [status for status, _body in responses] == [401] * 3  # AC-tag-muting-004/1
    assert [body for _status, body in responses] == [{"errors": {"token": ["is missing"]}}] * 3  # AC-tag-muting-004/2


def test_too_long_and_unstorable_tags(api, record_property):
    record_property("wi", "AC-tag-muting-005")
    _, token = _register(api)
    longest = _unique("t").ljust(100, "x")
    first_status, first_body = api.post(_mute_path(longest), token=token)
    second_status, second_body = api.post(_mute_path(longest + "x"), token=token)
    third_status, third_body = api.post("/api/tags/a%00b/mute", token=token)
    assert first_status == 200, first_body  # AC-tag-muting-005/1
    assert (second_status, second_body) == (422, {"errors": {"tag": ["is too long (maximum is 100 characters)"]}})  # AC-tag-muting-005/2
    assert (third_status, third_body) == (422, {"errors": {"tag": ["is invalid"]}})  # AC-tag-muting-005/3
    assert _get(api, MUTED_PATH, token)["tags"] == [longest]  # AC-tag-muting-005/4


# Susturma ile takip birlikte bulunmaz


def test_muting_followed_tag_unfollows_it(api, record_property):
    record_property("wi", "AC-tag-muting-006")
    _, token = _register(api)
    tag = _unique("t")
    _follow_tag(api, token, tag)
    _mute_tag(api, token, tag)
    status, body = api.delete(_mute_path(tag), token=token)
    assert status == 200, f"ön koşul: susturma kaldırılamadı ({status}, {body})"
    assert _get(api, FOLLOWED_PATH, token) == {"tags": []}  # AC-tag-muting-006/1
    assert _get(api, MUTED_PATH, token) == {"tags": []}  # AC-tag-muting-006/2


def test_following_muted_tag_unmutes_it(api, record_property):
    record_property("wi", "AC-tag-muting-007")
    _, token = _register(api)
    tag = _unique("t")
    _mute_tag(api, token, tag)
    _follow_tag(api, token, tag)
    assert _get(api, FOLLOWED_PATH, token) == {"tags": [tag]}  # AC-tag-muting-007/1
    assert _get(api, MUTED_PATH, token) == {"tags": []}  # AC-tag-muting-007/2


# Kişisel akışta susturulan etiketler


def test_muted_tag_articles_are_not_in_feed(api, record_property):
    record_property("wi", "AC-tag-muting-008")
    _, token = _register(api)
    t, u = _unique("t"), _unique("u")
    x, x_token = _register(api, "x")
    _, other_token = _register(api)
    _follow_author(api, token, x)
    _follow_tag(api, token, u)
    _mute_tag(api, token, t)
    _create_article(api, x_token, title="A", tagList=[t])
    _create_article(api, x_token, title="B")
    _create_article(api, other_token, title="C", tagList=[t, u])
    body = _get(api, FEED_PATH, token)
    assert _titles(body["articles"]) == ["B"]  # AC-tag-muting-008/1
    assert body["articlesCount"] == 1  # AC-tag-muting-008/2


# Makale listesinde hideMuted


def test_hide_muted_removes_articles_from_list(api, record_property):
    record_property("wi", "AC-tag-muting-009")
    _, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _mute_tag(api, token, tag)
    _create_article(api, x_token, title="A", tagList=[tag])
    _create_article(api, x_token, title="B")
    path = f"/api/articles?author={x}&hideMuted=true"
    bodies = [_get(api, path, token), _get(api, f"{path}&sort=favorites", token)]
    assert [_titles(body["articles"]) for body in bodies] == [["B"], ["B"]]  # AC-tag-muting-009/1
    assert [body["articlesCount"] for body in bodies] == [1, 1]  # AC-tag-muting-009/2


def test_list_without_hide_muted_is_unchanged(api, record_property):
    record_property("wi", "AC-tag-muting-010")
    _, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _mute_tag(api, token, tag)
    _create_article(api, x_token, tagList=[tag])
    bodies = [_get(api, f"/api/articles?tag={tag}", token), _get(api, f"/api/articles?author={x}", token)]
    assert [body["articlesCount"] for body in bodies] == [1, 1]  # AC-tag-muting-010/1


def test_own_article_is_not_hidden(api, record_property):
    record_property("wi", "AC-tag-muting-011")
    username, token = _register(api)
    tag = _unique("t")
    _mute_tag(api, token, tag)
    _create_article(api, token, tagList=[tag])
    body = _get(api, f"/api/articles?author={username}&hideMuted=true", token)
    assert body["articlesCount"] == 1  # AC-tag-muting-011/1


def test_mute_match_is_case_sensitive(api, record_property):
    record_property("wi", "AC-tag-muting-012")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    x, x_token = _register(api, "x")
    _mute_tag(api, token, f"t-{suffix}")
    _create_article(api, x_token, tagList=[f"T-{suffix}"])
    body = _get(api, f"/api/articles?author={x}&hideMuted=true", token)
    assert body["articlesCount"] == 1  # AC-tag-muting-012/1


# Ana sayfa listelerinde susturma


def test_home_and_your_feed_hide_muted_article(page, api, record_property):
    record_property("wi", "AC-tag-muting-013")
    username, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _follow_author(api, token, x)
    _mute_tag(api, token, tag)
    a = _create_article(api, x_token, title=_unique("A"), tagList=[tag])
    b = _create_article(api, x_token, title=_unique("B"))
    _open_as(page, username, token, "/")
    for path in ("/", YOUR_FEED):
        page.goto(path)
        expect(_card(page, b)).to_be_visible()  # AC-tag-muting-013/1
        _settle(page)
        expect(_card(page, a)).to_have_count(0)  # AC-tag-muting-013/2


def test_most_favorited_hides_muted_article(page, api, record_property):
    record_property("wi", "AC-tag-muting-014")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _mute_tag(api, token, tag)
    a = _create_article(api, author_token, title=_unique("A"), tagList=[tag])
    b = _create_article(api, author_token, title=_unique("B"))
    # İlk sayfa 50 makaledir: sayfa doluysa sonuncusundan fazla favori gerekir.
    popular_path = "/api/articles?sort=favorites&limit=50&offset=0"
    popular = _get(api, popular_path)["articles"]
    times = popular[-1]["favoritesCount"] + 1 if len(popular) == 50 else 1
    for _ in range(times):
        _, fan_token = _register(api, "fan")
        for article in (a, b):
            status, body = api.post(f"/api/articles/{article['slug']}/favorite", token=fan_token)
            assert status == 200, f"ön koşul: favoriye eklenemedi ({status}, {body})"
    first_page = [article["slug"] for article in _get(api, popular_path)["articles"]]
    assert a["slug"] in first_page and b["slug"] in first_page, "ön koşul: makaleler ilk sayfada değil"
    _open_as(page, username, token, "/?feed=popular")
    expect(_card(page, b)).to_be_visible()  # AC-tag-muting-014/1
    _settle(page)
    expect(_card(page, a)).to_have_count(0)  # AC-tag-muting-014/2


def test_search_does_not_hide_muted_article(page, api, record_property):
    record_property("wi", "AC-tag-muting-026")
    username, token = _register(api)
    tag = _unique("t")
    u = f"kelime{uuid.uuid4().hex[:12]}"
    _, author_token = _register(api)
    _mute_tag(api, token, tag)
    a = _create_article(api, author_token, title=f"A {u}", tagList=[tag])
    _open_as(page, username, token, "/")

    search_queries = []

    def search_query(request):
        """Aramanın `GET /api/articles` isteğiyse query parametreleri, değilse boş sözlük."""
        url = urlsplit(request.url)
        query = parse_qs(url.query, keep_blank_values=True)
        is_search = request.method == "GET" and url.path.endswith("/api/articles") and query.get("q") == [u]
        return query if is_search else {}

    def record(request):
        query = search_query(request)
        if query:
            search_queries.append(query)

    page.on("request", record)
    with page.expect_response(lambda response: bool(search_query(response.request))):
        page.goto(f"/?q={u}")
    _settle(page)
    expect(_card(page, a)).to_be_visible()  # AC-tag-muting-026/1

    selections = (
        ("sort", "En çok beğenilen", {"sort": ["favorites"]}),
        ("period", "Son bir hafta", {"sort": ["favorites"], "period": ["week"]}),
    )
    for name, label, params in selections:
        # Eski listenin kartı sayılmasın: seçime ait isteğin cevabı beklenir.
        with page.expect_response(lambda response: params.items() <= search_query(response.request).items()):
            page.locator(f'.search-filters select[name="{name}"]').select_option(label=label)
        _settle(page)
        expect(_card(page, a)).to_be_visible()  # AC-tag-muting-026/2

    assert [query for query in search_queries if "hideMuted" in query] == []  # AC-tag-muting-026/3


# Etiket sayfasında susturma butonu


def test_mute_from_tag_page(page, api, record_property):
    record_property("wi", "AC-tag-muting-015")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    _open_as(page, username, token, f"/tag/{tag}")
    _mark_no_reload(page)
    _mute_button(page, tag).click()
    expect(_unmute_button(page, tag)).to_be_visible()  # AC-tag-muting-015/1
    assert _not_reloaded(page), "sayfa yenilendi"
    page.reload()
    expect(_unmute_button(page, tag)).to_be_visible()  # AC-tag-muting-015/2
    expect(_card(page, article)).to_be_visible()  # AC-tag-muting-015/3


def test_muting_updates_follow_button(page, api, record_property):
    record_property("wi", "AC-tag-muting-016")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    _follow_tag(api, token, tag)
    _open_as(page, username, token, f"/tag/{tag}")
    expect(_unfollow_button(page, tag)).to_be_visible()
    _mark_no_reload(page)
    _mute_button(page, tag).click()
    expect(_follow_button(page, tag)).to_be_visible()  # AC-tag-muting-016/1
    assert _not_reloaded(page), "sayfa yenilendi"


def test_following_updates_mute_button(page, api, record_property):
    record_property("wi", "AC-tag-muting-017")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    _mute_tag(api, token, tag)
    _open_as(page, username, token, f"/tag/{tag}")
    expect(_unmute_button(page, tag)).to_be_visible()
    _mark_no_reload(page)
    _follow_button(page, tag).click()
    expect(_mute_button(page, tag)).to_be_visible()  # AC-tag-muting-017/1
    assert _not_reloaded(page), "sayfa yenilendi"


def test_visitor_mute_button_opens_login(page, api, base_url, record_property):
    record_property("wi", "AC-tag-muting-018")
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    page.goto(f"/tag/{tag}")
    _mute_button(page, tag).click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-tag-muting-018/1


def test_mute_request_fails(page, api, record_property):
    record_property("wi", "AC-tag-muting-019")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    page.route(MUTE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/tag/{tag}")
    _mute_button(page, tag).click()
    expect(page.get_by_text(ERROR_TEXT).first).to_be_visible()  # AC-tag-muting-019/1
    expect(_mute_button(page, tag)).to_be_visible()  # AC-tag-muting-019/2


# Ayarlarda susturulan etiketler


def test_settings_lists_muted_tags(page, api, base_url, record_property):
    record_property("wi", "AC-tag-muting-020")
    username, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    a, b = f"a-{suffix}", f"b-{suffix}"
    _mute_tag(api, token, b)
    _mute_tag(api, token, a)
    _open_as(page, username, token, "/settings")
    links = page.locator(".muted-tag a")
    expect(links).to_have_text([a, b])  # AC-tag-muting-020/1
    links.first.click()
    expect(page).to_have_url(_url(base_url, f"/tag/{a}"))  # AC-tag-muting-020/2


def test_unmute_from_settings(page, api, record_property):
    record_property("wi", "AC-tag-muting-021")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    article = _create_article(api, author_token, title=_unique("A"), tagList=[tag])
    _mute_tag(api, token, tag)
    _open_as(page, username, token, "/settings")
    _mark_no_reload(page)
    _unmute_button(page, tag).click()
    expect(page.get_by_text(EMPTY_TEXT)).to_be_visible()  # AC-tag-muting-021/1
    assert _not_reloaded(page), "sayfa yenilendi"
    page.goto("/")
    expect(_card(page, article)).to_be_visible()  # AC-tag-muting-021/2


def test_settings_without_muted_tags(page, api, record_property):
    record_property("wi", "AC-tag-muting-022")
    username, token = _register(api)
    _open_as(page, username, token, "/settings")
    expect(page.get_by_text(EMPTY_TEXT)).to_be_visible()  # AC-tag-muting-022/1
    _settle(page)
    expect(page.locator(".muted-tag")).to_have_count(0)  # AC-tag-muting-022/2


def test_muted_list_request_fails(page, api, record_property):
    record_property("wi", "AC-tag-muting-023")
    username, token = _register(api)
    page.route(MUTED_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, "/settings")
    expect(page.locator(SECTION_ERROR).first).to_be_visible()  # AC-tag-muting-023/1
    _settle(page)
    expect(page.get_by_text(EMPTY_TEXT)).to_have_count(0)  # AC-tag-muting-023/2


def test_unmute_request_fails(page, api, record_property):
    record_property("wi", "AC-tag-muting-024")
    username, token = _register(api)
    tag = _unique("t")
    _mute_tag(api, token, tag)
    page.route(MUTE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, "/settings")
    _unmute_button(page, tag).click()
    expect(page.locator(SECTION_ERROR).first).to_be_visible()  # AC-tag-muting-024/1
    expect(_unmute_button(page, tag)).to_be_visible()  # AC-tag-muting-024/2


def test_long_muted_tag_on_phone(page, api, record_property):
    record_property("wi", "AC-tag-muting-025")
    page.set_viewport_size(PHONE)
    username, token = _register(api)
    tag = f"t{uuid.uuid4().hex}".ljust(100, "x")
    _mute_tag(api, token, tag)
    _open_as(page, username, token, "/settings")
    for path in ("/settings", f"/tag/{tag}"):
        page.goto(path)
        expect(_unmute_button(page, tag)).to_be_visible()  # AC-tag-muting-025/1
        _settle(page)
        overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        assert overflow <= 0, f"{path} sayfası {overflow}px yatay kayıyor"  # AC-tag-muting-025/2
