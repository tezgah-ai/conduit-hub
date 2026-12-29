"""list-links capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve listeler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Pano, tarayıcının gerçek Clipboard API'siyle okunur.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
TOKEN_FORMAT = re.compile(r"[A-Za-z0-9_-]{22,}")
LISTS_PATH = "/api/user/lists"
LIST_NOT_FOUND = {"errors": {"list": ["not found"]}}
SHARE_LINK_NOT_FOUND = {"errors": {"shareLink": ["not found"]}}
PAGING_INVALID = {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}
# Kopyalamadan önce panoya yazılır; böylece panonun gerçekten değiştiği anlaşılır.
SENTINEL = "pano-henuz-degismedi"
NOINDEX_META = 'meta[name="robots"][content*="noindex"]'
FAVORITE_NAME = re.compile(r"Favorilere Ekle|Favorilerden Çıkar")
FAVORITE_BUTTONS = ".article-preview button.btn-primary, .article-preview button.btn-outline-primary"
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
MANAGE_BUTTONS = re.compile(r"(Adını Değiştir|Listeyi Sil|Listeden Çıkar)\s*$")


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
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _list_path(list_id):
    return f"{LISTS_PATH}/{list_id}"


def _item_path(list_id, slug):
    return f"{LISTS_PATH}/{list_id}/articles/{slug}"


def _share_path(list_id):
    return f"{LISTS_PATH}/{list_id}/share-link"


def _read_path(link_token):
    return f"/api/shared-lists/{link_token}"


def _create_list(api, token, name="Tatil"):
    """Ön koşul olarak liste açar -> id."""
    status, body = api.post(LISTS_PATH, {"list": {"name": name}}, token=token)
    assert status == 201, f"ön koşul: liste açılamadı ({status}, {body})"
    return body["list"]["id"]


def _add(api, token, list_id, slug):
    status, body = api.post(_item_path(list_id, slug), token=token)
    assert status == 200, f"ön koşul: yazı listeye eklenemedi ({status}, {body})"


def _create_link(api, token, list_id):
    """Paylaşım linki oluşturur -> link token'ı."""
    status, body = api.post(_share_path(list_id), token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    return body["shareLink"]["token"]


def _shared_list(api, titles=(), name="Tatil"):
    """Sahibi, yazarları ayrı olan yazıları sırayla ekleyip listeyi paylaşır.

    -> dict: owner, token, list_id, articles (ekleme sırasıyla), author_token, link
    """
    _, author_token = _register(api)
    articles = [_create_article(api, author_token, title=title) for title in titles]
    owner, token = _register(api)
    list_id = _create_list(api, token, name)
    for article in articles:
        _add(api, token, list_id, article["slug"])
    return {
        "owner": owner,
        "token": token,
        "list_id": list_id,
        "articles": articles,
        "author_token": author_token,
        "link": _create_link(api, token, list_id),
    }


def _read(api, link_token, query=""):
    """200 dönen linkle okuma cevabı."""
    path = _read_path(link_token) + (f"?{query}" if query else "")
    status, body = api.get(path)
    assert status == 200, f"linkle okuma başarısız ({status}, {body})"
    return body


def _titles(body):
    return [article["title"] for article in body["articles"]]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _share_url(page, link_token):
    """Sitenin adresi ile `/shared-list/<token>` yolundan oluşan tam adres."""
    return f"{page.evaluate('() => window.location.origin')}/shared-list/{link_token}"


def _create_button(page):
    return page.get_by_role("button", name="Paylaşım Linki Oluştur")


def _copy_button(page):
    # Buton metni kopyalamadan sonra değişebilir; yalnızca kopyalamadan önce kullanılır.
    return page.get_by_role("button", name="Paylaşım Linkini Kopyala")


def _cancel_button(page):
    return page.get_by_role("button", name="Paylaşım Linkini İptal Et")


def _link_field(page):
    return page.get_by_role("textbox", name="Paylaşım linki", exact=True)


def _open_shared_list_page(page, api):
    """Paylaşılan listenin `/lists/<id>` sayfasını sahibi olarak açar -> liste bilgisi."""
    shared = _shared_list(api)
    _open_as(page, shared["owner"], shared["token"], f"/lists/{shared['list_id']}")
    expect(_link_field(page)).to_have_value(_share_url(page, shared["link"]))
    return shared


def _cards(page):
    return page.locator(".article-preview")


def _clipboard_text(page):
    """Pano değişene kadar en çok 5 saniye bekler ve panodaki metni döndürür."""
    text = SENTINEL
    for _ in range(50):
        text = page.evaluate("() => navigator.clipboard.readText()")
        if text != SENTINEL:
            break
        page.wait_for_timeout(100)
    return text


# Liste paylaşım linki oluşturma


def test_create_share_link(api, record_property):
    record_property("wi", "AC-list-links-001")
    _, token = _register(api)
    list_id = _create_list(api, token)
    status, body = api.post(_share_path(list_id), token=token)
    assert status == 200  # AC-list-links-001/1
    assert TOKEN_FORMAT.fullmatch(body["shareLink"]["token"])  # AC-list-links-001/2


def test_second_request_returns_same_link(api, record_property):
    record_property("wi", "AC-list-links-002")
    _, token = _register(api)
    list_id = _create_list(api, token)
    link_token = _create_link(api, token, list_id)
    posted = api.post(_share_path(list_id), token=token)[1]
    read = api.get(_share_path(list_id), token=token)[1]
    assert [body["shareLink"]["token"] for body in (posted, read)] == [link_token] * 2  # AC-list-links-002/1


def test_list_without_link(api, record_property):
    record_property("wi", "AC-list-links-003")
    _, token = _register(api)
    list_id = _create_list(api, token)
    status, body = api.get(_share_path(list_id), token=token)
    assert status == 200  # AC-list-links-003/1
    assert body == {"shareLink": None}  # AC-list-links-003/2


# Liste paylaşımını yalnızca sahibi yönetir


def test_manage_link_without_session(api, record_property):
    record_property("wi", "AC-list-links-004")
    shared = _shared_list(api)
    path = _share_path(shared["list_id"])
    responses = [api.get(path), api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401] * 3  # AC-list-links-004/1
    assert api.get(_read_path(shared["link"]))[0] == 200  # AC-list-links-004/2


def test_other_user_cannot_manage_link(api, record_property):
    record_property("wi", "AC-list-links-005")
    shared = _shared_list(api)
    _, other_token = _register(api)
    path = _share_path(shared["list_id"])
    responses = [
        api.get(path, token=other_token),
        api.post(path, token=other_token),
        api.delete(path, token=other_token),
    ]
    assert [status for status, _ in responses] == [404] * 3  # AC-list-links-005/1
    assert [body for _, body in responses] == [LIST_NOT_FOUND] * 3  # AC-list-links-005/2
    assert api.get(_read_path(shared["link"]))[0] == 200  # AC-list-links-005/3


# Linkle liste okuma


def test_read_without_session(page, api, record_property):
    record_property("wi", "AC-list-links-006")
    a, b = _unique("A"), _unique("B")
    shared = _shared_list(api, titles=(a, b))
    # Cevap header'ı gerektiği için `page.request` kullanılır; `Authorization` header'ı gönderilmez.
    response = page.request.get(_read_path(shared["link"]))
    assert response.status == 200  # AC-list-links-006/1
    body = response.json()
    assert body["list"]["name"] == "Tatil"  # AC-list-links-006/2
    assert body["list"]["owner"]["username"] == shared["owner"]  # AC-list-links-006/3
    assert _titles(body) == [b, a]  # AC-list-links-006/4
    assert body["articlesCount"] == 2  # AC-list-links-006/5
    assert [article for article in body["articles"] if "body" in article] == []  # AC-list-links-006/6
    assert "noindex" in response.headers.get("x-robots-tag", "")  # AC-list-links-006/7


def test_session_and_block_do_not_affect_reading(api, record_property):
    record_property("wi", "AC-list-links-007")
    shared = _shared_list(api)
    other, other_token = _register(api)
    status, body = api.post(f"/api/profiles/{other}/block", token=shared["token"])
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"
    path = _read_path(shared["link"])
    responses = [api.get(path, token=token) for token in (INVALID_TOKEN, other_token)]
    assert [status for status, _ in responses] == [200, 200]  # AC-list-links-007/1


def test_link_shows_current_list(api, record_property):
    record_property("wi", "AC-list-links-008")
    removed, added = _unique("Çıkarılan"), _unique("Eklenen")
    shared = _shared_list(api, titles=(removed,))
    token, list_id = shared["token"], shared["list_id"]
    status, body = api.put(_list_path(list_id), {"list": {"name": "Gezi"}}, token=token)
    assert status == 200, f"ön koşul: ad değiştirilemedi ({status}, {body})"
    article = _create_article(api, shared["author_token"], title=added)
    _add(api, token, list_id, article["slug"])
    status, body = api.delete(_item_path(list_id, shared["articles"][0]["slug"]), token=token)
    assert status == 200, f"ön koşul: yazı çıkarılamadı ({status}, {body})"
    current = _read(api, shared["link"])
    assert current["list"]["name"] == "Gezi"  # AC-list-links-008/1
    assert added in _titles(current)  # AC-list-links-008/2
    assert removed not in _titles(current)  # AC-list-links-008/3


def test_deleted_article_is_hidden(api, record_property):
    record_property("wi", "AC-list-links-009")
    shared = _shared_list(api, titles=(_unique("Makale"),))
    slug, author_token = shared["articles"][0]["slug"], shared["author_token"]
    status, body = api.delete(f"/api/articles/{slug}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    after_delete = _read(api, shared["link"])
    assert after_delete["articles"] == []  # AC-list-links-009/1
    assert after_delete["articlesCount"] == 0  # AC-list-links-009/2
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    restored = _read(api, shared["link"])["articles"]
    assert [article["slug"] for article in restored] == [slug]  # AC-list-links-009/3


def test_pagination(api, record_property):
    record_property("wi", "AC-list-links-010")
    shared = _shared_list(api, titles=[_unique("Makale") for _ in range(21)])
    first = _read(api, shared["link"])
    second = _read(api, shared["link"], "limit=20&offset=20")
    assert len(first["articles"]) == 20  # AC-list-links-010/1
    assert len(second["articles"]) == 1  # AC-list-links-010/2
    assert [first["articlesCount"], second["articlesCount"]] == [21, 21]  # AC-list-links-010/3


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-list-links-011")
    shared = _shared_list(api)
    status, body = api.get(_read_path(shared["link"]) + "?limit=-1&offset=abc")
    assert status == 422  # AC-list-links-011/1
    assert body == PAGING_INVALID  # AC-list-links-011/2


# Paylaşım linki salt okunurdur


def test_link_is_read_only(api, record_property):
    record_property("wi", "AC-list-links-012")
    shared = _shared_list(api, titles=(_unique("Makale"),))
    before = _read(api, shared["link"])
    path = _read_path(shared["link"])
    responses = [api.post(path), api.put(path, {"list": {"name": "Gezi"}}), api.delete(path)]
    assert [status for status, _ in responses] == [405] * 3  # AC-list-links-012/1
    after = _read(api, shared["link"])
    assert (after["list"]["name"], _titles(after)) == (before["list"]["name"], _titles(before))  # AC-list-links-012/2


# Liste paylaşımını kapatma


def test_cancel_link(api, record_property):
    record_property("wi", "AC-list-links-013")
    shared = _shared_list(api)
    path = _share_path(shared["list_id"])
    statuses = [api.delete(path, token=shared["token"])[0] for _ in range(2)]
    assert statuses == [204, 204]  # AC-list-links-013/1
    assert api.get(_read_path(shared["link"])) == (404, SHARE_LINK_NOT_FOUND)  # AC-list-links-013/2


def test_new_link_after_cancel(api, record_property):
    record_property("wi", "AC-list-links-014")
    shared = _shared_list(api)
    status, body = api.delete(_share_path(shared["list_id"]), token=shared["token"])
    assert status == 204, f"ön koşul: link iptal edilemedi ({status}, {body})"
    new_token = _create_link(api, shared["token"], shared["list_id"])
    assert new_token != shared["link"]  # AC-list-links-014/1
    assert api.get(_read_path(shared["link"]))[0] == 404  # AC-list-links-014/2


def test_unknown_token(api, record_property):
    record_property("wi", "AC-list-links-015")
    responses = [api.get(_read_path(value)) for value in (uuid.uuid4().hex, "a" * 1000)]
    assert [status for status, _ in responses] == [404, 404]  # AC-list-links-015/1


# Silinen listenin linki


def test_link_of_deleted_list(api, record_property):
    record_property("wi", "AC-list-links-016")
    shared = _shared_list(api)
    status, body = api.delete(_list_path(shared["list_id"]), token=shared["token"])
    assert status == 204, f"ön koşul: liste silinemedi ({status}, {body})"
    assert api.get(_read_path(shared["link"]))[0] == 404  # AC-list-links-016/1


def test_link_of_deleted_account(api, record_property):
    record_property("wi", "AC-list-links-017")
    shared = _shared_list(api)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, shared["token"])
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert api.get(_read_path(shared["link"]))[0] == 404  # AC-list-links-017/1


# Liste sayfasında paylaşım


def test_create_link_from_page(page, api, record_property):
    record_property("wi", "AC-list-links-018")
    username, token = _register(api)
    list_id = _create_list(api, token)
    _open_as(page, username, token, f"/lists/{list_id}")
    _create_button(page).click()
    expect(_link_field(page)).to_be_visible()
    page.reload()
    expect(_link_field(page)).to_be_visible()
    status, body = api.get(_share_path(list_id), token=token)
    assert status == 200 and body["shareLink"], f"link okunamadı ({status}, {body})"
    expect(_link_field(page)).to_have_value(_share_url(page, body["shareLink"]["token"]))  # AC-list-links-018/1
    expect(_create_button(page)).to_have_count(0)  # AC-list-links-018/2


def test_copy_link(page, api, record_property):
    record_property("wi", "AC-list-links-019")
    _open_shared_list_page(page, api)
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("text => navigator.clipboard.writeText(text)", SENTINEL)
    _copy_button(page).click()
    assert _clipboard_text(page) == _link_field(page).input_value()  # AC-list-links-019/1
    expect(page.get_by_text("Link Kopyalandı").first).to_be_visible()  # AC-list-links-019/2


def test_cancel_link_from_page(page, api, record_property):
    record_property("wi", "AC-list-links-020")
    shared = _open_shared_list_page(page, api)
    with page.expect_response(lambda r: r.url.endswith("/share-link") and r.request.method == "DELETE"):
        _cancel_button(page).click()
    expect(_create_button(page)).to_be_visible()  # AC-list-links-020/1
    expect(_link_field(page)).to_have_count(0)  # AC-list-links-020/2
    page.goto(f"/shared-list/{shared['link']}")
    expect(page.locator(".not-found-page")).to_be_visible()  # AC-list-links-020/3


# Paylaşılan liste sayfası


def test_visitor_sees_list(page, api, base_url, record_property):
    record_property("wi", "AC-list-links-021")
    title = _unique("Makale")
    shared = _shared_list(api, titles=(title,))
    page.goto(f"/shared-list/{shared['link']}")
    expect(page.get_by_role("heading", name="Tatil", exact=True)).to_be_visible()
    expect(page.get_by_text(shared["owner"]).first).to_be_visible()  # AC-list-links-021/1
    expect(_cards(page)).to_contain_text([title])  # AC-list-links-021/2
    expect(page).to_have_url(_url(base_url, f"/shared-list/{shared['link']}"))  # AC-list-links-021/3
    # "Bulunmaz" satırlarından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    favorite = page.locator(FAVORITE_BUTTONS).or_(page.get_by_role("button", name=FAVORITE_NAME))
    expect(favorite).to_have_count(0)  # AC-list-links-021/4
    expect(page.get_by_role("button", name=MANAGE_BUTTONS)).to_have_count(0)  # AC-list-links-021/5
    expect(page.locator(NOINDEX_META)).not_to_have_count(0)  # AC-list-links-021/6


def test_card_opens_article(page, api, base_url, record_property):
    record_property("wi", "AC-list-links-022")
    title = _unique("Makale")
    shared = _shared_list(api, titles=(title,))
    page.goto(f"/shared-list/{shared['link']}")
    _cards(page).get_by_text(title, exact=True).click()
    slug = shared["articles"][0]["slug"]
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-list-links-022/1


def test_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-list-links-023")
    shared = _shared_list(api, titles=[_unique("Makale") for _ in range(21)])
    page.goto(f"/shared-list/{shared['link']}")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(page).to_have_url(_url(base_url, f"/shared-list/{shared['link']}?page=2"))  # AC-list-links-023/1
    expect(_cards(page)).to_have_count(1)  # AC-list-links-023/2


def test_empty_list(page, api, record_property):
    record_property("wi", "AC-list-links-024")
    shared = _shared_list(api)
    page.goto(f"/shared-list/{shared['link']}")
    expect(page.locator(".empty-feed-message")).to_have_text("Bu listede yazı yok.")  # AC-list-links-024/1


def test_unknown_link_page(page, record_property):
    record_property("wi", "AC-list-links-025")
    page.goto(f"/shared-list/{uuid.uuid4().hex}")
    not_found = page.locator(".not-found-page").get_by_text("Sayfa bulunamadı", exact=True)
    expect(not_found).to_be_visible()  # AC-list-links-025/1


def test_shared_list_on_phone(page, api, record_property):
    record_property("wi", "AC-list-links-026")
    title = (uuid.uuid4().hex * 4)[:100]
    shared = _shared_list(api, titles=(title,))
    page.set_viewport_size({"width": 360, "height": 740})
    page.goto(f"/shared-list/{shared['link']}")
    expect(_cards(page).get_by_text(title, exact=True)).to_be_visible()
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-list-links-026/1
