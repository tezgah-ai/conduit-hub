"""saved-searches capability acceptance test'leri (black-box).

Kullanıcılar ve aranan kelimeler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
SEARCHES_PATH = "/api/user/saved-searches"
EXPORT_PATH = "/api/user/export"
SEARCH_NOT_FOUND = {"errors": {"savedSearch": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
NAME_BLANK = {"errors": {"searchName": ["can't be blank"]}}
NAME_TAKEN = {"errors": {"searchName": ["has already been taken"]}}
NAME_TOO_LONG = {"errors": {"searchName": ["is too long (maximum is 50 characters)"]}}
Q_BLANK = {"errors": {"q": ["can't be blank"]}}
Q_TOO_LONG = {"errors": {"q": ["is too long (maximum is 100 characters)"]}}
PERIOD_INVALID = {"errors": {"period": ["is invalid"]}}
SORT_INVALID = {"errors": {"sort": ["is invalid"]}}
LIMIT_REACHED = {"errors": {"savedSearches": ["limit reached"]}}
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
SAVE_SEARCH_BUTTON = re.compile(r"Aramayı Kaydet\s*$")
PHONE = {"width": 360, "height": 740}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _word(prefix="kelime"):
    """Küçük harfli, URL'de kodlanması gerekmeyen benzersiz tek kelime."""
    return f"{prefix}{uuid.uuid4().hex[:12]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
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


def _search_path(search_id):
    return f"{SEARCHES_PATH}/{search_id}"


def _post_search(api, token, **fields):
    return api.post(SEARCHES_PATH, {"savedSearch": fields}, token=token)


def _create_search(api, token, name, q="golang", **filters):
    """Ön koşul olarak arama kaydeder -> id."""
    status, body = _post_search(api, token, name=name, q=q, **filters)
    assert status == 201, f"ön koşul: arama kaydedilemedi ({status}, {body})"
    return body["savedSearch"]["id"]


def _rename(api, token, search_id, name):
    return api.put(_search_path(search_id), {"savedSearch": {"name": name}}, token=token)


def _searches(api, token):
    status, body = api.get(SEARCHES_PATH, token=token)
    assert status == 200, f"GET {SEARCHES_PATH} başarısız ({status}, {body})"
    return body["savedSearches"]


def _names(api, token):
    return [item["name"] for item in _searches(api, token)]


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


def _search_input(page):
    return page.locator('input[name="q"]')


def _cards(page):
    return page.locator(".article-preview")


def _section(page):
    return page.locator(".saved-searches")


def _saved_link(page, name):
    return _section(page).get_by_role("link", name=name, exact=True)


def _save_search_button(page, include_hidden=False):
    return page.get_by_role("button", name=SAVE_SEARCH_BUTTON, include_hidden=include_hidden)


def _name_field(page):
    return page.get_by_role("textbox", name="Arama adı", exact=True)


def _save_button(page):
    return page.get_by_role("button", name="Kaydet", exact=True)


def _edit_button(page):
    return _section(page).get_by_role("button", name="Düzenle", exact=True)


def _rename_buttons(page):
    return _section(page).get_by_role("button", name="Adını Değiştir", exact=True)


def _delete_buttons(page):
    return _section(page).get_by_role("button", name="Sil", exact=True)


def _is_saved_search_request(method):
    def predicate(response):
        path = urlsplit(response.url).path
        return path.startswith(SEARCHES_PATH) and response.request.method == method

    return predicate


# Arama kaydetme ve kayıtlı aramaları görme


def test_save_search_with_filters(api, record_property):
    record_property("wi", "AC-saved-searches-001")
    _, token = _register(api)
    status, body = _post_search(api, token, name="  Go yazıları  ", q="  golang  ", period="week", sort="favorites")
    assert status == 201  # AC-saved-searches-001/1
    saved = body["savedSearch"]
    assert saved["name"] == "Go yazıları"  # AC-saved-searches-001/2
    assert saved["q"] == "golang"  # AC-saved-searches-001/3
    assert (saved["period"], saved["sort"]) == ("week", "favorites")  # AC-saved-searches-001/4
    assert type(saved["id"]) is int  # AC-saved-searches-001/5


def test_searches_are_in_creation_order(api, record_property):
    record_property("wi", "AC-saved-searches-002")
    _, token = _register(api)
    _create_search(api, token, "B", period="week", sort="favorites")
    _create_search(api, token, "A", q="rust")
    status, body = api.get(SEARCHES_PATH, token=token)
    assert status == 200  # AC-saved-searches-002/1
    assert [item["name"] for item in body["savedSearches"]] == ["B", "A"]  # AC-saved-searches-002/2
    second = body["savedSearches"][1]
    assert (second["period"], second["sort"]) == (None, None)  # AC-saved-searches-002/3


# Kayıtlı arama alanlarının sınırları


def test_invalid_fields(api, record_property):
    record_property("wi", "AC-saved-searches-003")
    _, token = _register(api)
    valid = {"name": "Go", "q": "golang", "period": "week", "sort": "favorites"}
    invalid = (
        {"name": "   "},
        {"name": "a" * 51},
        {"q": "   "},
        {"q": "a" * 101},
        {"period": "abc"},
        {"sort": 5},
    )
    responses = [_post_search(api, token, **{**valid, **fields}) for fields in invalid]
    assert [status for status, _ in responses] == [422] * 6  # AC-saved-searches-003/1
    expected = [NAME_BLANK, NAME_TOO_LONG, Q_BLANK, Q_TOO_LONG, PERIOD_INVALID, SORT_INVALID]
    assert [body for _, body in responses] == expected  # AC-saved-searches-003/2
    assert _searches(api, token) == []  # AC-saved-searches-003/3


# Ad tekliği ve on arama sınırı


def test_duplicate_name(api, record_property):
    record_property("wi", "AC-saved-searches-004")
    _, token = _register(api)
    _create_search(api, token, "İş")
    status, body = _post_search(api, token, name="iş", q="golang")
    assert status == 422  # AC-saved-searches-004/1
    assert body == NAME_TAKEN  # AC-saved-searches-004/2
    _, other_token = _register(api)
    assert _post_search(api, other_token, name="İş", q="golang")[0] == 201  # AC-saved-searches-004/3


def test_at_most_ten_searches(api, record_property):
    record_property("wi", "AC-saved-searches-005")
    _, token = _register(api)
    ids = [_create_search(api, token, f"Arama {number}") for number in range(10)]
    status, body = _post_search(api, token, name="On birinci", q="golang")
    assert status == 422  # AC-saved-searches-005/1
    assert body == LIMIT_REACHED  # AC-saved-searches-005/2
    assert len(_searches(api, token)) == 10  # AC-saved-searches-005/3
    status, body = api.delete(_search_path(ids[0]), token=token)
    assert status == 204, f"ön koşul: arama silinemedi ({status}, {body})"
    assert _post_search(api, token, name="On birinci", q="golang")[0] == 201  # AC-saved-searches-005/4


# Kayıtlı aramanın adını değiştirme ve silme


def test_rename_changes_only_name(api, record_property):
    record_property("wi", "AC-saved-searches-006")
    _, token = _register(api)
    search_id = _create_search(api, token, "Go", q="golang", period="week")
    status, body = api.put(_search_path(search_id), {"savedSearch": {"name": "Gopher", "q": "rust"}}, token=token)
    assert status == 200  # AC-saved-searches-006/1
    saved = body["savedSearch"]
    assert saved["name"] == "Gopher"  # AC-saved-searches-006/2
    assert (saved["q"], saved["period"]) == ("golang", "week")  # AC-saved-searches-006/3


def test_rename_to_taken_or_blank_name(api, record_property):
    record_property("wi", "AC-saved-searches-007")
    _, token = _register(api)
    _create_search(api, token, "Tatil")
    search_id = _create_search(api, token, "İş")
    responses = [_rename(api, token, search_id, name) for name in ("tatil", "   ", "İŞ")]
    assert [status for status, _ in responses[:2]] == [422, 422]  # AC-saved-searches-007/1
    assert [body for _, body in responses[:2]] == [NAME_TAKEN, NAME_BLANK]  # AC-saved-searches-007/2
    assert responses[2][0] == 200  # AC-saved-searches-007/3


def test_delete_search(api, record_property):
    record_property("wi", "AC-saved-searches-008")
    _, token = _register(api)
    holiday = _create_search(api, token, "Tatil")
    _create_search(api, token, "İş")
    status, _ = api.delete(_search_path(holiday), token=token)
    assert status == 204  # AC-saved-searches-008/1
    assert _names(api, token) == ["İş"]  # AC-saved-searches-008/2
    assert api.delete(_search_path(holiday), token=token) == (404, SEARCH_NOT_FOUND)  # AC-saved-searches-008/3


# Kayıtlı aramalar yalnızca sahibinindir


def test_other_users_search(api, record_property):
    record_property("wi", "AC-saved-searches-009")
    _, first_token = _register(api)
    search_id = _create_search(api, first_token, "Tatil")
    _, second_token = _register(api)
    responses = [
        _rename(api, second_token, search_id, "Gezi"),
        api.delete(_search_path(search_id), token=second_token),
    ]
    assert [status for status, _ in responses] == [404, 404]  # AC-saved-searches-009/1
    assert [body for _, body in responses] == [SEARCH_NOT_FOUND, SEARCH_NOT_FOUND]  # AC-saved-searches-009/2
    assert _searches(api, second_token) == []  # AC-saved-searches-009/3
    assert _names(api, first_token) == ["Tatil"]  # AC-saved-searches-009/4


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-saved-searches-010")
    responses = [
        api.get(SEARCHES_PATH),
        api.post(SEARCHES_PATH, {"savedSearch": {"name": "Go", "q": "golang"}}),
        api.put(_search_path(1), {"savedSearch": {"name": "Gopher"}}),
        api.delete(_search_path(1)),
    ]
    assert [status for status, _ in responses] == [401] * 4  # AC-saved-searches-010/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 4  # AC-saved-searches-010/2


# Kayıtlı aramaları dışa aktarma


def test_export_contains_own_searches(api, record_property):
    record_property("wi", "AC-saved-searches-011")
    _, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _create_search(api, ali_token, "B", q="golang", period="week", sort="favorites")
    _create_search(api, ali_token, "A", q="rust")
    responses = [api.get(EXPORT_PATH, token=token) for token in (ali_token, veli_token)]
    assert [status for status, _ in responses] == [200, 200], f"dışa aktarma başarısız ({responses})"
    ali, veli = (body for _, body in responses)
    assert ali.get("savedSearches") == [  # AC-saved-searches-011/1
        {"name": "B", "q": "golang", "period": "week", "sort": "favorites", "notify": False},
        {"name": "A", "q": "rust", "period": None, "sort": None, "notify": False},
    ]
    assert veli.get("savedSearches") == []  # AC-saved-searches-011/2


# Ana sayfadan aramayı kaydetme


def test_save_visible_search(page, api, base_url, record_property):
    record_property("wi", "AC-saved-searches-012")
    u = _word()
    username, token = _register(api)
    path = f"/?q={u}&period=week&sort=favorites"
    _open_as(page, username, token, path)
    _save_search_button(page).click()
    _name_field(page).fill("Haftanın iyileri")
    with page.expect_response(_is_saved_search_request("POST")):
        _save_button(page).click()
    expect(_saved_link(page, "Haftanın iyileri")).to_be_visible()  # AC-saved-searches-012/1
    expect(page).to_have_url(_url(base_url, path))  # AC-saved-searches-012/2
    saved = [(item["q"], item["period"], item["sort"]) for item in _searches(api, token)]
    assert saved == [(u, "week", "favorites")]  # AC-saved-searches-012/3


def test_save_button_only_for_signed_in_search(page, api, record_property):
    record_property("wi", "AC-saved-searches-013")
    u = _word()
    username, token = _register(api)
    # Arama sonucunda bir kart olsun: ziyaretçi sayfasının yüklendiği bununla anlaşılır.
    _create_article(api, token, title=f"Baslik {u}")
    _open_as(page, username, token, "/")
    expect(_cards(page).first).to_be_visible()
    expect(_save_search_button(page, include_hidden=True)).to_have_count(0)
    expect(_section(page)).to_have_count(0)
    _search_input(page).press_sequentially(u)
    expect(_save_search_button(page)).to_be_visible()  # AC-saved-searches-013/1
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/?q={u}")
    expect(page.locator('.navbar a[href="/login"]')).to_have_count(1)
    expect(_search_input(page)).to_have_value(u)
    expect(_cards(page).filter(has_text=u)).to_be_visible()
    expect(_save_search_button(page, include_hidden=True)).to_have_count(0)  # AC-saved-searches-013/2


def test_save_errors(page, api, record_property):
    record_property("wi", "AC-saved-searches-014")
    u = _word()
    username, token = _register(api)
    for number in range(10):
        _create_search(api, token, f"Arama {number}")
    _open_as(page, username, token, f"/?q={u}")
    _save_search_button(page).click()
    _name_field(page).fill("")
    _save_button(page).click()
    expect(page.get_by_text("Arama adı boş bırakılamaz").first).to_be_visible()  # AC-saved-searches-014/1
    _name_field(page).fill("Arama 0")
    _save_button(page).click()
    expect(page.get_by_text("Arama adı zaten kullanılıyor").first).to_be_visible()  # AC-saved-searches-014/2
    _name_field(page).fill("Yeni arama")
    _save_button(page).click()
    limit = page.get_by_text("En fazla 10 arama kaydedebilirsiniz").first
    expect(limit).to_be_visible()  # AC-saved-searches-014/3
    expect(_name_field(page)).to_be_visible()  # AC-saved-searches-014/4


# Kayıtlı aramayı tek tıkla açma


def _is_filtered_list_request(u):
    def predicate(response):
        url = urlsplit(response.url)
        query = parse_qs(url.query)
        return (
            response.request.method == "GET"
            and url.path.endswith("/api/articles")
            and query.get("q") == [u]
            and query.get("period") == ["week"]
            and query.get("sort") == ["favorites"]
        )

    return predicate


def test_open_saved_search(page, api, base_url, record_property):
    record_property("wi", "AC-saved-searches-015")
    u = _word()
    _, author_token = _register(api)
    article = _create_article(api, author_token, title=f"Baslik {u}")
    username, token = _register(api)
    _create_search(api, token, "Go", q=u, period="week", sort="favorites")
    _open_as(page, username, token, "/")
    link = _saved_link(page, "Go")
    expect(link).to_be_visible()
    with page.expect_response(_is_filtered_list_request(u)):
        link.click()
    expect(page).to_have_url(_url(base_url, f"/?q={u}&period=week&sort=favorites"))  # AC-saved-searches-015/1
    expect(_search_input(page)).to_have_value(u)  # AC-saved-searches-015/2
    period = page.locator('select[name="period"]')
    sort = page.locator('select[name="sort"]')
    expect(period).to_be_visible()
    expect(sort).to_be_visible()
    expect(period.locator("option:checked")).to_have_text("Son bir hafta")
    expect(sort.locator("option:checked")).to_have_text("En çok beğenilen")  # AC-saved-searches-015/3
    # Süzülmemiş eski liste sayılmasın: `u` yalnızca bu makalede geçer.
    expect(_cards(page)).to_have_count(1)
    expect(_cards(page).filter(has_text=article["title"])).to_be_visible()  # AC-saved-searches-015/4


# Ana sayfada kayıtlı aramaları yönetme


def test_rename_from_home_page(page, api, record_property):
    record_property("wi", "AC-saved-searches-016")
    username, token = _register(api)
    _create_search(api, token, "Go")
    _open_as(page, username, token, "/")
    _edit_button(page).click()
    _rename_buttons(page).click()
    _name_field(page).fill("Gopher")
    with page.expect_response(_is_saved_search_request("PUT")):
        _save_button(page).click()
    expect(_saved_link(page, "Gopher")).to_be_visible()  # AC-saved-searches-016/1
    page.reload()
    expect(_saved_link(page, "Gopher")).to_be_visible()  # AC-saved-searches-016/2
    expect(page.get_by_role("link", name="Go", exact=True)).to_have_count(0)  # AC-saved-searches-016/3


def test_delete_from_home_page(page, api, record_property):
    record_property("wi", "AC-saved-searches-017")
    username, token = _register(api)
    _create_search(api, token, "Go")
    _open_as(page, username, token, "/")
    _edit_button(page).click()
    with page.expect_response(_is_saved_search_request("DELETE")):
        _delete_buttons(page).click()
    expect(_section(page)).to_have_count(0)  # AC-saved-searches-017/1
    assert _searches(api, token) == []  # AC-saved-searches-017/2


def test_failed_delete(page, api, record_property):
    record_property("wi", "AC-saved-searches-018")
    username, token = _register(api)
    search_id = _create_search(api, token, "Go")
    page.route(
        f"**{_search_path(search_id)}",
        lambda route: route.fulfill(status=500, body="error"),
    )
    _open_as(page, username, token, "/")
    _edit_button(page).click()
    with page.expect_response(_is_saved_search_request("DELETE")):
        _delete_buttons(page).click()
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-saved-searches-018/1
    expect(_saved_link(page, "Go")).to_be_visible()  # AC-saved-searches-018/2


def test_long_names_fit_on_phone(page, api, record_property):
    record_property("wi", "AC-saved-searches-019")
    username, token = _register(api)
    for number in range(10):
        name = f"{number:02d}{uuid.uuid4().hex}" + "W" * 16  # 50 karakter, boşluksuz
        _create_search(api, token, name)
    page.set_viewport_size(PHONE)
    _open_as(page, username, token, "/")
    _edit_button(page).click()
    expect(_rename_buttons(page)).to_have_count(10)
    expect(_delete_buttons(page)).to_have_count(10)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-saved-searches-019/1
    buttons = (_rename_buttons(page).first, _delete_buttons(page).first)
    for button in buttons:
        expect(button).to_be_visible()
    boxes = [button.bounding_box() for button in buttons]
    assert all(box["x"] >= 0 and box["x"] + box["width"] <= PHONE["width"] for box in boxes)  # AC-saved-searches-019/2
