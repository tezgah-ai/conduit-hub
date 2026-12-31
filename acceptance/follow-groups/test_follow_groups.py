"""follow-groups capability acceptance test'leri (black-box).

Senaryolardaki `veli`, `x`, `y`, `a` ve `b` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
GROUPS_PATH = "/api/user/groups"
GROUP_NOT_FOUND = {"errors": {"group": ["not found"]}}
PROFILE_NOT_FOUND = {"errors": {"profile": ["not found"]}}
NOT_FOLLOWED = {"errors": {"author": ["is not followed"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
NAME_BLANK = {"errors": {"name": ["can't be blank"]}}
NAME_TAKEN = {"errors": {"name": ["has already been taken"]}}
NAME_TOO_LONG = {"errors": {"name": ["is too long (maximum is 50 characters)"]}}
NAME_INVALID = {"errors": {"name": ["is invalid"]}}
GROUP_LIMIT = {"errors": {"groups": ["limit reached (maximum is 10)"]}}
LIMIT_INVALID = {"errors": {"limit": ["is invalid"]}}
# Web isteklerinin adresleri
GROUPS_URL = re.compile(r"/api/user/groups$")
GROUP_URL = re.compile(r"/api/user/groups/\d+$")
AUTHOR_URL = re.compile(r"/api/user/groups/\d+/authors/[^/]+$")
FOLLOW_URL = re.compile(r"/api/profiles/[^/]+/follow$")
YOUR_FEED = "/?feed=following"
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


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: yazar takip edilemedi ({status}, {body})"


def _followed_author(api, token, prefix="veli"):
    """Yeni bir yazar kaydeder ve takip eder -> (username, yazarın token'ı)."""
    username, author_token = _register(api, prefix)
    _follow(api, token, username)
    return username, author_token


def _group_path(group_id):
    return f"{GROUPS_PATH}/{group_id}"


def _author_path(group_id, username):
    return f"{GROUPS_PATH}/{group_id}/authors/{username}"


def _articles_path(group_id):
    return f"{GROUPS_PATH}/{group_id}/articles"


def _post_group(api, token, name):
    return api.post(GROUPS_PATH, {"group": {"name": name}}, token=token)


def _rename(api, token, group_id, name):
    return api.put(_group_path(group_id), {"group": {"name": name}}, token=token)


def _create_group(api, token, name, authors=()):
    """Ön koşul olarak grup açar, verilen yazarları ekler -> id."""
    status, body = _post_group(api, token, name)
    assert status == 201, f"ön koşul: grup açılamadı ({status}, {body})"
    group_id = body["group"]["id"]
    for username in authors:
        status, body = api.post(_author_path(group_id, username), token=token)
        assert status == 200, f"ön koşul: yazar gruba eklenemedi ({status}, {body})"
    return group_id


def _groups(api, token):
    status, body = api.get(GROUPS_PATH, token=token)
    assert status == 200, f"GET {GROUPS_PATH} başarısız ({status}, {body})"
    return body["groups"]


def _names_and_authors(api, token):
    return [(group["name"], group["authors"]) for group in _groups(api, token)]


def _group_articles(api, token, group_id, query=""):
    path = _articles_path(group_id) + (f"?{query}" if query else "")
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _following(api, token, username):
    status, body = api.get(f"/api/profiles/{username}", token=token)
    assert status == 200, f"ön koşul: profil okunamadı ({status}, {body})"
    return body["profile"]["following"]


def _titles(body):
    return [article["title"] for article in body["articles"]]


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    # Dar ekranda menüde username yerine `Profil` yazar; linkin adresi her genişlikte aynıdır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _named_button(page, label, username):
    # Düğmedeki ikon karakteri ada karışabilir.
    return page.get_by_role("button", name=re.compile(rf"{label}: {re.escape(username)}\s*$"))


def _add_to_group_button(page, username):
    return _named_button(page, "Gruba Ekle", username)


def _checkbox(page, name):
    return page.get_by_role("checkbox", name=name, exact=True)


def _new_name_field(page):
    return page.get_by_role("textbox", name="Yeni grup adı")


def _create_button(page):
    return page.get_by_role("button", name="Oluştur", exact=True)


def _click_and_wait(page, target, url, method):
    """Öğeye basar ve `url` kalıbındaki isteğin cevabını bekler."""
    expect(target).to_be_visible()
    with page.expect_response(lambda r: url.search(r.url) and r.request.method == method):
        target.click()


def _group_link(page, name):
    """Grup linki; adın yanında yazar sayısı da linkin içinde olabilir."""
    return page.get_by_role("link", name=re.compile(rf"^\s*{re.escape(name)}(\s|\d|$)"))


def _heading(page, name):
    return page.get_by_role("heading", name=name, exact=True)


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


def _mark_no_reload(page):
    page.evaluate("() => { window.__noReload = 1 }")


def _not_reloaded(page):
    return page.evaluate("() => window.__noReload") == 1


# Grup açma ve grupları görme


def test_create_groups_in_order(api, record_property):
    record_property("wi", "AC-follow-groups-001")
    _, token = _register(api)
    responses = [_post_group(api, token, name) for name in ("  Yemek  ", "Yazılım")]
    assert [status for status, _body in responses] == [201, 201]  # AC-follow-groups-001/1
    assert [body["group"]["name"] for _status, body in responses] == ["Yemek", "Yazılım"]  # AC-follow-groups-001/2
    assert [body["group"]["authors"] for _status, body in responses] == [[], []]  # AC-follow-groups-001/3
    assert [group["name"] for group in _groups(api, token)] == ["Yemek", "Yazılım"]  # AC-follow-groups-001/4


def test_invalid_group_names(api, record_property):
    record_property("wi", "AC-follow-groups-002")
    _, token = _register(api)
    responses = [_post_group(api, token, name) for name in ("   ", "a" * 51, 5)]
    assert [status for status, _body in responses] == [422] * 3  # AC-follow-groups-002/1
    assert [body for _status, body in responses] == [NAME_BLANK, NAME_TOO_LONG, NAME_INVALID]  # AC-follow-groups-002/2
    assert _groups(api, token) == []  # AC-follow-groups-002/3


def test_duplicate_group_name(api, record_property):
    record_property("wi", "AC-follow-groups-003")
    _, token = _register(api)
    _, other_token = _register(api)
    _create_group(api, token, "İş")
    status, body = _post_group(api, token, "iş")
    assert status == 422  # AC-follow-groups-003/1
    assert body == NAME_TAKEN  # AC-follow-groups-003/2
    other_status, _other = _post_group(api, other_token, "İş")
    assert other_status == 201  # AC-follow-groups-003/3


def test_eleventh_group_is_rejected(api, record_property):
    record_property("wi", "AC-follow-groups-004")
    _, token = _register(api)
    group_ids = [_create_group(api, token, f"Grup {number}") for number in range(1, 11)]
    status, body = _post_group(api, token, "Yemek")
    assert status == 422  # AC-follow-groups-004/1
    assert body == GROUP_LIMIT  # AC-follow-groups-004/2
    deleted_status, deleted = api.delete(_group_path(group_ids[0]), token=token)
    assert deleted_status == 204, f"ön koşul: grup silinemedi ({deleted_status}, {deleted})"
    again_status, _again = _post_group(api, token, "Yemek")
    assert again_status == 201  # AC-follow-groups-004/3


# Grubun adını değiştirme ve silme


def test_rename_group(api, record_property):
    record_property("wi", "AC-follow-groups-005")
    _, token = _register(api)
    veli, _ = _followed_author(api, token)
    group_id = _create_group(api, token, "Yemek", [veli])
    _create_group(api, token, "İş")
    status, body = _rename(api, token, group_id, "Mutfak")
    assert (status, body["group"]["name"]) == (200, "Mutfak")  # AC-follow-groups-005/1
    assert _rename(api, token, group_id, "iş") == (422, NAME_TAKEN)  # AC-follow-groups-005/2
    assert dict(_names_and_authors(api, token)).get("Mutfak") == [veli]  # AC-follow-groups-005/3


def test_delete_group(api, record_property):
    record_property("wi", "AC-follow-groups-006")
    _, token = _register(api)
    veli, _ = _followed_author(api, token)
    group_id = _create_group(api, token, "Yemek", [veli])
    _create_group(api, token, "İş", [veli])
    status, _body = api.delete(_group_path(group_id), token=token)
    assert status == 204  # AC-follow-groups-006/1
    assert _names_and_authors(api, token) == [("İş", [veli])]  # AC-follow-groups-006/2
    assert _following(api, token, veli) is True  # AC-follow-groups-006/3
    assert api.delete(_group_path(group_id), token=token) == (404, GROUP_NOT_FOUND)  # AC-follow-groups-006/4


# Gruba yazar ekleme ve çıkarma


def test_author_in_two_groups(api, record_property):
    record_property("wi", "AC-follow-groups-007")
    _, token = _register(api)
    veli, _ = _followed_author(api, token)
    food = _create_group(api, token, "Yemek")
    software = _create_group(api, token, "Yazılım")
    responses = [api.post(_author_path(group_id, veli), token=token) for group_id in (food, software, food)]
    assert [status for status, _body in responses] == [200] * 3  # AC-follow-groups-007/1
    assert [body["group"]["authors"] for _status, body in responses] == [[veli]] * 3  # AC-follow-groups-007/2


def test_remove_author_from_group(api, record_property):
    record_property("wi", "AC-follow-groups-008")
    _, token = _register(api)
    veli, _ = _followed_author(api, token)
    food = _create_group(api, token, "Yemek", [veli])
    _create_group(api, token, "Yazılım", [veli])
    responses = [api.delete(_author_path(food, veli), token=token) for _ in range(2)]
    assert [(status, body["group"]["authors"]) for status, body in responses] == [(200, [])] * 2  # AC-follow-groups-008/1
    assert dict(_names_and_authors(api, token)).get("Yazılım") == [veli]  # AC-follow-groups-008/2
    assert _following(api, token, veli) is True  # AC-follow-groups-008/3


def test_users_that_cannot_be_added(api, record_property):
    record_property("wi", "AC-follow-groups-009")
    me, token = _register(api)
    veli, _ = _register(api, "veli")
    group_id = _create_group(api, token, "Yemek")
    usernames = (veli, me, _unique("nobody"))
    responses = [api.post(_author_path(group_id, username), token=token) for username in usernames]
    assert responses[:2] == [(422, NOT_FOLLOWED)] * 2  # AC-follow-groups-009/1
    assert responses[2] == (404, PROFILE_NOT_FOUND)  # AC-follow-groups-009/2
    assert _names_and_authors(api, token) == [("Yemek", [])]  # AC-follow-groups-009/3


# Takip bitince gruptan düşme


def test_unfollow_and_follow_again(api, record_property):
    record_property("wi", "AC-follow-groups-010")
    _, token = _register(api)
    veli, _ = _followed_author(api, token)
    _create_group(api, token, "Yemek", [veli])
    _create_group(api, token, "Yazılım", [veli])
    status, body = api.delete(f"/api/profiles/{veli}/follow", token=token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"
    _follow(api, token, veli)
    assert _names_and_authors(api, token) == [("Yemek", []), ("Yazılım", [])]  # AC-follow-groups-010/1


def test_block_and_account_deletion_remove_members(api, record_property):
    record_property("wi", "AC-follow-groups-011")
    me, token = _register(api)
    a, a_token = _followed_author(api, token, "a")
    b, b_token = _followed_author(api, token, "b")
    _create_group(api, token, "Yemek", [a, b])
    status, body = api.post(f"/api/profiles/{me}/block", token=a_token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, b_token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _names_and_authors(api, token) == [("Yemek", [])]  # AC-follow-groups-011/1


# Grubun yazıları


def test_group_articles_only_from_members(api, record_property):
    record_property("wi", "AC-follow-groups-012")
    _, token = _register(api)
    x, x_token = _followed_author(api, token, "x")
    _, y_token = _followed_author(api, token, "y")
    group_id = _create_group(api, token, "Yemek", [x])
    a = _create_article(api, x_token, title=_unique("A"))
    _create_article(api, y_token, title=_unique("B"))
    c = _create_article(api, x_token, title=_unique("C"))
    _create_article(api, x_token, title=_unique("Taslak"), draft=True)
    first = _group_articles(api, token, group_id)
    second = _group_articles(api, token, group_id, "limit=1&offset=1")
    assert _titles(first) == [c["title"], a["title"]]  # AC-follow-groups-012/1
    assert _titles(second) == [a["title"]]  # AC-follow-groups-012/2
    assert [first["articlesCount"], second["articlesCount"]] == [2, 2]  # AC-follow-groups-012/3
    assert all("body" not in article for article in first["articles"] + second["articles"])  # AC-follow-groups-012/4


def test_empty_group_and_invalid_limit(api, record_property):
    record_property("wi", "AC-follow-groups-013")
    _, token = _register(api)
    group_id = _create_group(api, token, "Yemek")
    _, author_token = _followed_author(api, token)
    _create_article(api, author_token)
    body = _group_articles(api, token, group_id)
    assert (body["articles"], body["articlesCount"]) == ([], 0)  # AC-follow-groups-013/1
    assert api.get(f"{_articles_path(group_id)}?limit=-1", token=token) == (422, LIMIT_INVALID)  # AC-follow-groups-013/2


def test_group_articles_hide_muted_author_and_tag(api, record_property):
    record_property("wi", "AC-follow-groups-014")
    _, token = _register(api)
    x, x_token = _followed_author(api, token, "x")
    y, y_token = _followed_author(api, token, "y")
    group_id = _create_group(api, token, "Yemek", [x, y])
    tag = _unique("t")
    status, body = api.post(f"/api/profiles/{x}/mute", token=token)
    assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
    status, body = api.post(f"/api/tags/{tag}/mute", token=token)
    assert status == 200, f"ön koşul: etiket susturulamadı ({status}, {body})"
    _create_article(api, y_token, title=_unique("A"), tagList=[tag])
    b = _create_article(api, y_token, title=_unique("B"))
    _create_article(api, x_token, title=_unique("C"))
    listed = _group_articles(api, token, group_id)
    assert _titles(listed) == [b["title"]]  # AC-follow-groups-014/1
    assert listed["articlesCount"] == 1  # AC-follow-groups-014/2
    assert x in dict(_names_and_authors(api, token))["Yemek"]  # AC-follow-groups-014/3


# Gruplar yalnızca sahibinindir


def test_other_users_group(api, record_property):
    record_property("wi", "AC-follow-groups-015")
    _, owner_token = _register(api)
    veli, _ = _followed_author(api, owner_token)
    group_id = _create_group(api, owner_token, "Yemek", [veli])
    _, token = _register(api)
    _follow(api, token, veli)
    responses = [
        api.get(_articles_path(group_id), token=token),
        _rename(api, token, group_id, "Mutfak"),
        api.post(_author_path(group_id, veli), token=token),
        api.delete(_author_path(group_id, veli), token=token),
        api.delete(_group_path(group_id), token=token),
    ]
    assert responses == [(404, GROUP_NOT_FOUND)] * 5  # AC-follow-groups-015/1
    assert _groups(api, token) == []  # AC-follow-groups-015/2
    assert _names_and_authors(api, owner_token) == [("Yemek", [veli])]  # AC-follow-groups-015/3


def test_requests_without_token_and_invalid_ids(api, record_property):
    record_property("wi", "AC-follow-groups-016")
    _, token = _register(api)
    anonymous = [api.get(GROUPS_PATH), api.post(GROUPS_PATH, {"group": {"name": "Yemek"}})]
    invalid = [api.get(_articles_path(group_id), token=token) for group_id in ("abc", "99999999999999999999")]
    assert anonymous == [(401, TOKEN_MISSING)] * 2  # AC-follow-groups-016/1
    assert invalid == [(404, GROUP_NOT_FOUND)] * 2  # AC-follow-groups-016/2


# Profil sayfasında gruba ekleme


def test_add_and_remove_from_profile_panel(page, api, record_property):
    record_property("wi", "AC-follow-groups-017")
    username, token = _register(api)
    veli, _ = _followed_author(api, token)
    _create_group(api, token, "Yemek")
    _create_group(api, token, "Yazılım")
    _open_as(page, username, token, f"/profile/{veli}")
    _add_to_group_button(page, veli).click()
    _click_and_wait(page, _checkbox(page, "Yemek"), AUTHOR_URL, "POST")
    expect(_checkbox(page, "Yemek")).to_be_checked()
    _click_and_wait(page, _checkbox(page, "Yazılım"), AUTHOR_URL, "POST")
    expect(_checkbox(page, "Yazılım")).to_be_checked()
    _click_and_wait(page, _checkbox(page, "Yazılım"), AUTHOR_URL, "DELETE")
    expect(_checkbox(page, "Yazılım")).not_to_be_checked()

    page.reload()
    _add_to_group_button(page, veli).click()
    expect(_checkbox(page, "Yemek")).to_be_checked()  # AC-follow-groups-017/1
    expect(_checkbox(page, "Yazılım")).to_be_visible()
    expect(_checkbox(page, "Yazılım")).not_to_be_checked()  # AC-follow-groups-017/2


def test_create_group_from_profile_panel(page, api, record_property):
    record_property("wi", "AC-follow-groups-018")
    username, token = _register(api)
    veli, _ = _followed_author(api, token)
    _open_as(page, username, token, f"/profile/{veli}")
    _add_to_group_button(page, veli).click()
    _new_name_field(page).fill("Yemek")
    _click_and_wait(page, _create_button(page), AUTHOR_URL, "POST")
    expect(_checkbox(page, "Yemek")).to_be_visible()
    expect(_checkbox(page, "Yemek")).to_be_checked()  # AC-follow-groups-018/1
    assert dict(_names_and_authors(api, token)).get("Yemek") == [veli]  # AC-follow-groups-018/2


def test_add_to_group_button_depends_on_follow(page, api, record_property):
    record_property("wi", "AC-follow-groups-019")
    username, token = _register(api)
    veli, _ = _register(api, "veli")
    _open_as(page, username, token, f"/profile/{veli}")
    follow = _named_button(page, "Takip et", veli)
    expect(follow).to_be_visible()
    _settle(page)
    expect(_add_to_group_button(page, veli)).to_have_count(0)  # AC-follow-groups-019/1
    _mark_no_reload(page)
    _click_and_wait(page, follow, FOLLOW_URL, "POST")
    expect(_add_to_group_button(page, veli)).to_be_visible()  # AC-follow-groups-019/2
    assert _not_reloaded(page), "sayfa yenilendi"
    _click_and_wait(page, _named_button(page, "Takibi bırak", veli), FOLLOW_URL, "DELETE")
    expect(_add_to_group_button(page, veli)).to_have_count(0)  # AC-follow-groups-019/3
    assert _not_reloaded(page), "sayfa yenilendi"


def test_profile_panel_errors(page, api, record_property):
    record_property("wi", "AC-follow-groups-020")
    username, token = _register(api)
    veli, _ = _followed_author(api, token)
    _create_group(api, token, "Yemek")
    page.route(AUTHOR_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, username, token, f"/profile/{veli}")
    _add_to_group_button(page, veli).click()
    _click_and_wait(page, _checkbox(page, "Yemek"), AUTHOR_URL, "POST")
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-follow-groups-020/1
    expect(_checkbox(page, "Yemek")).not_to_be_checked()  # AC-follow-groups-020/2
    _new_name_field(page).fill("yemek")
    _click_and_wait(page, _create_button(page), GROUPS_URL, "POST")
    expect(page.get_by_text("Grup adı zaten kullanılıyor").first).to_be_visible()  # AC-follow-groups-020/3


# Gruplarım sayfası


def test_my_groups_link_on_your_feed(page, api, base_url, record_property):
    record_property("wi", "AC-follow-groups-021")
    username, token = _register(api)
    _open_as(page, username, token, YOUR_FEED)
    page.get_by_role("link", name=re.compile(r"Gruplarım\s*$")).click()
    expect(page).to_have_url(_url(base_url, "/groups"))  # AC-follow-groups-021/1
    empty = page.locator(".empty-feed-message")
    expect(empty).to_have_text("Henüz grubunuz yok.")  # AC-follow-groups-021/2
    expect(empty).to_be_visible()


def test_create_group_on_my_groups_page_and_limit(page, api, record_property):
    record_property("wi", "AC-follow-groups-022")
    username, token = _register(api)
    for number in range(1, 10):
        _create_group(api, token, f"Grup {number}")
    _open_as(page, username, token, "/groups")
    expect(_group_link(page, "Grup 9")).to_be_visible()
    _new_name_field(page).fill("Yemek")
    _click_and_wait(page, _create_button(page), GROUPS_URL, "POST")
    link = _group_link(page, "Yemek")
    expect(link).to_be_visible()
    # Sayı linkin içinde ya da yanında olabilir: başka grup linki içermeyen en dış ata (yalnızca `Yemek` satırı).
    row = link.locator("xpath=ancestor-or-self::*[count(descendant-or-self::a[starts-with(@href, '/groups/')])=1][last()]")
    expect(row).to_contain_text(re.compile(r"(?<!\d)0 yazar"), use_inner_text=True)  # AC-follow-groups-022/1
    _new_name_field(page).fill("Spor")
    _click_and_wait(page, _create_button(page), GROUPS_URL, "POST")
    expect(page.get_by_text("En fazla 10 grup oluşturabilirsiniz")).to_be_visible()  # AC-follow-groups-022/2
    expect(_group_link(page, "Spor")).to_have_count(0)  # AC-follow-groups-022/3


def test_visitor_is_redirected_to_login(page, base_url, record_property):
    record_property("wi", "AC-follow-groups-023")
    page.goto("/groups")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-follow-groups-023/1


# Grup sayfası


def test_group_page_shows_only_members(page, api, base_url, record_property):
    record_property("wi", "AC-follow-groups-024")
    username, token = _register(api)
    x, x_token = _followed_author(api, token, "x")
    _, y_token = _followed_author(api, token, "y")
    group_id = _create_group(api, token, "Yemek", [x])
    a = _create_article(api, x_token, title=_unique("A"))
    _create_article(api, y_token, title=_unique("B"))
    _open_as(page, username, token, "/groups")
    _group_link(page, "Yemek").click()
    expect(page).to_have_url(_url(base_url, f"/groups/{group_id}"))
    expect(_heading(page, "Yemek")).to_be_visible()  # AC-follow-groups-024/1
    expect(_card(page, a)).to_be_visible()
    expect(_cards(page)).to_have_count(1)  # AC-follow-groups-024/2
    members = page.locator(".group-author")
    expect(members.first).to_be_visible()
    expect(members).to_have_text([re.compile(re.escape(x))])  # AC-follow-groups-024/3


def test_remove_member_on_group_page(page, api, record_property):
    record_property("wi", "AC-follow-groups-025")
    username, token = _register(api)
    veli, veli_token = _followed_author(api, token)
    article = _create_article(api, veli_token)
    group_id = _create_group(api, token, "Yemek", [veli])
    _open_as(page, username, token, f"/groups/{group_id}")
    expect(_card(page, article)).to_be_visible()
    _mark_no_reload(page)
    _click_and_wait(page, _named_button(page, "Gruptan Çıkar", veli), AUTHOR_URL, "DELETE")
    empty = page.locator(".empty-feed-message")
    expect(empty).to_have_text("Bu grupta yazar yok.")  # AC-follow-groups-025/1
    expect(empty).to_be_visible()
    assert _not_reloaded(page), "sayfa yenilendi"
    expect(_cards(page)).to_have_count(0)  # AC-follow-groups-025/2


def test_rename_and_delete_on_group_page(page, api, base_url, record_property):
    record_property("wi", "AC-follow-groups-026")
    username, token = _register(api)
    group_id = _create_group(api, token, "Yemek")
    _open_as(page, username, token, f"/groups/{group_id}")
    expect(_heading(page, "Yemek")).to_be_visible()
    page.get_by_role("button", name=re.compile(r"Adını Değiştir\s*$")).click()
    page.get_by_role("textbox", name="Grup adı", exact=True).fill("Mutfak")
    _click_and_wait(page, page.get_by_role("button", name="Kaydet", exact=True), GROUP_URL, "PUT")
    expect(_heading(page, "Mutfak")).to_be_visible()  # AC-follow-groups-026/1

    delete = page.get_by_role("button", name=re.compile(r"Grubu Sil\s*$"))
    dialog = page.get_by_role("dialog")
    delete.click()
    dialog.get_by_role("button", name="Vazgeç", exact=True).click()
    expect(dialog).to_be_hidden()
    _settle(page)
    expect(_heading(page, "Mutfak")).to_be_visible()  # AC-follow-groups-026/2

    delete.click()
    _click_and_wait(page, dialog.get_by_role("button", name="Grubu Sil", exact=True), GROUP_URL, "DELETE")
    expect(page).to_have_url(_url(base_url, "/groups"))  # AC-follow-groups-026/3
    expect(_new_name_field(page)).to_be_visible()
    _settle(page)
    expect(_group_link(page, "Mutfak")).to_have_count(0)  # AC-follow-groups-026/4


def test_group_without_articles_and_second_page(page, api, record_property):
    record_property("wi", "AC-follow-groups-027")
    username, token = _register(api)
    quiet, _ = _followed_author(api, token, "sessiz")
    busy, busy_token = _followed_author(api, token, "yazan")
    empty_group = _create_group(api, token, "Yemek", [quiet])
    full_group = _create_group(api, token, "Yazılım", [busy])
    articles = [_create_article(api, busy_token) for _ in range(21)]
    _open_as(page, username, token, f"/groups/{empty_group}")
    empty = page.locator(".empty-feed-message")
    expect(empty).to_have_text("Bu grupta yazı yok.")  # AC-follow-groups-027/1
    expect(empty).to_be_visible()

    page.goto(f"/groups/{full_group}")
    expect(_cards(page)).to_have_count(20)
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(_card(page, articles[0])).to_be_visible()
    expect(_cards(page)).to_have_count(1)  # AC-follow-groups-027/2


def test_other_users_group_page(page, api, record_property):
    record_property("wi", "AC-follow-groups-028")
    _, owner_token = _register(api)
    group_id = _create_group(api, owner_token, "Yemek")
    username, token = _register(api)
    _open_as(page, username, token, f"/groups/{group_id}")
    expect(page.locator(".not-found-page").get_by_text("Sayfa bulunamadı")).to_be_visible()  # AC-follow-groups-028/1
    _settle(page)
    expect(page.get_by_text("Yemek")).to_have_count(0)  # AC-follow-groups-028/2


def test_panel_and_group_page_on_phone(page, api, record_property):
    record_property("wi", "AC-follow-groups-029")
    page.set_viewport_size(PHONE)
    username, token = _register(api)
    veli, _ = _followed_author(api, token)
    name = f"Uzun{uuid.uuid4().hex}".ljust(50, "x")
    group_id = _create_group(api, token, name, [veli])
    _open_as(page, username, token, f"/profile/{veli}")
    _add_to_group_button(page, veli).click()
    for element in (_checkbox(page, name), _new_name_field(page), _create_button(page)):
        expect(element).to_be_in_viewport(ratio=0.99)  # AC-follow-groups-029/1

    page.goto(f"/groups/{group_id}")
    expect(_heading(page, name)).to_be_visible()
    expect(_named_button(page, "Gruptan Çıkar", veli)).to_be_visible()
    _settle(page)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"grup sayfası {overflow}px yatay kayıyor"  # AC-follow-groups-029/2
