"""favorites capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
PRIMARY = re.compile(r"(^|\s)btn-primary(\s|$)")
OUTLINE = re.compile(r"(^|\s)btn-outline-primary(\s|$)")
FAVORITE_URL = re.compile(r"/api/articles/[^/?]+/favorite$")
# İki metin birbirini içermez.
FAVORITE_NAME = re.compile(r"Favorilere Ekle")
UNFAVORITE_NAME = re.compile(r"Favorilerden Çıkar")
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}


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


def _new_article(api, **overrides):
    """Yeni bir yazarın makalesi."""
    _, token = _register(api)
    return _create_article(api, token, **overrides)


def _favorite_path(slug):
    return f"/api/articles/{slug}/favorite"


def _favorite(api, token, slug):
    """Ön koşul olarak favoriye ekler -> Article."""
    status, body = api.post(_favorite_path(slug), token=token)
    assert status == 200, f"ön koşul: favoriye eklenemedi ({status}, {body})"
    return body["article"]


def _read(api, slug, token=None):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _list(api, query, token=None):
    status, body = api.get(f"/api/articles?{query}", token=token)
    assert status == 200, f"GET /api/articles?{query} başarısız ({status}, {body})"
    return body


def _by_slug(articles):
    return {article["slug"]: article for article in articles}


def _titles(articles):
    return [article["title"] for article in articles]


def _slugs(articles):
    return [article["slug"] for article in articles]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_as(page, username, token, path):
    """Oturumlu kullanıcı olarak adresi açar ve oturum yüklenene kadar bekler."""
    _open_with_token(page, token, path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _mark_page(page):
    """Sayfa yenilenirse kaybolan bir işaret bırakır."""
    page.evaluate("() => { window.__noReload = 1 }")


def _page_mark(page):
    return page.evaluate("() => window.__noReload")


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


def _card_button(page, article):
    return _card(page, article).locator("button.btn-primary, button.btn-outline-primary")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _count(number):
    """Düğme metninde tek başına duran sayı."""
    return re.compile(rf"(?<!\d){number}(?!\d)")


def _favorite_button(page):
    return page.locator(".article-page").get_by_role("button", name=FAVORITE_NAME)


def _unfavorite_button(page):
    return page.locator(".article-page").get_by_role("button", name=UNFAVORITE_NAME)


def _click_and_wait(page, button, method):
    """Düğmeye basar ve favori isteğinin cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: FAVORITE_URL.search(r.url) is not None and r.request.method == method):
        button.click()


def _page_item(page, number):
    return page.locator(".page-item").filter(has_text=re.compile(rf"^\s*{number}\s*$"))


# Favoriye ekleme ve çıkarma


def test_favorite_article(api, record_property):
    record_property("wi", "AC-favorites-001")
    article = _new_article(api)
    _, token = _register(api)
    status, body = api.post(_favorite_path(article["slug"]), token=token)
    assert status == 200  # AC-favorites-001/1
    result = body["article"]
    assert result["slug"] == article["slug"]  # AC-favorites-001/2
    assert result["body"] == article["body"]  # AC-favorites-001/3
    assert result["favorited"] is True  # AC-favorites-001/4
    assert result["favoritesCount"] == 1  # AC-favorites-001/5
    assert result["updatedAt"] == article["updatedAt"]  # AC-favorites-001/6


def test_favorite_twice(api, record_property):
    record_property("wi", "AC-favorites-002")
    article = _new_article(api)
    _, token = _register(api)
    assert _favorite(api, token, article["slug"])["favoritesCount"] == 1, "ön koşul: sayı 1 olmalı"
    status, body = api.post(_favorite_path(article["slug"]), token=token)
    assert status == 200  # AC-favorites-002/1
    assert body["article"]["favorited"] is True  # AC-favorites-002/2
    assert body["article"]["favoritesCount"] == 1  # AC-favorites-002/3


def test_unfavorite_article(api, record_property):
    record_property("wi", "AC-favorites-003")
    article = _new_article(api)
    _, token = _register(api)
    _favorite(api, token, article["slug"])
    status, body = api.delete(_favorite_path(article["slug"]), token=token)
    assert status == 200  # AC-favorites-003/1
    assert body["article"]["favorited"] is False  # AC-favorites-003/2
    assert body["article"]["favoritesCount"] == 0  # AC-favorites-003/3


def test_unfavorite_article_favorited_only_by_other(api, record_property):
    record_property("wi", "AC-favorites-004")
    article = _new_article(api)
    _, other_token = _register(api)
    _, token = _register(api)
    _favorite(api, other_token, article["slug"])
    status, body = api.delete(_favorite_path(article["slug"]), token=token)
    assert status == 200  # AC-favorites-004/1
    assert body["article"]["favorited"] is False  # AC-favorites-004/2
    assert body["article"]["favoritesCount"] == 1  # AC-favorites-004/3


def test_author_favorites_own_article(api, record_property):
    record_property("wi", "AC-favorites-005")
    _, token = _register(api)
    article = _create_article(api, token)
    status, body = api.post(_favorite_path(article["slug"]), token=token)
    assert status == 200  # AC-favorites-005/1
    assert body["article"]["favorited"] is True  # AC-favorites-005/2
    assert body["article"]["favoritesCount"] == 1  # AC-favorites-005/3


# Favori isteği kontrolleri


def test_favorite_without_token(api, record_property):
    record_property("wi", "AC-favorites-006")
    article = _new_article(api)
    status, body = api.post(_favorite_path(article["slug"]))
    assert status == 401  # AC-favorites-006/1
    assert body == TOKEN_MISSING  # AC-favorites-006/2
    assert _read(api, article["slug"])["favoritesCount"] == 0  # AC-favorites-006/3


def test_unfavorite_without_token(api, record_property):
    record_property("wi", "AC-favorites-007")
    article = _new_article(api)
    _, token = _register(api)
    _favorite(api, token, article["slug"])
    status, body = api.delete(_favorite_path(article["slug"]))
    assert status == 401  # AC-favorites-007/1
    assert body == TOKEN_MISSING  # AC-favorites-007/2
    assert _read(api, article["slug"])["favoritesCount"] == 1  # AC-favorites-007/3


def test_favorite_with_invalid_token(api, record_property):
    record_property("wi", "AC-favorites-008")
    article = _new_article(api)
    status, body = api.post(_favorite_path(article["slug"]), token=INVALID_TOKEN)
    assert status == 401  # AC-favorites-008/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-favorites-008/2


def test_favorite_missing_article(api, record_property):
    record_property("wi", "AC-favorites-009")
    _, token = _register(api)
    status, body = api.post(_favorite_path("no-such-article"), token=token)
    assert status == 404  # AC-favorites-009/1
    assert body == ARTICLE_NOT_FOUND  # AC-favorites-009/2


def test_unfavorite_missing_article(api, record_property):
    record_property("wi", "AC-favorites-010")
    _, token = _register(api)
    status, body = api.delete(_favorite_path("no-such-article"), token=token)
    assert status == 404  # AC-favorites-010/1
    assert body == ARTICLE_NOT_FOUND  # AC-favorites-010/2


def test_token_is_checked_before_article(api, record_property):
    record_property("wi", "AC-favorites-011")
    status, _body = api.post(_favorite_path("no-such-article"))
    assert status == 401  # AC-favorites-011/1


# Makale cevaplarında favori alanları


def test_count_includes_all_users(api, record_property):
    record_property("wi", "AC-favorites-012")
    article = _new_article(api)
    _, first_token = _register(api)
    _, second_token = _register(api)
    _favorite(api, first_token, article["slug"])
    status, body = api.post(_favorite_path(article["slug"]), token=second_token)
    assert status == 200, f"favoriye eklenemedi ({status}, {body})"
    assert body["article"]["favoritesCount"] == 2  # AC-favorites-012/1
    assert body["article"]["favorited"] is True  # AC-favorites-012/2


def test_favorited_depends_on_requesting_user(api, record_property):
    record_property("wi", "AC-favorites-013")
    article = _new_article(api)
    _, first_token = _register(api)
    _, second_token = _register(api)
    _favorite(api, first_token, article["slug"])
    result = _read(api, article["slug"], second_token)
    assert result["favorited"] is False  # AC-favorites-013/1
    assert result["favoritesCount"] == 1  # AC-favorites-013/2


def test_single_and_list_responses_agree(api, record_property):
    record_property("wi", "AC-favorites-014")
    tag = _unique("t")
    _, author_token = _register(api)
    favorited = _create_article(api, author_token, tagList=[tag])
    other = _create_article(api, author_token, tagList=[tag])
    _, token = _register(api)
    _favorite(api, token, favorited["slug"])
    listed = _by_slug(_list(api, f"tag={tag}", token)["articles"])
    single = _read(api, favorited["slug"], token)
    both = (listed[favorited["slug"]], single)
    assert [article["favorited"] for article in both] == [True, True]  # AC-favorites-014/1
    assert [article["favoritesCount"] for article in both] == [1, 1]  # AC-favorites-014/2
    assert listed[other["slug"]]["favorited"] is False  # AC-favorites-014/3
    assert listed[other["slug"]]["favoritesCount"] == 0  # AC-favorites-014/4


def test_read_without_valid_token(api, record_property):
    record_property("wi", "AC-favorites-015")
    article = _new_article(api)
    _, token = _register(api)
    _favorite(api, token, article["slug"])
    path = f"/api/articles/{article['slug']}"
    responses = [api.get(path), api.get(path, token=INVALID_TOKEN)]
    assert [status for status, _ in responses] == [200, 200]  # AC-favorites-015/1
    assert [body["article"]["favorited"] for _, body in responses] == [False, False]  # AC-favorites-015/2
    assert [body["article"]["favoritesCount"] for _, body in responses] == [1, 1]  # AC-favorites-015/3


def test_update_response_has_favorite_fields(api, record_property):
    record_property("wi", "AC-favorites-016")
    _, token = _register(api)
    article = _create_article(api, token)
    _favorite(api, token, article["slug"])
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200, f"güncelleme başarısız ({status}, {body})"
    assert body["article"]["favorited"] is True  # AC-favorites-016/1
    assert body["article"]["favoritesCount"] == 1  # AC-favorites-016/2


def test_delete_favorited_article(api, record_property):
    record_property("wi", "AC-favorites-017")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _favorite(api, token, article["slug"])
    status, _body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204  # AC-favorites-017/1
    assert _list(api, f"favorited={username}")["articlesCount"] == 0  # AC-favorites-017/2


# Kullanıcının favorilerini listeleme


def test_favorite_list_is_newest_article_first(api, record_property):
    record_property("wi", "AC-favorites-018")
    _, author_token = _register(api)
    a, b, _c = [_create_article(api, author_token, title=title) for title in ("A", "B", "C")]
    username, token = _register(api)
    _favorite(api, token, b["slug"])
    _favorite(api, token, a["slug"])
    status, body = api.get(f"/api/articles?favorited={username}")
    assert status == 200  # AC-favorites-018/1
    assert _titles(body["articles"]) == ["B", "A"]  # AC-favorites-018/2
    assert body["articlesCount"] == 2  # AC-favorites-018/3
    assert [article["favorited"] for article in body["articles"]] == [False, False]  # AC-favorites-018/4
    assert [article["favoritesCount"] for article in body["articles"]] == [1, 1]  # AC-favorites-018/5


def test_favorited_in_list_depends_on_requesting_user(api, record_property):
    record_property("wi", "AC-favorites-019")
    _, author_token = _register(api)
    a = _create_article(api, author_token, title="A")
    b = _create_article(api, author_token, title="B")
    first, first_token = _register(api)
    _, second_token = _register(api)
    _favorite(api, first_token, a["slug"])
    _favorite(api, first_token, b["slug"])
    _favorite(api, second_token, a["slug"])
    listed = _by_slug(_list(api, f"favorited={first}", second_token)["articles"])
    assert listed[a["slug"]]["favorited"] is True  # AC-favorites-019/1
    assert listed[b["slug"]]["favorited"] is False  # AC-favorites-019/2


def test_favorite_list_of_user_without_favorites_or_missing_user(api, record_property):
    record_property("wi", "AC-favorites-020")
    # Süzülmemiş liste boş olmasın diye en az bir makale yayımlanır.
    _new_article(api)
    username, _ = _register(api)
    responses = [api.get(f"/api/articles?favorited={name}") for name in (username, _unique("nobody"))]
    empty = {"articles": [], "articlesCount": 0}
    assert [status for status, _ in responses] == [200, 200]  # AC-favorites-020/1
    assert [body for _, body in responses] == [empty, empty]  # AC-favorites-020/2


def test_favorited_and_author_filters(api, record_property):
    record_property("wi", "AC-favorites-021")
    first_author, first_author_token = _register(api)
    _, second_author_token = _register(api)
    wanted = _create_article(api, first_author_token)
    other = _create_article(api, second_author_token)
    username, token = _register(api)
    _favorite(api, token, wanted["slug"])
    _favorite(api, token, other["slug"])
    body = _list(api, f"favorited={username}&author={first_author}")
    assert _slugs(body["articles"]) == [wanted["slug"]]  # AC-favorites-021/1
    assert body["articlesCount"] == 1  # AC-favorites-021/2


def test_favorite_list_is_paginated(api, record_property):
    record_property("wi", "AC-favorites-022")
    _, author_token = _register(api)
    a, b, c = [_create_article(api, author_token, title=title) for title in ("A", "B", "C")]
    username, token = _register(api)
    for article in (b, c, a):
        _favorite(api, token, article["slug"])
    body = _list(api, f"favorited={username}&limit=1&offset=1")
    assert _titles(body["articles"]) == ["B"]  # AC-favorites-022/1
    assert body["articlesCount"] == 3  # AC-favorites-022/2


# Makale kartında favori düğmesi


def test_favorite_from_card(page, api, record_property):
    record_property("wi", "AC-favorites-023")
    tag = _unique("t")
    article = _new_article(api, tagList=[tag])
    username, token = _register(api)
    _open_as(page, username, token, f"/tag/{tag}")
    button = _card_button(page, article)
    expect(button).to_have_class(OUTLINE)
    _mark_page(page)
    _click_and_wait(page, button, "POST")
    expect(button).to_have_class(PRIMARY)  # AC-favorites-023/1
    expect(button).to_have_text(_count(1))  # AC-favorites-023/2
    assert _page_mark(page) == 1, "sayfa yenilendi"
    page.reload()
    expect(button).to_have_class(PRIMARY)  # AC-favorites-023/3


def test_unfavorite_from_card(page, api, record_property):
    record_property("wi", "AC-favorites-024")
    tag = _unique("t")
    article = _new_article(api, tagList=[tag])
    username, token = _register(api)
    _favorite(api, token, article["slug"])
    _open_as(page, username, token, f"/tag/{tag}")
    button = _card_button(page, article)
    expect(button).to_have_class(PRIMARY)
    _mark_page(page)
    _click_and_wait(page, button, "DELETE")
    expect(button).to_have_class(OUTLINE)  # AC-favorites-024/1
    expect(button).to_have_text(_count(0))  # AC-favorites-024/2
    assert _page_mark(page) == 1, "sayfa yenilendi"
    assert _read(api, article["slug"], token)["favorited"] is False  # AC-favorites-024/3


def test_visitor_favorite_on_card_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-favorites-025")
    tag = _unique("t")
    article = _new_article(api, tagList=[tag])
    page.goto(f"/tag/{tag}")
    button = _card_button(page, article)
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-favorites-025/1


def test_favorite_request_fails_on_card(page, api, record_property):
    record_property("wi", "AC-favorites-026")
    tag = _unique("t")
    article = _new_article(api, tagList=[tag])
    username, token = _register(api)
    page.route(FAVORITE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/tag/{tag}")
    button = _card_button(page, article)
    expect(button).to_have_class(OUTLINE)
    button.click()
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-favorites-026/1
    expect(button).to_have_class(OUTLINE)  # AC-favorites-026/2
    expect(button).to_have_text(_count(0))  # AC-favorites-026/3


# Makale sayfasında favori düğmesi


def test_favorite_from_article_page(page, api, record_property):
    record_property("wi", "AC-favorites-027")
    article = _new_article(api)
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    button = _favorite_button(page).first
    expect(button).to_be_visible()
    _mark_page(page)
    _click_and_wait(page, button, "POST")
    changed = _unfavorite_button(page).first
    expect(changed).to_be_visible()  # AC-favorites-027/1
    expect(changed).to_have_class(PRIMARY)  # AC-favorites-027/2
    expect(changed).to_have_text(_count(1))  # AC-favorites-027/3
    assert _page_mark(page) == 1, "sayfa yenilendi"
    page.reload()
    expect(_unfavorite_button(page).first).to_be_visible()  # AC-favorites-027/4


def test_unfavorite_from_article_page(page, api, record_property):
    record_property("wi", "AC-favorites-028")
    article = _new_article(api)
    username, token = _register(api)
    _favorite(api, token, article["slug"])
    _open_as(page, username, token, f"/article/{article['slug']}")
    button = _unfavorite_button(page).first
    expect(button).to_be_visible()
    _mark_page(page)
    _click_and_wait(page, button, "DELETE")
    changed = _favorite_button(page).first
    expect(changed).to_be_visible()  # AC-favorites-028/1
    expect(changed).to_have_class(OUTLINE)  # AC-favorites-028/2
    expect(changed).to_have_text(_count(0))  # AC-favorites-028/3
    assert _page_mark(page) == 1, "sayfa yenilendi"


def test_visitor_favorite_on_article_page_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-favorites-029")
    article = _new_article(api)
    page.goto(f"/article/{article['slug']}")
    button = _favorite_button(page).first
    expect(button).to_be_visible()
    button.click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-favorites-029/1


# Yazara favori düğmesi gösterilmemesi


def test_author_sees_no_favorite_button(page, api, record_property):
    record_property("wi", "AC-favorites-030")
    author, token = _register(api)
    article = _create_article(api, token)
    path = f"/article/{article['slug']}"
    # Kontrol adımı: düğme ziyaretçiye görünür; yoksa "düğme bulunmaz" satırları boş yere geçerdi.
    page.goto(path)
    expect(_favorite_button(page).first).to_be_visible()
    _open_as(page, author, token, path)
    # Kontrol adımı: yazara özel link görünene kadar beklenir.
    expect(page.get_by_role("link", name="Makaleyi Düzenle").first).to_be_visible()
    expect(page.get_by_role("button", name=FAVORITE_NAME)).to_have_count(0)  # AC-favorites-030/1
    expect(page.get_by_role("button", name=UNFAVORITE_NAME)).to_have_count(0)  # AC-favorites-030/2


# Profilde favori makaleler


def test_favorites_tab_on_profile(page, api, base_url, record_property):
    record_property("wi", "AC-favorites-031")
    username, token = _register(api)
    _create_article(api, token)
    favorited = _new_article(api)
    _favorite(api, token, favorited["slug"])
    page.goto(f"/profile/{username}")
    profile = page.locator(".profile-page")
    favorites_tab = profile.get_by_role("link", name="Favori Makaleler")
    favorites_tab.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/favorites"))  # AC-favorites-031/1
    expect(favorites_tab).to_have_class(ACTIVE)  # AC-favorites-031/2
    expect(profile.get_by_role("link", name="Makaleler", exact=True)).not_to_have_class(ACTIVE)  # AC-favorites-031/3
    user_info = page.locator(".user-info")
    expect(user_info.get_by_text(username, exact=True).first).to_be_visible()  # AC-favorites-031/4
    expect(_cards(page)).to_have_text(_card_texts([favorited]))  # AC-favorites-031/5


def test_favorites_page_without_favorites(page, api, record_property):
    record_property("wi", "AC-favorites-032")
    username, _ = _register(api)
    page.goto(f"/profile/{username}/favorites")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-favorites-032/1
    expect(_cards(page)).to_have_count(0)  # AC-favorites-032/2


def test_favorites_page_of_missing_user(page, record_property):
    record_property("wi", "AC-favorites-033")
    page.goto(f"/profile/{_unique('nobody')}/favorites")
    expect(page.get_by_text("Profil bulunamadı")).to_be_visible()  # AC-favorites-033/1


def test_favorites_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-favorites-034")
    _, author_token = _register(api)
    articles = [_create_article(api, author_token) for _ in range(21)]
    username, token = _register(api)
    # En eski makale en son favorilenir: sıra favoriye ekleme zamanına değil `createdAt` değerine göredir.
    for article in reversed(articles):
        _favorite(api, token, article["slug"])
    page.goto(f"/profile/{username}/favorites")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/favorites?page=2"))  # AC-favorites-034/1
    expect(_cards(page)).to_have_text(_card_texts([articles[0]]))  # AC-favorites-034/2
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-favorites-034/3


# Karttaki favori düğmesinde kalp

# Simgenin çizim verisi.
_SHAPE_JS = """
svg => [...svg.querySelectorAll('path, polygon, polyline, use')]
    .map(el => el.getAttribute('d') ?? el.getAttribute('points') ?? el.getAttribute('href'))
"""

# Simgenin ekran görüntüsünde orta piksel ile köşe (zemin) pikseli arasındaki renk farkı.
_CENTER_DIFFERENCE_JS = """
async data => {
    const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
    const image = await createImageBitmap(new Blob([bytes], { type: 'image/png' }));
    const context = new OffscreenCanvas(image.width, image.height).getContext('2d');
    context.drawImage(image, 0, 0);
    const pixel = (x, y) => Array.from(context.getImageData(x, y, 1, 1).data).slice(0, 3);
    const corner = pixel(0, 0);
    const center = pixel(Math.floor(image.width / 2), Math.floor(image.height / 2));
    return corner.reduce((sum, value, index) => sum + Math.abs(value - center[index]), 0);
}
"""


def _article_page_heart(page, article, button_of):
    """Makale sayfasındaki favori düğmesinin simgesinin çizim verisi; sayfa ayrı bir sekmede açılır."""
    other = page.context.new_page()
    try:
        other.goto(f"/article/{article['slug']}")
        icon = button_of(other).first.locator("svg").first
        expect(icon).to_be_visible()
        return icon.evaluate(_SHAPE_JS)
    finally:
        other.close()


def _card_heart(page, button):
    """Karttaki düğmede görünen -> (simgenin çizim verisi, "boş" ya da "dolu", yazı)."""
    text = button.inner_text().strip()
    icon = button.locator("svg:visible")
    if icon.count() != 1:
        return None, None, text
    data = base64.b64encode(icon.screenshot()).decode("ascii")
    filled = page.evaluate(_CENTER_DIFFERENCE_JS, data) > 60
    return icon.evaluate(_SHAPE_JS), "dolu" if filled else "boş", text


def _wait_card_heart(page, button, expected):
    """Renk geçişleri için: beklenen görünüm oluşana kadar en çok 5 sn okur."""
    seen = _card_heart(page, button)
    for _ in range(50):
        if seen == expected:
            break
        page.wait_for_timeout(100)
        seen = _card_heart(page, button)
    return seen


def test_card_shows_heart_next_to_count(page, api, record_property):
    record_property("wi", "AC-favorites-035")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    _, other_token = _register(api)
    _favorite(api, other_token, article["slug"])
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{author}")
    button = _card_button(page, article)
    expect(button).to_be_visible()
    page.wait_for_load_state("networkidle")
    empty = _article_page_heart(page, article, _favorite_button)
    assert empty, "ön koşul: makale sayfasındaki düğmede kalp simgesi okunamadı"
    before = _wait_card_heart(page, button, (empty, "boş", "1"))
    assert before == (empty, "boş", "1")  # AC-favorites-035/1
    expect(button).to_have_accessible_name("Favorilere Ekle (1)")  # AC-favorites-035/2
    _click_and_wait(page, button, "POST")
    expect(button).to_have_class(PRIMARY)
    full = _article_page_heart(page, article, _unfavorite_button)
    after = _wait_card_heart(page, button, (full, "dolu", "2"))
    assert after == (full, "dolu", "2")  # AC-favorites-035/3
    expect(button).to_have_accessible_name("Favorilerden Çıkar (2)")  # AC-favorites-035/4


# Karttaki favori düğmesinin genişliği


def _card_favorite_buttons(cards):
    return cards.get_by_role("button", name=re.compile(r"Favorilere Ekle|Favorilerden Çıkar"))


def _button_sizes(buttons):
    """Her düğmenin ekrandaki (genişlik, yükseklik) değeri."""
    return buttons.evaluate_all(
        "elements => elements.map(e => e.getBoundingClientRect()).map(r => [r.width, r.height])"
    )


def _narrow(sizes):
    """Genişliği yüksekliğinden küçük olan düğmeler (0.01 px: kayan nokta payı)."""
    return [(where, width, height) for where, width, height in sizes if width < height - 0.01]


def _short(sizes):
    return [(where, width, height) for where, width, height in sizes if height < 43.99]


def test_card_favorite_button_is_not_narrow_on_home_page(page, api, record_property):
    record_property("wi", "AC-favorites-036")
    article = _new_article(api)
    sizes = []
    for width in (360, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        page.goto("/")
        expect(_card_favorite_buttons(_card(page, article))).to_be_visible()
        page.wait_for_load_state("networkidle")
        buttons = _card_favorite_buttons(_cards(page))
        sizes += [(width, *size) for size in _button_sizes(buttons)]
    assert _narrow(sizes) == []  # AC-favorites-036/1
    assert _short(sizes) == []  # AC-favorites-036/2


def test_card_favorite_button_is_not_narrow_on_profile_and_reading_list(page, api, record_property):
    record_property("wi", "AC-favorites-037")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    status, body = api.post(f"/api/articles/{article['slug']}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"
    # Oturum geniş ekranda açılır; dar ekranda menü kullanıcı adını göstermeyebilir.
    _open_as(page, username, token, "/")
    sizes = []
    for path in (f"/profile/{author}", "/reading-list"):
        for width in (360, 1280):
            page.set_viewport_size({"width": width, "height": 800})
            page.goto(path)
            button = _card_favorite_buttons(_card(page, article))
            expect(button).to_be_visible()
            page.wait_for_load_state("networkidle")
            sizes += [((path, width), *size) for size in _button_sizes(button)]
    assert _narrow(sizes) == []  # AC-favorites-037/1
    assert _short(sizes) == []  # AC-favorites-037/2
