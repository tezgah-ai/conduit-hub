"""article-pinning capability acceptance test'leri (black-box).

Kullanıcılar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
`A`, `B`, `C` başlıklı makaleler her zaman yeni bir yazara aittir.
"""
import re
import time
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
PIN_BUTTON = re.compile(r"Makaleyi Sabitle\s*$")
UNPIN_BUTTON = re.compile(r"Sabitlemeyi Kaldır\s*$")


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
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _pin_path(slug):
    return f"/api/articles/{slug}/pin"


def _pin(api, token, slug):
    """Ön koşul olarak sabitler."""
    status, body = api.post(_pin_path(slug), token=token)
    assert status == 200, f"ön koşul: makale sabitlenemedi ({status}, {body})"


def _article(api, slug):
    """`Authorization` header'ı olmadan okunan makale."""
    status, body = api.get(f"/api/articles/{slug}")
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _list(api, query):
    status, body = api.get(f"/api/articles?{query}")
    assert status == 200, f"liste okunamadı ({status}, {body})"
    return body


def _titles(articles):
    return [article["title"] for article in articles]


def _abc_with_pinned_a(api):
    """Yeni yazar sırayla `A`, `B`, `C` yayımlar ve `A` makalesini sabitler -> username."""
    username, token = _register(api)
    first = _create_article(api, token, title="A")
    _create_article(api, token, title="B")
    _create_article(api, token, title="C")
    _pin(api, token, first["slug"])
    return username


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _pin_button(page):
    return page.get_by_role("button", name=PIN_BUTTON)


def _unpin_button(page):
    return page.get_by_role("button", name=UNPIN_BUTTON)


def _open_menu(page):
    page.get_by_role("button", name="Diğer işlemler").click()


def _click_and_wait(page, button, slug, method):
    """Düğmeye basar ve sabitleme isteğinin cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith(_pin_path(slug)) and r.request.method == method):
        button.click()


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


# Makale sabitleme ve kaldırma


def test_pin_article(api, record_property):
    record_property("wi", "AC-article-pinning-001")
    _, token = _register(api)
    before = _create_article(api, token)
    time.sleep(1.1)  # `updatedAt` yanlışlıkla yenilenirse fark görünsün
    status, body = api.post(_pin_path(before["slug"]), token=token)
    assert status == 200  # AC-article-pinning-001/1
    assert body["article"].get("pinned") is True  # AC-article-pinning-001/2
    assert body["article"]["updatedAt"] == before["updatedAt"]  # AC-article-pinning-001/3
    assert _article(api, before["slug"]).get("pinned") is True  # AC-article-pinning-001/4


def test_new_pin_replaces_old_one(api, record_property):
    record_property("wi", "AC-article-pinning-002")
    _, token = _register(api)
    first = _create_article(api, token, title="A")
    second = _create_article(api, token, title="B")
    _pin(api, token, first["slug"])
    status, body = api.post(_pin_path(second["slug"]), token=token)
    assert status == 200, f"sabitleme başarısız ({status}, {body})"
    assert _article(api, second["slug"]).get("pinned") is True  # AC-article-pinning-002/1
    assert _article(api, first["slug"]).get("pinned") is False  # AC-article-pinning-002/2


def test_unpin_article(api, record_property):
    record_property("wi", "AC-article-pinning-003")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _pin(api, token, slug)
    status, body = api.delete(_pin_path(slug), token=token)
    assert status == 200  # AC-article-pinning-003/1
    assert body["article"].get("pinned") is False  # AC-article-pinning-003/2
    assert _article(api, slug).get("pinned") is False  # AC-article-pinning-003/3


def test_pin_pinned_article_again(api, record_property):
    record_property("wi", "AC-article-pinning-004")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _pin(api, token, slug)
    status, body = api.post(_pin_path(slug), token=token)
    assert status == 200  # AC-article-pinning-004/1
    assert body["article"].get("pinned") is True  # AC-article-pinning-004/2


def test_unpin_not_pinned_article(api, record_property):
    record_property("wi", "AC-article-pinning-005")
    _, token = _register(api)
    first = _create_article(api, token, title="A")
    second = _create_article(api, token, title="B")
    _pin(api, token, first["slug"])
    status, body = api.delete(_pin_path(second["slug"]), token=token)
    assert status == 200  # AC-article-pinning-005/1
    assert body["article"].get("pinned") is False  # AC-article-pinning-005/2
    assert _article(api, first["slug"]).get("pinned") is True  # AC-article-pinning-005/3


# Sabitleme isteği kontrolleri


def test_pin_someone_elses_article(api, record_property):
    record_property("wi", "AC-article-pinning-006")
    _, author_token = _register(api)
    _, other_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    status, body = api.post(_pin_path(slug), token=other_token)
    assert status == 403  # AC-article-pinning-006/1
    assert body == {"errors": {"article": ["forbidden"]}}  # AC-article-pinning-006/2
    assert _article(api, slug).get("pinned") is False  # AC-article-pinning-006/3


def test_unpin_someone_elses_article(api, record_property):
    record_property("wi", "AC-article-pinning-007")
    _, author_token = _register(api)
    _, other_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _pin(api, author_token, slug)
    status, _ = api.delete(_pin_path(slug), token=other_token)
    assert status == 403  # AC-article-pinning-007/1
    assert _article(api, slug).get("pinned") is True  # AC-article-pinning-007/2


def test_pin_without_token(api, record_property):
    record_property("wi", "AC-article-pinning-008")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    status, body = api.post(_pin_path(slug))
    assert status == 401  # AC-article-pinning-008/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-article-pinning-008/2


def test_pin_draft(api, record_property):
    record_property("wi", "AC-article-pinning-009")
    _, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    status, body = api.post(_pin_path(draft["slug"]), token=token)
    assert status == 404  # AC-article-pinning-009/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-article-pinning-009/2


# Listede sabit makaleyi öne alma


def test_pinned_article_is_listed_first(api, record_property):
    record_property("wi", "AC-article-pinning-010")
    username = _abc_with_pinned_a(api)
    body = _list(api, f"author={username}&pinnedFirst=true")
    assert _titles(body["articles"]) == ["A", "C", "B"]  # AC-article-pinning-010/1
    assert body["articlesCount"] == 3  # AC-article-pinning-010/2
    assert body["articles"][0].get("pinned") is True  # AC-article-pinning-010/3


def test_pagination_applies_to_pinned_order(api, record_property):
    record_property("wi", "AC-article-pinning-011")
    username = _abc_with_pinned_a(api)
    body = _list(api, f"author={username}&pinnedFirst=true&limit=2&offset=1")
    assert _titles(body["articles"]) == ["C", "B"]  # AC-article-pinning-011/1


def test_order_is_unchanged_without_parameter(api, record_property):
    record_property("wi", "AC-article-pinning-012")
    username = _abc_with_pinned_a(api)
    body = _list(api, f"author={username}")
    assert _titles(body["articles"]) == ["C", "B", "A"]  # AC-article-pinning-012/1


def test_pinned_article_is_deleted(api, record_property):
    record_property("wi", "AC-article-pinning-013")
    username, token = _register(api)
    first = _create_article(api, token, title="A")
    _create_article(api, token, title="B")
    _pin(api, token, first["slug"])
    status, body = api.delete(f"/api/articles/{first['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.get(f"/api/articles?author={username}&pinnedFirst=true")
    assert status == 200  # AC-article-pinning-013/1
    assert _titles(body["articles"]) == ["B"]  # AC-article-pinning-013/2


# Makale sayfasında sabitleme düğmesi


def test_author_pins_from_article_page(page, api, record_property):
    record_property("wi", "AC-article-pinning-014")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _open_as(page, username, token, f"/article/{slug}")
    _open_menu(page)
    _click_and_wait(page, _pin_button(page).first, slug, "POST")
    _open_menu(page)
    expect(_unpin_button(page).first).to_be_visible()  # AC-article-pinning-014/1
    page.reload()
    _open_menu(page)
    expect(_unpin_button(page).first).to_be_visible()  # AC-article-pinning-014/2


def test_author_unpins_from_article_page(page, api, record_property):
    record_property("wi", "AC-article-pinning-015")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _pin(api, token, slug)
    _open_as(page, username, token, f"/article/{slug}")
    _open_menu(page)
    _click_and_wait(page, _unpin_button(page).first, slug, "DELETE")
    _open_menu(page)
    expect(_pin_button(page).first).to_be_visible()  # AC-article-pinning-015/1
    assert _article(api, slug).get("pinned") is False  # AC-article-pinning-015/2


def test_non_author_sees_no_pin_button(page, api, record_property):
    record_property("wi", "AC-article-pinning-016")
    author, author_token = _register(api)
    username, token = _register(api)
    article = _create_article(api, author_token)
    _pin(api, author_token, article["slug"])
    path = f"/article/{article['slug']}"
    # Kontrol adımı: düğme yazara görünür; yoksa "bulunmaz" satırları boş yere geçerdi.
    _open_as(page, author, author_token, path)
    _open_menu(page)
    expect(_unpin_button(page).first).to_be_visible()
    _open_as(page, username, token, path)
    expect(page.locator(".article-page").get_by_text(article["title"], exact=True).first).to_be_visible()
    # "Bulunmaz" satırlarından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(_pin_button(page)).to_have_count(0)  # AC-article-pinning-016/1
    expect(_unpin_button(page)).to_have_count(0)  # AC-article-pinning-016/2


def test_pin_request_fails(page, api, record_property):
    record_property("wi", "AC-article-pinning-017")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]
    page.route(f"**{_pin_path(slug)}", lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/article/{slug}")
    _open_menu(page)
    _click_and_wait(page, _pin_button(page).first, slug, "POST")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-article-pinning-017/1
    _open_menu(page)
    expect(_pin_button(page).first).to_be_visible()  # AC-article-pinning-017/2


# Profilde sabit makale


def test_visitor_sees_pinned_article_on_top(page, api, record_property):
    record_property("wi", "AC-article-pinning-018")
    author, token = _register(api)
    first = _create_article(api, token)
    second = _create_article(api, token)
    _pin(api, token, first["slug"])
    page.goto(f"/profile/{author}")
    expect(_cards(page).first).to_contain_text(first["title"])  # AC-article-pinning-018/1
    expect(_card(page, first).get_by_text("Sabitlendi", exact=True)).to_be_visible()  # AC-article-pinning-018/2
    # Kontrol adımı: `B` kartı yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(_card(page, second)).to_be_visible()
    expect(_card(page, second).get_by_text("Sabitlendi", exact=True)).to_have_count(0)  # AC-article-pinning-018/3


def test_tag_page_has_no_pinned_mark(page, api, record_property):
    record_property("wi", "AC-article-pinning-019")
    tag = _unique("t")
    _, token = _register(api)
    first = _create_article(api, token, tagList=[tag])
    second = _create_article(api, token, tagList=[tag])
    _pin(api, token, first["slug"])
    page.goto(f"/tag/{tag}")
    expect(_cards(page).first).to_contain_text(second["title"])  # AC-article-pinning-019/1
    # Kontrol adımı: sabit makalenin kartı da yüklenmiş olmalı.
    expect(_card(page, first)).to_be_visible()
    expect(page.get_by_text("Sabitlendi", exact=True)).to_have_count(0)  # AC-article-pinning-019/2
