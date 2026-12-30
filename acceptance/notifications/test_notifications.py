"""notifications capability acceptance test'leri (black-box).

Her testte kullanıcılar ve makaleler benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:?\d{2})?$")
LIST_URL = re.compile(r"/api/notifications(\?[^/]*)?$")
READ_URL = re.compile(r"/api/notifications/read$")
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
SOON_SECONDS = 8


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
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Makale gövdesi", **overrides}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_article(api):
    """-> (yazarın username'i, token'ı, yayımlanmış makalesi)."""
    author, token = _register(api, "yazar")
    return author, token, _create_article(api, token)


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _unfollow(api, token, username):
    status, body = api.delete(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _notifications(api, token, query=""):
    path = "/api/notifications" + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _mark_read(api, token):
    status, body = api.post("/api/notifications/read", token=token)
    assert status == 200, f"ön koşul: bildirimler okunmuş yapılamadı ({status}, {body})"


def _actors(body):
    return [notification["actor"]["username"] for notification in body["notifications"]]


def _types(body):
    return [notification["type"] for notification in body["notifications"]]


def _user_with_followers(api, *prefixes):
    """Yeni bir kullanıcıyı sırayla takip eden kullanıcılar -> (username, token, [(takipçi, token)])."""
    username, token = _register(api)
    followers = []
    for prefix in prefixes:
        follower = _register(api, prefix)
        _follow(api, follower[1], username)
        followers.append(follower)
    return username, token, followers


def _author_with_followers(api, *prefixes):
    """Takipçileri olan yeni bir yazar -> (username, token, [(takipçi, token)])."""
    author, author_token = _register(api, "yazar")
    followers = []
    for prefix in prefixes:
        follower = _register(api, prefix)
        _follow(api, follower[1], author)
        followers.append(follower)
    return author, author_token, followers


def _update_article(api, token, slug, **fields):
    status, body = api.put(f"/api/articles/{slug}", {"article": fields}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _schedule_article(api, token):
    """Birkaç saniye sonrasına zamanlanmış makale -> (makale, yayın zamanı metni)."""
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    publish_at = moment.strftime("%Y-%m-%dT%H:%M:%SZ")
    article = _create_article(api, token, publishAt=publish_at)
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    return article, publish_at


def _wait_past(publish_at):
    """Uygulamaya istek göndermeden yayın zamanının geçmesini bekler."""
    remaining = (_instant(publish_at) - datetime.now(timezone.utc)).total_seconds()
    time.sleep(max(remaining, 0) + 2)


def _user_with_21_notifications(api):
    """Makalesine 21 yorum yazılmış yeni yazar -> token."""
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    for number in range(21):
        _comment(api, token, article["slug"], f"yorum {number}")
    return author_token


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _is_list_response(response):
    return response.request.method == "GET" and bool(LIST_URL.search(response.url))


def _is_read_response(response):
    return response.request.method == "POST" and bool(READ_URL.search(response.url))


def _notifications_link(page):
    return page.locator(".navbar a").filter(has_text="Bildirimler")


def _items(page):
    return page.locator(".notification-item")


def _page_item(page, number):
    return page.locator(".page-item").filter(has_text=_exact(str(number)))


# Bildirim oluşturma


def test_follow_creates_notification(api, record_property):
    record_property("wi", "AC-notifications-001")
    ali, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    image = f"https://example.com/{ali}.png"
    status, body = api.put("/api/user", {"user": {"image": image}}, token=ali_token)
    assert status == 200, f"ön koşul: resim güncellenemedi ({status}, {body})"
    _follow(api, ali_token, ayse)
    status, body = api.get("/api/notifications", token=ayse_token)
    assert status == 200  # AC-notifications-001/1
    assert body["notificationsCount"] == 1  # AC-notifications-001/2
    assert body["unreadCount"] == 1  # AC-notifications-001/3
    notification = body["notifications"][0]
    assert type(notification["id"]) is int  # AC-notifications-001/4
    assert notification["type"] == "follow"  # AC-notifications-001/5
    actor = notification["actor"]
    assert (actor["username"], actor["image"]) == (ali, image)  # AC-notifications-001/6
    assert notification["article"] is None  # AC-notifications-001/7
    assert ISO_DATETIME.match(notification["createdAt"])  # AC-notifications-001/8
    assert notification["read"] is False  # AC-notifications-001/9


def test_comment_creates_notification(api, record_property):
    record_property("wi", "AC-notifications-002")
    _, author_token, article = _author_with_article(api)
    commenter, token = _register(api)
    _comment(api, token, article["slug"])
    notification = _notifications(api, author_token)["notifications"][0]
    assert notification["type"] == "comment"  # AC-notifications-002/1
    assert notification["actor"]["username"] == commenter  # AC-notifications-002/2
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-notifications-002/3


def test_favorite_creates_notification(api, record_property):
    record_property("wi", "AC-notifications-003")
    _, author_token, article = _author_with_article(api)
    fan, token = _register(api)
    _favorite(api, token, article["slug"])
    notification = _notifications(api, author_token)["notifications"][0]
    assert notification["type"] == "favorite"  # AC-notifications-003/1
    assert notification["actor"]["username"] == fan  # AC-notifications-003/2
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-notifications-003/3


def test_own_actions_create_no_notification(api, record_property):
    record_property("wi", "AC-notifications-004")
    author, author_token, article = _author_with_article(api)
    _comment(api, author_token, article["slug"])
    _favorite(api, author_token, article["slug"])
    # Kendini takip isteğinin cevabı bu senaryonun konusu değildir.
    api.post(f"/api/profiles/{author}/follow", token=author_token)
    _status, body = api.get("/api/notifications", token=author_token)
    assert body == {"notifications": [], "notificationsCount": 0, "unreadCount": 0}  # AC-notifications-004/1


def test_repeated_follow_and_favorite(api, record_property):
    record_property("wi", "AC-notifications-005")
    author, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _follow(api, token, author)
    _favorite(api, token, article["slug"])
    _mark_read(api, author_token)
    _follow(api, token, author)
    _favorite(api, token, article["slug"])
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 2  # AC-notifications-005/1
    assert body["unreadCount"] == 0  # AC-notifications-005/2


def test_two_comments_create_two_notifications(api, record_property):
    record_property("wi", "AC-notifications-006")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _comment(api, token, article["slug"], "ilk")
    _comment(api, token, article["slug"], "ikinci")
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 2  # AC-notifications-006/1
    assert _types(body) == ["comment", "comment"]  # AC-notifications-006/2


def test_other_commenter_is_not_notified(api, record_property):
    record_property("wi", "AC-notifications-007")
    _, _, article = _author_with_article(api)
    _, ali_token = _register(api, "ali")
    _, ayse_token = _register(api, "ayse")
    _comment(api, ali_token, article["slug"])
    _comment(api, ayse_token, article["slug"])
    body = _notifications(api, ali_token)
    assert body["notificationsCount"] == 0  # AC-notifications-007/1


# Bildirimleri okuma ve sayfalama


def test_order_and_reading_has_no_effect(api, record_property):
    record_property("wi", "AC-notifications-008")
    _, token, followers = _user_with_followers(api, "ali", "ayse")
    ali, ayse = (username for username, _ in followers)
    first = _notifications(api, token)
    second = _notifications(api, token)
    assert [_actors(first), _actors(second)] == [[ayse, ali], [ayse, ali]]  # AC-notifications-008/1
    assert second["unreadCount"] == 2  # AC-notifications-008/2


def test_limit_and_offset(api, record_property):
    record_property("wi", "AC-notifications-009")
    _, token, followers = _user_with_followers(api, "a", "b", "c")
    body = _notifications(api, token, "limit=1&offset=1")
    assert _actors(body) == [followers[1][0]]  # AC-notifications-009/1
    assert body["notificationsCount"] == 3  # AC-notifications-009/2
    assert body["unreadCount"] == 3  # AC-notifications-009/3


def test_default_limit(api, record_property):
    record_property("wi", "AC-notifications-010")
    author_token = _user_with_21_notifications(api)
    body = _notifications(api, author_token)
    assert len(body["notifications"]) == 20  # AC-notifications-010/1
    assert body["notificationsCount"] == 21  # AC-notifications-010/2
    assert body["unreadCount"] == 21  # AC-notifications-010/3


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-notifications-011")
    _, token = _register(api)
    status, body = api.get("/api/notifications?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-notifications-011/1
    assert body == {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}  # AC-notifications-011/2


# Bildirim listesine erişim


def test_list_without_token(api, record_property):
    record_property("wi", "AC-notifications-012")
    status, body = api.get("/api/notifications?limit=abc")
    assert status == 401  # AC-notifications-012/1
    assert body == TOKEN_MISSING  # AC-notifications-012/2


def test_list_with_invalid_token(api, record_property):
    record_property("wi", "AC-notifications-013")
    status, body = api.get("/api/notifications", token=INVALID_TOKEN)
    assert status == 401  # AC-notifications-013/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-notifications-013/2


# Bildirimleri okunmuş yapma


def test_mark_all_read(api, record_property):
    record_property("wi", "AC-notifications-014")
    token = _user_with_21_notifications(api)
    status, body = api.post("/api/notifications/read", token=token)
    assert status == 200  # AC-notifications-014/1
    assert body == {"unreadCount": 0}  # AC-notifications-014/2
    listed = _notifications(api, token, "limit=21")
    assert [n["read"] for n in listed["notifications"]] == [True] * 21  # AC-notifications-014/3
    assert listed["notificationsCount"] == 21  # AC-notifications-014/4


def test_notification_after_mark_read(api, record_property):
    record_property("wi", "AC-notifications-015")
    username, token, _ = _user_with_followers(api, "ali")
    _mark_read(api, token)
    _, new_token = _register(api)
    _follow(api, new_token, username)
    body = _notifications(api, token)
    assert body["unreadCount"] == 1  # AC-notifications-015/1
    assert body["notifications"][0]["read"] is False  # AC-notifications-015/2


def test_mark_read_does_not_affect_others(api, record_property):
    record_property("wi", "AC-notifications-016")
    _, first_token, _ = _user_with_followers(api, "ali")
    _, second_token, _ = _user_with_followers(api, "ayse")
    _mark_read(api, first_token)
    assert _notifications(api, second_token)["unreadCount"] == 1  # AC-notifications-016/1


def test_mark_read_without_token(api, record_property):
    record_property("wi", "AC-notifications-017")
    _, token, _ = _user_with_followers(api, "ali")
    status, body = api.post("/api/notifications/read")
    assert status == 401  # AC-notifications-017/1
    assert body == TOKEN_MISSING  # AC-notifications-017/2
    assert _notifications(api, token)["unreadCount"] == 1  # AC-notifications-017/3


# Geri alınan eylemin bildirimi


def test_unfollow_removes_notification(api, record_property):
    record_property("wi", "AC-notifications-018")
    username, token, followers = _user_with_followers(api, "ali", "ayse")
    (_, ali_token), (ayse, _) = followers
    _unfollow(api, ali_token, username)
    body = _notifications(api, token)
    assert _actors(body) == [ayse]  # AC-notifications-018/1
    assert body["unreadCount"] == 1  # AC-notifications-018/2


def test_unfavorite_removes_notification(api, record_property):
    record_property("wi", "AC-notifications-019")
    _, author_token, article = _author_with_article(api)
    _, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    _favorite(api, ali_token, article["slug"])
    _favorite(api, ayse_token, article["slug"])
    status, body = api.delete(f"/api/articles/{article['slug']}/favorite", token=ali_token)
    assert status == 200, f"ön koşul: favoriden çıkarılamadı ({status}, {body})"
    assert _actors(_notifications(api, author_token)) == [ayse]  # AC-notifications-019/1


def test_comment_delete_removes_notification(api, record_property):
    record_property("wi", "AC-notifications-020")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    first = _comment(api, token, article["slug"], "ilk")
    _comment(api, token, article["slug"], "ikinci")
    status, body = api.delete(f"/api/articles/{article['slug']}/comments/{first['id']}", token=token)
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"
    listed = _notifications(api, author_token)
    assert listed["notificationsCount"] == 1  # AC-notifications-020/1
    assert listed["unreadCount"] == 1  # AC-notifications-020/2


def test_article_delete_removes_its_notifications(api, record_property):
    record_property("wi", "AC-notifications-021")
    author, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _follow(api, token, author)
    _comment(api, token, article["slug"])
    _favorite(api, token, article["slug"])
    status, _body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204  # AC-notifications-021/1
    assert _types(_notifications(api, author_token)) == ["follow"]  # AC-notifications-021/2


def test_redone_follow_creates_unread_notification(api, record_property):
    record_property("wi", "AC-notifications-022")
    author, author_token = _register(api, "yazar")
    _, token = _register(api)
    _follow(api, token, author)
    _mark_read(api, author_token)
    _unfollow(api, token, author)
    _follow(api, token, author)
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 1  # AC-notifications-022/1
    assert body["unreadCount"] == 1  # AC-notifications-022/2


def test_hidden_comment_keeps_notification(api, record_property):
    record_property("wi", "AC-notifications-023")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    comment = _comment(api, token, article["slug"])
    status, body = api.post(f"/api/articles/{article['slug']}/comments/{comment['id']}/hide", token=author_token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    assert _notifications(api, author_token)["notificationsCount"] == 1  # AC-notifications-023/1


# Navbar'da bildirim linki ve sayısı


def test_navbar_shows_unread_count(page, api, record_property):
    record_property("wi", "AC-notifications-024")
    _, token, _ = _user_with_followers(api, "ali", "ayse")
    _open_with_token(page, token, "/")
    link = _notifications_link(page)
    expect(link).to_be_visible()
    expect(link).to_have_attribute("href", "/notifications")  # AC-notifications-024/1
    expect(page.locator(".notification-count")).to_have_text("2")  # AC-notifications-024/2


def test_navbar_without_unread_has_no_count(page, api, record_property):
    record_property("wi", "AC-notifications-025")
    _, token = _register(api)
    # Kontrol adımı: sayı yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    with page.expect_response(_is_list_response):
        _open_with_token(page, token, "/")
    page.wait_for_load_state("networkidle")
    expect(_notifications_link(page)).to_be_visible()  # AC-notifications-025/1
    expect(page.locator(".notification-count")).to_have_count(0)  # AC-notifications-025/2


def test_count_updates_on_navigation(page, api, record_property):
    record_property("wi", "AC-notifications-026")
    username, token = _register(api)
    with page.expect_response(_is_list_response):
        _open_with_token(page, token, "/settings")
    expect(page.locator('input[name="username"]')).to_have_value(username)
    page.wait_for_load_state("networkidle")
    _, other_token = _register(api)
    _follow(api, other_token, username)
    page.evaluate("() => { window.__noReload = 1 }")
    page.locator(".navbar a.nav-link").filter(has_text=_exact("Ana Sayfa")).click()
    expect(page.locator(".notification-count")).to_have_text("1")  # AC-notifications-026/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"


def test_visitor_navbar_has_no_link(page, api, record_property):
    record_property("wi", "AC-notifications-027")
    _, token = _register(api)
    # Kontrol adımı: link hiç yokken de "bulunmaz"; önce oturumlu navbar'da göründüğü doğrulanır.
    _open_with_token(page, token, "/")
    expect(_notifications_link(page)).to_be_visible()
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto("/")
    expect(page.locator(".navbar")).to_contain_text("Giriş Yap")
    expect(_notifications_link(page)).to_have_count(0)  # AC-notifications-027/1


# Bildirimler sayfası


def test_page_lists_notifications(page, api, record_property):
    record_property("wi", "AC-notifications-028")
    author, author_token, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _follow(api, ali_token, author)
    _comment(api, ali_token, article["slug"])
    _favorite(api, ali_token, article["slug"])
    _open_with_token(page, author_token, "/notifications")
    items = _items(page)
    expect(items.nth(0)).to_have_text(f"{ali}, {article['title']} makalesini favorilerine ekledi")  # AC-notifications-028/1
    expect(items.nth(1)).to_have_text(f"{ali}, {article['title']} makalesine yorum yaptı")  # AC-notifications-028/2
    expect(items.nth(2)).to_have_text(f"{ali} sizi takip etmeye başladı")  # AC-notifications-028/3


def test_opening_page_marks_read(page, api, record_property):
    record_property("wi", "AC-notifications-029")
    token = _user_with_21_notifications(api)
    with page.expect_response(_is_read_response):
        _open_with_token(page, token, "/notifications")
    # Kontrol adımı: sayfa yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(_items(page).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.locator(".notification-count")).to_have_count(0)  # AC-notifications-029/1
    assert _notifications(api, token)["unreadCount"] == 0  # AC-notifications-029/2


# Bildirim öğesinin linki


def test_follow_item_links_to_profile(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-030")
    _, token, followers = _user_with_followers(api, "ali")
    _open_with_token(page, token, "/notifications")
    _items(page).locator("a").click()
    expect(page).to_have_url(_url(base_url, f"/profile/{followers[0][0]}"))  # AC-notifications-030/1


def test_comment_and_favorite_items_link_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-031")
    for act in (_comment, _favorite):
        _, author_token, article = _author_with_article(api)
        _, token = _register(api)
        act(api, token, article["slug"])
        _open_with_token(page, author_token, "/notifications")
        _items(page).locator("a").click()
        expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-notifications-031/1


# Sayfalama, boş liste, erişim ve hata


def test_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-032")
    _, token, followers = _user_with_followers(api, *["takipci"] * 21)
    oldest = followers[0][0]
    _open_with_token(page, token, "/notifications")
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/notifications?page=2"))  # AC-notifications-032/1
    expect(_items(page)).to_have_text([f"{oldest} sizi takip etmeye başladı"])  # AC-notifications-032/2
    expect(_items(page)).to_be_visible()
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-notifications-032/3


def test_empty_page(page, api, record_property):
    record_property("wi", "AC-notifications-033")
    _, token = _register(api)
    _open_with_token(page, token, "/notifications")
    expect(page.locator(".empty-notifications-message")).to_be_visible()  # AC-notifications-033/1
    expect(_items(page)).to_have_count(0)  # AC-notifications-033/2


def test_visitor_is_redirected_to_login(page, base_url, record_property):
    record_property("wi", "AC-notifications-034")
    page.goto("/notifications")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-notifications-034/1


def test_reload_keeps_notifications_page(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-035")
    username, token = _register(api)
    _open_with_token(page, token, "/notifications")
    # Kontrol adımı: sayfa hiç yokken de adres değişmez; önce bildirimler sayfasının açıldığı doğrulanır.
    expect(page.locator(".empty-notifications-message")).to_be_visible()
    page.reload()
    # Oturum geri yüklenmeden adres kontrolü boş yere geçerdi.
    expect(page.locator(".navbar")).to_contain_text(username)
    page.wait_for_load_state("networkidle")
    expect(page).to_have_url(_url(base_url, "/notifications"))  # AC-notifications-035/1


def test_list_request_fails(page, api, record_property):
    record_property("wi", "AC-notifications-036")
    _, token = _register(api)
    page.route(LIST_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_with_token(page, token, "/notifications")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-notifications-036/1


# Yorumda etiketleme bildirimi


def test_mentioned_user_is_notified(api, record_property):
    record_property("wi", "AC-notifications-037")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    commenter, token = _register(api)
    _comment(api, token, article["slug"], f"merhaba @{ali}")
    body = _notifications(api, ali_token)
    assert _types(body)[:1] == ["mention"]  # AC-notifications-037/1
    notification = body["notifications"][0]
    assert notification["actor"]["username"] == commenter  # AC-notifications-037/2
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-notifications-037/3
    assert body["unreadCount"] == 1  # AC-notifications-037/4


def test_mention_with_uppercase_punctuation_and_suffix(api, record_property):
    record_property("wi", "AC-notifications-038")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    _, token = _register(api)
    _comment(api, token, article["slug"], f"Bak (@{ali.upper()}), sonra @{ayse}'ye sor.")
    assert _notifications(api, ali_token)["notificationsCount"] == 1  # AC-notifications-038/1
    assert _notifications(api, ayse_token)["notificationsCount"] == 1  # AC-notifications-038/2


def test_text_that_is_not_a_mention(api, record_property):
    record_property("wi", "AC-notifications-039")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _, token = _register(api)
    text = f"posta@{ali} ve @boyle-biri-yok"
    status, body = api.post(f"/api/articles/{article['slug']}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201  # AC-notifications-039/1
    assert body["comment"]["body"] == text  # AC-notifications-039/2
    assert _notifications(api, ali_token)["notificationsCount"] == 0  # AC-notifications-039/3


# Etiket bildiriminin sınırları


def test_repeated_mention_creates_one_notification(api, record_property):
    record_property("wi", "AC-notifications-040")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _, token = _register(api)
    _comment(api, token, article["slug"], f"@{ali} @{ali}")
    assert _notifications(api, ali_token)["notificationsCount"] == 1  # AC-notifications-040/1


def test_self_mention_creates_no_notification(api, record_property):
    record_property("wi", "AC-notifications-041")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _comment(api, ali_token, article["slug"], f"not: @{ali}")
    assert _notifications(api, ali_token)["notificationsCount"] == 0  # AC-notifications-041/1


def test_mentioned_article_author_gets_only_comment_notification(api, record_property):
    record_property("wi", "AC-notifications-042")
    author, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _comment(api, token, article["slug"], f"@{author}")
    body = _notifications(api, author_token)
    assert body["notificationsCount"] == 1  # AC-notifications-042/1
    assert body["notifications"][0]["type"] == "comment"  # AC-notifications-042/2


def test_mention_limit_is_ten_users(api, record_property):
    record_property("wi", "AC-notifications-043")
    _, _, article = _author_with_article(api)
    users = [_register(api, "kisi") for _ in range(11)]
    _, token = _register(api)
    text = " ".join(f"@{username}" for username, _ in users)
    status, body = api.post(f"/api/articles/{article['slug']}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201  # AC-notifications-043/1
    counts = [_notifications(api, user_token)["notificationsCount"] for _, user_token in users]
    assert counts[:10] == [1] * 10  # AC-notifications-043/2
    assert counts[10] == 0  # AC-notifications-043/3


def test_mention_after_many_unmatched_tags(api, record_property):
    record_property("wi", "AC-notifications-071")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _, token = _register(api)
    unmatched = " ".join(f"@x{number}" + "." * 97 for number in range(1, 41))
    text = f"{unmatched} @{ali}"
    status, body = api.post(f"/api/articles/{article['slug']}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201  # AC-notifications-071/1
    assert _notifications(api, ali_token)["notificationsCount"] == 1  # AC-notifications-071/2


# Etiket bildiriminin yorum değişikliğinde durumu


def test_mention_added_on_edit_creates_no_notification(api, record_property):
    record_property("wi", "AC-notifications-044")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _, token = _register(api)
    comment = _comment(api, token, article["slug"], "etiketsiz yorum")
    path = f"/api/articles/{article['slug']}/comments/{comment['id']}"
    status, _body = api.put(path, {"comment": {"body": f"@{ali}"}}, token=token)
    assert status == 200  # AC-notifications-044/1
    assert _notifications(api, ali_token)["notificationsCount"] == 0  # AC-notifications-044/2


def test_deleting_comment_removes_mention_notification(api, record_property):
    record_property("wi", "AC-notifications-045")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    _, token = _register(api)
    comment = _comment(api, token, article["slug"], f"@{ali}")
    # Kontrol adımı: bildirim hiç oluşmadan "sayı 0" satırı boş yere geçerdi.
    assert _notifications(api, ali_token)["notificationsCount"] == 1, "ön koşul: etiket bildirimi oluşmadı"
    status, _body = api.delete(f"/api/articles/{article['slug']}/comments/{comment['id']}", token=token)
    assert status == 204  # AC-notifications-045/1
    assert _notifications(api, ali_token)["notificationsCount"] == 0  # AC-notifications-045/2


# Bildirimler sayfasında etiket bildirimi


def test_mention_item_links_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-046")
    _, _, article = _author_with_article(api)
    ali, ali_token = _register(api, "ali")
    commenter, token = _register(api)
    _comment(api, token, article["slug"], f"merhaba @{ali}")
    _open_with_token(page, ali_token, "/notifications")
    link = _items(page).locator("a")
    text = f"{commenter}, {article['title']} makalesindeki bir yorumda sizden bahsetti"
    expect(link).to_have_text(text)  # AC-notifications-046/1
    link.click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-notifications-046/2


# Okunmuş yapma: erken ayrılma, adres yazımları ve hata


def _wait_until(page, condition, timeout_ms=5000):
    """Koşul sağlanana ya da süre dolana kadar bekler; tarayıcı olayları bu sırada işlenir."""
    for _ in range(timeout_ms // 100):
        if condition():
            return True
        page.wait_for_timeout(100)
    return condition()


def test_leaving_before_response_still_updates_count(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-057")
    _, token, _ = _user_with_followers(api, "ali", "ayse")
    held, released, list_responses = [], [], []

    def _delay(route):
        if released:
            route.continue_()
        else:
            held.append(route)

    page.route(READ_URL, _delay)
    # API her cevapta yeni token üretir; aynı saniyede üretilenler aynı metindir. Gerçek kullanıcıda saklanan token ile
    # `GET /api/user`'ın döndürdüğü token farklıdır: test bu durum oluşmadan başlamaz, yoksa hatayı ara sıra kaçırır.
    assert _wait_until(page, lambda: api.get("/api/user", token=token)[1]["user"]["token"] != token), "ön koşul: token yenilenmedi"
    _open_with_token(page, token, "/")
    expect(page.locator(".notification-count")).to_have_text("2")
    page.evaluate("() => { window.__noReload = 1 }")
    _notifications_link(page).click()
    assert _wait_until(page, lambda: held), "ön koşul: okunmuş yapma isteği gönderilmedi"
    expect(_items(page)).to_have_count(2)
    page.on("response", lambda response: list_responses.append(response) if _is_list_response(response) else None)
    page.locator(".navbar a.nav-link").filter(has_text=_exact("Ana Sayfa")).click()
    expect(page).to_have_url(_url(base_url, "/"))
    # Ana sayfanın sayı sorgusu (varsa) okunmuş yapmadan önce cevaplansın; aksi hâlde test boş yere geçebilirdi.
    _wait_until(page, lambda: list_responses, timeout_ms=3000)
    page.wait_for_timeout(500)
    with page.expect_response(_is_read_response):
        released.append(True)
        for route in held:
            route.continue_()
    expect(page.locator(".notification-count")).to_have_count(0)  # AC-notifications-057/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"
    expect(page).to_have_url(_url(base_url, "/"))  # AC-notifications-057/2


def test_trailing_slash_address_marks_read(page, api, record_property):
    record_property("wi", "AC-notifications-058")
    _, token, _ = _user_with_followers(api, "ali", "ayse")
    _open_with_token(page, token, "/notifications/")
    expect(_items(page)).to_have_count(2)  # AC-notifications-058/1
    _wait_until(page, lambda: _notifications(api, token)["unreadCount"] == 0)
    assert _notifications(api, token)["unreadCount"] == 0  # AC-notifications-058/2
    page.wait_for_load_state("networkidle")
    expect(page.locator(".notification-count")).to_have_count(0)  # AC-notifications-058/3


def test_uppercase_address_marks_read(page, api, record_property):
    record_property("wi", "AC-notifications-059")
    _, token, _ = _user_with_followers(api, "ali", "ayse")
    _open_with_token(page, token, "/Notifications")
    expect(_items(page)).to_have_count(2)  # AC-notifications-059/1
    _wait_until(page, lambda: _notifications(api, token)["unreadCount"] == 0)
    assert _notifications(api, token)["unreadCount"] == 0  # AC-notifications-059/2
    page.wait_for_load_state("networkidle")
    expect(page.locator(".notification-count")).to_have_count(0)  # AC-notifications-059/3


def test_failed_mark_read_keeps_count(page, api, record_property):
    record_property("wi", "AC-notifications-060")
    _, token, _ = _user_with_followers(api, "ali", "ayse")
    page.route(READ_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_with_token(page, token, "/")
    expect(page.locator(".notification-count")).to_have_text("2")
    with page.expect_response(_is_read_response):
        _notifications_link(page).click()
    expect(_items(page)).to_have_count(2)  # AC-notifications-060/1
    # Hata cevabı işlenmeden bakılırsa sayı henüz değişmemiş olabilirdi.
    page.wait_for_timeout(500)
    expect(page.locator(".notification-count")).to_have_text("2")  # AC-notifications-060/2


# Yeni makale bildirimi


def test_published_article_notifies_follower(api, record_property):
    record_property("wi", "AC-notifications-061")
    author, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    article = _create_article(api, author_token)
    body = _notifications(api, token)
    assert _types(body)[:1] == ["article"]  # AC-notifications-061/1
    notification = body["notifications"][0]
    assert notification["actor"]["username"] == author  # AC-notifications-061/2
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-notifications-061/3
    assert notification["read"] is False  # AC-notifications-061/4
    assert body["unreadCount"] == 1  # AC-notifications-061/5


def test_only_followers_are_notified_of_article(api, record_property):
    record_property("wi", "AC-notifications-062")
    _, author_token, followers = _author_with_followers(api, "ali", "ayse")
    _, other_token = _register(api, "veli")
    _create_article(api, author_token)
    counts = [_notifications(api, token)["notificationsCount"] for _, token in followers]
    assert counts == [1, 1]  # AC-notifications-062/1
    assert _notifications(api, other_token)["notificationsCount"] == 0  # AC-notifications-062/2
    assert "article" not in _types(_notifications(api, author_token))  # AC-notifications-062/3


def test_publishing_draft_notifies_follower(api, record_property):
    record_property("wi", "AC-notifications-063")
    _, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    draft = _create_article(api, author_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    first = _notifications(api, token)
    _update_article(api, author_token, draft["slug"], draft=False)
    second = _notifications(api, token)
    assert first["notificationsCount"] == 0  # AC-notifications-063/1
    assert second["notificationsCount"] == 1  # AC-notifications-063/2
    assert second["notifications"][0]["type"] == "article"  # AC-notifications-063/3


# Zamanlanmış makale bildirimi


def test_due_scheduled_article_notifies_follower(api, record_property):
    record_property("wi", "AC-notifications-064")
    _, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    _, publish_at = _schedule_article(api, author_token)
    first = _notifications(api, token)
    assert datetime.now(timezone.utc) < _instant(publish_at), "ön koşul: ilk çağrı yayın zamanından sonraya kaldı"
    _wait_past(publish_at)
    second = _notifications(api, token)
    assert first["notificationsCount"] == 0  # AC-notifications-064/1
    assert _types(second)[:1] == ["article"]  # AC-notifications-064/2
    assert _instant(second["notifications"][0]["createdAt"]) == _instant(publish_at)  # AC-notifications-064/3


def test_block_after_publish_time_keeps_article_notification(api, record_property):
    record_property("wi", "AC-notifications-070")
    author, author_token, followers = _author_with_followers(api, "ali", "ayse")
    (ali, ali_token), (_, ayse_token) = followers
    _, publish_at = _schedule_article(api, author_token)
    _wait_past(publish_at)
    status, body = api.post(f"/api/profiles/{ali}/block", token=author_token)
    assert status == 200, f"ön koşul: yazar takipçiyi engelleyemedi ({status}, {body})"
    status, body = api.post(f"/api/profiles/{author}/block", token=ayse_token)
    assert status == 200, f"ön koşul: takipçi yazarı engelleyemedi ({status}, {body})"
    first = _notifications(api, ali_token)
    second = _notifications(api, ayse_token)
    assert (first["notificationsCount"], _types(first)) == (1, ["article"])  # AC-notifications-070/1
    assert (second["notificationsCount"], _types(second)) == (1, ["article"])  # AC-notifications-070/2


def test_export_includes_due_article_notification(api, record_property):
    record_property("wi", "AC-notifications-072")
    author, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    article, publish_at = _schedule_article(api, author_token)
    _wait_past(publish_at)
    status, body = api.get("/api/user/export", token=token)
    assert status == 200, f"GET /api/user/export başarısız ({status}, {body})"
    notifications = body["notifications"]
    summary = [(n.get("type"), n.get("actor"), n.get("read")) for n in notifications]
    assert summary == [("article", author, False)]  # AC-notifications-072/1
    assert notifications[0].get("article") == {"slug": article["slug"], "title": article["title"]}  # AC-notifications-072/2
    assert _instant(notifications[0].get("createdAt")) == _instant(publish_at)  # AC-notifications-072/3


# Yeni makale bildiriminin kalıcılığı


def test_updating_article_does_not_notify_again(api, record_property):
    record_property("wi", "AC-notifications-065")
    _, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    article = _create_article(api, author_token)
    assert _types(_notifications(api, token)) == ["article"], "ön koşul: makale bildirimi oluşmadı"
    _mark_read(api, token)
    _update_article(api, author_token, article["slug"], title=_unique("Yeni başlık"), draft=False)
    body = _notifications(api, token)
    assert body["notificationsCount"] == 1  # AC-notifications-065/1
    assert body["unreadCount"] == 0  # AC-notifications-065/2


def test_later_follower_is_not_notified(api, record_property):
    record_property("wi", "AC-notifications-066")
    author, _, _ = _author_with_article(api)
    _, token = _register(api, "okur")
    _follow(api, token, author)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-066/1


def test_unfollow_keeps_article_notification(api, record_property):
    record_property("wi", "AC-notifications-067")
    author, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    first = _create_article(api, author_token)
    assert _types(_notifications(api, token)) == ["article"], "ön koşul: makale bildirimi oluşmadı"
    _unfollow(api, token, author)
    _create_article(api, author_token)
    body = _notifications(api, token)
    assert body["notificationsCount"] == 1  # AC-notifications-067/1
    assert body["notifications"][0]["article"]["title"] == first["title"]  # AC-notifications-067/2


def test_deleting_article_removes_article_notification(api, record_property):
    record_property("wi", "AC-notifications-068")
    _, author_token, followers = _author_with_followers(api, "okur")
    token = followers[0][1]
    article = _create_article(api, author_token)
    assert _types(_notifications(api, token)) == ["article"], "ön koşul: makale bildirimi oluşmadı"
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-068/1


# Bildirimler sayfasında yeni makale bildirimi


def test_article_item_links_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-069")
    author, author_token, followers = _author_with_followers(api, "okur")
    article = _create_article(api, author_token)
    _open_with_token(page, followers[0][1], "/notifications")
    link = _items(page).locator("a")
    expect(link).to_have_text(f"{author}, {article['title']} makalesini yayımladı")  # AC-notifications-069/1
    link.click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-notifications-069/2


# Haftalık hedef bildirimi


def _set_goal(api, token, goal):
    status, body = api.put("/api/user/reading-goal", {"goal": goal}, token=token)
    assert status == 200, f"ön koşul: hedef kaydedilemedi ({status}, {body})"


def _remove_goal(api, token):
    status, body = api.delete("/api/user/reading-goal", token=token)
    assert status == 204, f"ön koşul: hedef kaldırılamadı ({status}, {body})"


def _read_article(api, token, article):
    status, body = api.post(f"/api/articles/{article['slug']}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


def _other_articles(api, count):
    """Başka bir yazarın `count` yayımlanmış yazısı."""
    _, author_token = _register(api, "yazar")
    return [_create_article(api, author_token) for _number in range(count)]


def _reader_with_goal_notification(api):
    """Hedefi `1` olan, bir yazı okuyup `goal` bildirimini almış kullanıcı -> (token, okunmamış ikinci yazı)."""
    first, second = _other_articles(api, 2)
    _, token = _register(api, "okur")
    _set_goal(api, token, 1)
    _read_article(api, token, first)
    assert _types(_notifications(api, token)) == ["goal"], "ön koşul: hedef bildirimi oluşmadı"
    return token, second


def test_read_reaching_goal_notifies(api, record_property):
    record_property("wi", "AC-notifications-073")
    first_article, second_article = _other_articles(api, 2)
    username, token = _register(api, "okur")
    _set_goal(api, token, 2)
    _read_article(api, token, first_article)
    first = _notifications(api, token)
    _read_article(api, token, second_article)
    second = _notifications(api, token)
    assert first["notificationsCount"] == 0  # AC-notifications-073/1
    assert (second["notificationsCount"], second["unreadCount"]) == (1, 1)  # AC-notifications-073/2
    notification = second["notifications"][0]
    assert notification["type"] == "goal"  # AC-notifications-073/3
    assert notification["actor"]["username"] == username  # AC-notifications-073/4
    assert notification.get("article", "alan yok") is None  # AC-notifications-073/5


def test_rereading_same_article_does_not_reach_goal(api, record_property):
    record_property("wi", "AC-notifications-074")
    (article,) = _other_articles(api, 1)
    _, token = _register(api, "okur")
    _set_goal(api, token, 2)
    _read_article(api, token, article)
    _read_article(api, token, article)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-074/1


def test_setting_already_passed_goal_does_not_notify(api, record_property):
    record_property("wi", "AC-notifications-075")
    first, second, third = _other_articles(api, 3)
    _, token = _register(api, "okur")
    _read_article(api, token, first)
    _read_article(api, token, second)
    _set_goal(api, token, 2)
    _read_article(api, token, third)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-075/1


def test_user_without_goal_is_not_notified(api, record_property):
    record_property("wi", "AC-notifications-076")
    (article,) = _other_articles(api, 1)
    _, token = _register(api, "okur")
    _read_article(api, token, article)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-076/1


def test_disabled_history_does_not_notify(api, record_property):
    record_property("wi", "AC-notifications-077")
    (article,) = _other_articles(api, 1)
    _, token = _register(api, "okur")
    _set_goal(api, token, 1)
    status, body = api.put("/api/user/history", {"enabled": False}, token=token)
    assert status == 200, f"ön koşul: okuma geçmişi kapatılamadı ({status}, {body})"
    _read_article(api, token, article)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-077/1


# Haftada en çok bir hedef bildirimi


def test_raising_goal_does_not_notify_again(api, record_property):
    record_property("wi", "AC-notifications-078")
    token, second_article = _reader_with_goal_notification(api)
    _set_goal(api, token, 2)
    _read_article(api, token, second_article)
    assert _notifications(api, token)["notificationsCount"] == 1  # AC-notifications-078/1


def test_resetting_goal_does_not_notify_again(api, record_property):
    record_property("wi", "AC-notifications-079")
    token, second_article = _reader_with_goal_notification(api)
    _remove_goal(api, token)
    _set_goal(api, token, 2)
    _read_article(api, token, second_article)
    assert _notifications(api, token)["notificationsCount"] == 1  # AC-notifications-079/1


# Hedef bildiriminin kapatılması


def test_goal_reached_while_disabled_is_not_notified(api, record_property):
    record_property("wi", "AC-notifications-080")
    first, second = _other_articles(api, 2)
    _, token = _register(api, "okur")
    _set_goal(api, token, 1)
    status, body = api.put("/api/user", {"user": {"notificationPreferences": {"goal": False}}}, token=token)
    assert status == 200, f"ön koşul: tür kapatılamadı ({status}, {body})"
    _read_article(api, token, first)
    status, body = api.put("/api/user", {"user": {"notificationPreferences": {"goal": True}}}, token=token)
    assert status == 200, f"ön koşul: tür açılamadı ({status}, {body})"
    _read_article(api, token, second)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-notifications-080/1


# Bildirimler sayfasında hedef bildirimi


def test_goal_item_links_to_reading_summary(page, api, base_url, record_property):
    record_property("wi", "AC-notifications-081")
    token, _ = _reader_with_goal_notification(api)
    _open_with_token(page, token, "/notifications")
    link = _items(page).get_by_role("link")
    expect(link).to_be_visible()
    expect(link).to_have_text("Haftalık okuma hedefinize ulaştınız")  # AC-notifications-081/1
    link.click()
    expect(page).to_have_url(_url(base_url, "/reading-summary"))  # AC-notifications-081/2
