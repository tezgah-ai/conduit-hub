"""read-later capability acceptance test'leri (black-box).

Kullanıcılar ve başlıklar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
SAVE_BUTTON = re.compile(r"Sonra Oku\s*$")
REMOVE_BUTTON = re.compile(r"Okuma Listesinden Çıkar\s*$")
LIST_LINK = re.compile(r"Okuma Listesi\s*$")
LIST_PATH = "/api/user/read-later"
EMPTY_LIST = {"articles": [], "articlesCount": 0}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}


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
    fields = {
        "title": _unique("Makale"),
        "description": _unique("Açıklama"),
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_article(api):
    """Yeni bir yazarın makalesi."""
    _, token = _register(api)
    return _create_article(api, token)


def _save_path(slug):
    return f"/api/articles/{slug}/read-later"


def _save(api, token, slug):
    """Ön koşul olarak okuma listesine ekler."""
    status, body = api.post(_save_path(slug), token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


def _read(api, slug, token=None):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _saved_list(api, token, query=""):
    path = LIST_PATH + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _titles(articles):
    return [article["title"] for article in articles]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _save_button(page):
    return page.locator(".article-page").get_by_role("button", name=SAVE_BUTTON)


def _remove_button(page):
    return page.locator(".article-page").get_by_role("button", name=REMOVE_BUTTON)


def _click_and_wait(page, button, slug, method):
    """Düğmeye basar ve okuma listesi isteğinin cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith(_save_path(slug)) and r.request.method == method):
        button.click()


def _list_link(page):
    return page.locator(".navbar").get_by_role("link", name=LIST_LINK)


def _cards(page):
    return page.locator(".article-preview")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


# Okuma listesine ekleme ve çıkarma


def test_save_article(api, record_property):
    record_property("wi", "AC-read-later-001")
    before = _new_article(api)
    _, token = _register(api)
    time.sleep(1.1)  # `updatedAt` yanlışlıkla yenilenirse fark görünsün
    status, body = api.post(_save_path(before["slug"]), token=token)
    assert status == 200  # AC-read-later-001/1
    result = body["article"]
    assert result.get("readLater") is True  # AC-read-later-001/2
    assert result["favorited"] is False  # AC-read-later-001/3
    assert result["favoritesCount"] == 0  # AC-read-later-001/4
    assert result["updatedAt"] == before["updatedAt"]  # AC-read-later-001/5
    assert _read(api, before["slug"], token).get("readLater") is True  # AC-read-later-001/6


def test_save_article_twice(api, record_property):
    record_property("wi", "AC-read-later-002")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _save(api, token, slug)
    status, body = api.post(_save_path(slug), token=token)
    assert status == 200  # AC-read-later-002/1
    assert body["article"].get("readLater") is True  # AC-read-later-002/2
    assert _saved_list(api, token)["articlesCount"] == 1  # AC-read-later-002/3


def test_remove_article(api, record_property):
    record_property("wi", "AC-read-later-003")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _save(api, token, slug)
    status, body = api.delete(_save_path(slug), token=token)
    assert status == 200  # AC-read-later-003/1
    assert body["article"].get("readLater") is False  # AC-read-later-003/2
    assert _saved_list(api, token)["articlesCount"] == 0  # AC-read-later-003/3


def test_remove_article_not_in_list(api, record_property):
    record_property("wi", "AC-read-later-004")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    status, body = api.delete(_save_path(slug), token=token)
    assert status == 200  # AC-read-later-004/1
    assert body["article"].get("readLater") is False  # AC-read-later-004/2


def test_save_sends_no_notification(api, record_property):
    record_property("wi", "AC-read-later-005")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    _save(api, token, slug)
    status, body = api.get("/api/notifications", token=author_token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    assert body["notificationsCount"] == 0  # AC-read-later-005/1


# Okuma listesi isteği kontrolleri


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-read-later-006")
    path = _save_path("no-such-article")
    responses = [api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401, 401]  # AC-read-later-006/1
    assert [body for _, body in responses] == [TOKEN_MISSING, TOKEN_MISSING]  # AC-read-later-006/2


def test_save_with_invalid_token(api, record_property):
    record_property("wi", "AC-read-later-007")
    slug = _new_article(api)["slug"]
    status, body = api.post(_save_path(slug), token=INVALID_TOKEN)
    assert status == 401  # AC-read-later-007/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-read-later-007/2


def test_save_missing_article_and_draft(api, record_property):
    record_property("wi", "AC-read-later-008")
    _, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    responses = [api.post(_save_path(slug), token=token) for slug in (draft["slug"], "no-such-article")]
    assert [status for status, _ in responses] == [404, 404]  # AC-read-later-008/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND, ARTICLE_NOT_FOUND]  # AC-read-later-008/2


# Okuma listesi kişiye özeldir


def test_others_cannot_see_saved_state(api, record_property):
    record_property("wi", "AC-read-later-009")
    slug = _new_article(api)["slug"]
    _, first_token = _register(api)
    _, second_token = _register(api)
    _save(api, first_token, slug)
    path = f"/api/articles/{slug}"
    responses = [api.get(path, token=second_token), api.get(path)]
    assert [status for status, _ in responses] == [200, 200]  # AC-read-later-009/1
    assert [body["article"].get("readLater") for _, body in responses] == [False, False]  # AC-read-later-009/2


def test_each_user_gets_own_list(api, record_property):
    record_property("wi", "AC-read-later-010")
    slug = _new_article(api)["slug"]
    _, first_token = _register(api)
    _save(api, first_token, slug)
    _, second_token = _register(api)
    status, body = api.get(LIST_PATH, token=second_token)
    assert status == 200  # AC-read-later-010/1
    assert body == EMPTY_LIST  # AC-read-later-010/2


def test_list_without_token(api, record_property):
    record_property("wi", "AC-read-later-011")
    status, body = api.get(LIST_PATH)
    assert status == 401  # AC-read-later-011/1
    assert body == TOKEN_MISSING  # AC-read-later-011/2


# Okuma listesini listeleme


def test_list_is_in_save_order(api, record_property):
    record_property("wi", "AC-read-later-012")
    _, author_token = _register(api)
    a, b, c = [_create_article(api, author_token, title=title) for title in ("A", "B", "C")]
    _, token = _register(api)
    for article in (b, c, a):
        _save(api, token, article["slug"])
    status, body = api.get(LIST_PATH, token=token)
    assert status == 200  # AC-read-later-012/1
    assert _titles(body["articles"]) == ["A", "C", "B"]  # AC-read-later-012/2
    assert body["articlesCount"] == 3  # AC-read-later-012/3
    assert [article.get("readLater") for article in body["articles"]] == [True, True, True]  # AC-read-later-012/4
    assert [article for article in body["articles"] if "body" in article] == []  # AC-read-later-012/5


def test_list_is_paginated(api, record_property):
    record_property("wi", "AC-read-later-013")
    _, author_token = _register(api)
    articles = [_create_article(api, author_token, title=title) for title in ("A", "B", "C")]
    _, token = _register(api)
    for article in articles:
        _save(api, token, article["slug"])
    body = _saved_list(api, token, "limit=1&offset=1")
    assert _titles(body["articles"]) == ["B"]  # AC-read-later-013/1
    assert body["articlesCount"] == 3  # AC-read-later-013/2


def test_list_with_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-read-later-014")
    _, token = _register(api)
    status, body = api.get(f"{LIST_PATH}?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-read-later-014/1
    assert body == {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}  # AC-read-later-014/2


def test_deleted_article_leaves_list(api, record_property):
    record_property("wi", "AC-read-later-015")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    _save(api, token, slug)
    status, body = api.delete(f"/api/articles/{slug}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.get(LIST_PATH, token=token)
    assert status == 200  # AC-read-later-015/1
    assert body == EMPTY_LIST  # AC-read-later-015/2


# Makale sayfasında okuma listesi düğmesi


def test_save_from_article_page(page, api, record_property):
    record_property("wi", "AC-read-later-016")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{slug}")
    _click_and_wait(page, _save_button(page).first, slug, "POST")
    expect(_remove_button(page).first).to_be_visible()  # AC-read-later-016/1
    page.reload()
    expect(_remove_button(page).first).to_be_visible()  # AC-read-later-016/2


def test_remove_from_article_page(page, api, record_property):
    record_property("wi", "AC-read-later-017")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    _save(api, token, slug)
    _open_as(page, username, token, f"/article/{slug}")
    _click_and_wait(page, _remove_button(page).first, slug, "DELETE")
    expect(_save_button(page).first).to_be_visible()  # AC-read-later-017/1
    assert _saved_list(api, token)["articlesCount"] == 0  # AC-read-later-017/2


def test_visitor_save_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-read-later-018")
    slug = _new_article(api)["slug"]
    page.goto(f"/article/{slug}")
    button = _save_button(page).first
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-read-later-018/1


def test_save_request_fails(page, api, record_property):
    record_property("wi", "AC-read-later-019")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    page.route(f"**{_save_path(slug)}", lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/article/{slug}")
    _click_and_wait(page, _save_button(page).first, slug, "POST")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-read-later-019/1
    expect(_save_button(page).first).to_be_visible()  # AC-read-later-019/2


def test_author_sees_no_save_button(page, api, record_property):
    record_property("wi", "AC-read-later-020")
    author, token = _register(api)
    slug = _create_article(api, token)["slug"]
    path = f"/article/{slug}"
    # Kontrol adımı: düğme ziyaretçiye görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    page.goto(path)
    expect(_save_button(page).first).to_be_visible()
    _open_as(page, author, token, path)
    # Kontrol adımı: yazara özel link görünene ve sayfanın istekleri bitene kadar beklenir.
    expect(page.get_by_role("link", name="Makaleyi Düzenle").first).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("button", name=SAVE_BUTTON)).to_have_count(0)  # AC-read-later-020/1


# Okuma listesi sayfası


def test_reading_list_from_navbar(page, api, base_url, record_property):
    record_property("wi", "AC-read-later-021")
    _, author_token = _register(api)
    a = _create_article(api, author_token, title=_unique("A"))
    b = _create_article(api, author_token, title=_unique("B"))
    username, token = _register(api)
    _save(api, token, a["slug"])
    _save(api, token, b["slug"])
    _open_as(page, username, token, "/")
    _list_link(page).click()
    expect(page).to_have_url(_url(base_url, "/reading-list"))  # AC-read-later-021/1
    expect(_cards(page)).to_have_text(_card_texts([b, a]))  # AC-read-later-021/2


def test_empty_reading_list(page, api, record_property):
    record_property("wi", "AC-read-later-022")
    username, token = _register(api)
    _open_as(page, username, token, "/reading-list")
    expect(page.locator(".empty-feed-message")).to_have_text("Okuma listeniz boş.")  # AC-read-later-022/1


def test_visitor_opens_reading_list(page, base_url, record_property):
    record_property("wi", "AC-read-later-023")
    page.goto("/reading-list")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-read-later-023/1
    expect(page.locator(".navbar")).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(_list_link(page)).to_have_count(0)  # AC-read-later-023/2


def test_reading_list_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-read-later-024")
    _, author_token = _register(api)
    articles = [_create_article(api, author_token) for _ in range(21)]
    username, token = _register(api)
    # En yeni makale ilk kaydedilir: sıra yayımlanma zamanına değil kaydetme zamanına göredir.
    for article in reversed(articles):
        _save(api, token, article["slug"])
    _open_as(page, username, token, "/reading-list")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(page).to_have_url(_url(base_url, "/reading-list?page=2"))  # AC-read-later-024/1
    expect(_cards(page)).to_have_text(_card_texts([articles[-1]]))  # AC-read-later-024/2
