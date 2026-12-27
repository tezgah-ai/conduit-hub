"""profiles capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import uuid
from urllib.parse import unquote_to_bytes
from xml.etree import ElementTree

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
SVG_DATA_URL = re.compile(r"^data:image/svg\+xml")
PROFILE_URL = re.compile(r"/api/profiles/[^/?]+(\?.*)?$")
FOLLOW_URL = re.compile(r"/api/profiles/[^/?]+/follow$")
NOT_FOUND = {"errors": {"profile": ["not found"]}}


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _set_profile(api, token, fields):
    status, body = api.put("/api/user", {"user": fields}, token=token)
    assert status == 200, f"ön koşul: profil yazılamadı ({status}, {body})"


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


def _follow_path(username):
    return f"/api/profiles/{username}/follow"


def _follow(api, token, username):
    """Ön koşul olarak takip eder."""
    status, body = api.post(_follow_path(username), token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _profile(api, username, token=None):
    status, body = api.get(f"/api/profiles/{username}", token=token)
    assert status == 200, f"GET /api/profiles/{username} başarısız ({status}, {body})"
    return body["profile"]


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


def _follow_button(page, username):
    # Büyük/küçük harfe duyarlıdır: `Unfollow` ile eşleşmez. Düğmedeki ikon karakteri ada karışabilir.
    return page.get_by_role("button", name=re.compile(rf"Follow {re.escape(username)}\s*$"))


def _unfollow_button(page, username):
    return page.get_by_role("button", name=re.compile(rf"Unfollow {re.escape(username)}\s*$"))


def _click_and_wait(page, button, method):
    """Düğmeye basar ve takip isteğinin cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: FOLLOW_URL.search(r.url) is not None and r.request.method == method):
        button.click()


def _cards(page):
    return page.locator(".article-preview")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _page_item(page, number):
    return page.locator(".page-item").filter(has_text=re.compile(rf"^\s*{number}\s*$"))


# Profil okuma


def test_read_profile_without_session(api, record_property):
    record_property("wi", "AC-profiles-001")
    username, token = _register(api)
    fields = {"bio": "I work at statefarm", "image": f"https://example.com/{username}.png"}
    _set_profile(api, token, fields)
    status, body = api.get(f"/api/profiles/{username}")
    assert status == 200  # AC-profiles-001/1
    profile = body["profile"]
    assert profile["username"] == username  # AC-profiles-001/2
    assert profile["bio"] == fields["bio"]  # AC-profiles-001/3
    assert profile["image"] == fields["image"]  # AC-profiles-001/4
    assert profile["following"] is False  # AC-profiles-001/5


def test_read_missing_profile(api, record_property):
    record_property("wi", "AC-profiles-002")
    status, body = api.get(f"/api/profiles/{_unique('nobody')}")
    assert status == 404  # AC-profiles-002/1
    assert body == NOT_FOUND  # AC-profiles-002/2


def test_read_profile_with_invalid_token(api, record_property):
    record_property("wi", "AC-profiles-003")
    username, _ = _register(api)
    status, body = api.get(f"/api/profiles/{username}", token=INVALID_TOKEN)
    assert status == 200  # AC-profiles-003/1
    assert body["profile"]["following"] is False  # AC-profiles-003/2


# Yazarı takip etme ve bırakma


def test_follow_author(api, record_property):
    record_property("wi", "AC-profiles-004")
    author, _ = _register(api)
    _, token = _register(api)
    status, body = api.post(_follow_path(author), token=token)
    assert status == 200  # AC-profiles-004/1
    assert body["profile"]["username"] == author  # AC-profiles-004/2
    assert body["profile"]["following"] is True  # AC-profiles-004/3
    assert _profile(api, author, token)["following"] is True  # AC-profiles-004/4


def test_unfollow_author(api, record_property):
    record_property("wi", "AC-profiles-005")
    author, _ = _register(api)
    _, token = _register(api)
    _follow(api, token, author)
    status, body = api.delete(_follow_path(author), token=token)
    assert status == 200  # AC-profiles-005/1
    assert body["profile"]["following"] is False  # AC-profiles-005/2
    assert _profile(api, author, token)["following"] is False  # AC-profiles-005/3


def test_follow_again(api, record_property):
    record_property("wi", "AC-profiles-006")
    author, _ = _register(api)
    _, token = _register(api)
    _follow(api, token, author)
    status, body = api.post(_follow_path(author), token=token)
    assert status == 200  # AC-profiles-006/1
    assert body["profile"]["following"] is True  # AC-profiles-006/2


def test_unfollow_not_followed_author(api, record_property):
    record_property("wi", "AC-profiles-007")
    author, _ = _register(api)
    _, token = _register(api)
    status, body = api.delete(_follow_path(author), token=token)
    assert status == 200  # AC-profiles-007/1
    assert body["profile"]["following"] is False  # AC-profiles-007/2


def test_follow_belongs_to_one_user(api, record_property):
    record_property("wi", "AC-profiles-008")
    author, _ = _register(api)
    _, first_token = _register(api)
    _, second_token = _register(api)
    _follow(api, first_token, author)
    assert _profile(api, author, second_token)["following"] is False  # AC-profiles-008/1


def test_follow_self(api, record_property):
    record_property("wi", "AC-profiles-009")
    username, token = _register(api)
    status, body = api.post(_follow_path(username), token=token)
    assert status == 200  # AC-profiles-009/1
    assert body["profile"]["following"] is False  # AC-profiles-009/2
    assert _profile(api, username, token)["following"] is False  # AC-profiles-009/3


# Takip isteği kontrolleri


def test_follow_without_token(api, record_property):
    record_property("wi", "AC-profiles-010")
    author, _ = _register(api)
    status, body = api.post(_follow_path(author))
    assert status == 401  # AC-profiles-010/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-profiles-010/2


def test_unfollow_without_token(api, record_property):
    record_property("wi", "AC-profiles-011")
    author, _ = _register(api)
    status, body = api.delete(_follow_path(author))
    assert status == 401  # AC-profiles-011/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-profiles-011/2


def test_follow_with_invalid_token(api, record_property):
    record_property("wi", "AC-profiles-012")
    author, _ = _register(api)
    status, body = api.post(_follow_path(author), token=INVALID_TOKEN)
    assert status == 401  # AC-profiles-012/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-profiles-012/2


def test_follow_missing_user(api, record_property):
    record_property("wi", "AC-profiles-013")
    _, token = _register(api)
    status, body = api.post(_follow_path(_unique("nobody")), token=token)
    assert status == 404  # AC-profiles-013/1
    assert body == NOT_FOUND  # AC-profiles-013/2


def test_unfollow_missing_user(api, record_property):
    record_property("wi", "AC-profiles-014")
    _, token = _register(api)
    status, body = api.delete(_follow_path(_unique("nobody")), token=token)
    assert status == 404  # AC-profiles-014/1
    assert body == NOT_FOUND  # AC-profiles-014/2


# Yazar alanında takip durumu


def test_article_shows_following(api, record_property):
    record_property("wi", "AC-profiles-015")
    author, author_token = _register(api)
    _, token = _register(api)
    article = _create_article(api, author_token)
    _follow(api, token, author)
    status, body = api.get(f"/api/articles/{article['slug']}", token=token)
    assert status == 200, f"makale okunamadı ({status}, {body})"
    assert body["article"]["author"]["following"] is True  # AC-profiles-015/1


def test_list_shows_following_per_author(api, record_property):
    record_property("wi", "AC-profiles-016")
    tag = _unique("t")
    followed, followed_token = _register(api)
    _, other_token = _register(api)
    _, token = _register(api)
    followed_article = _create_article(api, followed_token, tagList=[tag])
    other_article = _create_article(api, other_token, tagList=[tag])
    _follow(api, token, followed)
    status, body = api.get(f"/api/articles?tag={tag}", token=token)
    assert status == 200, f"liste okunamadı ({status}, {body})"
    following = {article["slug"]: article["author"]["following"] for article in body["articles"]}
    assert following[followed_article["slug"]] is True  # AC-profiles-016/1
    assert following[other_article["slug"]] is False  # AC-profiles-016/2


def test_comment_shows_following(api, record_property):
    record_property("wi", "AC-profiles-017")
    author, author_token = _register(api)
    _, token = _register(api)
    article = _create_article(api, author_token)
    path = f"/api/articles/{article['slug']}/comments"
    status, body = api.post(path, {"comment": {"body": "It takes a Jacobian"}}, token=author_token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    comment_id = body["comment"]["id"]
    _follow(api, token, author)
    status, body = api.get(path, token=token)
    assert status == 200, f"yorumlar okunamadı ({status}, {body})"
    following = {comment["id"]: comment["author"]["following"] for comment in body["comments"]}
    assert following[comment_id] is True  # AC-profiles-017/1


def test_article_without_token_shows_not_following(api, record_property):
    record_property("wi", "AC-profiles-018")
    author, author_token = _register(api)
    _, token = _register(api)
    article = _create_article(api, author_token)
    _follow(api, token, author)
    status, body = api.get(f"/api/articles/{article['slug']}")
    assert status == 200  # AC-profiles-018/1
    assert body["article"]["author"]["following"] is False  # AC-profiles-018/2


# Profil sayfası


def test_visitor_sees_profile_and_articles(page, api, record_property):
    record_property("wi", "AC-profiles-019")
    author, author_token = _register(api)
    _, other_token = _register(api)
    bio = _unique("bio")
    _set_profile(api, author_token, {"bio": bio})
    article = _create_article(api, author_token)
    _create_article(api, other_token)
    page.goto(f"/profile/{author}")
    user_info = page.locator(".user-info")
    expect(user_info.get_by_text(author, exact=True).first).to_be_visible()  # AC-profiles-019/1
    expect(user_info.get_by_text(bio)).to_be_visible()  # AC-profiles-019/2
    tab = page.locator(".profile-page").get_by_role("link", name="My Articles")
    expect(tab).to_have_class(ACTIVE)  # AC-profiles-019/3
    expect(_cards(page)).to_have_text(_card_texts([article]))  # AC-profiles-019/4


def _svg_text(img):
    """`img` öğesinin SVG data URL'indeki `<text>` metni."""
    header, data = img.get_attribute("src").split(",", 1)
    raw = base64.b64decode(data) if header.endswith(";base64") else unquote_to_bytes(data)
    texts = [el for el in ElementTree.fromstring(raw).iter() if el.tag.rsplit("}", 1)[-1] == "text"]
    assert len(texts) == 1, f"SVG'de tek bir <text> öğesi bekleniyordu: {raw!r}"
    return "".join(texts[0].itertext()).strip()


def test_profile_without_image_shows_initial_avatar(page, api, record_property):
    record_property("wi", "AC-profiles-020")
    author, token = _register(api)
    assert _create_article(api, token)["author"]["image"] is None, "ön koşul: yazarın resmi olmamalı"
    page.goto(f"/profile/{author}")
    avatar = page.locator(".user-img")
    expect(avatar).to_have_attribute("src", SVG_DATA_URL)  # AC-profiles-020/1
    assert _svg_text(avatar) == author[0].upper()  # AC-profiles-020/2


def test_author_without_articles(page, api, record_property):
    record_property("wi", "AC-profiles-021")
    username, _ = _register(api)
    page.goto(f"/profile/{username}")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-profiles-021/1


def test_missing_profile_page(page, record_property):
    record_property("wi", "AC-profiles-022")
    page.goto(f"/profile/{_unique('nobody')}")
    expect(page.get_by_text("Profile not found")).to_be_visible()  # AC-profiles-022/1


def test_profile_request_fails(page, api, record_property):
    record_property("wi", "AC-profiles-023")
    username, _ = _register(api)
    page.route(PROFILE_URL, lambda route: route.fulfill(status=500, body="error"))
    page.goto(f"/profile/{username}")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-profiles-023/1


def test_author_link_opens_profile(page, api, base_url, record_property):
    record_property("wi", "AC-profiles-024")
    author, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    page.locator(".article-meta .author").first.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{author}"))  # AC-profiles-024/1
    expect(page.locator(".user-info").get_by_text(author, exact=True).first).to_be_visible()  # AC-profiles-024/2


# Profil sayfasında sayfalama


def test_profile_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-profiles-025")
    author, token = _register(api)
    oldest = [_create_article(api, token) for _ in range(21)][0]
    page.goto(f"/profile/{author}")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{author}?page=2"))  # AC-profiles-025/1
    expect(_cards(page)).to_have_text(_card_texts([oldest]))  # AC-profiles-025/2
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-profiles-025/3


# Profil sayfasında takip düğmesi


def test_follow_from_profile(page, api, record_property):
    record_property("wi", "AC-profiles-026")
    author, _ = _register(api)
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{author}")
    _click_and_wait(page, _follow_button(page, author), "POST")
    expect(_unfollow_button(page, author)).to_be_visible()  # AC-profiles-026/1
    page.reload()
    expect(_unfollow_button(page, author)).to_be_visible()  # AC-profiles-026/2


def test_unfollow_from_profile(page, api, record_property):
    record_property("wi", "AC-profiles-027")
    author, _ = _register(api)
    username, token = _register(api)
    _follow(api, token, author)
    _open_as(page, username, token, f"/profile/{author}")
    _click_and_wait(page, _unfollow_button(page, author), "DELETE")
    expect(_follow_button(page, author)).to_be_visible()  # AC-profiles-027/1
    assert _profile(api, author, token)["following"] is False  # AC-profiles-027/2


def test_visitor_follow_on_profile_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-profiles-028")
    author, _ = _register(api)
    page.goto(f"/profile/{author}")
    button = _follow_button(page, author)
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-profiles-028/1


def test_own_profile(page, api, record_property):
    record_property("wi", "AC-profiles-029")
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{username}")
    link = page.get_by_role("link", name="Edit Profile Settings")
    expect(link).to_have_attribute("href", re.compile(r"/settings$"))  # AC-profiles-029/1
    expect(_follow_button(page, username)).to_have_count(0)  # AC-profiles-029/2


def test_follow_request_fails_on_profile(page, api, record_property):
    record_property("wi", "AC-profiles-030")
    author, _ = _register(api)
    username, token = _register(api)
    page.route(FOLLOW_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/profile/{author}")
    button = _follow_button(page, author)
    expect(button).to_be_visible()
    button.click()
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-profiles-030/1
    expect(_follow_button(page, author)).to_be_visible()  # AC-profiles-030/2


# Makale sayfasında takip düğmesi


def test_follow_from_article_page(page, api, record_property):
    record_property("wi", "AC-profiles-031")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _click_and_wait(page, _follow_button(page, author).first, "POST")
    expect(_unfollow_button(page, author).first).to_be_visible()  # AC-profiles-031/1
    page.reload()
    expect(_unfollow_button(page, author).first).to_be_visible()  # AC-profiles-031/2


def test_unfollow_from_article_page(page, api, record_property):
    record_property("wi", "AC-profiles-032")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _follow(api, token, author)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _click_and_wait(page, _unfollow_button(page, author).first, "DELETE")
    expect(_follow_button(page, author).first).to_be_visible()  # AC-profiles-032/1
    assert _profile(api, author, token)["following"] is False  # AC-profiles-032/2


def test_visitor_follow_on_article_page_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-profiles-033")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    page.goto(f"/article/{article['slug']}")
    button = _follow_button(page, author).first
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-profiles-033/1


def test_author_sees_no_follow_button(page, api, record_property):
    record_property("wi", "AC-profiles-034")
    author, token = _register(api)
    article = _create_article(api, token)
    path = f"/article/{article['slug']}"
    # Kontrol adımı: düğme ziyaretçiye görünür; yoksa "düğme bulunmaz" satırı boş yere geçerdi.
    page.goto(path)
    expect(_follow_button(page, author).first).to_be_visible()
    _open_as(page, author, token, path)
    # Kontrol adımı: yazara özel düğme görünene kadar beklenir.
    expect(page.get_by_role("button", name="Delete Article").first).to_be_visible()
    expect(_follow_button(page, author)).to_have_count(0)  # AC-profiles-034/1


# Profil cevabında takipçi sayısı


def _add_followers(api, username, count):
    """`count` yeni kullanıcıya `username` kullanıcısını takip ettirir -> takipçi token'ları."""
    tokens = [_register(api)[1] for _ in range(count)]
    for token in tokens:
        _follow(api, token, username)
    return tokens


def _response_followers_count(response):
    """Başarılı bir profil cevabındaki `followersCount` değeri; alan yoksa `None`."""
    status, body = response
    assert status == 200, f"profil isteği başarısız ({status}, {body})"
    return body["profile"].get("followersCount")


def test_followers_count_without_followers(api, record_property):
    record_property("wi", "AC-profiles-035")
    username, _ = _register(api)
    profile = _profile(api, username)
    assert profile.get("followersCount") == 0  # AC-profiles-035/1


def test_followers_count_is_same_for_everyone(api, record_property):
    record_property("wi", "AC-profiles-036")
    author, author_token = _register(api)
    _add_followers(api, author, 2)
    status, body = api.get(f"/api/profiles/{author}")
    assert status == 200  # AC-profiles-036/1
    assert body["profile"].get("followersCount") == 2  # AC-profiles-036/2
    assert _profile(api, author, author_token).get("followersCount") == 2  # AC-profiles-036/3


def test_follow_increases_followers_count_once(api, record_property):
    record_property("wi", "AC-profiles-037")
    author, _ = _register(api)
    _, token = _register(api)
    first = api.post(_follow_path(author), token=token)
    second = api.post(_follow_path(author), token=token)
    assert _response_followers_count(first) == 1  # AC-profiles-037/1
    assert _response_followers_count(second) == 1  # AC-profiles-037/2


def test_unfollow_decreases_followers_count_once(api, record_property):
    record_property("wi", "AC-profiles-038")
    author, _ = _register(api)
    token, _ = _add_followers(api, author, 2)
    first = api.delete(_follow_path(author), token=token)
    second = api.delete(_follow_path(author), token=token)
    assert _response_followers_count(first) == 1  # AC-profiles-038/1
    assert _response_followers_count(second) == 1  # AC-profiles-038/2


def test_follow_self_keeps_followers_count(api, record_property):
    record_property("wi", "AC-profiles-039")
    username, token = _register(api)
    response = api.post(_follow_path(username), token=token)
    assert _response_followers_count(response) == 0  # AC-profiles-039/1


def test_deleted_follower_is_not_counted(api, record_property):
    record_property("wi", "AC-profiles-040")
    author, _ = _register(api)
    (token,) = _add_followers(api, author, 1)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _profile(api, author).get("followersCount") == 0  # AC-profiles-040/1


# Profil sayfasında takipçi sayısı


def _followers_count(page):
    return page.locator(".user-info .followers-count")


def test_user_sees_own_followers_count(page, api, record_property):
    record_property("wi", "AC-profiles-041")
    username, token = _register(api)
    _add_followers(api, username, 2)
    _open_as(page, username, token, f"/profile/{username}")
    expect(_followers_count(page)).to_be_visible()
    expect(_followers_count(page)).to_have_text("Followers: 2")  # AC-profiles-041/1


def test_visitor_sees_followers_count(page, api, record_property):
    record_property("wi", "AC-profiles-042")
    author, _ = _register(api)
    page.goto(f"/profile/{author}")
    expect(_followers_count(page)).to_be_visible()
    expect(_followers_count(page)).to_have_text("Followers: 0")  # AC-profiles-042/1


def test_followers_count_updates_after_follow(page, api, record_property):
    record_property("wi", "AC-profiles-043")
    author, _ = _register(api)
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{author}")
    # Ön koşul: düğmeye basmadan önce sayfa takipçisiz durumu gösterir.
    expect(_followers_count(page)).to_have_text("Followers: 0")
    _click_and_wait(page, _follow_button(page, author), "POST")
    expect(_followers_count(page)).to_have_text("Followers: 1")  # AC-profiles-043/1


def test_followers_count_updates_after_unfollow(page, api, record_property):
    record_property("wi", "AC-profiles-044")
    author, _ = _register(api)
    username, token = _register(api)
    _follow(api, token, author)
    _open_as(page, username, token, f"/profile/{author}")
    # Ön koşul: düğmeye basmadan önce sayfa tek takipçiyi gösterir.
    expect(_followers_count(page)).to_have_text("Followers: 1")
    _click_and_wait(page, _unfollow_button(page, author), "DELETE")
    expect(_followers_count(page)).to_have_text("Followers: 0")  # AC-profiles-044/1
