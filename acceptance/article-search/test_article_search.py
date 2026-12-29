"""article-search capability acceptance test'leri (black-box).

Kullanıcılar ve aranan kelimeler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import parse_qs, quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
EMPTY_RESULT = {"articles": [], "articlesCount": 0}
TOO_LONG = {"errors": {"q": ["is too long (maximum is 100 characters)"]}}


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _word(prefix="kelime"):
    """Küçük harfli, URL'de kodlanması gerekmeyen benzersiz tek kelime."""
    return f"{prefix}{uuid.uuid4().hex[:12]}"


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


def _search(api, query, token=None):
    path = f"/api/articles?{query}"
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _slugs(articles):
    return [article["slug"] for article in articles]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _search_input(page):
    return page.locator('.search-form input[name="q"]')


def _global_feed(page):
    return page.locator(".feed-toggle").get_by_role("link", name="Genel Akış")


def _open_with_token(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


# Makalelerde metin araması


def test_search_title_description_and_body(api, record_property):
    record_property("wi", "AC-article-search-001")
    u = _word()
    _, token = _register(api)
    a = _create_article(api, token, title=f"Baslik {u}")
    b = _create_article(api, token, description=f"Ozet {u}")
    c = _create_article(api, token, body=f"Govde {u}")
    _create_article(api, token)
    status, body = api.get(f"/api/articles?q={u}")
    assert status == 200  # AC-article-search-001/1
    assert _slugs(body["articles"]) == _slugs([c, b, a])  # AC-article-search-001/2
    assert body["articlesCount"] == 3  # AC-article-search-001/3


def test_search_matches_part_of_tag(api, record_property):
    record_property("wi", "AC-article-search-002")
    u = _word()
    _, token = _register(api)
    tagged = _create_article(api, token, tagList=[f"x{u}y"])
    _create_article(api, token)
    body = _search(api, f"q={u}")
    assert _slugs(body["articles"]) == [tagged["slug"]]  # AC-article-search-002/1


def test_search_ignores_case(api, record_property):
    record_property("wi", "AC-article-search-003")
    u = _word()
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {u}")
    # Daha yeni ve eşleşmeyen makale: süzülmemiş liste bu satırı geçemesin.
    _create_article(api, token)
    body = _search(api, f"q={u.upper()}")
    assert _slugs(body["articles"]) == [article["slug"]]  # AC-article-search-003/1


def test_search_requires_all_words(api, record_property):
    record_property("wi", "AC-article-search-004")
    u1, u2 = _word("bir"), _word("iki")
    _, token = _register(api)
    a = _create_article(api, token, title=f"Baslik {u1}", body=f"Govde {u2}")
    _create_article(api, token, title=f"Baslik {u1}")
    body = _search(api, f"q={quote(f'{u2} {u1}', safe='')}")
    assert _slugs(body["articles"]) == [a["slug"]]  # AC-article-search-004/1
    assert body["articlesCount"] == 1  # AC-article-search-004/2


def test_search_treats_special_characters_as_text(api, record_property):
    record_property("wi", "AC-article-search-005")
    username, token = _register(api)
    a = _create_article(api, token, title=f"{_unique('Makale')} 50%_")
    _create_article(api, token, title=f"{_unique('Makale')} 50ab")
    body = _search(api, f"author={username}&q={quote('50%_', safe='')}")
    assert _slugs(body["articles"]) == [a["slug"]]  # AC-article-search-005/1


def test_search_does_not_return_drafts(api, record_property):
    record_property("wi", "AC-article-search-006")
    u = _word()
    _, token = _register(api)
    draft = _create_article(api, token, title=f"Taslak {u}", draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    # Başka yazarın yayımlanmış, eşleşmeyen makalesi: süzülmemiş liste boş olmasın.
    _, other_token = _register(api)
    _create_article(api, other_token)
    body = _search(api, f"q={u}", token=token)
    assert body == EMPTY_RESULT  # AC-article-search-006/1


# Aramanın süzgeç ve sayfalamayla kullanımı


def test_search_with_author_filter_and_pagination(api, record_property):
    record_property("wi", "AC-article-search-007")
    u = _word()
    username, token = _register(api)
    _, other_token = _register(api)
    a = _create_article(api, token, title=f"A {u}")
    _create_article(api, token, title=f"B {u}")
    _create_article(api, other_token, title=f"C {u}")
    # İlk kullanıcının eşleşmeyen en yeni makalesi: `q` uygulanmadan beklenen sonuç çıkmasın.
    _create_article(api, token)
    body = _search(api, f"q={u}&author={username}&limit=1&offset=1")
    assert _slugs(body["articles"]) == [a["slug"]]  # AC-article-search-007/1
    assert body["articlesCount"] == 2  # AC-article-search-007/2


# Arama metninin sınırları


def test_blank_search_does_not_filter(api, record_property):
    record_property("wi", "AC-article-search-008")
    username, token = _register(api)
    _create_article(api, token)
    _create_article(api, token)
    # Kontrol adımı: `q` hiç tanınmıyorsa aşağıdaki satır boş yere geçerdi.
    control = _search(api, f"author={username}&q={_word('nomatch')}")
    assert control["articlesCount"] == 0, f"kontrol: `q` listeyi süzmüyor ({control['articlesCount']})"
    body = _search(api, f"author={username}&q=%20%20%20")
    assert body["articlesCount"] == 2  # AC-article-search-008/1


def test_search_length_limit(api, record_property):
    record_property("wi", "AC-article-search-009")
    status, body = api.get(f"/api/articles?q={'a' * 101}")
    assert status == 422  # AC-article-search-009/1
    assert body == TOO_LONG  # AC-article-search-009/2
    assert api.get(f"/api/articles?q={'a' * 100}")[0] == 200  # AC-article-search-009/3


def test_search_with_nul_character(api, record_property):
    record_property("wi", "AC-article-search-010")
    _, token = _register(api)
    # Süzülmemiş liste boş olmasın.
    _create_article(api, token)
    status, body = api.get("/api/articles?q=%00")
    assert status == 200  # AC-article-search-010/1
    assert body == EMPTY_RESULT  # AC-article-search-010/2


# Ana sayfada arama kutusu


def test_typing_shows_results(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-011")
    u = _word()
    _, token = _register(api)
    wanted = _create_article(api, token, title=f"Baslik {u}")
    _create_article(api, token)
    page.goto("/")
    _search_input(page).press_sequentially(u)
    expect(_cards(page)).to_have_text(_card_texts([wanted]))  # AC-article-search-011/1
    expect(page).to_have_url(_url(base_url, f"/?q={u}"))  # AC-article-search-011/2
    expect(_global_feed(page)).to_have_class(ACTIVE)  # AC-article-search-011/3
    expect(_search_input(page)).to_have_attribute("maxlength", "100")  # AC-article-search-011/4


def test_clearing_input_restores_list(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-012")
    query = _unique("no-match")
    _, token = _register(api)
    _create_article(api, token)
    page.goto(f"/?q={query}")
    expect(_search_input(page)).to_have_value(query)
    _search_input(page).fill("")
    expect(page).to_have_url(_url(base_url, "/"))  # AC-article-search-012/1
    expect(_cards(page).first).to_be_visible()  # AC-article-search-012/2


def test_search_address_opens_results(page, api, record_property):
    record_property("wi", "AC-article-search-013")
    u = _word()
    _, token = _register(api)
    wanted = _create_article(api, token, title=f"Baslik {u}")
    _create_article(api, token)
    page.goto(f"/?q={u}")
    expect(_search_input(page)).to_have_value(u)  # AC-article-search-013/1
    expect(_cards(page)).to_have_text(_card_texts([wanted]))  # AC-article-search-013/2


def test_search_without_results(page, record_property):
    record_property("wi", "AC-article-search-014")
    query = _unique("no-match")
    page.goto("/")
    _search_input(page).fill(query)
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-article-search-014/1
    expect(_cards(page)).to_have_count(0)  # AC-article-search-014/2


def test_search_from_your_feed(page, api, record_property):
    record_property("wi", "AC-article-search-015")
    u = _word()
    _, author_token = _register(api)
    article = _create_article(api, author_token, title=f"Baslik {u}")
    _, token = _register(api)
    _open_with_token(page, token, "/?feed=following")
    your_feed = page.locator(".feed-toggle").get_by_role("link", name="Akışım")
    expect(your_feed).to_have_class(ACTIVE)
    _search_input(page).fill(u)
    expect(_card(page, article)).to_be_visible()  # AC-article-search-015/1
    expect(_global_feed(page)).to_have_class(ACTIVE)  # AC-article-search-015/2


def test_global_feed_link_clears_search(page, base_url, record_property):
    record_property("wi", "AC-article-search-016")
    query = _unique("no-match")
    page.goto(f"/?q={query}")
    expect(_search_input(page)).to_have_value(query)
    _global_feed(page).click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-article-search-016/1
    expect(_search_input(page)).to_have_value("")  # AC-article-search-016/2


# Arama sonuçlarında sayfalama


def test_pagination_keeps_search(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-017")
    u = _word()
    _, token = _register(api)
    oldest = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    for _ in range(50):
        _create_article(api, token, title=f"{_unique('Makale')} {u}")
    page.goto(f"/?q={u}")
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, f"/?q={u}&page=2"))  # AC-article-search-017/1
    expect(_cards(page)).to_have_text(_card_texts([oldest]))  # AC-article-search-017/2


def test_changing_search_returns_to_first_page(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-018")
    u, v = _word("ilk"), _word("yeni")
    _, token = _register(api)
    oldest = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    for _ in range(49):
        _create_article(api, token, title=f"{_unique('Makale')} {u}")
    newest = _create_article(api, token, title=f"{_unique('Makale')} {u} {v}")
    page.goto(f"/?q={u}&page=2")
    # İkinci sayfa yüklenmeden kutu değiştirilmesin.
    expect(_card(page, oldest)).to_be_visible()
    _search_input(page).fill(v)
    expect(page).to_have_url(_url(base_url, f"/?q={v}"))  # AC-article-search-018/1
    expect(_card(page, newest)).to_be_visible()  # AC-article-search-018/2


# Makale listesinde tarih aralığı


def _favorite(api, article):
    """Makaleyi yeni bir kullanıcıyla bir kez favoriler."""
    _, token = _register(api)
    status, body = api.post(f"/api/articles/{article['slug']}/favorite", token=token)
    assert status == 200, f"ön koşul: favorileme başarısız ({status}, {body})"


def _favorited_older_pair(api, u):
    """`u` içeren A ve B'yi sırayla yayımlar, yalnızca A'yı bir kez favoriler -> (A, B)."""
    _, token = _register(api)
    a = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    b = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    _favorite(api, a)
    return a, b


def test_new_articles_are_in_every_period(api, record_property):
    record_property("wi", "AC-article-search-019")
    username, token = _register(api)
    _create_article(api, token)
    _create_article(api, token)
    responses = [api.get(f"/api/articles?author={username}&period={period}") for period in ("week", "month", "year")]
    assert [status for status, _ in responses] == [200, 200, 200]  # AC-article-search-019/1
    assert [body["articlesCount"] for _, body in responses] == [2, 2, 2]  # AC-article-search-019/2


def test_unknown_period_is_ignored(api, record_property):
    record_property("wi", "AC-article-search-020")
    username, token = _register(api)
    _create_article(api, token)
    _create_article(api, token)
    responses = [api.get(f"/api/articles?author={username}&period={period}") for period in ("abc", "")]
    assert [status for status, _ in responses] == [200, 200]  # AC-article-search-020/1
    assert [body["articlesCount"] for _, body in responses] == [2, 2]  # AC-article-search-020/2


def test_search_with_period_and_favorites_sort(api, record_property):
    record_property("wi", "AC-article-search-021")
    u = _word()
    a, _ = _favorited_older_pair(api, u)
    body = _search(api, f"q={u}&period=week&sort=favorites&limit=1")
    assert _slugs(body["articles"]) == [a["slug"]]  # AC-article-search-021/1
    assert body["articlesCount"] == 2  # AC-article-search-021/2


# Arama sonuçlarını daraltma ve sıralama seçimi


def _filters(page):
    return page.locator(".search-filters")


def _period_select(page):
    return page.locator('.search-filters select[name="period"]')


def _sort_select(page):
    return page.locator('.search-filters select[name="sort"]')


def _selected(select):
    return select.locator("option:checked")


def _is_week_list_request(request):
    url = urlsplit(request.url)
    return (
        request.method == "GET"
        and url.path.endswith("/api/articles")
        and parse_qs(url.query).get("period") == ["week"]
    )


def test_filters_are_shown_only_while_searching(page, api, record_property):
    record_property("wi", "AC-article-search-022")
    u = _word()
    _, token = _register(api)
    _create_article(api, token, title=f"Baslik {u}")
    page.goto("/")
    expect(_cards(page).first).to_be_visible()
    expect(_filters(page)).to_have_count(0)
    _search_input(page).press_sequentially(u)
    expect(_selected(_period_select(page))).to_have_text("Tüm zamanlar")  # AC-article-search-022/1
    expect(_selected(_sort_select(page))).to_have_text("En yeni")  # AC-article-search-022/2


def test_selecting_period(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-023")
    u = _word()
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {u}")
    page.goto(f"/?q={u}")
    expect(_card(page, article)).to_be_visible()
    with page.expect_request(_is_week_list_request) as week_request:
        _period_select(page).select_option(label="Son bir hafta")
    expect(page).to_have_url(_url(base_url, f"/?q={u}&period=week"))  # AC-article-search-023/1
    assert _is_week_list_request(week_request.value)  # AC-article-search-023/2
    # Eski listenin kartı sayılmasın: süzülmüş isteğin cevabı beklenir.
    week_request.value.response()
    expect(_card(page, article)).to_be_visible()  # AC-article-search-023/3


def test_sorting_by_favorites(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-024")
    u = _word()
    a, b = _favorited_older_pair(api, u)
    page.goto(f"/?q={u}")
    expect(_cards(page)).to_have_text(_card_texts([b, a]))
    _sort_select(page).select_option(label="En çok beğenilen")
    expect(page).to_have_url(_url(base_url, f"/?q={u}&sort=favorites"))  # AC-article-search-024/1
    expect(_cards(page)).to_have_text(_card_texts([a, b]))  # AC-article-search-024/2


# Arama seçimlerinin adreste saklanması


def test_shared_address_shows_same_results(page, api, record_property):
    record_property("wi", "AC-article-search-025")
    u = _word()
    a, b = _favorited_older_pair(api, u)
    page.goto(f"/?q={u}&period=month&sort=favorites")
    page.reload()
    expect(_selected(_period_select(page))).to_have_text("Son bir ay")  # AC-article-search-025/1
    expect(_selected(_sort_select(page))).to_have_text("En çok beğenilen")  # AC-article-search-025/2
    expect(_cards(page)).to_have_text(_card_texts([a, b]))  # AC-article-search-025/3


def test_returning_to_defaults_removes_parameters(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-026")
    u = _word()
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {u}")
    page.goto(f"/?q={u}&period=week&sort=favorites")
    expect(_card(page, article)).to_be_visible()
    _period_select(page).select_option(label="Tüm zamanlar")
    _sort_select(page).select_option(label="En yeni")
    expect(page).to_have_url(_url(base_url, f"/?q={u}"))  # AC-article-search-026/1


def test_pagination_keeps_selection(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-027")
    u = _word()
    _, token = _register(api)
    oldest = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    second_oldest = _create_article(api, token, title=f"{_unique('Makale')} {u}")
    for _ in range(49):
        _create_article(api, token, title=f"{_unique('Makale')} {u}")
    _favorite(api, oldest)
    page.goto(f"/?q={u}&sort=favorites")
    # Beğeni sırasındaki ilk sayfa yüklenmeden sayfa değiştirilmesin.
    expect(_card(page, oldest)).to_be_visible()
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, f"/?q={u}&sort=favorites&page=2"))  # AC-article-search-027/1
    expect(_cards(page)).to_have_text(_card_texts([second_oldest]))  # AC-article-search-027/2


def test_changing_selection_returns_to_first_page(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-028")
    u = _word()
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {u}")
    page.goto(f"/?q={u}&page=2")
    _sort_select(page).select_option(label="En çok beğenilen")
    expect(page).to_have_url(_url(base_url, f"/?q={u}&sort=favorites"))  # AC-article-search-028/1
    expect(_card(page, article)).to_be_visible()  # AC-article-search-028/2


def test_changing_search_text_keeps_selection(page, api, base_url, record_property):
    record_property("wi", "AC-article-search-029")
    v = _word("yeni")
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {v}")
    query = _unique("no-match")
    page.goto(f"/?q={query}&sort=favorites")
    expect(_search_input(page)).to_have_value(query)
    _search_input(page).fill(v)
    expect(page).to_have_url(_url(base_url, f"/?q={v}&sort=favorites"))  # AC-article-search-029/1
    expect(_card(page, article)).to_be_visible()  # AC-article-search-029/2


def test_clearing_search_removes_selection(page, base_url, record_property):
    record_property("wi", "AC-article-search-030")
    query = _unique("no-match")
    page.goto(f"/?q={query}&period=week&sort=favorites")
    expect(_search_input(page)).to_have_value(query)
    _search_input(page).fill("")
    expect(page).to_have_url(_url(base_url, "/"))  # AC-article-search-030/1
    expect(_filters(page)).to_have_count(0)  # AC-article-search-030/2


def test_unknown_values_in_address(page, api, record_property):
    record_property("wi", "AC-article-search-031")
    u = _word()
    _, token = _register(api)
    article = _create_article(api, token, title=f"Baslik {u}")
    page.goto(f"/?q={u}&period=abc&sort=abc")
    expect(_selected(_period_select(page))).to_have_text("Tüm zamanlar")  # AC-article-search-031/1
    expect(_selected(_sort_select(page))).to_have_text("En yeni")  # AC-article-search-031/2
    expect(_card(page, article)).to_be_visible()  # AC-article-search-031/3
