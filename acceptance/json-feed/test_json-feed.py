"""json-feed capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
`api` fixture'ı header döndürmediği için JSON Feed ve RSS cevapları aynı adresten ham olarak okunur.
"""
import html
import json
import time
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

PASSWORD = "jakejake"
FAR_FUTURE = "2099-01-15T12:30:00Z"
SOON_SECONDS = 8
VERSION = "https://jsonfeed.org/version/1.1"


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, username=None):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = username or _unique("jake")
    user = {"username": username, "email": f"{_unique('jake')}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    assert body["user"]["username"] == username, f"ön koşul: kullanıcı adı değişti ({body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _web_url(api, path):
    return api.base_url + path


def _request(url, headers=None):
    """Tam adrese GET -> (status, header'lar, ham gövde)"""
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


# JSON Feed yardımcıları


def _author_path(username):
    return f"/api/json-feed/authors/{quote(username, safe='')}"


def _tag_path(tag):
    return f"/api/json-feed/tags/{quote(tag, safe='')}"


def _fetch(api, path, headers=None):
    return _request(api.base_url + path, headers)


def _json(raw):
    """Gövdedeki JSON nesnesi; gövde bir JSON nesnesi değilse boş nesne."""
    try:
        body = json.loads(raw)
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _feed(api, path, token=None):
    """JSON Feed adresini ister, 200 ve `items` listesi bekler -> gövde."""
    headers = None if token is None else {"Authorization": f"Token {token}"}
    status, _headers, raw = _fetch(api, path, headers)
    assert status == 200, f"GET {path} başarısız ({status}, {raw[:200]!r})"
    body = _json(raw)
    assert isinstance(body.get("items"), list), f"`items` listesi yok ({raw[:200]!r})"
    return body


def _titles(feed):
    items = feed.get("items")
    return None if items is None else [item.get("title") for item in items]


def _only_item(feed):
    items = feed["items"]
    assert len(items) == 1, f"tek öğe bekleniyordu ({_titles(feed)})"
    return items[0]


# RSS yardımcıları


def _rss_channel(api, kind, name):
    """`kind`: `authors` ya da `tags`. RSS adresini ister, 200 bekler -> `channel` öğesi."""
    path = f"/api/rss/{kind}/{quote(name, safe='')}"
    status, _headers, raw = _fetch(api, path)
    assert status == 200, f"ön koşul: GET {path} başarısız ({status}, {raw[:200]!r})"
    channel = ET.fromstring(raw).find("channel")
    assert channel is not None, f"ön koşul: RSS `channel` yok ({raw[:200]!r})"
    return channel


def _rss_guids(channel):
    return [item.findtext("guid") for item in channel.findall("item")]


# Yazar ve etiket JSON Feed adresleri


def test_author_feed(api, record_property):
    record_property("wi", "AC-json-feed-001")
    author, token = _register(api)
    _other, other_token = _register(api)
    first = _create_article(api, token)
    _create_article(api, other_token)
    second = _create_article(api, token)

    status, headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-json-feed-001/1
    assert headers.get("Content-Type", "").startswith("application/feed+json")  # AC-json-feed-001/2
    feed = _json(raw)
    assert feed.get("version") == VERSION  # AC-json-feed-001/3
    assert _titles(feed) == [second["title"], first["title"]]  # AC-json-feed-001/4
    channel = _rss_channel(api, "authors", author)
    assert feed.get("title") == channel.findtext("title")  # AC-json-feed-001/5
    assert feed.get("description") == html.unescape(channel.findtext("description") or "")  # AC-json-feed-001/6
    assert feed.get("home_page_url") == _web_url(api, f"/profile/{author}")  # AC-json-feed-001/7
    assert feed.get("feed_url") == _web_url(api, f"/api/json-feed/authors/{author}")  # AC-json-feed-001/8


def test_tag_feed(api, record_property):
    record_property("wi", "AC-json-feed-002")
    tag = _unique("etiket")
    _first_author, first_token = _register(api)
    _second_author, second_token = _register(api)
    first = _create_article(api, first_token, tagList=[tag])
    second = _create_article(api, second_token, tagList=[tag])
    _create_article(api, second_token, tagList=[_unique("baska")])

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-json-feed-002/1
    feed = _json(raw)
    assert _titles(feed) == [second["title"], first["title"]]  # AC-json-feed-002/2
    channel = _rss_channel(api, "tags", tag)
    assert feed.get("title") == channel.findtext("title")  # AC-json-feed-002/3
    assert feed.get("description") == html.unescape(channel.findtext("description") or "")  # AC-json-feed-002/4
    assert feed.get("home_page_url") == _web_url(api, f"/tag/{tag}")  # AC-json-feed-002/5
    assert feed.get("feed_url") == _web_url(api, f"/api/json-feed/tags/{tag}")  # AC-json-feed-002/6


def test_tag_with_space_and_turkish_characters(api, record_property):
    record_property("wi", "AC-json-feed-003")
    tag = "gezi notları"
    _author, token = _register(api)
    article = _create_article(api, token, tagList=[tag])

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-json-feed-003/1
    feed = _json(raw)
    assert article["title"] in (_titles(feed) or [])  # AC-json-feed-003/2
    feed_url = feed.get("feed_url")
    assert feed_url, f"ön koşul: `feed_url` yok ({raw[:200]!r})"
    again_status, _again_headers, again_raw = _request(feed_url)
    assert again_status == 200 and article["title"] in (_titles(_json(again_raw)) or [])  # AC-json-feed-003/3


def test_unknown_author(api, record_property):
    record_property("wi", "AC-json-feed-004")
    username = _unique("yok")

    status, _headers, raw = _fetch(api, _author_path(username))

    assert status == 404  # AC-json-feed-004/1
    assert _json(raw) == {"errors": {"profile": ["not found"]}}  # AC-json-feed-004/2


def test_unused_tag(api, record_property):
    record_property("wi", "AC-json-feed-005")
    tag = _unique("kullanilmamis")

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-json-feed-005/1
    assert _json(raw).get("items") == []  # AC-json-feed-005/2


def test_author_with_only_draft(api, record_property):
    record_property("wi", "AC-json-feed-006")
    author, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"

    status, _headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-json-feed-006/1
    assert _json(raw).get("items") == []  # AC-json-feed-006/2


def test_invalid_token(api, record_property):
    record_property("wi", "AC-json-feed-007")
    author, token = _register(api)
    article = _create_article(api, token)

    status, _headers, raw = _fetch(api, _author_path(author), {"Authorization": "Token gecersiz-token"})

    assert status == 200  # AC-json-feed-007/1
    assert article["title"] in (_titles(_json(raw)) or [])  # AC-json-feed-007/2


# JSON Feed listesindeki yazılar


def test_draft_scheduled_and_deleted_are_not_listed(api, record_property):
    record_property("wi", "AC-json-feed-008")
    tag = _unique("etiket")
    author, token = _register(api)
    published = _create_article(api, token, tagList=[tag])
    draft = _create_article(api, token, tagList=[tag], draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    scheduled = _create_article(api, token, tagList=[tag], publishAt=FAR_FUTURE)
    assert scheduled.get("draft") is True, f"ön koşul: makale zamanlanmadı ({scheduled})"
    deleted = _create_article(api, token, tagList=[tag])
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"

    by_author = _feed(api, _author_path(author), token=token)
    by_tag = _feed(api, _tag_path(tag), token=token)

    assert _titles(by_author) == [published["title"]]  # AC-json-feed-008/1
    assert _titles(by_tag) == [published["title"]]  # AC-json-feed-008/2


def test_due_article_is_listed(api, record_property):
    record_property("wi", "AC-json-feed-009")
    author, token = _register(api)
    publish_at = datetime.now(timezone.utc) + timedelta(seconds=SOON_SECONDS)
    article = _create_article(api, token, publishAt=publish_at.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    time.sleep(SOON_SECONDS + 2)

    feed = _feed(api, _author_path(author))

    assert article["title"] in _titles(feed)  # AC-json-feed-009/1


def test_last_twenty_articles(api, record_property):
    record_property("wi", "AC-json-feed-010")
    author, token = _register(api)
    articles = [_create_article(api, token) for _ in range(21)]

    feed = _feed(api, _author_path(author))
    channel = _rss_channel(api, "authors", author)

    assert len(feed["items"]) == 20  # AC-json-feed-010/1
    assert articles[0]["title"] not in _titles(feed)  # AC-json-feed-010/2
    assert [item.get("id") for item in feed["items"]] == _rss_guids(channel)  # AC-json-feed-010/3


# JSON Feed öğesinin içeriği


def test_item_fields(api, record_property):
    record_property("wi", "AC-json-feed-011")
    author, token = _register(api)
    article = _create_article(api, token, description=_unique("Aciklama"))

    item = _only_item(_feed(api, _author_path(author)))
    guids = _rss_guids(_rss_channel(api, "authors", author))

    assert [item.get("id")] == guids  # AC-json-feed-011/1
    assert item.get("url") == _web_url(api, f"/article/{article['slug']}")  # AC-json-feed-011/2
    assert item.get("title") == article["title"]  # AC-json-feed-011/3
    created = _instant(article["createdAt"]).astimezone(timezone.utc)
    assert item.get("date_published") == created.strftime("%Y-%m-%dT%H:%M:%SZ")  # AC-json-feed-011/4
    assert item.get("content_text") == article["description"]  # AC-json-feed-011/5
    assert [entry.get("name") for entry in item.get("authors") or []] == [author]  # AC-json-feed-011/6


def test_id_survives_title_change(api, record_property):
    record_property("wi", "AC-json-feed-012")
    author, token = _register(api)
    article = _create_article(api, token)
    before = _only_item(_feed(api, _author_path(author))).get("id")
    assert before, "ön koşul: öğenin `id` değeri yok"
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"title": _unique("Yeni")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    slug = body["article"]["slug"]
    assert slug != article["slug"], f"ön koşul: `slug` değişmedi ({slug})"

    item = _only_item(_feed(api, _author_path(author)))

    assert item.get("id") == before  # AC-json-feed-012/1
    assert item.get("url") == _web_url(api, f"/article/{slug}")  # AC-json-feed-012/2


def test_html_and_special_characters(api, record_property):
    record_property("wi", "AC-json-feed-013")
    title = "A & B <c>"
    description = '<img src=x onerror=alert(1)> & "son"'
    author, token = _register(api)
    _create_article(api, token, title=title, description=description)

    item = _only_item(_feed(api, _author_path(author)))

    assert item.get("title") == title  # AC-json-feed-013/1
    assert item.get("content_text") == description  # AC-json-feed-013/2
    assert "content_html" not in item  # AC-json-feed-013/3


def test_content_text_starts_with_warning(api, record_property):
    record_property("wi", "AC-json-feed-015")
    author, token = _register(api)
    _create_article(api, token, description="Bir veda", contentWarning="<b>yas</b>")

    item = _only_item(_feed(api, _author_path(author)))

    assert item.get("content_text") == "İçerik uyarısı: <b>yas</b> — Bir veda"  # AC-json-feed-015/1


# JSON Feed metinleri


def test_descriptions_with_html_stay_plain_text(api, record_property):
    record_property("wi", "AC-json-feed-014")
    tag = "<b>gezi</b> &amp; not"
    author, token = _register(api, username=_unique("<b>ada</b> &"))
    article = _create_article(api, token, tagList=[tag])
    assert article["tagList"] == [tag], f"ön koşul: etiket değişti ({article['tagList']})"

    by_author = _feed(api, _author_path(author))
    by_tag = _feed(api, _tag_path(tag))

    assert by_author.get("description") == f"{author} adlı yazarın son yazıları"  # AC-json-feed-014/1
    assert by_tag.get("description") == f"{tag} etiketli son yazılar"  # AC-json-feed-014/2
