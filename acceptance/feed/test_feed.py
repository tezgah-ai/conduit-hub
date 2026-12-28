"""feed capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
FEED_URL = re.compile(r"/api/articles/feed(\?[^/]*)?$")
FEED_PATH = "/api/articles/feed"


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
        "description": _unique("Açıklama"),
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_articles(api, token, count):
    """Sırayla yayımlanmış `count` makale; ilk eleman en eskisidir."""
    return [_create_article(api, token) for _ in range(count)]


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _unfollow(api, token, username):
    status, body = api.delete(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"


def _followed_author(api, token):
    """`token` sahibinin takip ettiği yeni bir yazar -> yazarın token'ı."""
    author, author_token = _register(api)
    _follow(api, token, author)
    return author_token


def _feed(api, token, query=""):
    path = FEED_PATH + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _titles(articles):
    return [article["title"] for article in articles]


def _slugs(articles):
    return [article["slug"] for article in articles]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_as(page, username, token, path):
    """Oturumlu kullanıcı olarak adresi açar ve oturum yüklenene kadar bekler."""
    _open_with_token(page, token, path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _log_out(page):
    page.evaluate("() => localStorage.removeItem('jwtToken')")


def _your_feed(page):
    return page.locator(".feed-toggle").get_by_role("link", name="Akışım")


def _global_feed(page):
    return page.locator(".feed-toggle").get_by_role("link", name="Genel Akış")


def _cards(page):
    return page.locator(".article-preview")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _page_item(page, number):
    return page.locator(".page-item").filter(has_text=re.compile(rf"^\s*{number}\s*$"))


# Kişisel akış listesi


def test_feed_is_newest_first(api, record_property):
    record_property("wi", "AC-feed-001")
    _, token = _register(api)
    x_token = _followed_author(api, token)
    y_token = _followed_author(api, token)
    _, z_token = _register(api)
    for author_token, title in ((x_token, "A"), (y_token, "B"), (x_token, "C"), (z_token, "D")):
        _create_article(api, author_token, title=title)
    status, body = api.get(FEED_PATH, token=token)
    assert status == 200  # AC-feed-001/1
    assert _titles(body["articles"]) == ["C", "B", "A"]  # AC-feed-001/2
    assert body["articlesCount"] == 3  # AC-feed-001/3


def test_feed_item_fields(api, record_property):
    record_property("wi", "AC-feed-002")
    _, token = _register(api)
    author_token = _followed_author(api, token)
    slug = _create_article(api, author_token, tagList=[_unique("t"), _unique("t")])["slug"]
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favoriye eklenemedi ({status}, {body})"
    item = _feed(api, token)["articles"][0]
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"ön koşul: makale okunamadı ({status}, {body})"
    fields = ("slug", "title", "description", "tagList", "createdAt", "updatedAt", "favorited", "favoritesCount", "author")
    assert {f: item.get(f) for f in fields} == {f: body["article"][f] for f in fields}  # AC-feed-002/1
    assert item["author"]["following"] is True  # AC-feed-002/2
    assert item["favorited"] is True  # AC-feed-002/3
    assert "body" not in item  # AC-feed-002/4


def test_own_article_is_not_in_feed(api, record_property):
    record_property("wi", "AC-feed-003")
    _, token = _register(api)
    _create_article(api, token)
    followed = _create_article(api, _followed_author(api, token))
    body = _feed(api, token)
    assert _slugs(body["articles"]) == [followed["slug"]]  # AC-feed-003/1
    assert body["articlesCount"] == 1  # AC-feed-003/2


def test_unfollowed_author_leaves_feed(api, record_property):
    record_property("wi", "AC-feed-004")
    _, token = _register(api)
    author, author_token = _register(api)
    _create_article(api, author_token)
    _follow(api, token, author)
    _unfollow(api, token, author)
    body = _feed(api, token)
    assert body["articles"] == []  # AC-feed-004/1
    assert body["articlesCount"] == 0  # AC-feed-004/2


def test_feed_of_user_following_nobody(api, record_property):
    record_property("wi", "AC-feed-005")
    _, author_token = _register(api)
    _create_article(api, author_token)
    _, token = _register(api)
    status, body = api.get(FEED_PATH, token=token)
    assert status == 200  # AC-feed-005/1
    assert body == {"articles": [], "articlesCount": 0}  # AC-feed-005/2


# Akışta sayfalama


def test_default_limit_and_offset(api, record_property):
    record_property("wi", "AC-feed-006")
    _, token = _register(api)
    created = _create_articles(api, _followed_author(api, token), 21)
    body = _feed(api, token)
    assert _slugs(body["articles"]) == _slugs(created[::-1][:20])  # AC-feed-006/1
    assert body["articlesCount"] == 21  # AC-feed-006/2


def test_limit_and_offset(api, record_property):
    record_property("wi", "AC-feed-007")
    _, token = _register(api)
    author_token = _followed_author(api, token)
    for title in ("A", "B", "C"):
        _create_article(api, author_token, title=title)
    body = _feed(api, token, "limit=1&offset=1")
    assert _titles(body["articles"]) == ["B"]  # AC-feed-007/1
    assert body["articlesCount"] == 3  # AC-feed-007/2


def test_offset_past_total_and_zero_limit(api, record_property):
    record_property("wi", "AC-feed-008")
    _, token = _register(api)
    _create_articles(api, _followed_author(api, token), 2)
    bodies = [_feed(api, token, query) for query in ("offset=2", "limit=0")]
    assert [body["articles"] for body in bodies] == [[], []]  # AC-feed-008/1
    assert [body["articlesCount"] for body in bodies] == [2, 2]  # AC-feed-008/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-feed-009")
    _, token = _register(api)
    status, body = api.get(f"{FEED_PATH}?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-feed-009/1
    assert body == {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}  # AC-feed-009/2


# Akışta kimlik kontrolü


def test_feed_without_token(api, record_property):
    record_property("wi", "AC-feed-010")
    status, body = api.get(FEED_PATH)
    assert status == 401  # AC-feed-010/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-feed-010/2


def test_feed_with_invalid_token(api, record_property):
    record_property("wi", "AC-feed-011")
    status, body = api.get(FEED_PATH, token=INVALID_TOKEN)
    assert status == 401  # AC-feed-011/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-feed-011/2


def test_token_is_checked_before_parameters(api, record_property):
    record_property("wi", "AC-feed-012")
    status, _body = api.get(f"{FEED_PATH}?limit=abc")
    assert status == 401  # AC-feed-012/1


# Ana sayfada akış sekmeleri


def test_signed_in_user_sees_both_tabs(page, api, record_property):
    record_property("wi", "AC-feed-013")
    username, token = _register(api)
    _open_as(page, username, token, "/")
    expect(_your_feed(page)).to_be_visible()  # AC-feed-013/1
    expect(_global_feed(page)).to_have_class(ACTIVE)  # AC-feed-013/2
    expect(_your_feed(page)).not_to_have_class(ACTIVE)  # AC-feed-013/3


def test_visitor_does_not_see_your_feed(page, api, record_property):
    record_property("wi", "AC-feed-014")
    username, token = _register(api)
    # Kontrol adımı: sekme oturumlu kullanıcıya görünür; yoksa "link bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, "/")
    expect(_your_feed(page)).to_be_visible()
    _log_out(page)
    page.goto("/")
    expect(_global_feed(page)).to_be_visible()
    expect(_your_feed(page)).to_have_count(0)  # AC-feed-014/1


def test_click_your_feed(page, api, base_url, record_property):
    record_property("wi", "AC-feed-015")
    username, token = _register(api)
    followed = _create_article(api, _followed_author(api, token))
    _, other_token = _register(api)
    _create_article(api, other_token)
    _open_as(page, username, token, "/")
    _your_feed(page).click()
    expect(page).to_have_url(_url(base_url, "/?feed=following"))  # AC-feed-015/1
    expect(_your_feed(page)).to_have_class(ACTIVE)  # AC-feed-015/2
    expect(_global_feed(page)).not_to_have_class(ACTIVE)  # AC-feed-015/3
    expect(_cards(page)).to_have_text(_card_texts([followed]))  # AC-feed-015/4


def test_return_to_global_feed(page, api, base_url, record_property):
    record_property("wi", "AC-feed-016")
    username, token = _register(api)
    _open_as(page, username, token, "/?feed=following")
    # Kontrol adımı: kullanıcı gerçekten kişisel akıştadır.
    expect(_your_feed(page)).to_have_class(ACTIVE)
    _global_feed(page).click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-feed-016/1
    expect(_global_feed(page)).to_have_class(ACTIVE)  # AC-feed-016/2


def test_your_feed_from_tag_page(page, api, base_url, record_property):
    record_property("wi", "AC-feed-017")
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    username, token = _register(api)
    _open_as(page, username, token, f"/tag/{tag}")
    _your_feed(page).click()
    expect(page).to_have_url(_url(base_url, "/?feed=following"))  # AC-feed-017/1
    expect(_your_feed(page)).to_have_class(ACTIVE)  # AC-feed-017/2


# Kişisel akış sayfası


def test_address_opens_personal_feed(page, api, record_property):
    record_property("wi", "AC-feed-018")
    username, token = _register(api)
    followed = _create_article(api, _followed_author(api, token))
    _, other_token = _register(api)
    _create_article(api, other_token)
    _open_as(page, username, token, "/?feed=following")
    expect(_your_feed(page)).to_have_class(ACTIVE)  # AC-feed-018/1
    expect(_cards(page)).to_have_text(_card_texts([followed]))  # AC-feed-018/2


def test_click_page_button_in_feed(page, api, base_url, record_property):
    record_property("wi", "AC-feed-019")
    username, token = _register(api)
    oldest = _create_articles(api, _followed_author(api, token), 51)[0]
    _open_as(page, username, token, "/?feed=following")
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/?feed=following&page=2"))  # AC-feed-019/1
    expect(_cards(page)).to_have_text(_card_texts([oldest]))  # AC-feed-019/2
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-feed-019/3


def test_second_page_address_opens_directly(page, api, record_property):
    record_property("wi", "AC-feed-020")
    username, token = _register(api)
    oldest = _create_articles(api, _followed_author(api, token), 51)[0]
    _open_as(page, username, token, "/?feed=following&page=2")
    expect(_cards(page)).to_have_text(_card_texts([oldest]))  # AC-feed-020/1
    expect(_your_feed(page)).to_have_class(ACTIVE)  # AC-feed-020/2


def test_empty_feed(page, api, record_property):
    record_property("wi", "AC-feed-021")
    # Genel liste boş olmasın diye başka bir yazarın makalesi yayımlanır.
    _, author_token = _register(api)
    _create_article(api, author_token)
    username, token = _register(api)
    _open_as(page, username, token, "/?feed=following")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-feed-021/1
    expect(_cards(page)).to_have_count(0)  # AC-feed-021/2


def test_feed_request_fails(page, api, record_property):
    record_property("wi", "AC-feed-022")
    username, token = _register(api)
    page.route(FEED_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, "/?feed=following")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-feed-022/1
    expect(page.locator(".empty-feed-message")).to_have_count(0)  # AC-feed-022/2


def test_visitor_opens_personal_feed_address(page, api, record_property):
    record_property("wi", "AC-feed-023")
    _, author_token = _register(api)
    # 10'dan fazla makale: sayfa boyu kartlardan ayırt edilebilsin.
    _create_articles(api, author_token, 11)
    username, token = _register(api)
    # Kontrol adımı: sekme oturumlu kullanıcıya görünür; yoksa ziyaretçi satırları boş yere geçerdi.
    _open_as(page, username, token, "/?feed=following")
    expect(_your_feed(page)).to_be_visible()
    _log_out(page)
    status, body = api.get("/api/articles?limit=50&offset=0")
    assert status == 200, f"ön koşul: liste okunamadı ({status}, {body})"
    page.goto("/?feed=following")
    expect(_global_feed(page)).to_have_class(ACTIVE)  # AC-feed-023/1
    expect(_your_feed(page)).to_have_count(0)  # AC-feed-023/2
    # Manşet en çok beğenilen (eşitlikte en yeni) makaledir; başka testlerin beğenileri sırayı değiştirebilir.
    lead = max(body["articles"], key=lambda article: (article["favoritesCount"], article["createdAt"]))
    shown = [lead, *(article for article in body["articles"] if article is not lead)]
    expect(_cards(page)).to_have_text(_card_texts(shown))  # AC-feed-023/3
