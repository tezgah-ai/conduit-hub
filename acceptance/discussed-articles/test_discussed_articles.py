"""discussed-articles capability acceptance test'leri (black-box).

Kullanıcılar, yazılar, etiketler ve uyarı metinleri her testte benzersiz üretilir. Listede başka testlerin yazıları
da durabilir; bu yüzden testler listedeki en büyük `commentsCount` değerini okuyup kendi yazılarını onun üstüne kurar ya da
öteki yazarları sessize alan bir okurun listesine bakar.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
DISCUSSED_PATH = "/api/discussed-articles"
DISCUSSED_URL = re.compile(r"/api/discussed-articles(\?.*)?$")
HEADING = "Bu Hafta Konuşulanlar"
TAGS_HEADING = "Popüler Etiketler"
ARTICLE_LINKS = 'a[href^="/article/"]'
PHONE = {"width": 360, "height": 740}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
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


def _comments_path(slug):
    return f"/api/articles/{slug}/comments"


def _comment(api, token, slug):
    status, body = api.post(_comments_path(slug), {"comment": {"body": "Katılıyorum"}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _comment_many(api, token, slug, count):
    return [_comment(api, token, slug) for _number in range(count)]


def _reply(api, token, slug, comment_id):
    path = f"{_comments_path(slug)}/{comment_id}/replies"
    status, body = api.post(path, {"comment": {"body": "Bence de"}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"


def _delete_comment(api, token, slug, comment_id):
    status, body = api.delete(f"{_comments_path(slug)}/{comment_id}", token=token)
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"


def _hide_comment(api, token, slug, comment_id):
    status, body = api.post(f"{_comments_path(slug)}/{comment_id}/hide", token=token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


def _discussed(api, token=None):
    """200 dönen cevabın `articles` dizisi."""
    status, body = api.get(DISCUSSED_PATH, token=token)
    assert status == 200, f"GET {DISCUSSED_PATH} başarısız ({status}, {body})"
    return body["articles"]


def _slugs(articles):
    return [article["slug"] for article in articles]


def _discussed_only_by(api, author):
    """Yeni bir okurun, `author` dışındaki bütün yazarları sessize aldıktan sonra gördüğü liste.

    Başka testlerin yazıları beş yerlik listeyi dolduramaz.
    """
    _, token = _register(api, "okur")
    muted = set()
    while True:
        listed = _discussed(api, token)
        others = {article["author"]["username"] for article in listed} - {author}
        if not others:
            return listed
        assert others.isdisjoint(muted), f"ön koşul: sessize alınan yazar listede duruyor ({others & muted})"
        for username in others:
            status, body = api.post(f"/api/profiles/{username}/mute", token=token)
            assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
        muted |= others


def _max_count(api):
    """Listedeki en büyük `commentsCount`; liste boşsa 0."""
    return max((article["commentsCount"] for article in _discussed(api)), default=0)


def _require_top(api, *articles):
    """Ön koşul: verilen yazılar listenin ilk sıralarında, bu sırayla durur."""
    expected = _slugs(articles)
    actual = _slugs(_discussed(api))[: len(expected)]
    assert actual == expected, f"ön koşul: yazılar listenin başında değil ({actual} != {expected})"


def _discussed_article(api, author_token, commenter_token, count, **overrides):
    """`count` yorumlu yeni yazı."""
    article = _create_article(api, author_token, **overrides)
    _comment_many(api, commenter_token, article["slug"], count)
    return article


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _wait_for_session(page, username):
    # Dar ekranda menüde username yerine `Profil` yazar; linkin adresi her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    _wait_for_session(page, username)


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _section(page):
    return page.locator(".discussed-articles")


def _title_link(page, article):
    return _section(page).get_by_role("link", name=article["title"], exact=True)


def _item(page, slug):
    """Bölümde yazının öğesi: başlık linkinin, başka yazıya link içermeyen en dış atası.

    Bölümde en az iki yazı varken kullanılır.
    """
    link = _section(page).locator(f'a[href="/article/{slug}"]').first
    other = f".//a[starts-with(@href, '/article/') and @href != '/article/{slug}']"
    return link.locator(f"xpath=ancestor::*[not({other})][last()]")


# Son yedi günde en çok yorum alan yazılar


def test_five_most_commented_articles_in_order(api, record_property):
    record_property("wi", "AC-discussed-articles-001")
    top = _max_count(api)
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    articles = [_create_article(api, author_token) for _number in range(6)]
    for article, extra in zip(articles, (6, 5, 4, 3, 2, 1)):
        _comment_many(api, commenter_token, article["slug"], top + extra)
    status, body = api.get(DISCUSSED_PATH)
    assert status == 200  # AC-discussed-articles-001/1
    listed = body["articles"]
    assert _slugs(listed) == _slugs(articles[:5])  # AC-discussed-articles-001/2
    assert [item["commentsCount"] for item in listed] == [top + 6, top + 5, top + 4, top + 3, top + 2]  # AC-discussed-articles-001/3
    assert [item for item in listed if "body" in item] == []  # AC-discussed-articles-001/4


def test_newer_article_comes_first_on_tie(api, record_property):
    record_property("wi", "AC-discussed-articles-002")
    top = _max_count(api)
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    a = _create_article(api, author_token)
    b = _create_article(api, author_token)
    _comment_many(api, commenter_token, a["slug"], top + 1)
    _comment_many(api, commenter_token, b["slug"], top + 1)
    assert _slugs(_discussed(api))[:2] == [b["slug"], a["slug"]]  # AC-discussed-articles-002/1


# Sayılan yorumlar


def test_deleted_and_hidden_comments_are_not_counted(api, record_property):
    record_property("wi", "AC-discussed-articles-003")
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    # En büyük sayı en az 1 olsun: cevap, cevaplanan, silinen ve gizlenen için dört ayrı yorum gerekir.
    _discussed_article(api, author_token, commenter_token, 1)
    written = _max_count(api) + 3
    article = _create_article(api, author_token)
    slug = article["slug"]
    comments = _comment_many(api, commenter_token, slug, written - 1)
    _reply(api, commenter_token, slug, comments[0]["id"])
    _delete_comment(api, commenter_token, slug, comments[1]["id"])
    _hide_comment(api, author_token, slug, comments[2]["id"])
    counts = [item["commentsCount"] for item in _discussed(api) if item["slug"] == slug]
    assert counts == [written - 2]  # AC-discussed-articles-003/1


def test_article_without_countable_comment_is_not_listed(api, record_property):
    record_property("wi", "AC-discussed-articles-004")
    author, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    # Kontrol yazısı ötekilerden eskidir ve tek yorumu sayılır: silinen ya da gizlenen yorum yanlışlıkla sayılsa
    # o yazılar eşit sayıda yeni yazı olarak kontrol yazısının önüne girer.
    control = _discussed_article(api, author_token, commenter_token, 1)
    deleted = _create_article(api, author_token)
    hidden = _create_article(api, author_token)
    comment = _comment(api, commenter_token, deleted["slug"])
    _delete_comment(api, commenter_token, deleted["slug"], comment["id"])
    comment = _comment(api, commenter_token, hidden["slug"])
    _hide_comment(api, author_token, hidden["slug"], comment["id"])
    listed = _discussed_only_by(api, author)
    assert control["slug"] in _slugs(listed), "ön koşul: kontrol yazısı listede yok"
    assert {deleted["slug"], hidden["slug"]}.isdisjoint(_slugs(listed))  # AC-discussed-articles-004/1
    assert [item for item in listed if item["commentsCount"] < 1] == []  # AC-discussed-articles-004/2


def test_deleted_article_is_not_listed(api, record_property):
    record_property("wi", "AC-discussed-articles-005")
    top = _max_count(api)
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    article = _discussed_article(api, author_token, commenter_token, top + 1)
    _require_top(api, article)
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert article["slug"] not in _slugs(_discussed(api))  # AC-discussed-articles-005/1


# Engellenen ve susturulan yazılar listede çıkmaz


def test_blocked_author_article_is_not_listed(api, record_property):
    record_property("wi", "AC-discussed-articles-006")
    top = _max_count(api)
    _, token = _register(api, "ali")
    b, b_token = _register(api, "b")
    _, commenter_token = _register(api, "okur")
    article = _discussed_article(api, b_token, commenter_token, top + 1)
    _require_top(api, article)
    _block(api, token, b)
    own_list = _discussed(api, token)
    status, body = api.get(DISCUSSED_PATH, token="gecersiz")
    assert article["slug"] not in _slugs(own_list)  # AC-discussed-articles-006/1
    assert (status, _slugs(body["articles"])[:1]) == (200, [article["slug"]])  # AC-discussed-articles-006/2


def test_muted_author_and_muted_tag_are_not_listed(api, record_property):
    record_property("wi", "AC-discussed-articles-007")
    top = _max_count(api)
    tag = _unique("t")
    _, token = _register(api, "ali")
    s, s_token = _register(api, "s")
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    by_s = _discussed_article(api, s_token, commenter_token, top + 2)
    tagged = _discussed_article(api, author_token, commenter_token, top + 1, tagList=[tag])
    _require_top(api, by_s, tagged)
    status, body = api.post(f"/api/profiles/{s}/mute", token=token)
    assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
    status, body = api.post(f"/api/tags/{tag}/mute", token=token)
    assert status == 200, f"ön koşul: etiket susturulamadı ({status}, {body})"
    listed = _slugs(_discussed(api, token))
    assert {by_s["slug"], tagged["slug"]}.isdisjoint(listed)  # AC-discussed-articles-007/1


# Ana sayfada Bu Hafta Konuşulanlar bölümü


def test_home_shows_heading_titles_and_comment_counts(page, api, record_property):
    record_property("wi", "AC-discussed-articles-008")
    top = _max_count(api)
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    _discussed_article(api, author_token, commenter_token, top + 2)
    _discussed_article(api, author_token, commenter_token, top + 1)
    listed = _discussed(api)
    page.goto("/")
    section = page.locator(".sidebar .discussed-articles")
    expect(section.get_by_text(HEADING, exact=True)).to_be_visible()  # AC-discussed-articles-008/1
    links = section.locator(f"{ARTICLE_LINKS}:visible")
    expect(links).to_have_text([item["title"] for item in listed])  # AC-discussed-articles-008/2
    for item in listed:
        count = re.compile(rf"(?<!\d){item['commentsCount']} yorum(?!\w)")
        expect(_item(page, item["slug"]).get_by_text(count).first).to_be_visible()  # AC-discussed-articles-008/3


def test_title_link_opens_article(page, api, base_url, record_property):
    record_property("wi", "AC-discussed-articles-009")
    top = _max_count(api)
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    article = _discussed_article(api, author_token, commenter_token, top + 1)
    _require_top(api, article)
    page.goto("/")
    link = _section(page).locator(ARTICLE_LINKS).first
    expect(link).to_have_text(article["title"])
    link.click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-discussed-articles-009/1


def test_where_section_is_shown(page, api, record_property):
    record_property("wi", "AC-discussed-articles-010")
    top = _max_count(api)
    tag = _unique("t")
    username, token = _register(api, "ali")
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    article = _discussed_article(api, author_token, commenter_token, top + 1, tagList=[tag])
    for path in ("/", "/?feed=following", "/?feed=popular"):
        _open_as(page, username, token, path)
        expect(_section(page)).to_be_visible()  # AC-discussed-articles-010/1

    page.goto(f"/tag/{tag}")
    _wait_for_session(page, username)
    expect(page.locator(".article-preview").filter(has_text=article["title"])).to_be_visible()
    _settle(page)
    expect(_section(page)).to_have_count(0)  # AC-discussed-articles-010/2


def test_blocked_author_is_not_shown_in_section(page, api, record_property):
    record_property("wi", "AC-discussed-articles-011")
    top = _max_count(api)
    username, token = _register(api, "ali")
    b, b_token = _register(api, "b")
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    # Engelden sonra da bölümde görünecek bir yazı: bölümün yüklendiği bununla anlaşılır.
    other = _discussed_article(api, author_token, commenter_token, top + 1)
    blocked = _discussed_article(api, b_token, commenter_token, top + 2)
    _require_top(api, blocked)
    _block(api, token, b)
    _open_as(page, username, token, "/")
    expect(_title_link(page, other)).to_be_visible()
    _settle(page)
    expect(_section(page).get_by_text(blocked["title"])).to_have_count(0)  # AC-discussed-articles-011/1


# Gösterilecek yazı yoksa bölüm görünmez


def test_empty_list_hides_section(page, record_property):
    record_property("wi", "AC-discussed-articles-012")
    page.route(DISCUSSED_URL, lambda route: route.fulfill(status=200, json={"articles": []}))
    with page.expect_response(DISCUSSED_URL):
        page.goto("/")
    tags_heading = page.locator(".sidebar").get_by_text(TAGS_HEADING)
    expect(tags_heading).to_be_visible()
    _settle(page)
    expect(page.get_by_text(HEADING)).to_have_count(0)  # AC-discussed-articles-012/1
    expect(tags_heading).to_be_visible()  # AC-discussed-articles-012/2


def test_failed_request_hides_section(page, api, record_property):
    record_property("wi", "AC-discussed-articles-013")
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token)
    page.route(DISCUSSED_URL, lambda route: route.fulfill(status=500, body="error"))
    with page.expect_response(DISCUSSED_URL):
        page.goto("/")
    cards = page.locator(".article-preview")
    expect(cards.first).to_be_visible()
    _settle(page)
    expect(_section(page)).to_have_count(0)  # AC-discussed-articles-013/1
    expect(cards.first).to_be_visible()  # AC-discussed-articles-013/2


# Bölümde içerik uyarısı ve dar ekran


def test_warned_long_title_on_phone(page, api, record_property):
    record_property("wi", "AC-discussed-articles-014")
    top = _max_count(api)
    title = f"u{uuid.uuid4().hex}".ljust(100, "x")
    warning = _unique("uyari")
    _, author_token = _register(api, "yazar")
    _, commenter_token = _register(api, "okur")
    # İkinci bir yazı: uyarının doğru yazının öğesinde durduğu ayırt edilebilsin.
    _discussed_article(api, author_token, commenter_token, top + 1)
    article = _discussed_article(api, author_token, commenter_token, top + 2, title=title, contentWarning=warning)
    _require_top(api, article)
    page.set_viewport_size(PHONE)
    page.goto("/")
    expect(_title_link(page, article)).to_be_visible()
    label = _item(page, article["slug"]).locator(".content-warning-label")
    expect(label.filter(has_text=f"İçerik uyarısı: {warning}")).to_be_visible()  # AC-discussed-articles-014/1
    _settle(page)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"sayfa {overflow}px yatay kayıyor"  # AC-discussed-articles-014/2
