"""not-found capability acceptance test'leri (black-box).

Senaryolardaki `ada` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
UNKNOWN_PATH = "/no-such-page"
HEADING = "Sayfa bulunamadı"
HOME_LINK = "Ana sayfaya dön"


def _register(api, prefix="ada"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _author_with_deleted_article(api):
    """Yayımlanmış yazısını silmiş yazar -> (username, token, silinen yazı)."""
    username, token = _register(api)
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    article = body["article"]
    status, body = api.delete(f"/api/articles/{article['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    return username, token, article


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Oturumlu kullanıcı olarak adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _not_found_text(page):
    return page.locator(".not-found-page").get_by_text(HEADING, exact=True)


def _home_link(page):
    return page.locator(".not-found-page").get_by_role("link", name=HOME_LINK, exact=True)


# Bulunamadı ekranı


def test_unknown_address(page, base_url, record_property):
    record_property("wi", "AC-not-found-001")
    page.goto(UNKNOWN_PATH)
    heading = page.locator(".not-found-page h1").filter(has_text=re.compile(rf"^\s*{HEADING}\s*$"))
    expect(heading).to_be_visible()  # AC-not-found-001/1
    button = page.locator('.not-found-page a.btn[href="/"]').filter(has_text=re.compile(rf"^\s*{HOME_LINK}\s*$"))
    expect(button).to_be_visible()  # AC-not-found-001/2
    expect(page.locator(".navbar")).to_be_visible()  # AC-not-found-001/3
    expect(page).to_have_url(_url(base_url, UNKNOWN_PATH))  # AC-not-found-001/4


def test_back_to_home(page, base_url, record_property):
    record_property("wi", "AC-not-found-002")
    page.goto(UNKNOWN_PATH)
    _home_link(page).click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-not-found-002/1
    expect(page.locator(".feed-toggle")).to_be_visible()  # AC-not-found-002/2
    expect(page.get_by_text(HEADING)).to_have_count(0)  # AC-not-found-002/3


def test_unknown_path_under_known_address(page, api, record_property):
    record_property("wi", "AC-not-found-003")
    username, _ = _register(api)
    page.goto(f"/profile/{username}/no-such-tab")
    expect(_not_found_text(page)).to_be_visible()  # AC-not-found-003/1


def test_unknown_address_with_session(page, api, base_url, record_property):
    record_property("wi", "AC-not-found-004")
    username, token = _register(api)
    _open_as(page, username, token, UNKNOWN_PATH)
    expect(_not_found_text(page)).to_be_visible()  # AC-not-found-004/1
    expect(page).to_have_url(_url(base_url, UNKNOWN_PATH))  # AC-not-found-004/2


# Silinmiş yazının adresi


def test_deleted_article(page, api, record_property):
    record_property("wi", "AC-not-found-005")
    _, _, article = _author_with_deleted_article(api)
    page.goto(f"/article/{article['slug']}")
    expect(_not_found_text(page)).to_be_visible()  # AC-not-found-005/1
    expect(_home_link(page)).to_be_visible()  # AC-not-found-005/2
    expect(page.get_by_text(article["title"])).to_have_count(0)  # AC-not-found-005/3


def test_author_opens_own_deleted_article(page, api, record_property):
    record_property("wi", "AC-not-found-006")
    username, token, article = _author_with_deleted_article(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    expect(_not_found_text(page)).to_be_visible()  # AC-not-found-006/1
    expect(page.get_by_text(article["title"])).to_have_count(0)  # AC-not-found-006/2
