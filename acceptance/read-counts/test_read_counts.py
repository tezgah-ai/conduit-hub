"""read-counts capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve `readerId` değerleri her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import uuid
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
ARTICLE_FORBIDDEN = {"errors": {"article": ["forbidden"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
READER_BLANK = {"errors": {"readerId": ["can't be blank"]}}
READER_INVALID = {"errors": {"readerId": ["is invalid"]}}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _reader_id():
    return uuid.uuid4().hex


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
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_article(api):
    """-> (yazar, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token)


def _reads_path(slug):
    return f"/api/articles/{slug}/reads"


def _record_read(api, slug, token=None, reader_id=None):
    """Ön koşul olarak okuma kaydeder."""
    body = None if reader_id is None else {"readerId": reader_id}
    status, response = api.post(_reads_path(slug), body, token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {response})"


def _reads(api, author_token, slug):
    """Yazarın `GET /api/articles/:slug/reads` cevabının gövdesi."""
    status, body = api.get(_reads_path(slug), token=author_token)
    assert status == 200, f"GET {_reads_path(slug)} başarısız ({status}, {body})"
    return body


def _read_count(api, author_token, slug):
    return _reads(api, author_token, slug)["readCount"]


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _load_and_wait_for_read(page, slug, load):
    """`load` ile sayfayı yükler, okuma bildiriminin cevabını en çok 5 saniye bekler.

    -> gelen bildirim cevaplarının status listesi. Bildirim gelmezse liste boştur.
    """
    statuses = []

    def collect(response):
        if response.request.method == "POST" and urlsplit(response.url).path.endswith(_reads_path(slug)):
            statuses.append(response.status)

    page.on("response", collect)
    load()
    for _ in range(50):
        if statuses:
            break
        page.wait_for_timeout(100)
    page.wait_for_load_state("networkidle")
    page.remove_listener("response", collect)
    return statuses


def _read_count_element(page):
    return page.locator(".article-meta .read-count").first


def _article_title(page, article):
    return page.locator(".article-page").get_by_text(article["title"], exact=True).first


# Okumanın kaydedilmesi


def test_logged_in_reader_is_counted(api, record_property):
    record_property("wi", "AC-read-counts-001")
    _, author_token, article = _published_article(api)
    _, reader_token = _register(api)
    status, _body = api.post(_reads_path(article["slug"]), token=reader_token)
    assert status == 204  # AC-read-counts-001/1
    assert _reads(api, author_token, article["slug"]) == {"readCount": 1}  # AC-read-counts-001/2


def test_anonymous_readers_are_counted_separately(api, record_property):
    record_property("wi", "AC-read-counts-002")
    _, author_token, article = _published_article(api)
    _record_read(api, article["slug"], reader_id=_reader_id())
    _record_read(api, article["slug"], reader_id=_reader_id())
    assert _reads(api, author_token, article["slug"]) == {"readCount": 2}  # AC-read-counts-002/1


def test_same_reader_is_counted_once(api, record_property):
    record_property("wi", "AC-read-counts-003")
    _, author_token, article = _published_article(api)
    _, reader_token = _register(api)
    reader_id = _reader_id()
    path = _reads_path(article["slug"])
    _record_read(api, article["slug"], token=reader_token)
    _record_read(api, article["slug"], reader_id=reader_id)
    user_status, _body = api.post(path, token=reader_token)
    anonymous_status, _body = api.post(path, {"readerId": reader_id})
    assert (user_status, anonymous_status) == (204, 204)  # AC-read-counts-003/1
    assert _read_count(api, author_token, article["slug"]) == 2  # AC-read-counts-003/2


def test_authors_own_read_is_not_counted(api, record_property):
    record_property("wi", "AC-read-counts-004")
    _, author_token, article = _published_article(api)
    status, _body = api.post(_reads_path(article["slug"]), {"readerId": _reader_id()}, token=author_token)
    assert status == 204  # AC-read-counts-004/1
    assert _read_count(api, author_token, article["slug"]) == 0  # AC-read-counts-004/2


def test_fetching_article_is_not_counted(api, record_property):
    record_property("wi", "AC-read-counts-005")
    _, author_token, article = _published_article(api)
    _, reader_token = _register(api)
    status, body = api.get(f"/api/articles/{article['slug']}", token=reader_token)
    assert status == 200, f"ön koşul: makale okunamadı ({status}, {body})"
    assert _read_count(api, author_token, article["slug"]) == 0  # AC-read-counts-005/1


# Okuyucu kimliğinin doğrulanması


def test_missing_reader_id(api, record_property):
    record_property("wi", "AC-read-counts-006")
    _, author_token, article = _published_article(api)
    status, body = api.post(_reads_path(article["slug"]))
    assert status == 422  # AC-read-counts-006/1
    assert body == READER_BLANK  # AC-read-counts-006/2
    assert _read_count(api, author_token, article["slug"]) == 0  # AC-read-counts-006/3


def test_too_long_reader_id(api, record_property):
    record_property("wi", "AC-read-counts-007")
    _, _, article = _published_article(api)
    status, body = api.post(_reads_path(article["slug"]), {"readerId": "a" * 65})
    assert status == 422  # AC-read-counts-007/1
    assert body == READER_INVALID  # AC-read-counts-007/2


# Okunamayan makaleye okuma


def test_read_of_missing_article(api, record_property):
    record_property("wi", "AC-read-counts-008")
    status, body = api.post(_reads_path("no-such-article"), {"readerId": _reader_id()})
    assert status == 404  # AC-read-counts-008/1
    assert body == ARTICLE_NOT_FOUND  # AC-read-counts-008/2


def test_read_of_draft(api, record_property):
    record_property("wi", "AC-read-counts-009")
    _, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    status, body = api.post(_reads_path(draft["slug"]), {"readerId": _reader_id()})
    assert status == 404  # AC-read-counts-009/1
    assert body == ARTICLE_NOT_FOUND  # AC-read-counts-009/2


# Okuyucu sayısı yalnızca yazara açıktır


def test_non_author_cannot_get_read_count(api, record_property):
    record_property("wi", "AC-read-counts-010")
    _, _, article = _published_article(api)
    _, other_token = _register(api)
    status, body = api.get(_reads_path(article["slug"]), token=other_token)
    assert status == 403  # AC-read-counts-010/1
    assert body == ARTICLE_FORBIDDEN  # AC-read-counts-010/2


def test_read_count_requires_token(api, record_property):
    record_property("wi", "AC-read-counts-011")
    _, _, article = _published_article(api)
    status, body = api.get(_reads_path(article["slug"]))
    assert status == 401  # AC-read-counts-011/1
    assert body == TOKEN_MISSING  # AC-read-counts-011/2


# Silinen hesabın okumaları


def test_deleted_readers_read_is_removed(api, record_property):
    record_property("wi", "AC-read-counts-012")
    _, author_token, article = _published_article(api)
    _, reader_token = _register(api)
    _record_read(api, article["slug"], token=reader_token)
    assert _read_count(api, author_token, article["slug"]) == 1, "ön koşul: okuma sayılmadı"
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, reader_token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _read_count(api, author_token, article["slug"]) == 0  # AC-read-counts-012/1


# Makale sayfasında okumanın bildirilmesi


def test_anonymous_visitor_is_counted_once(page, api, record_property):
    record_property("wi", "AC-read-counts-013")
    _, author_token, article = _published_article(api)
    slug = article["slug"]
    _load_and_wait_for_read(page, slug, lambda: page.goto(f"/article/{slug}"))
    expect(_article_title(page, article)).to_be_visible()
    _load_and_wait_for_read(page, slug, page.reload)
    assert _read_count(api, author_token, slug) == 1  # AC-read-counts-013/1


def test_logged_in_reader_is_counted_by_account(page, api, record_property):
    record_property("wi", "AC-read-counts-014")
    _, author_token, article = _published_article(api)
    username, token = _register(api)
    slug = article["slug"]
    statuses = _load_and_wait_for_read(page, slug, lambda: _open_as(page, username, token, f"/article/{slug}"))
    # Kontrol adımı: web okumayı bildirmediyse aşağıdaki API isteği tek başına sayıyı 1 yapardı.
    assert statuses, "ön koşul: makale sayfası okumayı bildirmedi"
    _record_read(api, slug, token=token)
    assert _read_count(api, author_token, slug) == 1  # AC-read-counts-014/1


# Makale sayfasında okuyucu sayısı


def test_author_sees_read_count(page, api, record_property):
    record_property("wi", "AC-read-counts-015")
    author, author_token, article = _published_article(api)
    _, reader_token = _register(api)
    _record_read(api, article["slug"], token=reader_token)
    _record_read(api, article["slug"], reader_id=_reader_id())
    _open_as(page, author, author_token, f"/article/{article['slug']}")
    expect(_read_count_element(page)).to_have_text("2 okuyucu")  # AC-read-counts-015/1


def test_author_sees_single_reader(page, api, record_property):
    record_property("wi", "AC-read-counts-016")
    author, author_token, article = _published_article(api)
    _record_read(api, article["slug"], reader_id=_reader_id())
    _open_as(page, author, author_token, f"/article/{article['slug']}")
    expect(_read_count_element(page)).to_have_text("1 okuyucu")  # AC-read-counts-016/1


def test_non_author_sees_no_read_count(page, api, record_property):
    record_property("wi", "AC-read-counts-017")
    author, author_token, article = _published_article(api)
    username, token = _register(api)
    path = f"/article/{article['slug']}"
    # Kontrol adımı: öğe yazara görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, author, author_token, path)
    expect(_read_count_element(page)).to_be_visible()
    _open_as(page, username, token, path)
    expect(_article_title(page, article)).to_be_visible()
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(page.locator(".read-count")).to_have_count(0)  # AC-read-counts-017/1


def test_author_sees_zero_readers(page, api, record_property):
    record_property("wi", "AC-read-counts-018")
    author, author_token, article = _published_article(api)
    _open_as(page, author, author_token, f"/article/{article['slug']}")
    expect(_read_count_element(page)).to_have_text("0 okuyucu")  # AC-read-counts-018/1
