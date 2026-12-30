"""profile-links capability acceptance test'leri (black-box).

Her test kendi benzersiz kullanıcısını oluşturur; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
NAME_FIELD = "Adres adı"
URL_FIELD = "Web adresi"
ADD_LINK = "Adres ekle"
MOVE_UP = "Yukarı taşı"
MOVE_DOWN = "Aşağı taşı"
REMOVE_LINK = "Adresi sil"
SAVE = "Ayarları Kaydet"
PHONE = {"width": 360, "height": 740}
# Ölçümlerde alt piksel yuvarlama payı.
EPSILON = 0.01

INVALID_LINKS = {"errors": {"links": ["is invalid"]}}
INVALID_URL = {"errors": {"linkUrl": ["is invalid"]}}


# API yardımcıları


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _link(name, url=None):
    return {"name": name, "url": url or f"https://example.com/{uuid.uuid4().hex[:10]}"}


def _links(*names):
    return [_link(name) for name in names]


def _update(api, token, fields):
    """`PUT /api/user` -> (status, cevap gövdesi)."""
    return api.put("/api/user", {"user": fields}, token=token)


def _put_links(api, token, links):
    return _update(api, token, {"links": links})


def _register_with_links(api, *names):
    """Verilen adlarda adresleri olan yeni kullanıcı -> (bilgiler, token, adresler)."""
    user, token = _register(api)
    links = _links(*names)
    status, body = _put_links(api, token, links)
    assert status == 200, f"ön koşul: adresler kaydedilemedi ({status}, {body})"
    return user, token, links


def _current_user(api, token):
    status, body = api.get("/api/user", token=token)
    assert status == 200, f"GET /api/user başarısız ({status}, {body})"
    return body["user"]


def _profile(api, username):
    """Token'sız `GET /api/profiles/<username>`."""
    status, body = api.get(f"/api/profiles/{username}")
    assert status == 200, f"profil okunamadı ({status}, {body})"
    return body["profile"]


def _user_links(body):
    """Cevaptaki `user.links`; yoksa `alan yok`."""
    return ((body or {}).get("user") or {}).get("links", "alan yok")


def _first_link(body):
    links = _user_links(body)
    return links[0] if isinstance(links, list) and links else {}


# Tarayıcı yardımcıları


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _names(page):
    return page.get_by_label(NAME_FIELD, exact=True)


def _urls(page):
    return page.get_by_label(URL_FIELD, exact=True)


def _profile_links(page):
    return page.locator(".user-info .profile-links").get_by_role("link")


def _open_settings(page, token, user):
    """`/settings` sayfasını açar ve form kullanıcının bilgileriyle dolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(user["username"])


def _expect_rows(page, links):
    """Adres satırları verilen değerleri verilen sırayla gösterir."""
    expect(_names(page)).to_have_count(len(links))
    expect(_urls(page)).to_have_count(len(links))
    for index, link in enumerate(links):
        expect(_names(page).nth(index)).to_be_visible()
        expect(_names(page).nth(index)).to_have_value(link["name"])
        expect(_urls(page).nth(index)).to_be_visible()
        expect(_urls(page).nth(index)).to_have_value(link["url"])


def _add_row(page, name="", url=""):
    """`Adres ekle` ile yeni satır açar ve verilen değerleri yazar."""
    index = _names(page).count()
    _button(page, ADD_LINK).click()
    expect(_names(page)).to_have_count(index + 1)
    if name:
        _names(page).nth(index).fill(name)
    if url:
        _urls(page).nth(index).fill(url)


def _save(page):
    """`Ayarları Kaydet` butonuna basar ve `PUT /api/user` cevabının tamamlanmasını bekler."""
    with page.expect_response(lambda r: r.url.endswith("/api/user") and r.request.method == "PUT") as info:
        _button(page, SAVE).click()
    info.value.finished()


def _open_profile(page, username):
    """Profil sayfasını açar ve profil yüklenene kadar bekler."""
    page.goto(f"/profile/{username}")
    expect(page.locator(".user-info").get_by_role("heading", name=username, exact=True)).to_be_visible()
    page.wait_for_load_state("networkidle")


def _expect_profile_links(page, *names):
    links = _profile_links(page)
    expect(links).to_have_text(list(names))
    for index in range(len(names)):
        expect(links.nth(index)).to_be_visible()


def _overflow(page):
    return page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")


# Adreslerin kaydedilmesi


def test_add_links(api, record_property):
    record_property("wi", "AC-profile-links-001")
    user, token = _register(api)
    links = _links("Blog", "Kod")
    status, body = _put_links(api, token, links)
    assert (status, _user_links(body)) == (200, links)  # AC-profile-links-001/1
    assert _profile(api, user["username"]).get("links") == links  # AC-profile-links-001/2


def test_user_without_links(api, record_property):
    record_property("wi", "AC-profile-links-002")
    user, token = _register(api)
    current = _current_user(api, token)
    profile = _profile(api, user["username"])
    assert current.get("links") == []  # AC-profile-links-002/1
    assert profile.get("links") == []  # AC-profile-links-002/2


def test_reorder_links(api, record_property):
    record_property("wi", "AC-profile-links-003")
    user, token, (a, b, c) = _register_with_links(api, "A", "B", "C")
    status, body = _put_links(api, token, [c, a, b])
    assert status == 200, f"ön koşul: sıra değiştirilemedi ({status}, {body})"
    assert _profile(api, user["username"]).get("links") == [c, a, b]  # AC-profile-links-003/1


def test_remove_links(api, record_property):
    record_property("wi", "AC-profile-links-004")
    _, token, (_a, b) = _register_with_links(api, "A", "B")
    _, first = _put_links(api, token, [b])
    _, second = _put_links(api, token, [])
    assert _user_links(first) == [b]  # AC-profile-links-004/1
    assert _user_links(second) == []  # AC-profile-links-004/2


def test_update_without_links_field(api, record_property):
    record_property("wi", "AC-profile-links-005")
    _, token, links = _register_with_links(api, "A", "B")
    _, body = _update(api, token, {"bio": "yeni"})
    assert _user_links(body) == links  # AC-profile-links-005/1


# Adres sayısı ve alanlarının sınırları


def test_five_link_limit(api, record_property):
    record_property("wi", "AC-profile-links-006")
    _, token, _ = _register_with_links(api, "A")
    six = _links("1", "2", "3", "4", "5", "6")
    five = six[:5]
    status, body = _put_links(api, token, six)
    assert (status, body) == (422, {"errors": {"links": ["can't have more than 5 items"]}})  # AC-profile-links-006/1
    status, body = _put_links(api, token, five)
    assert (status, _user_links(body)) == (200, five)  # AC-profile-links-006/2


def test_blank_or_missing_fields(api, record_property):
    record_property("wi", "AC-profile-links-007")
    _, token = _register(api)
    blank_name = _put_links(api, token, [{"name": "   ", "url": "https://example.com"}])
    missing_url = _put_links(api, token, [{"name": "Blog"}])
    assert blank_name == (422, {"errors": {"linkName": ["can't be blank"]}})  # AC-profile-links-007/1
    assert missing_url == (422, {"errors": {"linkUrl": ["can't be blank"]}})  # AC-profile-links-007/2


def test_malformed_url(api, record_property):
    record_property("wi", "AC-profile-links-008")
    _, token = _register(api)
    urls = ("javascript:alert(1)", "example.com", "https://example.com/a b")
    results = [_put_links(api, token, [{"name": "Blog", "url": url}]) for url in urls]
    assert results == [(422, INVALID_URL)] * 3  # AC-profile-links-008/1


def test_length_limits(api, record_property):
    record_property("wi", "AC-profile-links-009")
    _, token = _register(api)
    prefix = "https://example.com/"
    long_name = _put_links(api, token, [_link("a" * 51)])
    long_url = _put_links(api, token, [_link("Blog", prefix.ljust(2001, "a"))])
    status, body = _put_links(api, token, [_link("a" * 50, prefix.ljust(2000, "a"))])
    assert long_name == (422, {"errors": {"linkName": ["is too long (maximum is 50 characters)"]}})  # AC-profile-links-009/1
    assert long_url == (422, {"errors": {"linkUrl": ["is too long (maximum is 2000 characters)"]}})  # AC-profile-links-009/2
    assert status == 200, body  # AC-profile-links-009/3


def test_wrong_type(api, record_property):
    record_property("wi", "AC-profile-links-010")
    _, token = _register(api)
    results = [_put_links(api, token, value) for value in ("x", None, [1])]
    assert results == [(422, INVALID_LINKS)] * 3  # AC-profile-links-010/1


def test_edges_are_trimmed(api, record_property):
    record_property("wi", "AC-profile-links-011")
    _, token = _register(api)
    status, body = _put_links(api, token, [{"name": "  Blogum  ", "url": "  https://example.com/blog  "}])
    assert status == 200, f"ön koşul: adres kaydedilemedi ({status}, {body})"
    assert _first_link(body).get("name") == "Blogum"  # AC-profile-links-011/1
    assert _first_link(body).get("url") == "https://example.com/blog"  # AC-profile-links-011/2


def test_rejected_update_is_not_partially_applied(api, record_property):
    record_property("wi", "AC-profile-links-012")
    _, token, links = _register_with_links(api, "Blog")
    status, _body = _update(api, token, {"bio": "yeni", "links": [{"name": "Kod", "url": "example.com"}]})
    assert status == 422  # AC-profile-links-012/1
    current = _current_user(api, token)
    assert (current["bio"], current.get("links")) == (None, links)  # AC-profile-links-012/2


# Profil sayfasında adresler


def test_visitor_sees_links(page, api, record_property):
    record_property("wi", "AC-profile-links-013")
    user, _, links = _register_with_links(api, "Blogum", "Kodlarım")
    _open_profile(page, user["username"])
    _expect_profile_links(page, "Blogum", "Kodlarım")  # AC-profile-links-013/1
    hrefs = [_profile_links(page).nth(index).get_attribute("href") for index in range(2)]
    assert hrefs == [link["url"] for link in links]  # AC-profile-links-013/2


def test_no_list_without_links(page, api, record_property):
    record_property("wi", "AC-profile-links-014")
    user, _ = _register(api)
    _open_profile(page, user["username"])
    expect(page.locator(".profile-links")).to_have_count(0)  # AC-profile-links-014/1


def test_long_name_on_phone(page, api, record_property):
    record_property("wi", "AC-profile-links-015")
    name = "W" * 50
    user, _, _ = _register_with_links(api, name)
    page.set_viewport_size(PHONE)
    _open_profile(page, user["username"])
    _expect_profile_links(page, name)
    assert _overflow(page) <= 0  # AC-profile-links-015/1


# Ayarlardan adres düzenleme


def test_add_links_in_settings(page, api, record_property):
    record_property("wi", "AC-profile-links-016")
    user, token = _register(api)
    links = _links("Blogum", "Kodlarım")
    _open_settings(page, token, user)
    for link in links:
        _add_row(page, link["name"], link["url"])
    _save(page)
    page.reload()
    _expect_rows(page, links)  # AC-profile-links-016/1
    _open_profile(page, user["username"])
    _expect_profile_links(page, "Blogum", "Kodlarım")  # AC-profile-links-016/2


def test_reorder_in_settings(page, api, record_property):
    record_property("wi", "AC-profile-links-017")
    user, token, links = _register_with_links(api, "A", "B")
    _open_settings(page, token, user)
    _expect_rows(page, links)
    _button(page, MOVE_UP).nth(1).click()
    _save(page)
    _open_profile(page, user["username"])
    _expect_profile_links(page, "B", "A")  # AC-profile-links-017/1


def test_remove_in_settings(page, api, record_property):
    record_property("wi", "AC-profile-links-018")
    user, token, links = _register_with_links(api, "Blogum")
    _open_settings(page, token, user)
    _expect_rows(page, links)
    _button(page, REMOVE_LINK).click()
    _save(page)
    _open_profile(page, user["username"])
    expect(page.locator(".profile-links")).to_have_count(0)  # AC-profile-links-018/1


# Ayarlarda adres satırlarının sınırları


def test_no_more_rows_after_fifth(page, api, record_property):
    record_property("wi", "AC-profile-links-019")
    user, token, links = _register_with_links(api, "A", "B", "C", "D")
    _open_settings(page, token, user)
    _expect_rows(page, links)
    _button(page, ADD_LINK).click()
    _expect_rows(page, [*links, {"name": "", "url": ""}])  # AC-profile-links-019/1
    expect(_button(page, ADD_LINK)).to_be_disabled()  # AC-profile-links-019/2


def test_malformed_url_in_form(page, api, record_property):
    record_property("wi", "AC-profile-links-020")
    user, token = _register(api)
    _open_settings(page, token, user)
    _add_row(page, "Blogum", "example.com")
    _button(page, SAVE).click()
    error = page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*Web adresi geçersiz\s*$"))
    expect(error).to_be_visible()  # AC-profile-links-020/1
    _expect_rows(page, [{"name": "Blogum", "url": "example.com"}])  # AC-profile-links-020/2


def test_empty_row_is_not_saved(page, api, record_property):
    record_property("wi", "AC-profile-links-021")
    user, token = _register(api)
    _open_settings(page, token, user)
    _add_row(page)
    _save(page)
    # Hata listesinin yokluğu kayıttan önce de doğrudur; cevabın ekrana yansıması için beklenir.
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1000)
    assert _current_user(api, token).get("links") == []  # AC-profile-links-021/1
    expect(page.locator(".error-messages:visible")).to_have_count(0)  # AC-profile-links-021/2


def test_link_rows_on_phone(page, api, record_property):
    record_property("wi", "AC-profile-links-022")
    user, token, links = _register_with_links(api, "A", "B", "C", "D", "E")
    page.set_viewport_size(PHONE)
    _open_settings(page, token, user)
    _expect_rows(page, links)
    page.wait_for_load_state("networkidle")
    assert _overflow(page) <= 0  # AC-profile-links-022/1
    heights = {}
    for name, count in ((ADD_LINK, 1), (MOVE_UP, 5), (MOVE_DOWN, 5), (REMOVE_LINK, 5)):
        expect(_button(page, name)).to_have_count(count)
        for index in range(count):
            button = _button(page, name).nth(index)
            expect(button).to_be_visible()
            heights[f"{name} {index + 1}"] = button.bounding_box()["height"]
    assert min(heights.values()) >= 44 - EPSILON, heights  # AC-profile-links-022/2
