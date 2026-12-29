"""reading-lists capability acceptance test'leri (black-box).

Kullanıcılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
LISTS_PATH = "/api/user/lists"
LIST_NOT_FOUND = {"errors": {"list": ["not found"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
NAME_BLANK = {"errors": {"name": ["can't be blank"]}}
NAME_TAKEN = {"errors": {"name": ["has already been taken"]}}
NAME_TOO_LONG = {"errors": {"name": ["is too long (maximum is 50 characters)"]}}
NAME_INVALID = {"errors": {"name": ["is invalid"]}}
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
ADD_BUTTON = re.compile(r"Listeye Ekle\s*$")
REMOVE_BUTTON = re.compile(r"Listeden Çıkar\s*$")
MY_LISTS_LINK = re.compile(r"Listelerim\s*$")
PHONE = {"width": 360, "height": 740}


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
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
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


def _list_path(list_id):
    return f"{LISTS_PATH}/{list_id}"


def _articles_path(list_id):
    return f"{LISTS_PATH}/{list_id}/articles"


def _item_path(list_id, slug):
    return f"{LISTS_PATH}/{list_id}/articles/{slug}"


def _post_list(api, token, name):
    return api.post(LISTS_PATH, {"list": {"name": name}}, token=token)


def _rename(api, token, list_id, name):
    return api.put(_list_path(list_id), {"list": {"name": name}}, token=token)


def _create_list(api, token, name):
    """Ön koşul olarak liste açar -> id."""
    status, body = _post_list(api, token, name)
    assert status == 201, f"ön koşul: liste açılamadı ({status}, {body})"
    return body["list"]["id"]


def _add(api, token, list_id, slug):
    """Ön koşul olarak yazıyı listeye ekler."""
    status, body = api.post(_item_path(list_id, slug), token=token)
    assert status == 200, f"ön koşul: yazı listeye eklenemedi ({status}, {body})"


def _lists(api, token, query=""):
    path = LISTS_PATH + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body["lists"]


def _names_and_counts(api, token):
    return [(item["name"], item["articlesCount"]) for item in _lists(api, token)]


def _list_articles(api, token, list_id, query=""):
    path = _articles_path(list_id) + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _read(api, slug, token):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _titles(articles):
    return [article["title"] for article in articles]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # Dar ekranda linkte username yazmaz ve üst menü gizlenebilir; adres ve varlık beklenir.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _toolbar(page):
    return page.get_by_role("toolbar", name="İşlemler")


def _add_button(page):
    return _toolbar(page).get_by_role("button", name=ADD_BUTTON)


def _checkbox(page, name):
    return page.get_by_role("checkbox", name=name, exact=True)


def _new_name_field(page):
    return page.get_by_role("textbox", name="Yeni liste adı")


def _create_button(page):
    return page.get_by_role("button", name="Oluştur", exact=True)


def _click_and_wait(page, target, path, method):
    """Öğeye basar ve `path` isteğinin cevabını bekler."""
    expect(target).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith(path) and r.request.method == method):
        target.click()


def _list_link(page, name):
    """Liste linki; adın yanında yazı sayısı da linkin içinde olabilir."""
    return page.get_by_role("link", name=re.compile(rf"^\s*{re.escape(name)}(\s|\d|$)"))


def _heading(page, name):
    return page.get_by_role("heading", name=name, exact=True)


def _cards(page):
    return page.locator(".article-preview")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


# Liste oluşturma ve listeleri görme


def test_create_list(api, record_property):
    record_property("wi", "AC-reading-lists-001")
    _, token = _register(api)
    status, body = _post_list(api, token, "  Tatil  ")
    assert status == 201  # AC-reading-lists-001/1
    assert body["list"]["name"] == "Tatil"  # AC-reading-lists-001/2
    assert body["list"]["articlesCount"] == 0  # AC-reading-lists-001/3
    assert type(body["list"]["id"]) is int  # AC-reading-lists-001/4


def test_lists_are_in_creation_order(api, record_property):
    record_property("wi", "AC-reading-lists-002")
    _, token = _register(api)
    for name in ("Tatil", "İş"):
        _create_list(api, token, name)
    status, body = api.get(LISTS_PATH, token=token)
    assert status == 200  # AC-reading-lists-002/1
    assert [item["name"] for item in body["lists"]] == ["Tatil", "İş"]  # AC-reading-lists-002/2


def test_invalid_names(api, record_property):
    record_property("wi", "AC-reading-lists-003")
    _, token = _register(api)
    responses = [_post_list(api, token, name) for name in ("   ", "a" * 51, 5)]
    assert [status for status, _ in responses] == [422, 422, 422]  # AC-reading-lists-003/1
    assert [body for _, body in responses] == [NAME_BLANK, NAME_TOO_LONG, NAME_INVALID]  # AC-reading-lists-003/2
    assert _lists(api, token) == []  # AC-reading-lists-003/3


def test_duplicate_name(api, record_property):
    record_property("wi", "AC-reading-lists-004")
    _, token = _register(api)
    _create_list(api, token, "İş")
    status, body = _post_list(api, token, "iş")
    assert status == 422  # AC-reading-lists-004/1
    assert body == NAME_TAKEN  # AC-reading-lists-004/2
    _, other_token = _register(api)
    assert _post_list(api, other_token, "İş")[0] == 201  # AC-reading-lists-004/3


# Listenin adını değiştirme ve silme


def test_rename_list(api, record_property):
    record_property("wi", "AC-reading-lists-005")
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _add(api, token, list_id, _new_article(api)["slug"])
    responses = [_rename(api, token, list_id, name) for name in ("Yaz Tatili", "YAZ TATİLİ")]
    assert [status for status, _ in responses] == [200, 200]  # AC-reading-lists-005/1
    assert [body["list"]["name"] for _, body in responses] == ["Yaz Tatili", "YAZ TATİLİ"]  # AC-reading-lists-005/2
    assert [body["list"]["articlesCount"] for _, body in responses] == [1, 1]  # AC-reading-lists-005/3


def test_rename_to_taken_or_blank_name(api, record_property):
    record_property("wi", "AC-reading-lists-006")
    _, token = _register(api)
    _create_list(api, token, "Tatil")
    list_id = _create_list(api, token, "İş")
    responses = [_rename(api, token, list_id, name) for name in ("tatil", "   ")]
    assert [status for status, _ in responses] == [422, 422]  # AC-reading-lists-006/1
    assert [body for _, body in responses] == [NAME_TAKEN, NAME_BLANK]  # AC-reading-lists-006/2
    names = {item["id"]: item["name"] for item in _lists(api, token)}
    assert names[list_id] == "İş"  # AC-reading-lists-006/3


def test_delete_list_keeps_articles(api, record_property):
    record_property("wi", "AC-reading-lists-007")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    holiday = _create_list(api, token, "Tatil")
    work = _create_list(api, token, "İş")
    _add(api, token, holiday, slug)
    _add(api, token, work, slug)
    for action in ("read-later", "favorite"):
        status, body = api.post(f"/api/articles/{slug}/{action}", token=token)
        assert status == 200, f"ön koşul: {action} başarısız ({status}, {body})"
    status, body = api.delete(_list_path(holiday), token=token)
    assert status == 204  # AC-reading-lists-007/1
    assert _names_and_counts(api, token) == [("İş", 1)]  # AC-reading-lists-007/2
    article = _read(api, slug, token)
    assert (article["readLater"], article["favorited"]) == (True, True)  # AC-reading-lists-007/3
    assert api.delete(_list_path(holiday), token=token) == (404, LIST_NOT_FOUND)  # AC-reading-lists-007/4


# Listeye yazı ekleme ve çıkarma


def test_article_in_two_lists(api, record_property):
    record_property("wi", "AC-reading-lists-008")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    list_ids = [_create_list(api, token, name) for name in ("Tatil", "İş")]
    before = _read(api, slug, token)
    time.sleep(1.1)  # `updatedAt` yanlışlıkla yenilenirse fark görünsün
    responses = [api.post(_item_path(list_id, slug), token=token) for list_id in list_ids]
    assert [status for status, _ in responses] == [200, 200]  # AC-reading-lists-008/1
    assert [body["list"]["articlesCount"] for _, body in responses] == [1, 1]  # AC-reading-lists-008/2
    after = _read(api, slug, token)
    fields = ("updatedAt", "favoritesCount", "readLater")
    assert {f: after[f] for f in fields} == {f: before[f] for f in fields}  # AC-reading-lists-008/3


def test_remove_from_one_list(api, record_property):
    record_property("wi", "AC-reading-lists-009")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    holiday = _create_list(api, token, "Tatil")
    work = _create_list(api, token, "İş")
    _add(api, token, holiday, slug)
    _add(api, token, work, slug)
    status, body = api.delete(_item_path(holiday, slug), token=token)
    assert status == 200  # AC-reading-lists-009/1
    assert body["list"]["articlesCount"] == 0  # AC-reading-lists-009/2
    counts = {item["id"]: item["articlesCount"] for item in _lists(api, token)}
    assert counts[work] == 1  # AC-reading-lists-009/3


def test_repeated_add_and_remove(api, record_property):
    record_property("wi", "AC-reading-lists-010")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _add(api, token, list_id, slug)
    path = _item_path(list_id, slug)
    responses = [api.post(path, token=token), api.delete(path, token=token), api.delete(path, token=token)]
    assert [status for status, _ in responses] == [200, 200, 200]  # AC-reading-lists-010/1
    assert [body["list"]["articlesCount"] for _, body in responses] == [1, 0, 0]  # AC-reading-lists-010/2


def test_add_draft_or_missing_article(api, record_property):
    record_property("wi", "AC-reading-lists-011")
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    slugs = (draft["slug"], "no-such-article")
    responses = [api.post(_item_path(list_id, slug), token=token) for slug in slugs]
    assert [status for status, _ in responses] == [404, 404]  # AC-reading-lists-011/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND, ARTICLE_NOT_FOUND]  # AC-reading-lists-011/2


# Listedeki yazıları görme


def test_list_articles_order_and_pagination(api, record_property):
    record_property("wi", "AC-reading-lists-012")
    _, author_token = _register(api)
    # Yayımlanma sırası ekleme sırasından farklıdır.
    c, a, b = [_create_article(api, author_token, title=title) for title in ("C", "A", "B")]
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    for article in (a, b, c):
        _add(api, token, list_id, article["slug"])
    first = _list_articles(api, token, list_id)
    second = _list_articles(api, token, list_id, "limit=1&offset=1")
    assert _titles(first["articles"]) == ["C", "B", "A"]  # AC-reading-lists-012/1
    assert _titles(second["articles"]) == ["B"]  # AC-reading-lists-012/2
    assert [first["articlesCount"], second["articlesCount"]] == [3, 3]  # AC-reading-lists-012/3
    assert [item for item in first["articles"] + second["articles"] if "body" in item] == []  # AC-reading-lists-012/4


def test_lists_say_whether_they_have_article(api, record_property):
    record_property("wi", "AC-reading-lists-013")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    holiday = _create_list(api, token, "Tatil")
    _create_list(api, token, "İş")
    _add(api, token, holiday, slug)
    has_article = {item["name"]: item.get("hasArticle") for item in _lists(api, token, f"article={slug}")}
    assert has_article["Tatil"] is True  # AC-reading-lists-013/1
    assert has_article["İş"] is False  # AC-reading-lists-013/2


def test_deleted_and_restored_article(api, record_property):
    record_property("wi", "AC-reading-lists-014")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _add(api, token, list_id, slug)
    status, body = api.delete(f"/api/articles/{slug}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert _list_articles(api, token, list_id)["articlesCount"] == 0  # AC-reading-lists-014/1
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    restored = _list_articles(api, token, list_id)["articles"]
    assert [article["slug"] for article in restored] == [slug]  # AC-reading-lists-014/2


# Listeler yalnızca sahibinindir


def test_other_users_list(api, record_property):
    record_property("wi", "AC-reading-lists-015")
    slug = _new_article(api)["slug"]
    other_slug = _new_article(api)["slug"]
    _, first_token = _register(api)
    list_id = _create_list(api, first_token, "Tatil")
    _add(api, first_token, list_id, slug)
    _, second_token = _register(api)
    responses = [
        api.get(_articles_path(list_id), token=second_token),
        _rename(api, second_token, list_id, "Gezi"),
        api.post(_item_path(list_id, other_slug), token=second_token),
        api.delete(_item_path(list_id, slug), token=second_token),
        api.delete(_list_path(list_id), token=second_token),
    ]
    assert [status for status, _ in responses] == [404] * 5  # AC-reading-lists-015/1
    assert [body for _, body in responses] == [LIST_NOT_FOUND] * 5  # AC-reading-lists-015/2
    assert _lists(api, second_token) == []  # AC-reading-lists-015/3
    assert _names_and_counts(api, first_token) == [("Tatil", 1)]  # AC-reading-lists-015/4


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-reading-lists-016")
    responses = [api.get(LISTS_PATH), api.post(LISTS_PATH, {"list": {"name": "Tatil"}})]
    assert [status for status, _ in responses] == [401, 401]  # AC-reading-lists-016/1
    assert [body for _, body in responses] == [TOKEN_MISSING, TOKEN_MISSING]  # AC-reading-lists-016/2


def test_non_numeric_or_huge_list_id(api, record_property):
    record_property("wi", "AC-reading-lists-017")
    _, token = _register(api)
    responses = [api.get(_articles_path(list_id), token=token) for list_id in ("abc", "99999999999999999999")]
    assert [status for status, _ in responses] == [404, 404]  # AC-reading-lists-017/1
    assert [body for _, body in responses] == [LIST_NOT_FOUND, LIST_NOT_FOUND]  # AC-reading-lists-017/2


# Makale sayfasında listeye ekleme


def test_add_and_remove_from_panel(page, api, record_property):
    record_property("wi", "AC-reading-lists-018")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    holiday = _create_list(api, token, "Tatil")
    work = _create_list(api, token, "İş")
    _open_as(page, username, token, f"/article/{slug}")
    _add_button(page).click()
    _click_and_wait(page, _checkbox(page, "Tatil"), _item_path(holiday, slug), "POST")
    _click_and_wait(page, _checkbox(page, "İş"), _item_path(work, slug), "POST")
    expect(_checkbox(page, "İş")).to_be_checked()
    _click_and_wait(page, _checkbox(page, "İş"), _item_path(work, slug), "DELETE")
    page.reload()
    _add_button(page).click()
    expect(_checkbox(page, "Tatil")).to_be_checked()  # AC-reading-lists-018/1
    expect(_checkbox(page, "İş")).not_to_be_checked()  # AC-reading-lists-018/2


def test_create_list_from_panel(page, api, record_property):
    record_property("wi", "AC-reading-lists-019")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _open_as(page, username, token, f"/article/{slug}")
    _add_button(page).click()
    _new_name_field(page).fill("Tatil")
    # Yeni listeye yazının eklendiği isteğin cevabı beklenir; liste kimliği önceden bilinmez.
    added = re.compile(rf"/api/user/lists/\d+/articles/{re.escape(slug)}$")
    with page.expect_response(lambda r: added.search(r.url) is not None and r.request.method == "POST"):
        _create_button(page).click()
    expect(_checkbox(page, "Tatil")).to_be_checked()  # AC-reading-lists-019/1
    assert _names_and_counts(api, token) == [("Tatil", 1)]  # AC-reading-lists-019/2


def test_visitor_add_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-reading-lists-020")
    slug = _new_article(api)["slug"]
    page.goto(f"/article/{slug}")
    _add_button(page).click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-reading-lists-020/1


def test_panel_errors(page, api, record_property):
    record_property("wi", "AC-reading-lists-021")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    page.route(f"**{_item_path(list_id, slug)}", lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/article/{slug}")
    _add_button(page).click()
    _click_and_wait(page, _checkbox(page, "Tatil"), _item_path(list_id, slug), "POST")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-reading-lists-021/1
    expect(_checkbox(page, "Tatil")).not_to_be_checked()  # AC-reading-lists-021/2
    _new_name_field(page).fill("tatil")
    _create_button(page).click()
    expect(page.get_by_text("Liste adı zaten kullanılıyor").first).to_be_visible()  # AC-reading-lists-021/3


def test_panel_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-reading-lists-022")
    slug = _new_article(api)["slug"]
    username, token = _register(api)
    name = uuid.uuid4().hex + "W" * 18  # 50 karakter, boşluksuz
    _create_list(api, token, name)
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"
    page.set_viewport_size(PHONE)
    _open_as(page, username, token, f"/article/{slug}")
    _add_button(page).click()
    expect(_checkbox(page, name)).to_be_visible()
    buttons = _toolbar(page).locator("button:visible, .btn:visible").all()
    assert buttons, "ön koşul: çubukta buton yok"
    for button in buttons:
        expect(button).to_be_in_viewport(ratio=0.99)  # AC-reading-lists-022/1
    for element in (_checkbox(page, name), _new_name_field(page), _create_button(page)):
        expect(element).to_be_in_viewport(ratio=0.99)  # AC-reading-lists-022/2


# Listelerim sayfası


def test_my_lists_from_reading_list(page, api, base_url, record_property):
    record_property("wi", "AC-reading-lists-023")
    username, token = _register(api)
    _open_as(page, username, token, "/reading-list")
    page.get_by_role("link", name=MY_LISTS_LINK).click()
    expect(page).to_have_url(_url(base_url, "/lists"))  # AC-reading-lists-023/1
    expect(page.locator(".empty-feed-message")).to_have_text("Henüz listeniz yok.")  # AC-reading-lists-023/2


def test_create_list_on_my_lists(page, api, record_property):
    record_property("wi", "AC-reading-lists-024")
    username, token = _register(api)
    _open_as(page, username, token, "/lists")
    _new_name_field(page).fill("İş")
    _create_button(page).click()
    expect(_list_link(page, "İş")).to_be_visible()  # AC-reading-lists-024/1
    expect(page.get_by_text("0 yazı").first).to_be_visible()  # AC-reading-lists-024/2


def test_visitor_opens_my_lists(page, base_url, record_property):
    record_property("wi", "AC-reading-lists-025")
    page.goto("/lists")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-reading-lists-025/1


# Liste sayfası


def test_open_list_and_remove_article(page, api, record_property):
    record_property("wi", "AC-reading-lists-026")
    _, author_token = _register(api)
    a = _create_article(api, author_token, title=_unique("A"))
    b = _create_article(api, author_token, title=_unique("B"))
    username, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _add(api, token, list_id, a["slug"])
    _add(api, token, list_id, b["slug"])
    _open_as(page, username, token, "/lists")
    _list_link(page, "Tatil").click()
    remove = _cards(page).filter(has_text=b["title"]).get_by_role("button", name=REMOVE_BUTTON)
    _click_and_wait(page, remove, _item_path(list_id, b["slug"]), "DELETE")
    expect(_heading(page, "Tatil")).to_be_visible()  # AC-reading-lists-026/1
    expect(_cards(page)).to_have_text(_card_texts([a]))  # AC-reading-lists-026/2
    page.reload()
    expect(_cards(page)).to_have_text(_card_texts([a]))  # AC-reading-lists-026/3


def test_rename_from_list_page(page, api, record_property):
    record_property("wi", "AC-reading-lists-027")
    username, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _open_as(page, username, token, f"/lists/{list_id}")
    page.get_by_role("button", name="Adını Değiştir").click()
    page.get_by_role("textbox", name="Liste adı", exact=True).fill("Gezi")
    save = page.get_by_role("button", name="Kaydet", exact=True)
    _click_and_wait(page, save, _list_path(list_id), "PUT")
    expect(_heading(page, "Gezi")).to_be_visible()  # AC-reading-lists-027/1
    page.goto("/lists")
    expect(_list_link(page, "Gezi")).to_be_visible()  # AC-reading-lists-027/2


def test_delete_from_list_page(page, api, base_url, record_property):
    record_property("wi", "AC-reading-lists-028")
    username, token = _register(api)
    list_id = _create_list(api, token, "Tatil")
    _add(api, token, list_id, _new_article(api)["slug"])
    # Kontrol listesi: `/lists` yüklenmeden sayılırsa "görünmez" satırı boş yere geçerdi.
    _create_list(api, token, "Kalan")
    _open_as(page, username, token, f"/lists/{list_id}")
    delete = page.get_by_role("button", name="Listeyi Sil", exact=True)
    dialog = page.get_by_role("dialog")
    delete.click()
    dialog.get_by_role("button", name="Vazgeç", exact=True).click()
    expect(dialog).to_be_hidden()
    expect(_heading(page, "Tatil")).to_be_visible()  # AC-reading-lists-028/1
    delete.click()
    dialog.get_by_role("button", name="Listeyi Sil", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/lists"))  # AC-reading-lists-028/2
    expect(_list_link(page, "Kalan")).to_be_visible()
    expect(_list_link(page, "Tatil")).to_have_count(0)  # AC-reading-lists-028/3


def test_empty_list_and_second_page(page, api, record_property):
    record_property("wi", "AC-reading-lists-029")
    _, author_token = _register(api)
    articles = [_create_article(api, author_token) for _ in range(21)]
    username, token = _register(api)
    empty = _create_list(api, token, "Boş")
    full = _create_list(api, token, "Dolu")
    # En yeni makale ilk eklenir: sıra yayımlanma zamanına değil ekleme zamanına göredir.
    for article in reversed(articles):
        _add(api, token, full, article["slug"])
    _open_as(page, username, token, f"/lists/{empty}")
    expect(page.locator(".empty-feed-message")).to_have_text("Bu listede yazı yok.")  # AC-reading-lists-029/1
    page.goto(f"/lists/{full}")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(_cards(page)).to_have_text(_card_texts([articles[-1]]))  # AC-reading-lists-029/2


def test_other_users_list_page(page, api, record_property):
    record_property("wi", "AC-reading-lists-030")
    _, first_token = _register(api)
    list_id = _create_list(api, first_token, "Tatil")
    username, token = _register(api)
    _open_as(page, username, token, f"/lists/{list_id}")
    not_found = page.locator(".not-found-page").get_by_text("Sayfa bulunamadı", exact=True)
    expect(not_found).to_be_visible()  # AC-reading-lists-030/1
    page.wait_for_load_state("networkidle")
    expect(page.get_by_text("Tatil")).to_have_count(0)  # AC-reading-lists-030/2
