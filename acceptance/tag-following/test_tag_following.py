"""tag-following capability acceptance test'leri (black-box).

Senaryolardaki `t`, `u` etiketleri ve `ali`, `veli`, `ayse`, `x`, `y` kullanıcıları her testte benzersiz üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
FOLLOWED_PATH = "/api/tags/followed"
FEED_PATH = "/api/articles/feed"
FOLLOW_URL = re.compile(r"/api/tags/[^/]+/follow$")
YOUR_FEED = "/?feed=following"
PHONE = {"width": 360, "height": 740}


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


def _follow_path(tag):
    return f"/api/tags/{quote(tag, safe='')}/follow"


def _follow_tag(api, token, tag):
    status, body = api.post(_follow_path(tag), token=token)
    assert status == 200, f"ön koşul: etiket takip edilemedi ({status}, {body})"


def _follow_author(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: yazar takip edilemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _unblock(api, token, username):
    status, body = api.delete(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engel kaldırılamadı ({status}, {body})"


def _followed(api, token):
    status, body = api.get(FOLLOWED_PATH, token=token)
    assert status == 200, f"GET {FOLLOWED_PATH} başarısız ({status}, {body})"
    return body


def _feed(api, token):
    status, body = api.get(FEED_PATH, token=token)
    assert status == 200, f"GET {FEED_PATH} başarısız ({status}, {body})"
    return body


def _slugs(articles):
    return [article["slug"] for article in articles]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # Dar ekranda menüde username yerine `Profil` yazar (AC-responsive-layout-020); linkin adresi her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _follow_button(page, tag):
    return page.get_by_role("button", name=re.compile(rf"Takip et: {re.escape(tag)}\s*$"))


def _unfollow_button(page, tag):
    return page.get_by_role("button", name=re.compile(rf"Takibi bırak: {re.escape(tag)}\s*$"))


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


# Etiketi takip etme ve takibi bırakma


def test_follow_tag(api, record_property):
    record_property("wi", "AC-tag-following-001")
    _, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    status, body = api.post(_follow_path(tag), token=token)
    assert status == 200  # AC-tag-following-001/1
    assert body == {"tag": {"name": tag, "following": True}}  # AC-tag-following-001/2
    assert _followed(api, token) == {"tags": [tag]}  # AC-tag-following-001/3


def test_unfollow_tag(api, record_property):
    record_property("wi", "AC-tag-following-002")
    _, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    _follow_tag(api, token, tag)
    status, body = api.delete(_follow_path(tag), token=token)
    assert status == 200  # AC-tag-following-002/1
    assert body["tag"]["following"] is False  # AC-tag-following-002/2
    assert _followed(api, token) == {"tags": []}  # AC-tag-following-002/3
    assert _feed(api, token)["articlesCount"] == 0  # AC-tag-following-002/4


def test_repeated_follow_requests(api, record_property):
    record_property("wi", "AC-tag-following-003")
    _, token = _register(api)
    path = _follow_path(_unique("t"))
    responses = [api.post(path, token=token), api.post(path, token=token)]
    responses += [api.delete(path, token=token), api.delete(path, token=token)]
    assert [status for status, _body in responses] == [200] * 4  # AC-tag-following-003/1
    assert [body["tag"]["following"] for _status, body in responses] == [True, True, False, False]  # AC-tag-following-003/2


def test_followed_list_is_alphabetical_and_private(api, record_property):
    record_property("wi", "AC-tag-following-004")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    suffix = uuid.uuid4().hex[:10]
    a, b = f"a-{suffix}", f"b-{suffix}"
    _follow_tag(api, ali_token, b)
    _follow_tag(api, ali_token, a)
    ali_body = _followed(api, ali_token)
    veli_body = _followed(api, veli_token)
    assert ali_body["tags"] == [a, b]  # AC-tag-following-004/1
    assert veli_body["tags"] == []  # AC-tag-following-004/2


def test_follow_unused_tag(api, record_property):
    record_property("wi", "AC-tag-following-005")
    _, token = _register(api)
    tag = _unique("t")
    _follow_tag(api, token, tag)
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    assert _slugs(_feed(api, token)["articles"]) == [article["slug"]]  # AC-tag-following-005/1


def test_follow_tag_with_special_characters(api, record_property):
    record_property("wi", "AC-tag-following-006")
    _, token = _register(api)
    tag = f"c#/.net {uuid.uuid4().hex[:10]}"
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    status, body = api.post(_follow_path(tag), token=token)
    assert status == 200, f"etiket takip edilemedi ({status}, {body})"
    assert body["tag"]["name"] == tag  # AC-tag-following-006/1
    assert _feed(api, token)["articlesCount"] == 1  # AC-tag-following-006/2


# Etiket takibi isteği kontrolleri


def test_tag_follow_requests_without_token(api, record_property):
    record_property("wi", "AC-tag-following-007")
    responses = [api.post("/api/tags/x/follow"), api.delete("/api/tags/x/follow"), api.get(FOLLOWED_PATH)]
    assert [status for status, _body in responses] == [401] * 3  # AC-tag-following-007/1
    assert [body for _status, body in responses] == [{"errors": {"token": ["is missing"]}}] * 3  # AC-tag-following-007/2


def test_too_long_and_unstorable_tags(api, record_property):
    record_property("wi", "AC-tag-following-008")
    _, token = _register(api)
    longest = _unique("t").ljust(100, "x")
    first_status, first_body = api.post(_follow_path(longest), token=token)
    second_status, second_body = api.post(_follow_path(longest + "x"), token=token)
    third_status, third_body = api.post("/api/tags/a%00b/follow", token=token)
    assert first_status == 200, first_body  # AC-tag-following-008/1
    assert (second_status, second_body) == (422, {"errors": {"tag": ["is too long (maximum is 100 characters)"]}})  # AC-tag-following-008/2
    assert (third_status, third_body) == (422, {"errors": {"tag": ["is invalid"]}})  # AC-tag-following-008/3
    assert _followed(api, token)["tags"] == [longest]  # AC-tag-following-008/4


# Akışta takip edilen etiketler


def test_author_and_tag_articles_are_sorted_together(api, record_property):
    record_property("wi", "AC-tag-following-009")
    _, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _, y_token = _register(api, "y")
    _follow_author(api, token, x)
    _follow_tag(api, token, tag)
    _create_article(api, x_token, title="A")
    _create_article(api, y_token, title="B", tagList=[tag])
    _create_article(api, x_token, title="C")
    body = _feed(api, token)
    assert [article["title"] for article in body["articles"]] == ["C", "B", "A"]  # AC-tag-following-009/1
    assert body["articlesCount"] == 3  # AC-tag-following-009/2
    assert body["articles"][1]["author"]["following"] is False  # AC-tag-following-009/3


def test_article_appears_once(api, record_property):
    record_property("wi", "AC-tag-following-010")
    _, token = _register(api)
    t, u = _unique("t"), _unique("u")
    x, x_token = _register(api, "x")
    _follow_author(api, token, x)
    _follow_tag(api, token, t)
    _follow_tag(api, token, u)
    _create_article(api, x_token, tagList=[t, u])
    body = _feed(api, token)
    assert len(body["articles"]) == 1  # AC-tag-following-010/1
    assert body["articlesCount"] == 1  # AC-tag-following-010/2


def test_blocked_user_article_is_not_in_feed(api, record_property):
    record_property("wi", "AC-tag-following-011")
    _, token = _register(api)
    tag = _unique("t")
    veli, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    _follow_tag(api, token, tag)
    _create_article(api, veli_token, tagList=[tag])
    ayse_article = _create_article(api, ayse_token, tagList=[tag])
    _block(api, token, veli)
    body = _feed(api, token)
    assert _slugs(body["articles"]) == [ayse_article["slug"]]  # AC-tag-following-011/1
    assert body["articlesCount"] == 1  # AC-tag-following-011/2


def test_unblocked_user_article_returns(api, record_property):
    record_property("wi", "AC-tag-following-012")
    _, token = _register(api)
    tag = _unique("t")
    veli, veli_token = _register(api, "veli")
    _follow_tag(api, token, tag)
    article = _create_article(api, veli_token, tagList=[tag])
    _block(api, token, veli)
    _unblock(api, token, veli)
    assert article["slug"] in _slugs(_feed(api, token)["articles"])  # AC-tag-following-012/1


def test_own_article_and_draft_are_not_in_feed(api, record_property):
    record_property("wi", "AC-tag-following-013")
    _, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _follow_tag(api, token, tag)
    _create_article(api, token, tagList=[tag])
    draft = _create_article(api, author_token, tagList=[tag], draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    assert _feed(api, token) == {"articles": [], "articlesCount": 0}  # AC-tag-following-013/1


def test_tag_match_is_case_sensitive(api, record_property):
    record_property("wi", "AC-tag-following-014")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    _follow_tag(api, token, f"t-{suffix}")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[f"T-{suffix}"])
    assert _feed(api, token)["articlesCount"] == 0  # AC-tag-following-014/1


def test_article_leaves_feed_when_tag_is_removed(api, record_property):
    record_property("wi", "AC-tag-following-015")
    _, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _follow_tag(api, token, tag)
    article = _create_article(api, author_token, tagList=[tag])
    # Kontrol adımı: makale önce akıştadır; yoksa "akıştan çıkar" satırı boş yere geçerdi.
    assert _slugs(_feed(api, token)["articles"]) == [article["slug"]]
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"tagList": []}}, token=author_token)
    assert status == 200, f"ön koşul: etiketler kaldırılamadı ({status}, {body})"
    assert _feed(api, token)["articlesCount"] == 0  # AC-tag-following-015/1


# Etiket sayfasında takip düğmesi


def test_follow_from_tag_page(page, api, record_property):
    record_property("wi", "AC-tag-following-016")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    _open_as(page, username, token, f"/tag/{tag}")
    page.evaluate("() => { window.__noReload = 1 }")
    _follow_button(page, tag).click()
    expect(_unfollow_button(page, tag)).to_be_visible()  # AC-tag-following-016/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"
    page.reload()
    expect(_unfollow_button(page, tag)).to_be_visible()  # AC-tag-following-016/2


def test_unfollow_from_tag_page(page, api, record_property):
    record_property("wi", "AC-tag-following-017")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    _follow_tag(api, token, tag)
    _open_as(page, username, token, f"/tag/{tag}")
    _unfollow_button(page, tag).click()
    expect(_follow_button(page, tag)).to_be_visible()  # AC-tag-following-017/1
    assert _followed(api, token)["tags"] == []  # AC-tag-following-017/2


def test_visitor_follow_button_opens_login(page, api, base_url, record_property):
    record_property("wi", "AC-tag-following-018")
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    page.goto(f"/tag/{tag}")
    _follow_button(page, tag).click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-tag-following-018/1


def test_follow_request_fails(page, api, record_property):
    record_property("wi", "AC-tag-following-019")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    _create_article(api, author_token, tagList=[tag])
    page.route(FOLLOW_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/tag/{tag}")
    _follow_button(page, tag).click()
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-tag-following-019/1
    expect(_follow_button(page, tag)).to_be_visible()  # AC-tag-following-019/2


# Akışım sayfasında takip edilen etiketler


def test_your_feed_shows_tag_article_and_tag(page, api, base_url, record_property):
    record_property("wi", "AC-tag-following-020")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    _follow_tag(api, token, tag)
    _open_as(page, username, token, YOUR_FEED)
    expect(_cards(page)).to_have_text([re.compile(re.escape(article["title"]))])  # AC-tag-following-020/1
    link = page.locator(".followed-tags").get_by_role("link", name=tag, exact=True)
    expect(link).to_be_visible()  # AC-tag-following-020/2
    link.click()
    expect(page).to_have_url(_url(base_url, f"/tag/{tag}"))  # AC-tag-following-020/3


def test_your_feed_without_followed_tags(page, api, record_property):
    record_property("wi", "AC-tag-following-021")
    username, token = _register(api)
    _open_as(page, username, token, YOUR_FEED)
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-tag-following-021/1
    _settle(page)
    expect(page.locator(".followed-tags")).to_have_count(0)  # AC-tag-following-021/2


# Akışım kartında etiket notu


def test_tag_reason_on_card(page, api, record_property):
    record_property("wi", "AC-tag-following-022")
    username, token = _register(api)
    tag = _unique("t")
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    _follow_tag(api, token, tag)
    _open_as(page, username, token, YOUR_FEED)
    expect(_card(page, article).locator(".feed-reason")).to_have_text(f"{tag} etiketinden")  # AC-tag-following-022/1


def test_no_reason_on_followed_author_card(page, api, record_property):
    record_property("wi", "AC-tag-following-023")
    username, token = _register(api)
    tag = _unique("t")
    x, x_token = _register(api, "x")
    _, y_token = _register(api, "y")
    _follow_author(api, token, x)
    _follow_tag(api, token, tag)
    x_article = _create_article(api, x_token, tagList=[tag])
    y_article = _create_article(api, y_token, tagList=[tag])
    _open_as(page, username, token, YOUR_FEED)
    # Önce `y` kartındaki not beklenir: notlar yüklenmeden "bulunmaz" satırı boş yere geçmesin.
    expect(_card(page, y_article).locator(".feed-reason")).to_have_text(f"{tag} etiketinden")  # AC-tag-following-023/2
    expect(_card(page, x_article)).to_be_visible()
    expect(_card(page, x_article).locator(".feed-reason")).to_have_count(0)  # AC-tag-following-023/1


def test_single_reason_for_several_followed_tags(page, api, record_property):
    record_property("wi", "AC-tag-following-024")
    username, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    a, b, c = f"a-{suffix}", f"b-{suffix}", f"c-{suffix}"
    _follow_tag(api, token, a)
    _follow_tag(api, token, b)
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[c, b, a])
    assert article["tagList"] == [c, b, a], f"ön koşul: etiket sırası ({article['tagList']})"
    _open_as(page, username, token, YOUR_FEED)
    reason = _card(page, article).locator(".feed-reason")
    expect(reason).to_have_count(1)  # AC-tag-following-024/1
    expect(reason).to_have_text(f"{b} etiketinden")  # AC-tag-following-024/2


def test_no_reason_on_other_lists(page, api, record_property):
    record_property("wi", "AC-tag-following-025")
    username, token = _register(api)
    tag = _unique("t")
    _follow_tag(api, token, tag)
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    _open_as(page, username, token, "/")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    expect(_card(page, article).locator(".feed-reason")).to_have_count(0)  # AC-tag-following-025/1
    page.goto(f"/tag/{tag}")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    expect(_card(page, article).locator(".feed-reason")).to_have_count(0)  # AC-tag-following-025/2


def test_long_tag_reason_on_phone(page, api, record_property):
    record_property("wi", "AC-tag-following-026")
    page.set_viewport_size(PHONE)
    username, token = _register(api)
    tag = f"t{uuid.uuid4().hex}".ljust(100, "x")
    _follow_tag(api, token, tag)
    _, author_token = _register(api)
    article = _create_article(api, author_token, tagList=[tag])
    _open_as(page, username, token, YOUR_FEED)
    expect(_card(page, article).locator(".feed-reason")).to_be_visible()  # AC-tag-following-026/1
    _settle(page)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"sayfa {overflow}px yatay kayıyor"  # AC-tag-following-026/2
