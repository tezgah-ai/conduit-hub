"""rss capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
`api` fixture'ı yalnızca JSON gövde döndürdüğü için XML cevabı ve header'lar aynı adresten ham olarak okunur.
"""
import html
import json
import re
import time
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote

PASSWORD = "jakejake"
FAR_FUTURE = "2099-01-15T12:30:00Z"
SOON_SECONDS = 8
CREATOR = "{http://purl.org/dc/elements/1.1/}creator"
RFC_822 = r"(\w{3}, )?\d{1,2} \w{3} (\d{2}|\d{4}) \d{2}:\d{2}:\d{2} (GMT|UT|Z|[+-]\d{4})"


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


# RSS yardımcıları


def _author_path(username):
    return f"/api/rss/authors/{quote(username, safe='')}"


def _tag_path(tag):
    return f"/api/rss/tags/{quote(tag, safe='')}"


def _web_url(api, path):
    return api.base_url + path


def _fetch(api, path, token=None):
    """-> (status, header'lar, ham gövde)"""
    headers = {} if token is None else {"Authorization": f"Token {token}"}
    req = urllib.request.Request(api.base_url + path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def _parse(raw):
    """Gövdenin kök öğesi; gövde geçerli XML değilse `None`."""
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        return None


def _channel_of(raw):
    root = _parse(raw)
    assert root is not None, f"gövde geçerli XML değil ({raw[:200]!r})"
    channel = root.find("channel")
    assert channel is not None, f"`channel` yok ({raw[:200]!r})"
    return channel


def _channel(api, path, token=None):
    """RSS adresini ister, 200 bekler -> `channel` öğesi."""
    status, _headers, raw = _fetch(api, path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {raw[:200]!r})"
    return _channel_of(raw)


def _titles(channel):
    return [item.findtext("title") for item in channel.findall("item")]


def _only_item(channel):
    items = channel.findall("item")
    assert len(items) == 1, f"tek `item` bekleniyordu ({_titles(channel)})"
    return items[0]


# Yazar ve etiket RSS adresleri


def test_author_feed(api, record_property):
    record_property("wi", "AC-rss-001")
    author, token = _register(api)
    _other, other_token = _register(api)
    first = _create_article(api, token)
    _create_article(api, other_token)
    second = _create_article(api, token)

    status, headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-rss-001/1
    assert headers.get("Content-Type", "").startswith("application/rss+xml")  # AC-rss-001/2
    root = _parse(raw)
    assert root is not None and (root.tag, root.get("version")) == ("rss", "2.0")  # AC-rss-001/3
    channel = _channel_of(raw)
    assert _titles(channel) == [second["title"], first["title"]]  # AC-rss-001/4
    assert author in (channel.findtext("title") or "")  # AC-rss-001/5
    assert channel.findtext("link") == _web_url(api, f"/profile/{author}")  # AC-rss-001/6
    assert (channel.findtext("description") or "").strip() != ""  # AC-rss-001/7


def test_tag_feed(api, record_property):
    record_property("wi", "AC-rss-002")
    tag = _unique("etiket")
    _first_author, first_token = _register(api)
    _second_author, second_token = _register(api)
    first = _create_article(api, first_token, tagList=[tag])
    second = _create_article(api, second_token, tagList=[tag])
    _create_article(api, second_token, tagList=[_unique("baska")])

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-rss-002/1
    channel = _channel_of(raw)
    assert _titles(channel) == [second["title"], first["title"]]  # AC-rss-002/2
    assert tag in (channel.findtext("title") or "")  # AC-rss-002/3
    assert channel.findtext("link") == _web_url(api, f"/tag/{tag}")  # AC-rss-002/4


def test_tag_with_space_and_turkish_characters(api, record_property):
    record_property("wi", "AC-rss-003")
    tag = "gezi notları"
    _author, token = _register(api)
    article = _create_article(api, token, tagList=[tag])

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-rss-003/1
    assert article["title"] in _titles(_channel_of(raw))  # AC-rss-003/2


def test_unknown_author(api, record_property):
    record_property("wi", "AC-rss-004")
    username = _unique("yok")

    status, _headers, raw = _fetch(api, _author_path(username))

    assert status == 404  # AC-rss-004/1
    assert json.loads(raw) == {"errors": {"profile": ["not found"]}}  # AC-rss-004/2


def test_unused_tag(api, record_property):
    record_property("wi", "AC-rss-005")
    tag = _unique("kullanilmamis")

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-rss-005/1
    assert len(_channel_of(raw).findall("item")) == 0  # AC-rss-005/2


def test_author_with_only_draft(api, record_property):
    record_property("wi", "AC-rss-006")
    author, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"

    status, _headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-rss-006/1
    assert len(_channel_of(raw).findall("item")) == 0  # AC-rss-006/2


# RSS listesindeki yazılar


def test_draft_scheduled_and_deleted_are_not_listed(api, record_property):
    record_property("wi", "AC-rss-007")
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

    by_author = _channel(api, _author_path(author), token=token)
    by_tag = _channel(api, _tag_path(tag), token=token)

    assert _titles(by_author) == [published["title"]]  # AC-rss-007/1
    assert _titles(by_tag) == [published["title"]]  # AC-rss-007/2


def test_due_article_is_listed(api, record_property):
    record_property("wi", "AC-rss-008")
    author, token = _register(api)
    publish_at = datetime.now(timezone.utc) + timedelta(seconds=SOON_SECONDS)
    article = _create_article(api, token, publishAt=publish_at.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    time.sleep(SOON_SECONDS + 2)

    channel = _channel(api, _author_path(author))

    assert article["title"] in _titles(channel)  # AC-rss-008/1


def test_last_twenty_articles(api, record_property):
    record_property("wi", "AC-rss-009")
    author, token = _register(api)
    articles = [_create_article(api, token) for _ in range(21)]

    channel = _channel(api, _author_path(author))

    assert len(channel.findall("item")) == 20  # AC-rss-009/1
    assert articles[0]["title"] not in _titles(channel)  # AC-rss-009/2


# RSS öğesinin içeriği


def test_item_fields(api, record_property):
    record_property("wi", "AC-rss-010")
    author, token = _register(api)
    article = _create_article(api, token, description=_unique("Aciklama"))

    item = _only_item(_channel(api, _author_path(author)))

    assert item.findtext("title") == article["title"]  # AC-rss-010/1
    assert item.findtext("link") == _web_url(api, f"/article/{article['slug']}")  # AC-rss-010/2
    pub_date = item.findtext("pubDate") or ""
    assert re.fullmatch(RFC_822, pub_date) and parsedate_to_datetime(pub_date) == _instant(article["createdAt"]).replace(microsecond=0)  # AC-rss-010/3
    assert item.findtext("description") == article["description"]  # AC-rss-010/4
    assert item.findtext(CREATOR) == author  # AC-rss-010/5
    guid = item.find("guid")
    assert guid is not None and (guid.text or "").strip() != "" and guid.get("isPermaLink") == "false"  # AC-rss-010/6


def test_guid_survives_title_change(api, record_property):
    record_property("wi", "AC-rss-011")
    author, token = _register(api)
    article = _create_article(api, token)
    before = _only_item(_channel(api, _author_path(author))).findtext("guid")
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"title": _unique("Yeni")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    slug = body["article"]["slug"]
    assert slug != article["slug"], f"ön koşul: `slug` değişmedi ({slug})"

    item = _only_item(_channel(api, _author_path(author)))

    assert item.findtext("guid") == before  # AC-rss-011/1
    assert item.findtext("link") == _web_url(api, f"/article/{slug}")  # AC-rss-011/2


def test_html_and_special_characters(api, record_property):
    record_property("wi", "AC-rss-012")
    title = "A & B <c>"
    description = '<img src=x onerror=alert(1)> & "son"'
    author, token = _register(api)
    _create_article(api, token, title=title, description=description)

    item = _only_item(_channel(api, _author_path(author)))

    assert item.findtext("title") == title  # AC-rss-012/1
    text = item.findtext("description") or ""
    assert "<" not in text  # AC-rss-012/2
    assert html.unescape(text) == description  # AC-rss-012/3


def test_forbidden_control_character(api, record_property):
    record_property("wi", "AC-rss-013")
    prefix, suffix = _unique("Denetim"), "karakteri"
    author, token = _register(api)
    article = _create_article(api, token, title=f"{prefix}\u0001{suffix}")
    assert "\u0001" in article["title"], f"ön koşul: başlıkta denetim karakteri yok ({article['title']!r})"

    status, _headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-rss-013/1
    assert _parse(raw) is not None  # AC-rss-013/2
    assert _only_item(_channel_of(raw)).findtext("title") == f"{prefix}{suffix}"  # AC-rss-013/3


def test_description_starts_with_warning(api, record_property):
    record_property("wi", "AC-rss-017")
    author, token = _register(api)
    _create_article(api, token, description="Bir veda", contentWarning="<b>yas</b>")

    item = _only_item(_channel(api, _author_path(author)))

    text = item.findtext("description") or ""
    assert "<" not in text  # AC-rss-017/1
    assert html.unescape(text) == "İçerik uyarısı: <b>yas</b> — Bir veda"  # AC-rss-017/2


# RSS kanal metinleri


def test_channel_texts_with_html_username(api, record_property):
    record_property("wi", "AC-rss-014")
    author, _token = _register(api, username=f"{_unique('ada')} <img src=x onerror=alert(1)>")

    status, _headers, raw = _fetch(api, _author_path(author))

    assert status == 200  # AC-rss-014/1
    channel = _channel_of(raw)
    description = channel.findtext("description") or ""
    assert "<" not in description  # AC-rss-014/2
    assert html.unescape(description) == f"{author} adlı yazarın son yazıları"  # AC-rss-014/3
    assert channel.findtext("title") == f"Conduit: {author}"  # AC-rss-014/4


def test_channel_texts_with_html_and_entity_tag(api, record_property):
    record_property("wi", "AC-rss-015")
    tag = "<b>gezi</b> &amp; not"
    _author, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    assert article["tagList"] == [tag], f"ön koşul: etiket değişti ({article['tagList']})"

    status, _headers, raw = _fetch(api, _tag_path(tag))

    assert status == 200  # AC-rss-015/1
    channel = _channel_of(raw)
    description = channel.findtext("description") or ""
    assert "<" not in description  # AC-rss-015/2
    assert html.unescape(description) == f"{tag} etiketli son yazılar"  # AC-rss-015/3
    assert channel.findtext("title") == f"Conduit: {tag}"  # AC-rss-015/4


def test_channel_description_keeps_quotes(api, record_property):
    record_property("wi", "AC-rss-016")
    tag = "Ankara'da \"kış\""
    _author, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    assert article["tagList"] == [tag], f"ön koşul: etiket değişti ({article['tagList']})"

    channel = _channel(api, _tag_path(tag))

    assert channel.findtext("description") == f"{tag} etiketli son yazılar"  # AC-rss-016/1
