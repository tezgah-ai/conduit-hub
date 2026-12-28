"""series-following capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

PASSWORD = "jakejake"
SERIES = "Go dersleri"
OTHER_SERIES = "Rust notları"
TURKISH_SERIES = "İleri Go"
TURKISH_SERIES_VARIANT = "ileri  go"
STATS_PATH = "/api/user/article-stats"
NOTIFICATIONS_PATH = "/api/notifications"
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
SERIES_NOT_FOUND = {"errors": {"series": ["not found"]}}
SERIES_BLOCKED = {"errors": {"series": ["blocked"]}}
FOLLOW_BUTTON = "Seriyi takip et"
UNFOLLOW_BUTTON = "Seriyi takibi bırak"
REQUEST_FAILED = "İstek tamamlanamadı"
FOLLOW_HINT = "Yeni yazı çıkınca bildirim gelir"
FOLLOW_URL = re.compile(r"/api/articles/[^/?]+/series/follow$")
PHONE = {"width": 360, "height": 740}
SOON_SECONDS = 8
# "Bulunmaz" bekleyen satırlardan önce geç gelen çizimler için bekleme (ms).
SETTLE_MS = 1000

# Öğenin kutusu ve içindeki metin parçaları tamamen ekranın içinde mi.
_INSIDE_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [el.getBoundingClientRect(), ...range.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    const width = document.documentElement.clientWidth;
    const height = window.innerHeight;
    return rects.length > 0 && rects.every(
        r => r.left >= -0.5 && r.right <= width + 0.5 && r.top >= -0.5 && r.bottom <= height + 0.5
    );
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _post_article(api, token, **overrides):
    """-> (status, gövde)."""
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    return api.post("/api/articles", {"article": fields}, token=token)


def _create_article(api, token, **overrides):
    status, body = _post_article(api, token, **overrides)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_in_series(api, token, name=SERIES, **overrides):
    """Seride olduğu doğrulanmış bir makale oluşturur."""
    article = _create_article(api, token, series=name, **overrides)
    assert article.get("series") is not None, f"ön koşul: makale seriye eklenmedi ({article})"
    return article


def _follow_path(slug):
    return f"/api/articles/{slug}/series/follow"


def _following(body):
    """`{"series": {"following": ...}}` gövdesindeki değer; gövde farklıysa `None`."""
    series = body.get("series") if isinstance(body, dict) else None
    return series.get("following") if isinstance(series, dict) else None


def _follow_series(api, token, slug):
    status, body = api.post(_follow_path(slug), token=token)
    assert status == 200 and _following(body) is True, f"ön koşul: seri takip edilemedi ({status}, {body})"


def _series_with_follower(api):
    """Serisinde bir yazısı olan yazar ve seriyi takip eden okuyucu."""
    author, author_token = _register(api)
    article = _create_in_series(api, author_token)
    reader, reader_token = _register(api)
    _follow_series(api, reader_token, article["slug"])
    return (author, author_token), (reader, reader_token), article


def _follow_user(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: kullanıcı takip edilemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _delete_account(api, token):
    """-> (status, gövde)."""
    return api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)


def _notifications(api, token):
    status, body = api.get(NOTIFICATIONS_PATH, token=token)
    assert status == 200, f"GET {NOTIFICATIONS_PATH} başarısız ({status}, {body})"
    return body


def _stats_by_slug(api, token):
    status, body = api.get(STATS_PATH, token=token)
    assert status == 200, f"GET {STATS_PATH} başarısız ({status}, {body})"
    return {item["slug"]: item for item in body["articles"]}


def _followers_count(item):
    return item.get("seriesFollowersCount", "alan yok")


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _log_in(page, token):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    _log_in(page, token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _section_button(page, name):
    return page.locator(".article-series").get_by_role("button", name=name, exact=True)


def _section_hint(page):
    return page.locator(".article-series").get_by_text(FOLLOW_HINT, exact=True)


def _hint_count(page):
    """Sayfanın istekleri bittikten sonra açıklama metninin sayısı."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(SETTLE_MS)
    return page.get_by_text(FOLLOW_HINT).count()


def _series_buttons_count(page):
    """Sayfanın istekleri bittikten sonra iki seri butonunun sayıları."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(SETTLE_MS)
    return [page.get_by_role("button", name=name, exact=True).count() for name in (FOLLOW_BUTTON, UNFOLLOW_BUTTON)]


def _row(page, title):
    return page.locator("table tr").filter(has=page.get_by_role("link", name=title, exact=True))


def _title_cell(page, title):
    return _row(page, title).locator("th, td").first


# Seriyi takip etme ve takibi bırakma


def test_follow_series(api, record_property):
    record_property("wi", "AC-series-following-001")
    author, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    _, token = _register(api)
    status, body = api.post(_follow_path(slug), token=token)
    assert status == 200  # AC-series-following-001/1
    assert body == {"series": {"following": True}}  # AC-series-following-001/2
    _, current = api.get(_follow_path(slug), token=token)
    assert _following(current) is True  # AC-series-following-001/3
    profile_status, profile_body = api.get(f"/api/profiles/{author}", token=token)
    assert profile_status == 200, f"profil okunamadı ({profile_status}, {profile_body})"
    assert profile_body["profile"]["following"] is False  # AC-series-following-001/4


def test_unfollow_series(api, record_property):
    record_property("wi", "AC-series-following-002")
    (_, author_token), (_, token), article = _series_with_follower(api)
    _, body = api.delete(_follow_path(article["slug"]), token=token)
    _create_in_series(api, author_token)
    assert _following(body) is False  # AC-series-following-002/1
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-series-following-002/2


def test_repeated_requests(api, record_property):
    record_property("wi", "AC-series-following-003")
    _, author_token = _register(api)
    path = _follow_path(_create_in_series(api, author_token)["slug"])
    _, token = _register(api)
    responses = [
        api.post(path, token=token),
        api.post(path, token=token),
        api.delete(path, token=token),
        api.delete(path, token=token),
    ]
    assert [status for status, _ in responses] == [200, 200, 200, 200]  # AC-series-following-003/1
    assert [_following(body) for _, body in responses] == [True, True, False, False]  # AC-series-following-003/2


def test_own_series_is_not_followed(api, record_property):
    record_property("wi", "AC-series-following-004")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    status, body = api.post(_follow_path(slug), token=author_token)
    assert status == 200  # AC-series-following-004/1
    assert _following(body) is False  # AC-series-following-004/2


# Takibin bağlandığı seri


def test_letter_case_and_spacing_match_the_same_series(api, record_property):
    record_property("wi", "AC-series-following-020")
    _, author_token = _register(api)
    article = _create_in_series(api, author_token, TURKISH_SERIES)
    _, token = _register(api)
    _follow_series(api, token, article["slug"])
    _create_in_series(api, author_token, TURKISH_SERIES_VARIANT)
    assert _notifications(api, token)["notificationsCount"] == 1  # AC-series-following-020/1


def test_follow_stays_on_old_series_name(api, record_property):
    record_property("wi", "AC-series-following-021")
    (_, author_token), (_, token), moved = _series_with_follower(api)
    status, body = api.put(f"/api/articles/{moved['slug']}", {"article": {"series": OTHER_SERIES}}, token=author_token)
    assert status == 200, f"ön koşul: seri adı değiştirilemedi ({status}, {body})"
    moved_slug = body["article"]["slug"]
    _create_in_series(api, author_token, OTHER_SERIES)
    new_part = _create_in_series(api, author_token, SERIES)
    notifications = _notifications(api, token)
    assert notifications["notificationsCount"] == 1  # AC-series-following-021/1
    assert notifications["notifications"][0]["article"]["title"] == new_part["title"]  # AC-series-following-021/2
    _, current = api.get(_follow_path(moved_slug), token=token)
    assert _following(current) is False  # AC-series-following-021/3


def test_follow_survives_username_change(api, record_property):
    record_property("wi", "AC-series-following-022")
    (_, author_token), (_, token), _ = _series_with_follower(api)
    new_username = _unique("yeni")
    status, body = api.put("/api/user", {"user": {"username": new_username}}, token=author_token)
    assert status == 200, f"ön koşul: username değiştirilemedi ({status}, {body})"
    _create_in_series(api, body["user"]["token"])
    notifications = _notifications(api, token)
    assert notifications["notificationsCount"] == 1  # AC-series-following-022/1
    assert notifications["notifications"][0]["actor"]["username"] == new_username  # AC-series-following-022/2


# Seri takibi isteği kontrolleri


def test_follow_requests_require_token(api, record_property):
    record_property("wi", "AC-series-following-005")
    _, author_token = _register(api)
    path = _follow_path(_create_in_series(api, author_token)["slug"])
    responses = [api.get(path), api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401, 401, 401]  # AC-series-following-005/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 3  # AC-series-following-005/2


def test_article_without_series_missing_and_draft(api, record_property):
    record_property("wi", "AC-series-following-006")
    _, author_token = _register(api)
    plain = _create_article(api, author_token)
    draft = _create_in_series(api, author_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _, token = _register(api)
    slugs = [plain["slug"], _unique("olmayan"), draft["slug"]]
    responses = [api.post(_follow_path(slug), token=token) for slug in slugs]
    assert [status for status, _ in responses] == [404, 404, 404]  # AC-series-following-006/1
    assert responses[0][1] == SERIES_NOT_FOUND  # AC-series-following-006/2
    assert [body for _, body in responses[1:]] == [ARTICLE_NOT_FOUND] * 2  # AC-series-following-006/3


# Serinin yeni yazısının bildirimi


def test_new_part_notifies_series_follower(api, record_property):
    record_property("wi", "AC-series-following-007")
    (author, author_token), (_, token), _ = _series_with_follower(api)
    article = _create_in_series(api, author_token)
    body = _notifications(api, token)
    assert body["notificationsCount"] == 1  # AC-series-following-007/1
    notification = body["notifications"][0]
    assert notification["type"] == "article"  # AC-series-following-007/2
    assert notification["actor"]["username"] == author  # AC-series-following-007/3
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-series-following-007/4
    assert notification["read"] is False  # AC-series-following-007/5


def test_published_draft_notifies_series_follower(api, record_property):
    record_property("wi", "AC-series-following-008")
    (_, author_token), (_, token), _ = _series_with_follower(api)
    draft = _create_in_series(api, author_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    first = _notifications(api, token)
    status, body = api.put(f"/api/articles/{draft['slug']}", {"article": {"draft": False}}, token=author_token)
    assert status == 200, f"ön koşul: taslak yayımlanamadı ({status}, {body})"
    second = _notifications(api, token)
    assert first["notificationsCount"] == 0  # AC-series-following-008/1
    assert second["notificationsCount"] == 1  # AC-series-following-008/2


def test_scheduled_part_notifies_series_follower(api, record_property):
    record_property("wi", "AC-series-following-009")
    (_, author_token), (_, token), _ = _series_with_follower(api)
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    publish_at = moment.strftime("%Y-%m-%dT%H:%M:%SZ")
    scheduled = _create_in_series(api, author_token, publishAt=publish_at)
    assert scheduled.get("draft") is True, f"ön koşul: makale zamanlanmadı ({scheduled})"
    time.sleep(max((moment - datetime.now(timezone.utc)).total_seconds(), 0) + 2)
    notifications = _notifications(api, token)["notifications"]
    assert [item["type"] for item in notifications[:1]] == ["article"]  # AC-series-following-009/1
    assert _instant(notifications[0]["createdAt"]) == moment  # AC-series-following-009/2


def test_follower_of_author_and_series_gets_one_notification(api, record_property):
    record_property("wi", "AC-series-following-010")
    (author, author_token), (_, token), _ = _series_with_follower(api)
    _follow_user(api, token, author)
    before = _notifications(api, token)
    assert before["notificationsCount"] == 0, f"ön koşul: bildirim olmamalı ({before})"
    _create_in_series(api, author_token)
    assert _notifications(api, token)["notificationsCount"] == 1  # AC-series-following-010/1


def test_other_articles_are_not_notified(api, record_property):
    record_property("wi", "AC-series-following-011")
    _, author_token = _register(api)
    followed = _create_in_series(api, author_token, SERIES)
    _create_in_series(api, author_token, OTHER_SERIES)
    _, token = _register(api)
    _follow_series(api, token, followed["slug"])
    _create_in_series(api, author_token, OTHER_SERIES)
    _create_article(api, author_token)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-series-following-011/1


def test_earlier_articles_are_not_notified(api, record_property):
    record_property("wi", "AC-series-following-012")
    _, author_token = _register(api)
    first = _create_in_series(api, author_token)
    _create_in_series(api, author_token)
    _, token = _register(api)
    _follow_series(api, token, first["slug"])
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-series-following-012/1


# Engelleme ve hesap silmenin seri takibine etkisi


def test_block_removes_series_follow(api, record_property):
    record_property("wi", "AC-series-following-013")
    (_, author_token), (reader, token), article = _series_with_follower(api)
    _block(api, author_token, reader)
    _create_in_series(api, author_token)
    assert _notifications(api, token)["notificationsCount"] == 0  # AC-series-following-013/1
    _, current = api.get(_follow_path(article["slug"]), token=token)
    assert _following(current) is False  # AC-series-following-013/2


def test_cannot_follow_while_blocked(api, record_property):
    record_property("wi", "AC-series-following-014")
    author, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    _, token = _register(api)
    _block(api, token, author)
    status, body = api.post(_follow_path(slug), token=token)
    assert status == 403  # AC-series-following-014/1
    assert body == SERIES_BLOCKED  # AC-series-following-014/2


def test_series_follower_can_delete_account(api, record_property):
    record_property("wi", "AC-series-following-015")
    (_, author_token), (_, token), _ = _series_with_follower(api)
    status, _body = _delete_account(api, token)
    assert status == 204  # AC-series-following-015/1
    publish_status, _body = _post_article(api, author_token, series=SERIES)
    assert publish_status == 201  # AC-series-following-015/2


# Makale sayfasında seri takip butonu


def test_follow_and_unfollow_with_button(page, api, record_property):
    record_property("wi", "AC-series-following-016")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    reader, token = _register(api)
    _open_as(page, reader, token, f"/article/{slug}")
    _section_button(page, FOLLOW_BUTTON).click()
    expect(_section_button(page, UNFOLLOW_BUTTON)).to_be_visible()  # AC-series-following-016/1
    page.reload()
    expect(_section_button(page, UNFOLLOW_BUTTON)).to_be_visible()  # AC-series-following-016/2
    _section_button(page, UNFOLLOW_BUTTON).click()
    expect(_section_button(page, FOLLOW_BUTTON)).to_be_visible()  # AC-series-following-016/3


def test_visitor_is_sent_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-series-following-017")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    page.goto(f"/article/{slug}")
    _section_button(page, FOLLOW_BUTTON).click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-series-following-017/1


def test_button_is_absent_on_own_and_seriesless_article(page, api, record_property):
    record_property("wi", "AC-series-following-018")
    author, author_token = _register(api)
    in_series = _create_in_series(api, author_token)
    plain = _create_article(api, author_token)
    reader, token = _register(api)
    _open_as(page, author, author_token, f"/article/{in_series['slug']}")
    expect(page.locator(".article-series")).to_be_visible()  # AC-series-following-018/1
    own_counts = _series_buttons_count(page)
    _open_as(page, reader, token, f"/article/{plain['slug']}")
    expect(page.locator(".article-page h1").first).to_have_text(plain["title"])
    plain_counts = _series_buttons_count(page)
    assert own_counts + plain_counts == [0, 0, 0, 0]  # AC-series-following-018/2


# Seri takip butonunun açıklaması


def test_hint_is_shown_before_and_after_following(page, api, record_property):
    record_property("wi", "AC-series-following-027")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    reader, token = _register(api)
    _open_as(page, reader, token, f"/article/{slug}")
    expect(_section_button(page, FOLLOW_BUTTON)).to_be_visible()
    expect(_section_hint(page)).to_be_visible()  # AC-series-following-027/1
    _section_button(page, FOLLOW_BUTTON).click()
    expect(_section_button(page, UNFOLLOW_BUTTON)).to_be_visible()
    expect(_section_hint(page)).to_be_visible()  # AC-series-following-027/2
    page.reload()
    expect(_section_button(page, UNFOLLOW_BUTTON)).to_be_visible()
    expect(_section_hint(page)).to_be_visible()  # AC-series-following-027/3
    _section_button(page, UNFOLLOW_BUTTON).click()
    expect(_section_button(page, FOLLOW_BUTTON)).to_be_visible()
    expect(_section_hint(page)).to_be_visible()  # AC-series-following-027/4


def test_visitor_sees_hint(page, api, record_property):
    record_property("wi", "AC-series-following-028")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    page.goto(f"/article/{slug}")
    expect(_section_button(page, FOLLOW_BUTTON)).to_be_visible()
    expect(_section_hint(page)).to_be_visible()  # AC-series-following-028/1


def test_hint_is_absent_without_button(page, api, record_property):
    record_property("wi", "AC-series-following-029")
    author, author_token = _register(api)
    in_series = _create_in_series(api, author_token)
    plain = _create_article(api, author_token)
    reader, token = _register(api)
    _open_as(page, author, author_token, f"/article/{in_series['slug']}")
    expect(page.locator(".article-series")).to_be_visible()  # AC-series-following-029/1
    own_count = _hint_count(page)
    _open_as(page, reader, token, f"/article/{plain['slug']}")
    expect(page.locator(".article-page h1").first).to_have_text(plain["title"])
    plain_count = _hint_count(page)
    assert [own_count, plain_count] == [0, 0]  # AC-series-following-029/2


# Seri takibi başarısız olduğunda hata


def test_failed_follow_shows_error(page, api, record_property):
    record_property("wi", "AC-series-following-019")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    reader, token = _register(api)

    def fail_post(route):
        if route.request.method == "POST":
            route.fulfill(status=500, body="error")
        else:
            route.fallback()

    page.route(FOLLOW_URL, fail_post)
    _open_as(page, reader, token, f"/article/{slug}")
    _section_button(page, FOLLOW_BUTTON).click()
    expect(page.get_by_text(REQUEST_FAILED).first).to_be_visible()  # AC-series-following-019/1
    expect(_section_button(page, FOLLOW_BUTTON)).to_be_visible()  # AC-series-following-019/2


# İstatistik cevabında seri takipçi sayısı


def test_stats_return_series_followers_count(api, record_property):
    record_property("wi", "AC-series-following-023")
    _, author_token = _register(api)
    a = _create_in_series(api, author_token, TURKISH_SERIES)
    b = _create_in_series(api, author_token, TURKISH_SERIES_VARIANT)
    c = _create_in_series(api, author_token, OTHER_SERIES)
    d = _create_article(api, author_token)
    for _ in range(2):
        _, token = _register(api)
        _follow_series(api, token, a["slug"])
    items = _stats_by_slug(api, author_token)
    assert _followers_count(items[a["slug"]]) == 2  # AC-series-following-023/1
    assert _followers_count(items[b["slug"]]) == 2  # AC-series-following-023/2
    assert _followers_count(items[c["slug"]]) == 0  # AC-series-following-023/3
    assert _followers_count(items[d["slug"]]) is None  # AC-series-following-023/4


def test_departed_followers_are_not_counted(api, record_property):
    record_property("wi", "AC-series-following-024")
    _, author_token = _register(api)
    slug = _create_in_series(api, author_token)["slug"]
    followers = [_register(api) for _ in range(3)]
    for _, token in followers:
        _follow_series(api, token, slug)
    (_, leaving_token), (blocked, _), (_, deleting_token) = followers
    status, body = api.delete(_follow_path(slug), token=leaving_token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"
    _block(api, author_token, blocked)
    status, body = _delete_account(api, deleting_token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    item = _stats_by_slug(api, author_token)[slug]
    assert _followers_count(item) == 0  # AC-series-following-024/1


# İstatistik tablosunda seri takipçi sayısı


def test_table_shows_series_followers_count(page, api, record_property):
    record_property("wi", "AC-series-following-025")
    author, author_token = _register(api)
    followed = _create_in_series(api, author_token, SERIES)
    unfollowed = _create_in_series(api, author_token, OTHER_SERIES)
    plain = _create_article(api, author_token)
    _, token = _register(api)
    _follow_series(api, token, followed["slug"])
    _open_as(page, author, author_token, "/stats")
    followed_text = _title_cell(page, followed["title"]).get_by_text("Seri takipçisi: 1", exact=True)
    expect(followed_text).to_be_visible()  # AC-series-following-025/1
    unfollowed_text = _title_cell(page, unfollowed["title"]).get_by_text("Seri takipçisi: 0", exact=True)
    expect(unfollowed_text).to_be_visible()  # AC-series-following-025/2
    expect(_row(page, plain["title"])).to_have_count(1)
    expect(_row(page, plain["title"]).locator(".series-followers")).to_have_count(0)  # AC-series-following-025/3
    link = _title_cell(page, followed["title"]).get_by_role("link")
    expect(link).to_have_text(followed["title"])  # AC-series-following-025/4
    headers = page.locator("table tr").first.locator("th, td")
    expect(headers).to_have_text(["Yazı", "Okunma", "Beğeni", "Yorum"])  # AC-series-following-025/5


def test_series_followers_fit_phone(page, api, record_property):
    record_property("wi", "AC-series-following-026")
    author, author_token = _register(api)
    title = "".join(uuid.uuid4().hex for _ in range(4))[:100]
    _create_in_series(api, author_token, title=title)
    page.set_viewport_size(PHONE)
    _log_in(page, author_token)
    page.goto("/stats")
    followers = page.locator(".series-followers")
    expect(followers).to_be_visible()
    page.wait_for_load_state("networkidle")
    assert followers.evaluate(_INSIDE_JS)  # AC-series-following-026/1
    overflow = page.evaluate(
        "() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)"
    )
    assert overflow == 0  # AC-series-following-026/2
