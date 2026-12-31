"""random-article capability acceptance test'leri (black-box).

Kullanıcılar, yazılar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"Yayımlanmış bütün yazıları okumuş" ön koşulu sitedeki bütün yazıların okuması bildirilerek kurulur; adaylar
bundan sonra yayımlanır.
"""
import re
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
RANDOM_PATH = "/api/random-article"
RANDOM_URL = re.compile(r"/api/random-article(\?.*)?$")
BUTTON = "Şansıma"
EMPTY_MESSAGE = "Açacak yazı kalmadı."
FAILED_MESSAGE = "İstek tamamlanamadı"
PHONE = {"width": 360, "height": 740}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="okur"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, name="Makale", tags=(), **overrides):
    fields = {
        "title": _unique(name),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
        "tagList": list(tags),
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_slugs(api):
    """Yayımlanmış bütün yazıların slug'ları."""
    slugs, offset = [], 0
    while True:
        status, body = api.get(f"/api/articles?limit=50&offset={offset}")
        assert status == 200, f"ön koşul: makale listesi okunamadı ({status}, {body})"
        slugs += [article["slug"] for article in body["articles"]]
        offset += len(body["articles"])
        if not body["articles"] or offset >= body["articlesCount"]:
            return slugs


def _read(api, token, slug):
    """Okumayı bildirir -> status."""
    return api.post(f"/api/articles/{quote(slug, safe='')}/reads", token=token)[0]


def _read_all(api, token):
    """Ön koşul: kullanıcı yayımlanmış bütün yazıları okur."""
    slugs = _published_slugs(api)
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(lambda slug: _read(api, token, slug), slugs))
    # Eşzamanlı istekte başarısız olan okuma tek başına bir kez daha denenir.
    failed = [slug for slug, status in zip(slugs, statuses) if status != 204 and _read(api, token, slug) != 204]
    assert failed == [], f"ön koşul: okumalar kaydedilemedi ({failed[:5]})"


def _reader_of_everything(api):
    """Yayımlanmış bütün yazıları okumuş yeni kullanıcı -> (username, token)."""
    username, token = _register(api)
    _read_all(api, token)
    return username, token


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


def _random_slug(api, token):
    """200 dönen cevaptaki yazının slug'ı; `article` `null` ise `None`."""
    status, body = api.get(RANDOM_PATH, token=token)
    assert status == 200, f"rastgele yazı okunamadı ({status}, {body})"
    article = body["article"]
    return None if article is None else article["slug"]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    _wait_for_session(page, username)


def _wait_for_session(page, username):
    # 900 px altında linkte username yerine `Profil` yazar; adres her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _button(page):
    return page.get_by_role("button", name=BUTTON, exact=True)


def _is_request(method, path):
    """Verilen method ve yol ile biten isteğin cevabı mı."""
    return lambda response: response.request.method == method and urlsplit(response.url).path.endswith(path)


# Rastgele yazı alma


def test_visitor_gets_an_article(api, record_property):
    record_property("wi", "AC-random-article-001")
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token)
    responses = [api.get(RANDOM_PATH), api.get(RANDOM_PATH, token="gecersiz")]
    assert [status for status, _ in responses] == [200, 200]  # AC-random-article-001/1
    articles = [body["article"] for _, body in responses]
    opened = [api.get(f"/api/articles/{quote(article['slug'], safe='')}")[0] for article in articles]
    assert opened == [200, 200]  # AC-random-article-001/2
    assert ["body" in article for article in articles] == [False, False]  # AC-random-article-001/3


def test_selection_varies(api, record_property):
    record_property("wi", "AC-random-article-002")
    _, token = _reader_of_everything(api)
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    y = _create_article(api, author_token, "Y")
    slugs = [_random_slug(api, token) for _number in range(40)]
    assert set(slugs) <= {x["slug"], y["slug"]}  # AC-random-article-002/1
    assert {x["slug"], y["slug"]} <= set(slugs)  # AC-random-article-002/2


# Okunan ve kendi yazısı çıkmaz


def test_only_unread_article_comes(api, record_property):
    record_property("wi", "AC-random-article-003")
    _, token = _reader_of_everything(api)
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    assert _random_slug(api, token) == x["slug"]  # AC-random-article-003/1


def test_own_article_does_not_come(api, record_property):
    record_property("wi", "AC-random-article-004")
    _, token = _reader_of_everything(api)
    _create_article(api, token, "K")
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    slugs = [_random_slug(api, token) for _number in range(10)]
    assert slugs == [x["slug"]] * 10  # AC-random-article-004/1


def test_deleting_history_does_not_bring_article_back(api, record_property):
    record_property("wi", "AC-random-article-005")
    _, token = _reader_of_everything(api)
    status, body = api.delete("/api/user/history", token=token)
    assert status == 204, f"ön koşul: geçmiş silinemedi ({status}, {body})"
    status, body = api.put("/api/user/history", {"enabled": False}, token=token)
    assert status == 200, f"ön koşul: geçmiş kapatılamadı ({status}, {body})"
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    assert _read(api, token, x["slug"]) == 204, "ön koşul: X okunamadı"
    status, body = api.get(RANDOM_PATH, token=token)
    assert status == 200  # AC-random-article-005/1
    assert body == {"article": None}  # AC-random-article-005/2


# Engellenen ve susturulan yazılar çıkmaz


def test_blocked_author_article_does_not_come(api, record_property):
    record_property("wi", "AC-random-article-006")
    _, token = _reader_of_everything(api)
    blocked, blocked_token = _register(api, "engelli")
    _block(api, token, blocked)
    _create_article(api, blocked_token, "B")
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    slugs = [_random_slug(api, token) for _number in range(10)]
    assert slugs == [x["slug"]] * 10  # AC-random-article-006/1


def test_muted_tag_article_does_not_come(api, record_property):
    record_property("wi", "AC-random-article-007")
    _, token = _reader_of_everything(api)
    tag = _unique("t")
    status, body = api.post(f"/api/tags/{tag}/mute", token=token)
    assert status == 200, f"ön koşul: etiket susturulamadı ({status}, {body})"
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token, "T", tags=[tag])
    x = _create_article(api, author_token, "X")
    slugs = [_random_slug(api, token) for _number in range(10)]
    assert slugs == [x["slug"]] * 10  # AC-random-article-007/1


def test_muted_author_article_does_not_come(api, record_property):
    record_property("wi", "AC-random-article-013")
    _, token = _reader_of_everything(api)
    muted, muted_token = _register(api, "sessiz")
    status, body = api.post(f"/api/profiles/{muted}/mute", token=token)
    assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
    _create_article(api, muted_token, "S")
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    slugs = [_random_slug(api, token) for _number in range(10)]
    assert slugs == [x["slug"]] * 10  # AC-random-article-013/1


def test_no_article_left(api, record_property):
    record_property("wi", "AC-random-article-008")
    _, token = _reader_of_everything(api)
    blocked, blocked_token = _register(api, "engelli")
    _block(api, token, blocked)
    _create_article(api, token, "K")
    _create_article(api, blocked_token, "B")
    _, author_token = _register(api, "yazar")
    draft = _create_article(api, author_token, "Taslak", draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    deleted = _create_article(api, author_token, "Silinen")
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.get(RANDOM_PATH, token=token)
    assert status == 200  # AC-random-article-008/1
    assert body == {"article": None}  # AC-random-article-008/2


# Ana sayfada Şansıma düğmesi


def test_visitor_opens_article_with_button(page, api, base_url, record_property):
    record_property("wi", "AC-random-article-009")
    _, author_token = _register(api, "yazar")
    _create_article(api, author_token)
    page.goto("/")
    button = _button(page)
    expect(button).to_be_visible()
    with page.expect_response(_is_request("GET", RANDOM_PATH)) as response:
        button.click()
    article = response.value.json()["article"]
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-random-article-009/1
    # Ana sayfadaki kart da aynı başlığı taşıyabilir; önce ana sayfanın kalkması beklenir.
    expect(button).to_have_count(0)
    title = page.get_by_text(article["title"], exact=True).locator("visible=true").first
    expect(title).to_be_visible()  # AC-random-article-009/2


def test_where_button_is_shown(page, api, record_property):
    record_property("wi", "AC-random-article-010")
    tag = _unique("t")
    username, token = _register(api)
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token, tags=[tag])
    page.set_viewport_size(PHONE)
    button = _button(page)
    inside = {}
    for path in ("/", "/?feed=following", "/?feed=popular"):
        _open_as(page, username, token, path)
        expect(button).to_be_visible()
        page.wait_for_load_state("networkidle")
        box = button.bounding_box()
        # 1 px: alt piksel yuvarlaması.
        inside[path] = box["x"] >= -1 and box["x"] + box["width"] <= PHONE["width"] + 1
    assert inside == {"/": True, "/?feed=following": True, "/?feed=popular": True}  # AC-random-article-010/1

    page.goto(f"/tag/{tag}")
    _wait_for_session(page, username)
    expect(page.get_by_text(article["title"]).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    hidden_too = page.get_by_role("button", name=BUTTON, exact=True, include_hidden=True)
    expect(hidden_too).to_have_count(0)  # AC-random-article-010/2


# Şansıma düğmesinin sonuç mesajları


def test_no_article_left_after_reading(page, api, base_url, record_property):
    record_property("wi", "AC-random-article-011")
    username, token = _reader_of_everything(api)
    _, author_token = _register(api, "yazar")
    x = _create_article(api, author_token, "X")
    _open_as(page, username, token, "/")
    button = _button(page)
    expect(button).to_be_visible()
    with page.expect_response(_is_request("POST", f"/api/articles/{x['slug']}/reads")) as read:
        button.click()
    expect(page).to_have_url(_url(base_url, f"/article/{x['slug']}"))  # AC-random-article-011/1
    assert read.value.status == 204, "ön koşul: X okunmuş olarak kaydedilmedi"

    page.goto("/")
    expect(button).to_be_visible()
    button.click()
    expect(page.get_by_text(EMPTY_MESSAGE)).to_be_visible()  # AC-random-article-011/2
    expect(page).to_have_url(_url(base_url, "/"))  # AC-random-article-011/3


def test_request_fails(page, base_url, record_property):
    record_property("wi", "AC-random-article-012")
    page.route(RANDOM_URL, lambda route: route.fulfill(status=500, body="error"))
    page.goto("/")
    button = _button(page)
    expect(button).to_be_visible()
    button.click()
    expect(page.get_by_text(FAILED_MESSAGE).first).to_be_visible()  # AC-random-article-012/1
    expect(page).to_have_url(_url(base_url, "/"))  # AC-random-article-012/2
    expect(button).to_be_enabled()  # AC-random-article-012/3
