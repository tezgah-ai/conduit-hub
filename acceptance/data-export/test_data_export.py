"""data-export capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli`, `ayse` ve `jake` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import json
import re
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import expect

EXPORT_PATH = "/api/user/export"
FILE_NAME = "conduit-verilerim.json"
BUTTON_NAME = "Verilerimi İndir"
INVALID_TOKEN = "abc.def.ghi"
TOKEN_INVALID = {"errors": {"token": ["is invalid"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
FAR_FUTURE = "2099-01-15T12:30:00Z"
ARTICLE_FIELDS = (
    "slug",
    "title",
    "description",
    "body",
    "tagList",
    "draft",
    "publishAt",
    "commentsClosed",
    "createdAt",
    "updatedAt",
)
COMMENT_FIELDS = ("id", "body", "createdAt", "updatedAt", "editedAt", "hidden")
TIME_FIELDS = ("publishAt", "createdAt", "updatedAt", "editedAt")
RACE_ROUNDS = 20
RACE_WORKERS = 3


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": _unique("sifre")}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": _unique("govde")}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _comment(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": _unique("yorum")}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _export(api, token):
    """Ön koşul: dışa aktarma 200 döner -> gövde."""
    status, body = api.get(EXPORT_PATH, token=token)
    assert status == 200, f"GET {EXPORT_PATH} başarısız ({status}, {body})"
    return body


def _text(body):
    """Cevap gövdesinin tamamı, içinde arama yapılacak metin olarak."""
    return json.dumps(body, ensure_ascii=False)


def _ref(article):
    return {"slug": article["slug"], "title": article["title"]}


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse ya da okunamıyorsa `None`."""
    if not isinstance(value, str) or "T" not in value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _values(item, fields):
    """Karşılaştırılacak alanlar; eksik alan "alan yok" olur, zamanlar an olarak karşılaştırılır."""
    values = {}
    for field in fields:
        value = item.get(field, "alan yok")
        if field in TIME_FIELDS and _instant(value) is not None:
            value = _instant(value)
        values[field] = value
    return values


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_settings(page, token, user):
    """Token'ı localStorage'a yazıp `/settings` sayfasını açar ve form dolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])


def _download_button(page):
    button = page.get_by_role("button", name=BUTTON_NAME)
    expect(button).to_be_visible()
    return button


# Hesap bilgilerini ve yazılanları dışa aktarma


def test_export_account_fields(api, record_property):
    record_property("wi", "AC-data-export-001")
    user, token = _register(api)
    profile = {"bio": "I work at statefarm", "image": f"https://example.com/{user['username']}.png"}
    status, body = api.put("/api/user", {"user": profile}, token=token)
    assert status == 200, f"ön koşul: bio ve image yazılamadı ({status}, {body})"
    status, body = api.get(EXPORT_PATH, token=token)
    assert status == 200  # AC-data-export-001/1
    assert body["user"] == {"username": user["username"], "email": user["email"], **profile}  # AC-data-export-001/2
    assert _instant(body.get("exportedAt")) is not None  # AC-data-export-001/3
    text = _text(body)
    assert user["password"] not in text  # AC-data-export-001/4
    assert token not in text  # AC-data-export-001/5


def test_export_includes_drafts_and_scheduled_articles(api, record_property):
    record_property("wi", "AC-data-export-002")
    _, token = _register(api)
    published = _create_article(api, token, tagList=[_unique("etiket")])
    draft = _create_article(api, token, draft=True)
    scheduled = _create_article(api, token, publishAt=FAR_FUTURE)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    assert scheduled.get("publishAt") is not None, f"ön koşul: makale zamanlanmadı ({scheduled})"
    created = {article["slug"]: article for article in (published, draft, scheduled)}
    exported = _export(api, token)["articles"]
    assert sorted(article["slug"] for article in exported) == sorted(created)  # AC-data-export-002/1
    assert {a["slug"]: _values(a, ARTICLE_FIELDS) for a in exported} == {slug: _values(a, ARTICLE_FIELDS) for slug, a in created.items()}  # AC-data-export-002/2


def test_export_includes_hidden_comment(api, record_property):
    record_property("wi", "AC-data-export-003")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    article = _create_article(api, author_token)
    path = f"/api/articles/{article['slug']}/comments"
    first = _comment(api, token, article["slug"])
    status, body = api.post(f"{path}/{first['id']}/replies", {"comment": {"body": _unique("cevap")}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    second = body["comment"]
    status, body = api.post(f"{path}/{first['id']}/hide", token=author_token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    status, body = api.get(path, token=token)
    assert status == 200, f"ön koşul: yorumlar okunamadı ({status}, {body})"
    current = {comment["id"]: comment for comment in body["comments"]}
    assert [current[first["id"]]["hidden"], current[second["id"]]["hidden"]] == [True, False], "ön koşul: gizlilik"
    exported = _export(api, token)["comments"]
    assert sorted(comment["id"] for comment in exported) == sorted([first["id"], second["id"]])  # AC-data-export-003/1
    assert {c["id"]: _values(c, COMMENT_FIELDS) for c in exported} == {i: _values(c, COMMENT_FIELDS) for i, c in current.items()}  # AC-data-export-003/2
    assert [comment.get("article") for comment in exported] == [_ref(article)] * 2  # AC-data-export-003/3
    parents = {comment["id"]: comment.get("parentId", "alan yok") for comment in exported}
    assert parents[second["id"]] == first["id"]  # AC-data-export-003/4
    assert parents[first["id"]] is None  # AC-data-export-003/5


# Etkileşimleri dışa aktarma


def test_export_favorites_and_follows(api, record_property):
    record_property("wi", "AC-data-export-004")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    ayse, ayse_token = _register(api, "ayse")
    article = _create_article(api, veli_token)
    _favorite(api, ali_token, article["slug"])
    _follow(api, ali_token, veli["username"])
    _follow(api, ayse_token, ali["username"])
    body = _export(api, ali_token)
    assert body["favorites"] == [_ref(article)]  # AC-data-export-004/1
    assert body["following"] == [veli["username"]]  # AC-data-export-004/2
    assert body["followers"] == [ayse["username"]]  # AC-data-export-004/3


def test_export_keeps_notifications_unread(api, record_property):
    record_property("wi", "AC-data-export-005")
    _, token = _register(api)
    commenter, commenter_token = _register(api, "okur")
    article = _create_article(api, token)
    _comment(api, commenter_token, article["slug"])
    notifications = _export(api, token)["notifications"]
    summary = [(n.get("type"), n.get("actor"), n.get("read")) for n in notifications]
    assert summary == [("comment", commenter["username"], False)]  # AC-data-export-005/1
    assert notifications[0].get("article") == _ref(article)  # AC-data-export-005/2
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    assert body["unreadCount"] == 1  # AC-data-export-005/3


def test_export_read_and_pinned_articles(api, record_property):
    record_property("wi", "AC-data-export-006")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    read = _create_article(api, author_token)
    pinned = _create_article(api, token)
    _create_article(api, token)
    status, body = api.post(f"/api/articles/{read['slug']}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"
    status, body = api.post(f"/api/articles/{pinned['slug']}/pin", token=token)
    assert status == 200, f"ön koşul: makale sabitlenemedi ({status}, {body})"
    exported = _export(api, token)
    assert exported["readArticles"] == [_ref(read)]  # AC-data-export-006/1
    assert exported["pinnedArticle"] == _ref(pinned)  # AC-data-export-006/2


def test_export_of_new_user(api, record_property):
    record_property("wi", "AC-data-export-007")
    _, token = _register(api)
    status, body = api.get(EXPORT_PATH, token=token)
    assert status == 200  # AC-data-export-007/1
    lists = ("articles", "comments", "favorites", "following", "followers", "blockedUsers", "notifications", "readArticles", "readLaterArticles")
    assert {name: body.get(name) for name in lists} == {name: [] for name in lists}  # AC-data-export-007/2
    assert body.get("pinnedArticle", "alan yok") is None  # AC-data-export-007/3


def test_export_lists_are_not_truncated(api, record_property):
    record_property("wi", "AC-data-export-008")
    _, token = _register(api)
    for _number in range(21):
        _create_article(api, token)
    assert len(_export(api, token)["articles"]) == 21  # AC-data-export-008/1


def test_export_reading_list(api, record_property):
    record_property("wi", "AC-data-export-014")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    _, other_token = _register(api, "okur")
    # B, A'dan önce yayımlanır: beklenen sıra yayımlanma zamanına değil kaydetme sırasına dayanır.
    b = _create_article(api, author_token, title=_unique("B"))
    a = _create_article(api, author_token, title=_unique("A"))
    c = _create_article(api, author_token, title=_unique("C"))
    for saver_token, article in ((token, a), (token, b), (other_token, c)):
        status, body = api.post(f"/api/articles/{article['slug']}/read-later", token=saver_token)
        assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"
    assert _export(api, token).get("readLaterArticles") == [_ref(b), _ref(a)]  # AC-data-export-014/1


def test_export_blocked_users(api, record_property):
    record_property("wi", "AC-data-export-015")
    ali, ali_token = _register(api, "ali")
    veli, _ = _register(api, "veli")
    ayse, ayse_token = _register(api, "ayse")
    _block(api, ali_token, veli["username"])
    _block(api, ayse_token, ali["username"])
    body = _export(api, ali_token)
    assert body.get("blockedUsers") == [veli["username"]]  # AC-data-export-015/1
    assert ayse["username"] not in _text(body)  # AC-data-export-015/2


def test_export_reading_progress(api, record_property):
    record_property("wi", "AC-data-export-016")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    _, other_token = _register(api, "okur")
    article = _create_article(api, author_token)
    other_article = _create_article(api, author_token)
    for reader_token, read, progress in ((token, article, 40), (other_token, other_article, 70)):
        status, body = api.put(f"/api/articles/{read['slug']}/progress", {"progress": progress}, token=reader_token)
        assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {body})"
    assert _export(api, token).get("readingProgress") == [{**_ref(article), "progress": 40}]  # AC-data-export-016/1


# Okuma listelerini dışa aktarma


def _create_list(api, token, name):
    status, body = api.post("/api/user/lists", {"list": {"name": name}}, token=token)
    assert status == 201, f"ön koşul: liste açılamadı ({status}, {body})"
    return body["list"]["id"]


def test_export_lists(api, record_property):
    record_property("wi", "AC-data-export-025")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    _, other_token = _register(api, "okur")
    # B, A'dan önce yayımlanır: beklenen sıra yayımlanma zamanına değil ekleme sırasına dayanır.
    b = _create_article(api, author_token, title=_unique("B"))
    a = _create_article(api, author_token, title=_unique("A"))
    list_id = _create_list(api, token, "Tatil")
    _create_list(api, token, "İş")
    _create_list(api, other_token, _unique("Liste"))
    for article in (a, b):
        status, body = api.post(f"/api/user/lists/{list_id}/articles/{article['slug']}", token=token)
        assert status == 200, f"ön koşul: yazı listeye eklenemedi ({status}, {body})"
    lists = _export(api, token).get("lists") or []
    assert [item.get("name") for item in lists] == ["Tatil", "İş"]  # AC-data-export-025/1
    assert lists[0].get("articles") == [_ref(b), _ref(a)]  # AC-data-export-025/2
    assert lists[1].get("articles") == []  # AC-data-export-025/3


# Yorum beğenilerini dışa aktarma


def test_export_liked_comments(api, record_property):
    record_property("wi", "AC-data-export-018")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    article = _create_article(api, author_token)
    liked = _comment(api, veli_token, article["slug"])
    other = _comment(api, veli_token, article["slug"])
    for liker_token, comment in ((ali_token, liked), (ayse_token, other)):
        status, body = api.post(f"/api/articles/{article['slug']}/comments/{comment['id']}/like", token=liker_token)
        assert status == 200, f"ön koşul: yorum beğenilemedi ({status}, {body})"
    exported = _export(api, ali_token)
    assert exported.get("likedComments") == [{"id": liked["id"], "article": _ref(article)}]  # AC-data-export-018/1
    assert liked["body"] not in _text(exported)  # AC-data-export-018/2


# Yorum şikâyetlerini dışa aktarma


def test_export_comment_reports(api, record_property):
    record_property("wi", "AC-data-export-024")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    article = _create_article(api, author_token)
    reported = _comment(api, veli_token, article["slug"])
    other = _comment(api, veli_token, article["slug"])
    for reporter_token, comment in ((ali_token, reported), (ayse_token, other)):
        path = f"/api/articles/{article['slug']}/comments/{comment['id']}/reports"
        status, body = api.post(path, {"report": {"reason": "insult"}}, token=reporter_token)
        assert status == 201, f"ön koşul: yorum şikâyet edilemedi ({status}, {body})"
    exported = _export(api, ali_token)
    expected = [{"commentId": reported["id"], "reason": "insult", "article": _ref(article)}]
    assert exported.get("commentReports") == expected  # AC-data-export-024/1
    assert reported["body"] not in _text(exported)  # AC-data-export-024/2


# Kapak tercihini dışa aktarma


def test_export_cover_preference(api, record_property):
    record_property("wi", "AC-data-export-017")
    _, token = _register(api)
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200, f"ön koşul: kapak tercihi kaydedilemedi ({status}, {body})"
    status, body = api.get(EXPORT_PATH, token=token)
    assert status == 200  # AC-data-export-017/1
    assert body.get("hideCovers") is True  # AC-data-export-017/2


# Bildirim tercihlerini dışa aktarma


def test_export_notification_preferences(api, record_property):
    record_property("wi", "AC-data-export-021")
    _, token = _register(api)
    status, body = api.put("/api/user", {"user": {"notificationPreferences": {"favorite": False}}}, token=token)
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"
    preferences = _export(api, token).get("notificationPreferences") or {}
    assert preferences.get("favorite") is False  # AC-data-export-021/1
    others = ("follow", "comment", "reply", "mention", "article", "announcement", "recommendation", "goal")
    assert [preferences.get(kind) for kind in others] == [True] * 8  # AC-data-export-021/2


# Okuma hedefini dışa aktarma


def test_export_weekly_reading_goal(api, record_property):
    record_property("wi", "AC-data-export-036")
    _, ali_token = _register(api, "ali")
    _, ayse_token = _register(api, "ayse")
    status, body = api.put("/api/user/reading-goal", {"goal": 5}, token=ali_token)
    assert status == 200, f"ön koşul: okuma hedefi kaydedilemedi ({status}, {body})"
    ali = _export(api, ali_token)
    ayse = _export(api, ayse_token)
    assert ali.get("weeklyReadingGoal") == 5  # AC-data-export-036/1
    assert ayse.get("weeklyReadingGoal", "alan yok") is None  # AC-data-export-036/2


# Gönderilen yazı önerilerini dışa aktarma


def _recommend(api, token, slug, recipient, note):
    payload = {"recommendation": {"recipient": recipient, "note": note}}
    status, body = api.post(f"/api/articles/{slug}/recommendations", payload, token=token)
    assert status == 201, f"ön koşul: öneri gönderilemedi ({status}, {body})"


def test_export_recommendations(api, record_property):
    record_property("wi", "AC-data-export-035")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow(api, veli_token, ali["username"])
    _follow(api, ali_token, veli["username"])
    article = _create_article(api, ali_token)
    other = _create_article(api, veli_token)
    _recommend(api, ali_token, article["slug"], veli["username"], "Oku")
    _recommend(api, veli_token, other["slug"], ali["username"], _unique("veli-notu"))
    items = _export(api, ali_token).get("recommendations") or []
    assert len(items) == 1  # AC-data-export-035/1
    assert (items[0].get("recipient"), items[0].get("note")) == (veli["username"], "Oku")  # AC-data-export-035/2
    assert items[0].get("article") == _ref(article)  # AC-data-export-035/3


# Duyuruları dışa aktarma


def _publish_announcement(api, token, text):
    status, body = api.post("/api/announcements", {"announcement": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: duyuru yayımlanamadı ({status}, {body})"
    return body["announcement"]


def test_export_announcements(api, record_property):
    record_property("wi", "AC-data-export-032")
    _, ali_token = _register(api, "ali")
    ayse, ayse_token = _register(api, "ayse")
    _follow(api, ali_token, ayse["username"])
    ali_text, ayse_text = _unique("ali-duyurusu"), _unique("ayse-duyurusu")
    published = _publish_announcement(api, ali_token, ali_text)
    _publish_announcement(api, ayse_token, ayse_text)
    exported = _export(api, ali_token)
    fields = ("body", "createdAt")
    items = [(sorted(item), _values(item, fields)) for item in exported.get("announcements") or []]
    assert items == [(sorted(fields), _values(published, fields))]  # AC-data-export-032/1
    assert ayse_text not in _text(exported)  # AC-data-export-032/2


# Seri adını dışa aktarma


def test_export_series_name(api, record_property):
    record_property("wi", "AC-data-export-019")
    _, token = _register(api)
    in_series = _create_article(api, token, series="Go dersleri")
    without_series = _create_article(api, token)
    exported = {article["slug"]: article for article in _export(api, token)["articles"]}
    assert exported[in_series["slug"]].get("series") == "Go dersleri"  # AC-data-export-019/1
    assert exported[without_series["slug"]].get("series", "alan yok") is None  # AC-data-export-019/2


# İçerik uyarısını dışa aktarma


def test_export_content_warning(api, record_property):
    record_property("wi", "AC-data-export-034")
    _, token = _register(api)
    warning = _unique("uyari")
    warned = _create_article(api, token, contentWarning=warning)
    plain = _create_article(api, token)
    exported = {article["slug"]: article for article in _export(api, token)["articles"]}
    assert exported[warned["slug"]].get("contentWarning") == warning  # AC-data-export-034/1
    assert exported[plain["slug"]].get("contentWarning", "alan yok") is None  # AC-data-export-034/2


# Takip edilen etiketleri dışa aktarma


def test_export_followed_tags(api, record_property):
    record_property("wi", "AC-data-export-020")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    a, b = f"a-{suffix}", f"b-{suffix}"
    for tag in (b, a):
        status, body = api.post(f"/api/tags/{tag}/follow", token=token)
        assert status == 200, f"ön koşul: etiket takip edilemedi ({status}, {body})"
    assert _export(api, token).get("followedTags") == [a, b]  # AC-data-export-020/1


def test_export_muted_tags(api, record_property):
    record_property("wi", "AC-data-export-026")
    _, token = _register(api)
    suffix = uuid.uuid4().hex[:10]
    a, b = f"a-{suffix}", f"b-{suffix}"
    for tag in (b, a):
        status, body = api.post(f"/api/tags/{tag}/mute", token=token)
        assert status == 200, f"ön koşul: etiket susturulamadı ({status}, {body})"
    assert _export(api, token).get("mutedTags") == [a, b]  # AC-data-export-026/1


# Sessize alınan yazarları dışa aktarma


def test_export_muted_authors(api, record_property):
    record_property("wi", "AC-data-export-039")
    _, ali_token = _register(api, "ali")
    a, a_token = _register(api, "a")
    b, _ = _register(api, "b")
    for author in (b, a):
        status, body = api.post(f"/api/profiles/{author['username']}/mute", token=ali_token)
        assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
    ali, author_a = _export(api, ali_token), _export(api, a_token)
    assert ali.get("mutedAuthors") == [a["username"], b["username"]]  # AC-data-export-039/1
    assert author_a.get("mutedAuthors", "alan yok") == []  # AC-data-export-039/2


# Yazım önerilerini dışa aktarma


def test_export_typo_suggestions(api, record_property):
    record_property("wi", "AC-data-export-028")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    veli_article = _create_article(api, veli_token)
    ali_article = _create_article(api, ali_token)
    for token, article, original, correction in (
        (ali_token, veli_article, "Herkez geldi.", "Herkes geldi."),
        (ayse_token, ali_article, "Yanlız kaldık.", "Yalnız kaldık."),
    ):
        suggestion = {"original": original, "correction": correction}
        status, body = api.post(
            f"/api/articles/{article['slug']}/suggestions", {"suggestion": suggestion}, token=token
        )
        assert status == 201, f"ön koşul: öneri gönderilemedi ({status}, {body})"
    items = _export(api, ali_token).get("typoSuggestions", [])
    assert [item.get("original") for item in items] == ["Herkez geldi."]  # AC-data-export-028/1
    values = [items[0].get(field) for field in ("original", "correction", "status")]
    assert values == ["Herkez geldi.", "Herkes geldi.", "pending"]  # AC-data-export-028/2
    assert items[0].get("article") == _ref(veli_article)  # AC-data-export-028/3


# Eski sürümleri dışa aktarma


def test_export_article_versions(api, record_property):
    record_property("wi", "AC-data-export-022")
    _, token = _register(api)
    edited = _create_article(api, token, body="birinci")
    untouched = _create_article(api, token)
    status, body = api.put(f"/api/articles/{edited['slug']}", {"article": {"body": "ikinci"}}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    exported = {article["slug"]: article for article in _export(api, token)["articles"]}
    versions = exported[edited["slug"]].get("versions", [])
    assert [version.get("body") for version in versions] == ["birinci"]  # AC-data-export-022/1
    assert {"savedAt", "title", "description", "tagList"} <= set(versions[0])  # AC-data-export-022/2
    assert exported[untouched["slug"]].get("versions") == []  # AC-data-export-022/3


# Yazı notlarını dışa aktarma


def test_export_article_notes(api, record_property):
    record_property("wi", "AC-data-export-029")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, ayse_token = _register(api, "ayse")
    article = _create_article(api, author_token)
    own = _create_article(api, ali_token)
    ali_note, ayse_note = _unique("ali-notu"), _unique("ayse-notu")
    for token, noted, text in ((ali_token, article, ali_note), (ayse_token, own, ayse_note)):
        status, body = api.put(f"/api/articles/{noted['slug']}/note", {"note": {"body": text}}, token=token)
        assert status == 200, f"ön koşul: not kaydedilemedi ({status}, {body})"
    exported = _export(api, ali_token)
    assert exported.get("articleNotes") == [{**_ref(article), "body": ali_note}]  # AC-data-export-029/1
    assert ayse_note not in _text(exported)  # AC-data-export-029/2


# Yazı kaynaklarını dışa aktarma


def test_export_article_sources(api, record_property):
    record_property("wi", "AC-data-export-030")
    _, token = _register(api)
    sources = [{"name": name, "url": f"https://ornek.test/{_unique('kaynak')}"} for name in ("Vikipedi", "Arşiv")]
    with_sources = _create_article(api, token, sources=sources)
    without_sources = _create_article(api, token)
    exported = {article["slug"]: article for article in _export(api, token)["articles"]}
    assert exported[with_sources["slug"]].get("sources") == sources  # AC-data-export-030/1
    assert exported[without_sources["slug"]].get("sources", "alan yok") == []  # AC-data-export-030/2


# Saklanan cümleleri dışa aktarma


def test_export_highlights(api, record_property):
    record_property("wi", "AC-data-export-031")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, ayse_token = _register(api, "ayse")
    ali_sentence, ayse_sentence = f"{_unique('ali-cumlesi')}.", f"{_unique('ayse-cumlesi')}."
    article = _create_article(api, author_token, body=f"{ali_sentence}\n\n{ayse_sentence}")
    for token, text in ((ali_token, ali_sentence), (ayse_token, ayse_sentence)):
        payload = {"highlight": {"text": text, "occurrence": 0}}
        status, body = api.post(f"/api/articles/{article['slug']}/highlights", payload, token=token)
        assert status == 201, f"ön koşul: cümle saklanamadı ({status}, {body})"
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"body": ayse_sentence}}, token=author_token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    exported = _export(api, ali_token)
    assert exported.get("highlights") == [{**_ref(article), "text": ali_sentence}]  # AC-data-export-031/1
    assert ayse_sentence not in _text(exported)  # AC-data-export-031/2


# Okuma geçmişini dışa aktarma


def test_export_reading_history(api, record_property):
    record_property("wi", "AC-data-export-033")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, other_token = _register(api, "okur")
    a, b, c = [_create_article(api, author_token, title=_unique(name)) for name in ("A", "B", "C")]
    for reader_token, article in ((ali_token, a), (ali_token, b), (other_token, c)):
        status, body = api.post(f"/api/articles/{article['slug']}/reads", token=reader_token)
        assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"
    status, body = api.get("/api/user/history", token=ali_token)
    assert status == 200, f"ön koşul: okuma geçmişi okunamadı ({status}, {body})"
    read_at = {entry["article"]["slug"]: _instant(entry["readAt"]) for entry in body["history"]}
    status, body = api.put("/api/user/history", {"enabled": False}, token=ali_token)
    assert status == 200, f"ön koşul: geçmiş tutma kapatılamadı ({status}, {body})"
    exported = _export(api, ali_token)
    items = [
        (sorted(item), item.get("slug"), item.get("title"), _instant(item.get("readAt")))
        for item in exported.get("readingHistory") or []
    ]
    keys = ["readAt", "slug", "title"]
    assert items == [(keys, x["slug"], x["title"], read_at[x["slug"]]) for x in (b, a)]  # AC-data-export-033/1
    assert exported.get("keepReadingHistory") is False  # AC-data-export-033/2


# Profil adreslerini dışa aktarma


def test_export_profile_links(api, record_property):
    record_property("wi", "AC-data-export-038")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    links = [{"name": name, "url": f"https://ornek.test/{_unique('adres')}"} for name in ("Blog", "Kod")]
    status, body = api.put("/api/user", {"user": {"links": links}}, token=ali_token)
    assert status == 200, f"ön koşul: profil adresleri kaydedilemedi ({status}, {body})"
    ali, veli = _export(api, ali_token), _export(api, veli_token)
    assert ali.get("links") == links  # AC-data-export-038/1
    assert veli.get("links", "alan yok") == []  # AC-data-export-038/2


# Anketleri ve oyları dışa aktarma


def _put_poll(api, token, slug, options):
    """Ön koşul: anket kaydedilir -> (soru, seçenek id'leri)."""
    question = _unique("Soru")
    status, body = api.put(f"/api/articles/{slug}/poll", {"poll": {"question": question, "options": options}}, token=token)
    assert status == 200, f"ön koşul: anket kaydedilemedi ({status}, {body})"
    return question, [option["id"] for option in body["poll"]["options"]]


def _vote(api, token, slug, option_id):
    status, body = api.post(f"/api/articles/{slug}/poll/vote", {"vote": {"optionId": option_id}}, token=token)
    assert status == 200, f"ön koşul: oy verilemedi ({status}, {body})"


def test_export_polls_and_votes(api, record_property):
    record_property("wi", "AC-data-export-027")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    own = _create_article(api, ali_token)
    voted = _create_article(api, veli_token)
    _, own_ids = _put_poll(api, ali_token, own["slug"], ["Go", "Rust"])
    question, voted_ids = _put_poll(api, veli_token, voted["slug"], ["Evet", "Hayır"])
    _vote(api, ali_token, voted["slug"], voted_ids[0])
    _vote(api, ayse_token, voted["slug"], voted_ids[1])
    _vote(api, ayse_token, own["slug"], own_ids[0])
    exported = _export(api, ali_token)
    articles = {article["slug"]: article for article in exported["articles"]}
    assert (articles[own["slug"]].get("poll") or {}).get("options") == ["Go", "Rust"]  # AC-data-export-027/1
    assert exported.get("pollVotes") == [{"question": question, "option": "Evet", "article": _ref(voted)}]  # AC-data-export-027/2


# Yazı tepkilerini dışa aktarma


def test_export_reactions(api, record_property):
    record_property("wi", "AC-data-export-037")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    article = _create_article(api, veli_token)
    for token, reaction_type in ((ali_token, "moved"), (ayse_token, "funny")):
        status, body = api.put(
            f"/api/articles/{article['slug']}/reactions", {"reaction": {"type": reaction_type}}, token=token
        )
        assert status == 200, f"ön koşul: tepki verilemedi ({status}, {body})"
    items = _export(api, ali_token).get("reactions") or []
    assert len(items) == 1  # AC-data-export-037/1
    assert items[0].get("type") == "moved"  # AC-data-export-037/2
    assert items[0].get("article") == _ref(article)  # AC-data-export-037/3


# Hatırlatmaları dışa aktarma


def _remind(api, token, slug, moment):
    payload = {"reminder": {"remindAt": moment.isoformat()}}
    status, body = api.put(f"/api/articles/{slug}/reminder", payload, token=token)
    assert status == 200, f"ön koşul: hatırlatma kurulamadı ({status}, {body})"


def test_export_reminders(api, record_property):
    record_property("wi", "AC-data-export-041")
    _, author_token = _register(api, "yazar")
    _, ali_token = _register(api, "ali")
    _, ayse_token = _register(api, "ayse")
    article = _create_article(api, author_token)
    other = _create_article(api, author_token)
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(days=1)
    _remind(api, ali_token, article["slug"], moment)
    _remind(api, ayse_token, other["slug"], moment)
    items = _export(api, ali_token).get("reminders") or []
    assert len(items) == 1  # AC-data-export-041/1
    assert _instant(items[0].get("remindAt")) == moment  # AC-data-export-041/2
    assert items[0].get("article") == _ref(article)  # AC-data-export-041/3


def test_export_due_reminder_as_notification(api, record_property):
    record_property("wi", "AC-data-export-042")
    _, author_token = _register(api, "yazar")
    _, token = _register(api)
    article = _create_article(api, author_token)
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=8)
    _remind(api, token, article["slug"], moment)
    time.sleep(max(0, (moment - datetime.now(timezone.utc)).total_seconds() + 2))
    exported = _export(api, token)
    types = [item.get("type") for item in exported["notifications"]]
    assert types.count("reminder") == 1  # AC-data-export-042/1
    assert exported.get("reminders") == []  # AC-data-export-042/2


# Dışa aktarma yalnızca sahibine aittir


def test_export_has_no_content_of_others(api, record_property):
    record_property("wi", "AC-data-export-009")
    _, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    draft = _create_article(api, veli_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    published = _create_article(api, veli_token)
    own = _create_article(api, ali_token)
    _favorite(api, ali_token, published["slug"])
    comment = _comment(api, veli_token, own["slug"])
    text = _text(_export(api, ali_token))
    assert veli["email"] not in text  # AC-data-export-009/1
    assert draft["title"] not in text  # AC-data-export-009/2
    assert published["body"] not in text  # AC-data-export-009/3
    assert comment["body"] not in text  # AC-data-export-009/4


def test_export_without_valid_token(api, record_property):
    record_property("wi", "AC-data-export-010")
    missing_status, missing_body = api.get(EXPORT_PATH)
    invalid_status, invalid_body = api.get(EXPORT_PATH, token=INVALID_TOKEN)
    assert [missing_status, invalid_status] == [401, 401]  # AC-data-export-010/1
    assert missing_body == TOKEN_MISSING  # AC-data-export-010/2
    assert invalid_body == TOKEN_INVALID  # AC-data-export-010/3


def test_export_with_token_of_deleted_account(api, record_property):
    record_property("wi", "AC-data-export-011")
    user, token = _register(api)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": user["password"]}}, token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    status, body = api.get(EXPORT_PATH, token=token)
    assert status == 401  # AC-data-export-011/1
    assert body == TOKEN_INVALID  # AC-data-export-011/2


def _export_while_deleting(api, user, token):
    """Hesap silme sürerken art arda dışa aktarır -> (silme status'u, dışa aktarma cevapları).

    Silme cevabı gelene kadar birkaç thread istek göndermeye devam eder; tek bir istek çoğu zaman çakışmaz.
    """
    deleted = threading.Event()

    def send():
        responses = []
        while not deleted.is_set():
            responses.append(api.get(EXPORT_PATH, token=token))
        return responses

    with ThreadPoolExecutor(max_workers=RACE_WORKERS) as pool:
        senders = [pool.submit(send) for _number in range(RACE_WORKERS)]
        time.sleep(0.05)  # silme başladığında dışa aktarma istekleri yolda olsun
        try:
            status, _body = api.call("DELETE", "/api/user", {"user": {"password": user["password"]}}, token)
        finally:
            deleted.set()
        responses = [response for sender in senders for response in sender.result()]
    return status, responses


def test_account_deleted_while_exporting(api, record_property):
    record_property("wi", "AC-data-export-023")
    delete_statuses, unexpected, incomplete, wrong_bodies = [], [], [], []
    for _number in range(RACE_ROUNDS):
        user, token = _register(api)
        article = _create_article(api, token)
        comment = _comment(api, token, article["slug"])
        delete_status, responses = _export_while_deleting(api, user, token)
        delete_statuses.append(delete_status)
        for status, body in responses:
            if status == 200:
                slugs = [exported["slug"] for exported in body["articles"]]
                ids = [exported["id"] for exported in body["comments"]]
                if article["slug"] not in slugs or comment["id"] not in ids:
                    incomplete.append({"articles": slugs, "comments": ids})
            elif status != 401:
                unexpected.append(status)
            elif body != TOKEN_INVALID:
                wrong_bodies.append(body)
    assert unexpected == []  # AC-data-export-023/1
    assert incomplete == []  # AC-data-export-023/2
    assert wrong_bodies == []  # AC-data-export-023/3
    assert delete_statuses == [204] * RACE_ROUNDS  # AC-data-export-023/4


# Ayarlar sayfasından veri indirme


def test_download_from_settings(page, api, base_url, record_property):
    record_property("wi", "AC-data-export-012")
    user, token = _register(api)
    article = _create_article(api, token)
    _open_settings(page, token, user)
    button = _download_button(page)
    with page.expect_download() as info:
        button.click()
    download = info.value
    assert download.suggested_filename == FILE_NAME  # AC-data-export-012/1
    data = json.loads(Path(download.path()).read_text(encoding="utf-8"))
    assert data["user"]["username"] == user["username"]  # AC-data-export-012/2
    assert article["title"] in [exported["title"] for exported in data["articles"]]  # AC-data-export-012/3
    expect(page).to_have_url(_url(base_url, "/settings"))  # AC-data-export-012/4


def test_download_failure(page, api, record_property):
    record_property("wi", "AC-data-export-013")
    user, token = _register(api)
    page.route(f"**{EXPORT_PATH}", lambda route: route.fulfill(status=500, body="error"))
    _open_settings(page, token, user)
    button = _download_button(page)
    downloads = []
    page.on("download", downloads.append)
    button.click()
    error = page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*İstek tamamlanamadı\s*$"))
    expect(error).to_be_visible()  # AC-data-export-013/1
    page.wait_for_timeout(1000)  # geç başlayan bir indirme de yakalansın
    assert downloads == []  # AC-data-export-013/2
    expect(button).to_be_enabled()  # AC-data-export-013/3
