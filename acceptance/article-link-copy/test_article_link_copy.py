"""article-link-copy capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Pano, tarayıcının gerçek Clipboard API'siyle okunur.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
# Kopyalamadan önce panoya yazılır; böylece panonun gerçekten değiştiği anlaşılır.
SENTINEL = "pano-henuz-degismedi"
COPY_BUTTON_TEXT = re.compile(r"^\s*(Linki Kopyala|Link Kopyalandı)\s*$")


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


def _published_article(api):
    """-> (yazar, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _article_url(page, slug):
    """Sitenin adresi ile `/article/<slug>` yolundan oluşan tam adres."""
    return f"{page.evaluate('() => window.location.origin')}/article/{slug}"


def _copy_button(page):
    """`.article-meta` içindeki buton; metni `Link Kopyalandı` olduğunda da aynı elemanı bulur."""
    return page.locator(".article-page .article-meta button").filter(has_text=COPY_BUTTON_TEXT).first


def _click_copy_link(page):
    """Panoya izin verir, panoya işaret metni yazar ve `Linki Kopyala` butonuna basar."""
    button = _copy_button(page)
    expect(button).to_have_text("Linki Kopyala")
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("text => navigator.clipboard.writeText(text)", SENTINEL)
    button.click()


def _clipboard_text(page):
    """Pano değişene kadar en çok 5 saniye bekler ve panodaki metni döndürür."""
    text = SENTINEL
    for _ in range(50):
        text = page.evaluate("() => navigator.clipboard.readText()")
        if text != SENTINEL:
            break
        page.wait_for_timeout(100)
    return text


def test_visitor_copies_link(page, api, record_property):
    record_property("wi", "AC-article-link-copy-001")
    _, _, article = _published_article(api)
    page.goto(f"/article/{article['slug']}")
    expect(_copy_button(page)).to_be_visible()
    address = page.url
    _click_copy_link(page)
    assert _clipboard_text(page) == _article_url(page, article["slug"])  # AC-article-link-copy-001/1
    expect(page).to_have_url(address)  # AC-article-link-copy-001/2


def test_author_copies_own_link(page, api, record_property):
    record_property("wi", "AC-article-link-copy-002")
    username, token, article = _published_article(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _click_copy_link(page)
    assert _clipboard_text(page) == _article_url(page, article["slug"])  # AC-article-link-copy-002/1


def test_query_and_fragment_are_not_copied(page, api, record_property):
    record_property("wi", "AC-article-link-copy-003")
    _, _, article = _published_article(api)
    page.goto(f"/article/{article['slug']}?ref=x#bolum")
    _click_copy_link(page)
    assert _clipboard_text(page) == _article_url(page, article["slug"])  # AC-article-link-copy-003/1


def test_old_address_copies_current_link(page, api, record_property):
    record_property("wi", "AC-article-link-copy-004")
    _, token, before = _published_article(api)
    title = _unique("Yeni Makale")
    status, body = api.put(f"/api/articles/{before['slug']}", {"article": {"title": title}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    slug = body["article"]["slug"]
    assert slug != before["slug"], f"ön koşul: slug yenilenmedi ({slug})"
    page.goto(f"/article/{before['slug']}")
    expect(page.locator(".article-page").get_by_text(title, exact=True).first).to_be_visible()
    _click_copy_link(page)
    assert _clipboard_text(page) == _article_url(page, slug)  # AC-article-link-copy-004/1


def test_button_shows_link_copied(page, api, record_property):
    record_property("wi", "AC-article-link-copy-005")
    _, _, article = _published_article(api)
    page.goto(f"/article/{article['slug']}")
    _click_copy_link(page)
    expect(_copy_button(page)).to_have_text("Link Kopyalandı")  # AC-article-link-copy-005/1
    expect(_copy_button(page)).to_have_text("Linki Kopyala", timeout=5000)  # AC-article-link-copy-005/2


def test_draft_page_has_no_copy_link(page, api, record_property):
    record_property("wi", "AC-article-link-copy-006")
    username, token, article = _published_article(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    # Kontrol adımı: buton yayımlanmış makalede görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, f"/article/{article['slug']}")
    expect(_copy_button(page)).to_be_visible()
    page.goto(f"/article/{draft['slug']}")
    expect(page.locator(".article-page").get_by_text(draft["title"], exact=True).first).to_be_visible()
    expect(page.locator(".navbar")).to_contain_text(username)
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("button", name="Linki Kopyala")).to_have_count(0)  # AC-article-link-copy-006/1
