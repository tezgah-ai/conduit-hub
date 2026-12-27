"""article-list capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import uuid
from urllib.parse import unquote_to_bytes
from xml.etree import ElementTree

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
ARTICLE_LIST_URL = re.compile(r"/api/articles(\?[^/]*)?$")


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


def _create_articles(api, token, count, **overrides):
    """Sırayla yayımlanmış `count` makale; ilk eleman en eskisidir."""
    return [_create_article(api, token, **overrides) for _ in range(count)]


def _list(api, query=""):
    path = "/api/articles" + (f"?{query}" if query else "")
    status, body = api.get(path)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _tags(api):
    status, body = api.get("/api/tags")
    assert status == 200, f"GET /api/tags başarısız ({status}, {body})"
    return body["tags"]


def _tags_with_counts(api, token=None):
    """-> (tags, tagCounts); `tagCounts` cevapta yoksa boş sözlük döner."""
    status, body = api.get("/api/tags", token=token)
    assert status == 200, f"GET /api/tags başarısız ({status}, {body})"
    return body["tags"], body.get("tagCounts") or {}


def _titles(articles):
    return [article["title"] for article in articles]


def _slugs(articles):
    return [article["slug"] for article in articles]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _page_item(page, number):
    return page.locator(".page-item").filter(has_text=_exact(str(number)))


def _click_page(page, number):
    page.locator(".pagination .page-item").get_by_text(str(number), exact=True).click()


# Makale listesi


def test_list_is_newest_first(api, record_property):
    record_property("wi", "AC-article-list-001")
    username, token = _register(api)
    _create_article(api, token, title="A")
    _create_article(api, token, title="B")
    status, body = api.get(f"/api/articles?author={username}")
    assert status == 200  # AC-article-list-001/1
    assert _titles(body["articles"]) == ["B", "A"]  # AC-article-list-001/2
    assert body["articlesCount"] == 2  # AC-article-list-001/3


def test_list_item_fields(api, record_property):
    record_property("wi", "AC-article-list-002")
    username, token = _register(api)
    slug = _create_article(api, token, tagList=["dragons", "training"])["slug"]
    item = _list(api, f"author={username}")["articles"][0]
    status, body = api.get(f"/api/articles/{slug}")
    assert status == 200, f"ön koşul: makale okunamadı ({status}, {body})"
    fields = ("slug", "title", "description", "tagList", "createdAt", "updatedAt", "favorited", "favoritesCount", "author")
    assert {f: item.get(f) for f in fields} == {f: body["article"][f] for f in fields}  # AC-article-list-002/1
    assert "body" not in item  # AC-article-list-002/2


def test_update_does_not_change_order(api, record_property):
    record_property("wi", "AC-article-list-003")
    username, token = _register(api)
    first = _create_article(api, token, title="A")
    _create_article(api, token, title="B")
    status, body = api.put(f"/api/articles/{first['slug']}", {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200, f"ön koşul: güncelleme başarısız ({status}, {body})"
    listed = _list(api, f"author={username}")
    assert _titles(listed["articles"]) == ["B", "A"]  # AC-article-list-003/1


def test_list_with_invalid_token(api, record_property):
    record_property("wi", "AC-article-list-004")
    status, _body = api.get("/api/articles", token=INVALID_TOKEN)
    assert status == 200  # AC-article-list-004/1


# Listede sayfalama


def test_default_limit_and_offset(api, record_property):
    record_property("wi", "AC-article-list-005")
    username, token = _register(api)
    created = _create_articles(api, token, 21)
    body = _list(api, f"author={username}")
    assert _slugs(body["articles"]) == _slugs(created[::-1][:20])  # AC-article-list-005/1
    assert body["articlesCount"] == 21  # AC-article-list-005/2


def test_limit_and_offset(api, record_property):
    record_property("wi", "AC-article-list-006")
    username, token = _register(api)
    for title in ("A", "B", "C"):
        _create_article(api, token, title=title)
    body = _list(api, f"author={username}&limit=1&offset=1")
    assert _titles(body["articles"]) == ["B"]  # AC-article-list-006/1
    assert body["articlesCount"] == 3  # AC-article-list-006/2


def test_offset_past_total_and_zero_limit(api, record_property):
    record_property("wi", "AC-article-list-007")
    username, token = _register(api)
    _create_articles(api, token, 2)
    bodies = [_list(api, f"author={username}&{extra}") for extra in ("offset=2", "limit=0")]
    assert [body["articles"] for body in bodies] == [[], []]  # AC-article-list-007/1
    assert [body["articlesCount"] for body in bodies] == [2, 2]  # AC-article-list-007/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-article-list-008")
    status, body = api.get("/api/articles?limit=-1&offset=abc")
    assert status == 422  # AC-article-list-008/1
    assert body == {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}  # AC-article-list-008/2


# Listeyi süzme


def test_filter_by_tag(api, record_property):
    record_property("wi", "AC-article-list-009")
    tag = _unique("t")
    _, token = _register(api)
    tagged = _create_article(api, token, tagList=[tag])
    _create_article(api, token)
    body = _list(api, f"tag={tag}")
    assert _slugs(body["articles"]) == [tagged["slug"]]  # AC-article-list-009/1
    assert body["articlesCount"] == 1  # AC-article-list-009/2


def test_filter_by_author(api, record_property):
    record_property("wi", "AC-article-list-010")
    username, token = _register(api)
    _, other_token = _register(api)
    own = _create_article(api, token)
    _create_article(api, other_token)
    body = _list(api, f"author={username}")
    assert _slugs(body["articles"]) == [own["slug"]]  # AC-article-list-010/1
    assert body["articlesCount"] == 1  # AC-article-list-010/2


def test_filter_by_tag_and_author(api, record_property):
    record_property("wi", "AC-article-list-011")
    tag = _unique("t")
    username, token = _register(api)
    _, other_token = _register(api)
    wanted = _create_article(api, token, tagList=[tag])
    _create_article(api, other_token, tagList=[tag])
    _create_article(api, token)
    body = _list(api, f"tag={tag}&author={username}")
    assert _slugs(body["articles"]) == [wanted["slug"]]  # AC-article-list-011/1
    assert body["articlesCount"] == 1  # AC-article-list-011/2


def test_filter_without_match(api, record_property):
    record_property("wi", "AC-article-list-012")
    status, body = api.get(f"/api/articles?author={_unique('nobody')}")
    assert status == 200  # AC-article-list-012/1
    assert body == {"articles": [], "articlesCount": 0}  # AC-article-list-012/2


def test_tag_match_is_case_sensitive(api, record_property):
    record_property("wi", "AC-article-list-013")
    suffix = uuid.uuid4().hex[:10]
    _, token = _register(api)
    _create_article(api, token, tagList=[f"tag-{suffix}"])
    body = _list(api, f"tag=TAG-{suffix}")
    assert body["articlesCount"] == 0  # AC-article-list-013/1


# Etiket listesi


def test_used_tag_is_listed_once(api, record_property):
    record_property("wi", "AC-article-list-014")
    tag = _unique("t")
    _, token = _register(api)
    _create_articles(api, token, 2, tagList=[tag])
    status, body = api.get("/api/tags")
    assert status == 200  # AC-article-list-014/1
    assert body["tags"].count(tag) == 1  # AC-article-list-014/2


def test_unused_tag_is_not_listed(api, record_property):
    record_property("wi", "AC-article-list-015")
    tag = _unique("t")
    _, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    assert tag in _tags(api), "ön koşul: etiket silmeden önce listede olmalı"
    status, body = api.delete(f"/api/articles/{article['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert tag not in _tags(api)  # AC-article-list-015/1


def test_tag_order(api, record_property):
    record_property("wi", "AC-article-list-016")
    suffix = uuid.uuid4().hex[:10]
    a, b, c = (f"{letter}-{suffix}" for letter in "abc")
    _, token = _register(api)
    # Yayımlama sırası beklenen sıradan bilerek farklıdır.
    for tag in (c, a, b, b):
        _create_article(api, token, tagList=[tag])
    assert [tag for tag in _tags(api) if tag in (a, b, c)] == [b, a, c]  # AC-article-list-016/1


# Ana sayfada Global Feed


def test_home_shows_articles_and_tags(page, api, record_property):
    record_property("wi", "AC-article-list-017")
    tag = _unique("t")
    username, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    page.goto("/")
    global_feed = page.locator(".feed-toggle").get_by_role("link", name="Genel Akış")
    expect(global_feed).to_have_class(ACTIVE)  # AC-article-list-017/1
    card = _card(page, article)
    for text in (article["title"], article["description"], username, tag):
        expect(card.get_by_text(text, exact=True).first).to_be_visible()  # AC-article-list-017/2
    tags, counts = _tags_with_counts(api)
    pills = page.locator(".sidebar .tag-list .tag-pill")
    expect(pills).to_have_count(len(tags))
    expected = sorted(f"{name} ({counts.get(name)})" for name in tags)
    assert sorted(text.strip() for text in pills.all_text_contents()) == expected  # AC-article-list-017/3


def test_card_opens_article_page(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-018")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto("/")
    _card(page, article).locator(".preview-link").click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-article-list-018/1
    title = page.locator(".article-page").get_by_text(article["title"], exact=True).first
    expect(title).to_be_visible()  # AC-article-list-018/2


def _svg_text(img):
    """`img` öğesinin SVG data URL'indeki `<text>` metni; `src` bir SVG data URL olana kadar bekler."""
    expect(img).to_have_attribute("src", re.compile(r"^data:image/svg\+xml"))
    header, data = img.get_attribute("src").split(",", 1)
    raw = base64.b64decode(data) if header.endswith(";base64") else unquote_to_bytes(data)
    texts = [el for el in ElementTree.fromstring(raw).iter() if el.tag.rsplit("}", 1)[-1] == "text"]
    assert len(texts) == 1, f"SVG'de tek bir <text> öğesi bekleniyordu: {raw!r}"
    return "".join(texts[0].itertext()).strip()


def test_initial_avatar_on_card(page, api, record_property):
    record_property("wi", "AC-article-list-019")
    username, token = _register(api)
    article = _create_article(api, token)
    assert article["author"]["image"] is None, "ön koşul: yazarın resmi olmamalı"
    page.goto("/")
    avatar = _card(page, article).locator(".article-meta img")
    assert _svg_text(avatar) == username[0].upper()  # AC-article-list-019/1


# Ana sayfada sayfalama


def test_page_address_opens_that_page(page, api, record_property):
    record_property("wi", "AC-article-list-020")
    _, token = _register(api)
    _create_articles(api, token, 51)
    second_page = _list(api, "limit=50&offset=50")["articles"]
    page.goto("/?page=2")
    expect(_cards(page)).to_have_text(_card_texts(second_page))  # AC-article-list-020/1
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-article-list-020/2
    expect(_page_item(page, 1)).not_to_have_class(ACTIVE)  # AC-article-list-020/3


def test_click_page_button(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-021")
    _, token = _register(api)
    _create_articles(api, token, 51)
    page.goto("/")
    _click_page(page, 2)
    expect(page).to_have_url(_url(base_url, "/?page=2"))  # AC-article-list-021/1
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-article-list-021/2


def test_invalid_page_parameter(page, api, record_property):
    record_property("wi", "AC-article-list-022")
    _, token = _register(api)
    _create_articles(api, token, 51)
    page.goto("/?page=abc")
    expect(_page_item(page, 1)).to_have_class(ACTIVE)  # AC-article-list-022/1


def test_single_page_has_no_pagination(page, api, record_property):
    record_property("wi", "AC-article-list-023")
    tag = _unique("t")
    _, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    page.goto(f"/tag/{tag}")
    # Kontrol adımı: liste yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(_card(page, article)).to_be_visible()
    expect(page.locator(".page-item")).to_have_count(0)  # AC-article-list-023/1


# Etiket sayfası


def test_tag_page_shows_only_that_tag(page, api, record_property):
    record_property("wi", "AC-article-list-024")
    tag = _unique("t")
    _, token = _register(api)
    tagged = _create_article(api, token, tagList=[tag])
    _create_article(api, token)
    page.goto(f"/tag/{tag}")
    expect(_cards(page)).to_have_text(_card_texts([tagged]))  # AC-article-list-024/1
    tab = page.locator(".feed-toggle a").filter(has_text=_exact(tag))
    expect(tab).to_have_class(ACTIVE)  # AC-article-list-024/2


def test_select_tag_from_sidebar(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-025")
    tag = _unique("t")
    _, token = _register(api)
    article = _create_article(api, token, tagList=[tag])
    page.goto("/")
    # Link metni yazı sayısını da taşır (AC-article-list-040); etiket benzersiz olduğu için adıyla seçilir.
    page.locator(".sidebar .tag-pill").filter(has_text=tag).click()
    expect(page).to_have_url(_url(base_url, f"/tag/{tag}"))  # AC-article-list-025/1
    expect(_card(page, article)).to_be_visible()  # AC-article-list-025/2


def test_tag_page_is_paginated(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-026")
    tag = _unique("t")
    _, token = _register(api)
    oldest = _create_articles(api, token, 51, tagList=[tag])[0]
    page.goto(f"/tag/{tag}")
    _click_page(page, 2)
    expect(page).to_have_url(_url(base_url, f"/tag/{tag}?page=2"))  # AC-article-list-026/1
    expect(_cards(page)).to_have_text(_card_texts([oldest]))  # AC-article-list-026/2
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-article-list-026/3


# Boş ve alınamayan liste


def test_empty_list(page, record_property):
    record_property("wi", "AC-article-list-027")
    page.goto(f"/tag/{_unique('no-tag')}")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-article-list-027/1
    expect(_cards(page)).to_have_count(0)  # AC-article-list-027/2


def test_list_request_fails(page, record_property):
    record_property("wi", "AC-article-list-028")
    page.route(ARTICLE_LIST_URL, lambda route: route.fulfill(status=500, body="error"))
    page.goto("/")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-article-list-028/1
    expect(page.locator(".empty-feed-message")).to_have_count(0)  # AC-article-list-028/2


# Beğeniye göre sıralama


def _favorite(api, article, times):
    """Makaleyi `times` ayrı yeni kullanıcıya favoriletir."""
    for _ in range(times):
        _, token = _register(api)
        status, body = api.post(f"/api/articles/{article['slug']}/favorite", token=token)
        assert status == 200, f"ön koşul: favoriye eklenemedi ({status}, {body})"


def _author_with_favorites(api, favorites):
    """Yeni bir yazar; `favorites` sırasıyla (başlık, favori sayısı) çiftleridir -> username."""
    username, token = _register(api)
    for title, times in favorites:
        _favorite(api, _create_article(api, token, title=title), times)
    return username


def test_most_favorited_comes_first(api, record_property):
    record_property("wi", "AC-article-list-029")
    username = _author_with_favorites(api, [("A", 1), ("B", 2), ("C", 0)])
    status, body = api.get(f"/api/articles?author={username}&sort=favorites")
    assert status == 200  # AC-article-list-029/1
    assert _titles(body["articles"]) == ["B", "A", "C"]  # AC-article-list-029/2


def test_equal_favorites_newest_first(api, record_property):
    record_property("wi", "AC-article-list-030")
    username = _author_with_favorites(api, [("A", 1), ("B", 1), ("C", 0)])
    body = _list(api, f"author={username}&sort=favorites")
    assert _titles(body["articles"]) == ["B", "A", "C"]  # AC-article-list-030/1


def test_sorted_list_is_paginated(api, record_property):
    record_property("wi", "AC-article-list-031")
    username = _author_with_favorites(api, [("A", 2), ("B", 1), ("C", 0)])
    # Kontrol adımı: liste gerçekten beğeniye göre sıralıdır; en yeniden eskiye sırada da ortadaki makale `B`'dir.
    first = _list(api, f"author={username}&sort=favorites&limit=1&offset=0")
    assert _titles(first["articles"]) == ["A"], f"ön koşul: liste beğeniye göre sıralı değil ({first})"
    body = _list(api, f"author={username}&sort=favorites&limit=1&offset=1")
    assert _titles(body["articles"]) == ["B"]  # AC-article-list-031/1
    assert body["articlesCount"] == 3  # AC-article-list-031/2


def test_unknown_sort_value_is_ignored(api, record_property):
    record_property("wi", "AC-article-list-032")
    username = _author_with_favorites(api, [("A", 1), ("B", 0)])
    # Kontrol adımı: `sort=favorites` sırayı değiştirir; yoksa "yok sayılır" satırları boş yere geçerdi.
    favorites = _list(api, f"author={username}&sort=favorites")
    assert _titles(favorites["articles"]) == ["A", "B"], f"ön koşul: liste beğeniye göre sıralı değil ({favorites})"
    status, body = api.get(f"/api/articles?author={username}&sort=abc")
    assert status == 200  # AC-article-list-032/1
    assert _titles(body["articles"]) == ["B", "A"]  # AC-article-list-032/2


# En çok beğenilenler sekmesi


def _feed_tab(page, name):
    return page.locator(".feed-toggle").get_by_role("link", name=name)


def _ordered_card_texts(articles):
    """Genel listede başlıklar tekrar edebilir; her kart başlık ve açıklamayla eşleştirilir."""
    return [
        re.compile(re.escape(article["title"]) + r"[\s\S]*" + re.escape(article["description"]))
        for article in articles
    ]


def test_visitor_opens_most_favorited(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-033")
    _, token = _register(api)
    _favorite(api, _create_article(api, token), 1)
    # 10'dan fazla makale: sayfa boyu kartlardan ayırt edilebilsin.
    _create_articles(api, token, 10)
    popular = _list(api, "sort=favorites&limit=50&offset=0")["articles"]
    page.goto("/")
    _feed_tab(page, "En Beğenilenler").click()
    expect(page).to_have_url(_url(base_url, "/?feed=popular"))  # AC-article-list-033/1
    expect(_feed_tab(page, "En Beğenilenler")).to_have_class(ACTIVE)  # AC-article-list-033/2
    expect(_feed_tab(page, "Genel Akış")).not_to_have_class(ACTIVE)  # AC-article-list-033/3
    expect(_cards(page)).to_have_text(_ordered_card_texts(popular))  # AC-article-list-033/4


def test_most_favorited_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-034")
    _, token = _register(api)
    oldest = _create_articles(api, token, 51)[0]
    _favorite(api, oldest, 1)
    newest_second_page = _list(api, "limit=50&offset=50")["articles"]
    second_page = _list(api, "sort=favorites&limit=50&offset=50")["articles"]
    # Ön koşul: iki sıra aynı olsaydı beğeniye göre sıralamayan bir sayfa da testi geçerdi.
    assert _slugs(second_page) != _slugs(newest_second_page), "ön koşul: iki sıranın ikinci sayfası aynı"
    page.goto("/?feed=popular")
    _click_page(page, 2)
    expect(page).to_have_url(_url(base_url, "/?feed=popular&page=2"))  # AC-article-list-034/1
    expect(_cards(page)).to_have_text(_ordered_card_texts(second_page))  # AC-article-list-034/2
    expect(_page_item(page, 2)).to_have_class(ACTIVE)  # AC-article-list-034/3


# Sayfa boyutu


def test_home_shows_fifty_articles(page, api, record_property):
    record_property("wi", "AC-article-list-035")
    _, token = _register(api)
    _create_articles(api, token, 51)
    page.goto("/")
    expect(_cards(page)).to_have_count(50)  # AC-article-list-035/1
    expect(page.locator(".pagination .page-item").filter(has_text=_exact("2"))).to_have_count(1)  # AC-article-list-035/2


def test_exactly_fifty_articles_have_no_pagination(page, api, record_property):
    record_property("wi", "AC-article-list-036")
    tag = _unique("t")
    _, token = _register(api)
    _create_articles(api, token, 50, tagList=[tag])
    page.goto(f"/tag/{tag}")
    expect(_cards(page)).to_have_count(50)  # AC-article-list-036/1
    expect(page.locator(".page-item")).to_have_count(0)  # AC-article-list-036/2
    # Kontrol adımı: sınır gerçekten 50'dir; 51. makaleyle sayfalama görünür.
    _create_article(api, token, tagList=[tag])
    page.reload()
    expect(_page_item(page, 2)).to_be_visible()


# Etiket başına yazı sayısı


def test_tag_counts(api, record_property):
    record_property("wi", "AC-article-list-037")
    t, u = _unique("t"), _unique("u")
    _, token = _register(api)
    _create_articles(api, token, 2, tagList=[t])
    _create_article(api, token, tagList=[u])
    tags, counts = _tags_with_counts(api)
    assert counts.get(t) == 2  # AC-article-list-037/1
    assert counts.get(u) == 1  # AC-article-list-037/2
    assert sorted(counts) == sorted(tags)  # AC-article-list-037/3


def test_drafts_are_not_counted(api, record_property):
    record_property("wi", "AC-article-list-038")
    t, d = _unique("t"), _unique("d")
    _, token = _register(api)
    _create_article(api, token, tagList=[t])
    draft = _create_article(api, token, tagList=[t, d], draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    _, counts = _tags_with_counts(api, token)
    assert counts.get(t) == 1  # AC-article-list-038/1
    assert d not in counts  # AC-article-list-038/2


def test_deleted_article_is_not_counted(api, record_property):
    record_property("wi", "AC-article-list-039")
    tag = _unique("t")
    _, token = _register(api)
    deleted = _create_articles(api, token, 2, tagList=[tag])[0]
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    _, counts = _tags_with_counts(api)
    assert counts.get(tag) == 1  # AC-article-list-039/1


# Popüler etiketlerde yazı sayısı


def test_sidebar_shows_tag_count(page, api, record_property):
    record_property("wi", "AC-article-list-040")
    tag = _unique("t")
    _, token = _register(api)
    _create_articles(api, token, 2, tagList=[tag])
    page.goto("/")
    pill = page.locator(".sidebar .tag-pill").filter(has_text=tag)
    expect(pill).to_have_text(f"{tag} (2)")  # AC-article-list-040/1


def test_click_counted_tag(page, api, base_url, record_property):
    record_property("wi", "AC-article-list-041")
    tag = _unique("t")
    _, token = _register(api)
    _create_article(api, token, tagList=[tag])
    page.goto("/")
    link = page.locator(".sidebar").get_by_role("link", name=f"{tag} (1)", exact=True)
    expect(link).to_be_visible()
    link.click()
    expect(page).to_have_url(_url(base_url, f"/tag/{tag}"))  # AC-article-list-041/1
    tab = page.locator(".feed-toggle a").filter(has_text=_exact(tag))
    expect(tab).to_have_class(ACTIVE)  # AC-article-list-041/2
