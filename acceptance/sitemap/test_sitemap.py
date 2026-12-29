"""sitemap capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz. Site haritasında başka
testlerin yazıları da bulunabileceği için yalnızca testin kendi yazılarının adresleri aranır.
`api` fixture'ı yalnızca JSON gövde döndürdüğü için XML / metin cevabı ve header'lar aynı adresten ham olarak okunur.
"""
import time
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

PASSWORD = "jakejake"
FAR_FUTURE = "2099-01-15T12:30:00Z"
SOON_SECONDS = 8
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
SITEMAP_PATH = "/sitemap.xml"
ROBOTS_PATH = "/robots.txt"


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


def _delete_article(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _utc_date(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).date().isoformat()


# Site haritası yardımcıları


def _fetch(api, path, token=None):
    """-> (status, header'lar, ham gövde)"""
    headers = {} if token is None else {"Authorization": f"Token {token}"}
    req = urllib.request.Request(api.base_url + path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def _article_url(api, article):
    return f"{api.base_url}/article/{article['slug']}"


def _parse(raw):
    """Gövdenin kök öğesi; gövde geçerli XML değilse `None`."""
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        return None


def _locs(raw):
    """Site haritasındaki bütün `loc` değerleri; gövde bir `urlset` değilse test başarısız olur."""
    root = _parse(raw)
    assert root is not None and root.tag == f"{NS}urlset", f"gövde site haritası değil ({raw[:200]!r})"
    return [url.findtext(f"{NS}loc") for url in root.findall(f"{NS}url")]


def _sitemap_locs(api):
    """Oturum açmadan site haritasını ister, 200 bekler -> `loc` değerleri."""
    status, _headers, raw = _fetch(api, SITEMAP_PATH)
    assert status == 200, f"GET {SITEMAP_PATH} başarısız ({status}, {raw[:200]!r})"
    return _locs(raw)


# Site haritası adresi


def test_published_articles_are_listed(api, record_property):
    record_property("wi", "AC-sitemap-001")
    _first_author, first_token = _register(api)
    _second_author, second_token = _register(api)
    articles = [_create_article(api, first_token), _create_article(api, second_token)]
    expected_locs = [_article_url(api, article) for article in articles]

    status, headers, raw = _fetch(api, SITEMAP_PATH)

    assert status == 200  # AC-sitemap-001/1
    assert headers.get("Content-Type", "").startswith("application/xml")  # AC-sitemap-001/2
    root = _parse(raw)
    assert root is not None and root.tag == f"{NS}urlset"  # AC-sitemap-001/3
    entries = [(url.findtext(f"{NS}loc"), url.findtext(f"{NS}lastmod")) for url in root.findall(f"{NS}url")]
    listed = [loc for loc, _lastmod in entries]
    assert [listed.count(loc) for loc in expected_locs] == [1, 1]  # AC-sitemap-001/4
    lastmods = dict(entries)
    assert [lastmods[loc] for loc in expected_locs] == [_utc_date(article["updatedAt"]) for article in articles]  # AC-sitemap-001/5


def test_retitled_article_is_listed_with_new_slug(api, record_property):
    record_property("wi", "AC-sitemap-002")
    _author, token = _register(api)
    article = _create_article(api, token)
    assert _article_url(api, article) in _sitemap_locs(api), "ön koşul: yazı site haritasında görülmedi"
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"title": _unique("Yeni")}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    renamed = body["article"]
    assert renamed["slug"] != article["slug"], f"ön koşul: `slug` değişmedi ({renamed['slug']})"

    locs = _sitemap_locs(api)

    assert _article_url(api, renamed) in locs  # AC-sitemap-002/1
    assert _article_url(api, article) not in locs  # AC-sitemap-002/2


def test_more_than_twenty_articles_are_listed(api, record_property):
    record_property("wi", "AC-sitemap-003")
    _author, token = _register(api)
    articles = [_create_article(api, token) for _ in range(21)]

    locs = _sitemap_locs(api)

    assert {_article_url(api, article) for article in articles} <= set(locs)  # AC-sitemap-003/1


# Site haritasında görünmeyen yazılar


def test_draft_scheduled_and_deleted_are_not_listed(api, record_property):
    record_property("wi", "AC-sitemap-004")
    _author, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    scheduled = _create_article(api, token, publishAt=FAR_FUTURE)
    assert scheduled.get("draft") is True, f"ön koşul: makale zamanlanmadı ({scheduled})"
    deleted = _create_article(api, token)
    _delete_article(api, token, deleted["slug"])
    hidden = {_article_url(api, article) for article in (draft, scheduled, deleted)}

    status, _headers, raw = _fetch(api, SITEMAP_PATH, token=token)

    assert status == 200  # AC-sitemap-004/1
    assert hidden.isdisjoint(_locs(raw))  # AC-sitemap-004/2


def test_due_article_is_listed(api, record_property):
    record_property("wi", "AC-sitemap-005")
    _author, token = _register(api)
    publish_at = datetime.now(timezone.utc) + timedelta(seconds=SOON_SECONDS)
    article = _create_article(api, token, publishAt=publish_at.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert article.get("draft") is True, f"ön koşul: makale zamanlanmadı ({article})"
    time.sleep(SOON_SECONDS + 2)

    locs = _sitemap_locs(api)

    assert _article_url(api, article) in locs  # AC-sitemap-005/1


def test_restored_article_is_listed(api, record_property):
    record_property("wi", "AC-sitemap-006")
    _author, token = _register(api)
    article = _create_article(api, token)
    _delete_article(api, token, article["slug"])
    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    restored = body["article"]

    locs = _sitemap_locs(api)

    assert _article_url(api, restored) in locs  # AC-sitemap-006/1


# Site haritasının arama motorlarına bildirilmesi


def test_robots_txt_points_to_sitemap(api, record_property):
    record_property("wi", "AC-sitemap-007")

    status, headers, raw = _fetch(api, ROBOTS_PATH)

    assert status == 200  # AC-sitemap-007/1
    assert headers.get("Content-Type", "").startswith("text/plain")  # AC-sitemap-007/2
    lines = [line.strip() for line in raw.decode("utf-8").splitlines()]
    assert "User-agent: *" in lines  # AC-sitemap-007/3
    assert f"Sitemap: {api.base_url}/sitemap.xml" in lines  # AC-sitemap-007/4
    rules = [line.split("#", 1)[0].partition(":") for line in lines]
    blocked = [value.strip() for field, _, value in rules if field.strip().lower() == "disallow" and value.strip()]
    assert blocked == []  # AC-sitemap-007/5
