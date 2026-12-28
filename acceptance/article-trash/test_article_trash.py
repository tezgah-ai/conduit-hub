"""article-trash capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import json
import re
import time
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
DELETED_PATH = "/api/user/deleted-articles"
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
SOON_SECONDS = 8
FAR_FUTURE = "2099-01-15T12:30:00Z"

# Butonun kutusu, en küçük köşe yarıçapı (px) ve yazı kalınlığı.
_BUTTON_JS = """
element => {
    const rect = element.getBoundingClientRect();
    const style = getComputedStyle(element);
    const radius = value => {
        const first = value.split(' ')[0];
        return first.endsWith('%') ? parseFloat(first) * rect.height / 100 : parseFloat(first);
    };
    return {
        x: rect.x, y: rect.y, width: rect.width, height: rect.height,
        radius: Math.min(...[style.borderTopLeftRadius, style.borderTopRightRadius,
            style.borderBottomRightRadius, style.borderBottomLeftRadius].map(radius)),
        weight: style.fontWeight,
    };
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


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_article(api, **overrides):
    """-> (yazarın username'i, token'ı, makalesi)."""
    username, token = _register(api)
    return username, token, _create_article(api, token, **overrides)


def _get_ok(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _article(api, slug, token=None):
    return _get_ok(api, f"/api/articles/{slug}", token)["article"]


def _retitle(api, token, slug):
    """Başlığı değiştirir -> yeni `slug` taşıyan makale."""
    status, body = api.put(f"/api/articles/{slug}", {"article": {"title": _unique("Yeni")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    assert body["article"]["slug"] != slug, f"ön koşul: slug değişmedi ({body})"
    return body["article"]


def _comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _read_later(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


def _record_read(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


def _pin(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/pin", token=token)
    assert status == 200, f"ön koşul: makale sabitlenemedi ({status}, {body})"


def _delete(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _restore_path(slug):
    return f"{DELETED_PATH}/{slug}/restore"


def _restore(api, token, slug):
    """200 dönen geri getirme cevabındaki `article` alanı."""
    status, body = api.post(_restore_path(slug), token=token)
    assert status == 200, f"makale geri getirilemedi ({status}, {body})"
    return body["article"]


def _purge(api, token, slug):
    return api.delete(f"{DELETED_PATH}/{slug}", token=token)


def _deleted(api, token):
    return _get_ok(api, DELETED_PATH, token)


def _deleted_slugs(api, token):
    return [article["slug"] for article in _deleted(api, token)["articles"]]


def _notifications(api, token):
    return _get_ok(api, "/api/notifications", token)


def _about(body, slug):
    """Bildirim cevabındaki, verilen makaleye ait bildirimler."""
    return [n for n in body["notifications"] if (n.get("article") or {}).get("slug") == slug]


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _open_as(page, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler.

    `Ayarlar` linki her genişlikte görünür; username 900 px altında menüde yazmaz.
    """
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()


def _item(page, article):
    return page.locator(".deleted-article").filter(has_text=article["title"])


def _restore_button(page, article):
    return _item(page, article).get_by_role("button", name="Geri Getir", exact=True)


def _purge_button(page, article):
    return _item(page, article).get_by_role("button", name="Kalıcı Sil", exact=True)


def _purge_dialog(page):
    return page.get_by_role("dialog", name="Yazı kalıcı olarak silinsin mi?")


def _open_settings_with_deleted(page, api):
    """Bir makalesini silmiş yazarla `/settings` sayfasını açar -> (token, makale)."""
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    _open_as(page, token, "/settings")
    expect(_item(page, article)).to_be_visible()
    return token, article


def _open_purge_dialog(page, api):
    """-> (token, makale)"""
    token, article = _open_settings_with_deleted(page, api)
    _purge_button(page, article).click()
    expect(_purge_dialog(page)).to_be_visible()
    return token, article


def _delete_through_ui(page, api):
    """Yazar makalesini sayfasındaki menüden onaylayarak siler -> (username, token, makale)."""
    username, token, article = _author_with_article(api)
    _open_as(page, token, f"/article/{article['slug']}")
    page.get_by_role("button", name="Diğer işlemler").click()
    page.get_by_role("button", name="Makaleyi Sil").click()
    dialog = page.get_by_role("dialog", name="Makale silinsin mi?")
    dialog.get_by_role("button", name="Makaleyi Sil").click()
    return username, token, article


def _undo_row(page):
    return page.locator(".undo-delete")


def _undo_button(page):
    return _undo_row(page).get_by_role("button", name="Geri al", exact=True)


def _error(page, text):
    return page.locator(".error-messages li").filter(has_text=_exact(text))


# Silinen yazıların listesi


def test_deleted_article_is_listed(api, record_property):
    record_property("wi", "AC-article-trash-001")
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    status, body = api.get(DELETED_PATH, token=token)
    assert status == 200  # AC-article-trash-001/1
    assert body["articlesCount"] == 1  # AC-article-trash-001/2
    item = body["articles"][0]
    assert (item["slug"], item["title"], item["draft"]) == (article["slug"], article["title"], False)  # AC-article-trash-001/3
    assert _instant(item["purgeAt"]) - _instant(item["deletedAt"]) == timedelta(days=30)  # AC-article-trash-001/4


def test_order_and_ownership(api, record_property):
    record_property("wi", "AC-article-trash-002")
    _, token = _register(api)
    a = _create_article(api, token)
    b = _create_article(api, token)
    _, other_token, c = _author_with_article(api)
    _delete(api, token, a["slug"])
    _delete(api, token, b["slug"])
    _delete(api, other_token, c["slug"])
    body = _deleted(api, token)
    assert [item["slug"] for item in body["articles"]] == [b["slug"], a["slug"]]  # AC-article-trash-002/1
    assert body["articlesCount"] == 2  # AC-article-trash-002/2


# Silinen yazı görünmez


def test_link_holders_cannot_open(api, record_property):
    record_property("wi", "AC-article-trash-003")
    _, token, original = _author_with_article(api)
    current = _retitle(api, token, original["slug"])
    _, other_token = _register(api)
    _comment(api, other_token, current["slug"])
    _delete(api, token, current["slug"])
    responses = [
        api.get(path, token=viewer)
        for viewer in (token, other_token, None)
        for slug in (original["slug"], current["slug"])
        for path in (f"/api/articles/{slug}", f"/api/articles/{slug}/comments")
    ]
    assert [status for status, _ in responses] == [404] * len(responses)  # AC-article-trash-003/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND] * len(responses)  # AC-article-trash-003/2


def test_no_actions_on_deleted_article(api, record_property):
    record_property("wi", "AC-article-trash-004")
    _, token, article = _author_with_article(api)
    _, other_token = _register(api)
    _delete(api, token, article["slug"])
    path = f"/api/articles/{article['slug']}"
    responses = [
        api.put(path, {"article": {"body": "yeni"}}, token=token),
        api.delete(path, token=token),
        api.post(f"{path}/favorite", token=other_token),
        api.post(f"{path}/comments", {"comment": {"body": "yorum"}}, token=other_token),
        api.post(f"{path}/read-later", token=other_token),
        api.put(f"{path}/progress", {"progress": 40}, token=other_token),
    ]
    assert [status for status, _ in responses] == [404] * len(responses)  # AC-article-trash-004/1


def test_absent_from_lists_and_tags(api, record_property):
    record_property("wi", "AC-article-trash-005")
    tag = _unique("t")
    author, token, article = _author_with_article(api, tagList=[tag])
    reader, reader_token = _register(api)
    _follow(api, reader_token, author)
    _favorite(api, reader_token, article["slug"])
    _read_later(api, reader_token, article["slug"])
    _delete(api, token, article["slug"])
    filtered = [
        _get_ok(api, f"/api/articles?{query}", reader_token)
        for query in (f"tag={tag}", f"author={author}", f"favorited={reader}", f"q={quote(article['title'])}")
    ]
    others = [
        _get_ok(api, path, reader_token)
        for path in ("/api/articles", "/api/articles/feed", "/api/user/read-later")
    ]
    tags = _get_ok(api, "/api/tags", reader_token)["tags"]
    listed = [item["slug"] for body in filtered + others for item in body["articles"]]
    assert article["slug"] not in listed  # AC-article-trash-005/1
    assert [body["articlesCount"] for body in filtered] == [0, 0, 0, 0]  # AC-article-trash-005/2
    assert tag not in tags  # AC-article-trash-005/3


def test_deleted_draft(api, record_property):
    record_property("wi", "AC-article-trash-006")
    _, token, draft = _author_with_article(api, draft=True)
    _delete(api, token, draft["slug"])
    drafts = _get_ok(api, "/api/articles/drafts", token)["articles"]
    deleted = _deleted(api, token)["articles"]
    assert draft["slug"] not in [item["slug"] for item in drafts]  # AC-article-trash-006/1
    assert [item["draft"] for item in deleted if item["slug"] == draft["slug"]] == [True]  # AC-article-trash-006/2


def test_notifications_are_hidden(api, record_property):
    record_property("wi", "AC-article-trash-007")
    author, token = _register(api)
    _, follower_token = _register(api)
    _, other_token = _register(api)
    _follow(api, follower_token, author)
    article = _create_article(api, token)
    _create_article(api, token)  # takipçinin silinmeyen makaleden bildirimi
    _comment(api, other_token, article["slug"])
    _favorite(api, other_token, article["slug"])
    assert len(_about(_notifications(api, follower_token), article["slug"])) == 1, "ön koşul: takipçi bildirimi yok"
    assert len(_about(_notifications(api, token), article["slug"])) == 2, "ön koşul: yazar bildirimleri yok"
    _delete(api, token, article["slug"])
    bodies = [_notifications(api, follower_token), _notifications(api, token)]
    assert [_about(body, article["slug"]) for body in bodies] == [[], []]  # AC-article-trash-007/1
    # Takipçide öteki makalenin, yazarda takibin bildirimi kalır.
    assert [(body["notificationsCount"], body["unreadCount"]) for body in bodies] == [(1, 1), (1, 1)]  # AC-article-trash-007/2


def test_absent_from_export(api, record_property):
    record_property("wi", "AC-article-trash-008")
    _, token, article = _author_with_article(api)
    _, reader_token = _register(api)
    slug = article["slug"]
    text = _unique("yorum")
    _comment(api, reader_token, slug, text)
    _favorite(api, reader_token, slug)
    _record_read(api, reader_token, slug)
    _read_later(api, reader_token, slug)
    status, body = api.put(f"/api/articles/{slug}/progress", {"progress": 40}, token=reader_token)
    assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {body})"
    _delete(api, token, slug)
    responses = [api.get("/api/user/export", token=viewer) for viewer in (token, reader_token)]
    assert [status for status, _ in responses] == [200, 200]  # AC-article-trash-008/1
    texts = [json.dumps(body, ensure_ascii=False) for _, body in responses]
    assert [value for value in (slug, article["title"]) for dump in texts if value in dump] == []  # AC-article-trash-008/2
    exported = responses[1][1]
    assert text not in [comment.get("body") for comment in exported["comments"]]  # AC-article-trash-008/3
    assert slug not in [item.get("slug") for item in exported["readingProgress"]]  # AC-article-trash-008/4


def test_not_suggested_as_next_article(api, record_property):
    record_property("wi", "AC-article-trash-023")
    tag = _unique("t")
    _, token = _register(api)
    a = _create_article(api, token, tagList=[tag])
    b = _create_article(api, token, tagList=[tag])
    r = _create_article(api, token, tagList=[tag])
    _delete(api, token, b["slug"])
    first = _get_ok(api, f"/api/articles/{r['slug']}/next")
    _restore(api, token, b["slug"])
    second = _get_ok(api, f"/api/articles/{r['slug']}/next")
    assert (first["article"] or {}).get("slug") == a["slug"]  # AC-article-trash-023/1
    assert (second["article"] or {}).get("slug") == b["slug"]  # AC-article-trash-023/2


# Silinen yazının geri getirilmesi


def test_content_and_interactions_return(api, record_property):
    record_property("wi", "AC-article-trash-009")
    _, token, original = _author_with_article(api, tagList=[_unique("t"), _unique("t")])
    slug = _retitle(api, token, original["slug"])["slug"]
    _, reader_token = _register(api)
    _comment(api, reader_token, slug)
    _favorite(api, reader_token, slug)
    _record_read(api, reader_token, slug)
    fields = ("slug", "title", "description", "body", "tagList", "createdAt", "updatedAt", "favoritesCount")
    before = _article(api, slug, token)
    comments = _get_ok(api, f"/api/articles/{slug}/comments", token)
    read_count = _get_ok(api, f"/api/articles/{slug}/reads", token)["readCount"]
    _delete(api, token, slug)
    status, body = api.post(_restore_path(slug), token=token)
    assert status == 200  # AC-article-trash-009/1
    assert {f: body["article"][f] for f in fields} == {f: before[f] for f in fields}  # AC-article-trash-009/2
    assert _get_ok(api, f"/api/articles/{slug}/comments", token) == comments  # AC-article-trash-009/3
    assert _article(api, original["slug"])["slug"] == slug  # AC-article-trash-009/4
    assert _get_ok(api, f"/api/articles/{slug}/reads", token)["readCount"] == read_count  # AC-article-trash-009/5
    assert slug not in _deleted_slugs(api, token)  # AC-article-trash-009/6


def test_returns_to_lists_and_records(api, record_property):
    record_property("wi", "AC-article-trash-010")
    tag = _unique("t")
    author, token, article = _author_with_article(api, tagList=[tag])
    _create_article(api, token)  # daha yeni makale: sabit olan ilk sırayı sabitlemeyle alır
    _pin(api, token, article["slug"])
    reader, reader_token = _register(api)
    _favorite(api, reader_token, article["slug"])
    _read_later(api, reader_token, article["slug"])
    count = _get_ok(api, "/api/tags")["tagCounts"][tag]
    _delete(api, token, article["slug"])
    _restore(api, token, article["slug"])
    first = _get_ok(api, f"/api/articles?author={author}&pinnedFirst=true")["articles"][0]
    assert (first["slug"], first.get("pinned")) == (article["slug"], True)  # AC-article-trash-010/1
    saved = _get_ok(api, "/api/user/read-later", reader_token)["articles"]
    assert article["slug"] in [item["slug"] for item in saved]  # AC-article-trash-010/2
    favorited = _get_ok(api, f"/api/articles?favorited={reader}")["articles"]
    assert article["slug"] in [item["slug"] for item in favorited]  # AC-article-trash-010/3
    assert _get_ok(api, "/api/tags")["tagCounts"].get(tag) == count  # AC-article-trash-010/4


def test_notifications_return_with_read_state(api, record_property):
    record_property("wi", "AC-article-trash-011")
    _, token, article = _author_with_article(api)
    _, other_token = _register(api)
    _comment(api, other_token, article["slug"])
    before = _about(_notifications(api, token), article["slug"])
    assert [(n["type"], n["read"]) for n in before] == [("comment", False)], f"ön koşul: bildirim yok ({before})"
    _delete(api, token, article["slug"])
    status, body = api.post("/api/notifications/read", token=token)
    assert status == 200, f"ön koşul: bildirimler okunmuş yapılamadı ({status}, {body})"
    _restore(api, token, article["slug"])
    comments = [n for n in _about(_notifications(api, token), article["slug"]) if n["type"] == "comment"]
    assert len(comments) == 1  # AC-article-trash-011/1
    assert comments[0]["read"] is False  # AC-article-trash-011/2


def test_another_article_pinned_meanwhile(api, record_property):
    record_property("wi", "AC-article-trash-012")
    _, token = _register(api)
    a = _create_article(api, token)
    b = _create_article(api, token)
    _pin(api, token, a["slug"])
    _delete(api, token, a["slug"])
    _pin(api, token, b["slug"])
    _restore(api, token, a["slug"])
    assert _article(api, a["slug"]).get("pinned") is False  # AC-article-trash-012/1
    assert _article(api, b["slug"]).get("pinned") is True  # AC-article-trash-012/2


def test_draft_returns_as_draft(api, record_property):
    record_property("wi", "AC-article-trash-013")
    author, token = _register(api)
    _, follower_token = _register(api)
    _follow(api, follower_token, author)
    draft = _create_article(api, token, draft=True)
    _delete(api, token, draft["slug"])
    restored = _restore(api, token, draft["slug"])
    assert restored.get("draft") is True  # AC-article-trash-013/1
    assert api.get(f"/api/articles/{draft['slug']}")[0] == 404  # AC-article-trash-013/2
    assert _about(_notifications(api, follower_token), draft["slug"]) == []  # AC-article-trash-013/3


# Silinen yazının yayın zamanlaması


def test_publish_time_passes_while_deleted(api, record_property):
    record_property("wi", "AC-article-trash-014")
    author, token = _register(api)
    _, follower_token = _register(api)
    _follow(api, follower_token, author)
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    draft = _create_article(api, token, publishAt=moment.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert draft.get("draft") is True, f"ön koşul: makale zamanlanmadı ({draft})"
    _delete(api, token, draft["slug"])
    # Uygulamaya istek göndermeden yayın zamanının geçmesi beklenir.
    time.sleep(max((moment - datetime.now(timezone.utc)).total_seconds(), 0) + 2)
    restored = _restore(api, token, draft["slug"])
    assert restored.get("draft") is True  # AC-article-trash-014/1
    assert restored.get("publishAt", "alan yok") is None  # AC-article-trash-014/2
    assert _about(_notifications(api, follower_token), draft["slug"]) == []  # AC-article-trash-014/3


def test_future_schedule_is_kept(api, record_property):
    record_property("wi", "AC-article-trash-015")
    _, token, draft = _author_with_article(api, publishAt=FAR_FUTURE)
    assert draft.get("publishAt") is not None, f"ön koşul: makale zamanlanmadı ({draft})"
    _delete(api, token, draft["slug"])
    restored = _restore(api, token, draft["slug"])
    assert restored.get("publishAt") == draft["publishAt"]  # AC-article-trash-015/1


# Geri getirme ve liste kontrolleri


def test_cannot_restore_others_article(api, record_property):
    record_property("wi", "AC-article-trash-016")
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    _, other_token = _register(api)
    status, body = api.post(_restore_path(article["slug"]), token=other_token)
    assert status == 404  # AC-article-trash-016/1
    assert body == ARTICLE_NOT_FOUND  # AC-article-trash-016/2
    assert article["slug"] in _deleted_slugs(api, token)  # AC-article-trash-016/3


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-article-trash-017")
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    responses = [
        api.get(DELETED_PATH),
        api.post(_restore_path(article["slug"])),
        api.delete(f"{DELETED_PATH}/{article['slug']}"),
    ]
    assert [status for status, _ in responses] == [401, 401, 401]  # AC-article-trash-017/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 3  # AC-article-trash-017/2


def test_restore_twice(api, record_property):
    record_property("wi", "AC-article-trash-018")
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    _restore(api, token, article["slug"])
    status, _body = api.post(_restore_path(article["slug"]), token=token)
    assert status == 404  # AC-article-trash-018/1
    assert api.get(f"/api/articles/{article['slug']}")[0] == 200  # AC-article-trash-018/2


# Silinen yazıyı kalıcı silme


def test_purged_article_does_not_return(api, record_property):
    record_property("wi", "AC-article-trash-024")
    _, token, article = _author_with_article(api)
    _, other_token = _register(api)
    _comment(api, other_token, article["slug"])
    _delete(api, token, article["slug"])
    status, _body = _purge(api, token, article["slug"])
    assert status == 204  # AC-article-trash-024/1
    assert article["slug"] not in _deleted_slugs(api, token)  # AC-article-trash-024/2
    assert api.post(_restore_path(article["slug"]), token=token)[0] == 404  # AC-article-trash-024/3
    assert _purge(api, token, article["slug"])[0] == 404  # AC-article-trash-024/4
    same_title = _create_article(api, other_token, title=article["title"])
    assert same_title["slug"] == article["slug"]  # AC-article-trash-024/5


def test_cannot_purge_others_article(api, record_property):
    record_property("wi", "AC-article-trash-025")
    _, token, article = _author_with_article(api)
    _delete(api, token, article["slug"])
    _, other_token = _register(api)
    status, _body = _purge(api, other_token, article["slug"])
    assert status == 404  # AC-article-trash-025/1
    assert article["slug"] in _deleted_slugs(api, token)  # AC-article-trash-025/2


def test_cannot_purge_article_that_is_not_deleted(api, record_property):
    record_property("wi", "AC-article-trash-026")
    _, token, article = _author_with_article(api)
    status, _body = _purge(api, token, article["slug"])
    assert status == 404  # AC-article-trash-026/1
    assert api.get(f"/api/articles/{article['slug']}")[0] == 200  # AC-article-trash-026/2


# Silmenin ardından geri alma satırı


def test_undo_row_appears_after_delete(page, api, base_url, record_property):
    record_property("wi", "AC-article-trash-027")
    _delete_through_ui(page, api)
    expect(page).to_have_url(_url(base_url, "/"))  # AC-article-trash-027/1
    row = _undo_row(page).filter(has_text="Yazı silindi")
    expect(row.get_by_role("button", name="Geri al", exact=True)).to_be_visible()  # AC-article-trash-027/2


def test_undo(page, api, base_url, record_property):
    record_property("wi", "AC-article-trash-028")
    _, _, article = _delete_through_ui(page, api)
    expect(_undo_row(page)).to_be_visible()
    _undo_button(page).click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-article-trash-028/1
    expect(page.locator(".article-page h1").filter(has_text=article["title"])).to_be_visible()  # AC-article-trash-028/2
    assert api.get(f"/api/articles/{article['slug']}")[0] == 200  # AC-article-trash-028/3


def test_undo_row_disappears(page, api, base_url, record_property):
    record_property("wi", "AC-article-trash-029")
    _, token, article = _delete_through_ui(page, api)
    expect(page).to_have_url(_url(base_url, "/"))
    opened = time.monotonic()
    page.wait_for_timeout(5000)
    assert _undo_row(page).is_visible()  # AC-article-trash-029/1
    page.wait_for_timeout(max(15 - (time.monotonic() - opened), 0) * 1000)
    assert _undo_row(page).count() == 0  # AC-article-trash-029/2
    assert article["slug"] in _deleted_slugs(api, token)  # AC-article-trash-029/3


def test_undo_row_is_gone_after_reload(page, api, record_property):
    record_property("wi", "AC-article-trash-030")
    username, _, _ = _delete_through_ui(page, api)
    expect(_undo_row(page)).to_be_visible()
    page.reload()
    expect(page.locator(".navbar")).to_contain_text(username)
    page.wait_for_load_state("networkidle")
    assert _undo_row(page).count() == 0  # AC-article-trash-030/1


def test_undo_of_purged_article(page, api, record_property):
    record_property("wi", "AC-article-trash-031")
    _, token, article = _delete_through_ui(page, api)
    expect(_undo_row(page)).to_be_visible()
    status, body = _purge(api, token, article["slug"])
    assert status == 204, f"ön koşul: kalıcı silinemedi ({status}, {body})"
    _undo_button(page).click()
    expect(_error(page, "Makale bulunamadı")).to_be_visible()  # AC-article-trash-031/1


def test_undo_error_is_aligned_with_content(page, api, record_property):
    record_property("wi", "AC-article-trash-035")
    boxes = {}
    for width in (900, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        _, token, article = _delete_through_ui(page, api)
        expect(_undo_row(page)).to_be_visible()
        status, body = _purge(api, token, article["slug"])
        assert status == 204, f"ön koşul: kalıcı silinemedi ({status}, {body})"
        _undo_button(page).click()
        line = _error(page, "Makale bulunamadı")
        expect(line).to_be_visible()
        expect(page.locator(".feed-toggle")).to_be_visible()
        page.wait_for_load_state("networkidle")
        boxes[width] = (line.bounding_box(), page.locator(".feed-toggle").bounding_box())
    # Satırın sol ve sağ kenarının `.feed-toggle` kenarlarına uzaklığı (px); 0.5 px yuvarlama payıdır.
    left = {width: line["x"] - toggle["x"] for width, (line, toggle) in boxes.items()}
    right = {width: line["x"] + line["width"] - toggle["x"] - toggle["width"] for width, (line, toggle) in boxes.items()}
    assert all(offset >= -0.5 for offset in left.values()), boxes  # AC-article-trash-035/1
    assert all(offset <= 48.5 for offset in left.values()), boxes  # AC-article-trash-035/2
    assert all(offset <= 0.5 for offset in right.values()), boxes  # AC-article-trash-035/3


# Ayarlar sayfasından kalıcı silme


def test_cancel_purge(page, api, record_property):
    record_property("wi", "AC-article-trash-032")
    token, article = _open_purge_dialog(page, api)
    _purge_dialog(page).get_by_role("button", name="Vazgeç", exact=True).click()
    expect(_purge_dialog(page)).to_be_hidden()  # AC-article-trash-032/1
    page.wait_for_load_state("networkidle")
    expect(_item(page, article)).to_be_visible()  # AC-article-trash-032/2
    assert article["slug"] in _deleted_slugs(api, token)  # AC-article-trash-032/3


def test_confirm_purge(page, api, base_url, record_property):
    record_property("wi", "AC-article-trash-033")
    token, article = _open_purge_dialog(page, api)
    _purge_dialog(page).get_by_role("button", name="Kalıcı Sil", exact=True).click()
    expect(_item(page, article)).to_have_count(0)  # AC-article-trash-033/1
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-article-trash-033/2
    assert article["slug"] not in _deleted_slugs(api, token)  # AC-article-trash-033/3


def test_deleted_article_buttons_shape(page, api, record_property):
    record_property("wi", "AC-article-trash-034")
    page.set_viewport_size({"width": 360, "height": 740})
    _, article = _open_settings_with_deleted(page, api)
    buttons = []
    for button in (_restore_button(page, article), _purge_button(page, article)):
        expect(button).to_be_visible()
        buttons.append(button.evaluate(_BUTTON_JS))
    first, second = buttons
    assert min(b["height"] for b in buttons) >= 43.99, buttons  # AC-article-trash-034/1
    assert all(b["radius"] >= b["height"] / 2 - 0.5 for b in buttons), buttons  # AC-article-trash-034/2
    assert [b["weight"] for b in buttons] == ["700", "700"]  # AC-article-trash-034/3
    horizontal = max(second["x"] - first["x"] - first["width"], first["x"] - second["x"] - second["width"])
    vertical = max(second["y"] - first["y"] - first["height"], first["y"] - second["y"] - second["height"])
    assert max(horizontal, vertical) >= 7.5, buttons  # AC-article-trash-034/4


# Hesap silme silinen yazıları da siler


def test_account_with_deleted_article_can_be_deleted(api, record_property):
    record_property("wi", "AC-article-trash-019")
    _, token, article = _author_with_article(api)
    _, other_token = _register(api)
    _comment(api, other_token, article["slug"])
    _delete(api, token, article["slug"])
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204  # AC-article-trash-019/1
    same_title = _create_article(api, other_token, title=article["title"])
    assert same_title["slug"] == article["slug"]  # AC-article-trash-019/2


# Ayarlar sayfasında silinen yazılar


def test_restore_from_settings(page, api, base_url, record_property):
    record_property("wi", "AC-article-trash-020")
    _, article = _open_settings_with_deleted(page, api)
    _restore_button(page, article).click()
    expect(_item(page, article)).to_have_count(0)  # AC-article-trash-020/1
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-article-trash-020/2
    assert api.get(f"/api/articles/{article['slug']}")[0] == 200  # AC-article-trash-020/3


def test_no_deleted_articles(page, api, record_property):
    record_property("wi", "AC-article-trash-021")
    _, token = _register(api)
    _open_as(page, token, "/settings")
    expect(page.get_by_text("Silinen yazı yok")).to_be_visible()  # AC-article-trash-021/1
    expect(page.locator(".deleted-article")).to_have_count(0)  # AC-article-trash-021/2


def test_restored_meanwhile(page, api, record_property):
    record_property("wi", "AC-article-trash-022")
    token, article = _open_settings_with_deleted(page, api)
    _restore(api, token, article["slug"])
    _restore_button(page, article).click()
    expect(_error(page, "Makale bulunamadı")).to_be_visible()  # AC-article-trash-022/1
