"""external-links capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
`https://example.com` istekleri tarayıcıda taklit edilir; testler dış ağa bağlı değildir.
Yazdırma görünümü, tarayıcının `print` medya türü taklit edilerek açılır.
"""
import base64
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
DOCS_URL = "https://example.com/docs"
SOURCE_URL = "https://example.com/kaynak"
DOCS_BODY = f"Ayrıntı için [belge]({DOCS_URL}) bağlantısına bakın."
MARK = ".external-link-mark"
NEW_TAB_TEXT = "yeni sekmede açılır"
NEW_TAB_NAME = re.compile(NEW_TAB_TEXT)
# Yeni sekmenin açılması için beklenen en uzun süre (ms).
NEW_TAB_TIMEOUT = 10000
PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhWpVLQAAAABJRU5ErkJggg=="
)


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Açıklama", "body": "Gövde."}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _article_with_source(api):
    return _create_article(api, _register(api), sources=[{"name": "Örnek kaynak", "url": SOURCE_URL}])


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _stub_external(page):
    """Bu context'teki (yeni sekmeler dahil) `https://example.com` isteklerini yerelde karşılar."""

    def fulfill(route):
        if route.request.url.endswith(".png"):
            route.fulfill(status=200, content_type="image/png", body=PIXEL_PNG)
        else:
            route.fulfill(status=200, content_type="text/html", body="<p>Dış sayfa</p>")

    page.context.route("https://example.com/**", fulfill)


def _content(page):
    return page.locator(".article-content")


def _open_article(page, slug):
    """Makale sayfasını açar ve gövde görünene kadar bekler."""
    page.goto(f"/article/{slug}")
    expect(_content(page).locator("p").first).to_be_visible()


def _open_with_token(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _source_link(page):
    return page.locator(f'a[href="{SOURCE_URL}"]')


def _click_for_new_tab(page, link):
    """Linke tıklar ve açılan yeni sekmeyi döner."""
    with page.context.expect_page(timeout=NEW_TAB_TIMEOUT) as opened:
        link.click()
    return opened.value


# Dış link yeni sekmede açılır


def test_body_link_opens_in_new_tab(page, api, base_url, record_property):
    record_property("wi", "AC-external-links-001")
    article = _create_article(api, _register(api), body=DOCS_BODY)
    _stub_external(page)
    _open_article(page, article["slug"])
    new_tab = _click_for_new_tab(page, _content(page).get_by_role("link", name="belge"))
    expect(new_tab).to_have_url(DOCS_URL)  # AC-external-links-001/1
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-external-links-001/2


def test_source_link_opens_in_new_tab(page, api, base_url, record_property):
    record_property("wi", "AC-external-links-002")
    article = _article_with_source(api)
    _stub_external(page)
    _open_article(page, article["slug"])
    new_tab = _click_for_new_tab(page, _source_link(page))
    expect(new_tab).to_have_url(SOURCE_URL)  # AC-external-links-002/1
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-external-links-002/2


def test_addresses_resembling_site_are_external(page, api, base_url, record_property):
    record_property("wi", "AC-external-links-003")
    lookalike = f"https://example.com/?u={base_url.rstrip('/')}"
    body = f"[protokolsüz](//example.com/a)\n\n[sorgulu]({lookalike})"
    article = _create_article(api, _register(api), body=body)
    _open_article(page, article["slug"])
    links = [_content(page).get_by_role("link", name=name) for name in ("protokolsüz", "sorgulu")]
    for link in links: expect(link).to_have_attribute("target", "_blank")  # AC-external-links-003/1
    for link in links: expect(link.locator(MARK)).to_be_visible()  # AC-external-links-003/2


# Dış link işareti


def test_mark_and_accessible_name(page, api, record_property):
    record_property("wi", "AC-external-links-004")
    article = _create_article(api, _register(api), body=DOCS_BODY)
    _open_article(page, article["slug"])
    link = _content(page).get_by_role("link", name="belge")
    expect(link.locator(MARK)).to_be_visible()  # AC-external-links-004/1
    expect(link).to_have_accessible_name(re.compile(f"^(?=.*belge)(?=.*{NEW_TAB_TEXT})"))  # AC-external-links-004/2
    assert link.text_content() == "belge"  # AC-external-links-004/3


def test_source_link_mark(page, api, record_property):
    record_property("wi", "AC-external-links-005")
    article = _article_with_source(api)
    _open_article(page, article["slug"])
    link = _source_link(page)
    expect(link.locator(MARK)).to_be_visible()  # AC-external-links-005/1
    expect(link).to_have_accessible_name(NEW_TAB_NAME)  # AC-external-links-005/2
    assert link.text_content() == SOURCE_URL  # AC-external-links-005/3


def test_image_link_mark(page, api, record_property):
    record_property("wi", "AC-external-links-006")
    body = "Resimli bağlantı:\n\n[![kedi](https://example.com/kedi.png)](https://example.com/)"
    article = _create_article(api, _register(api), body=body)
    _stub_external(page)
    _open_article(page, article["slug"])
    link = _content(page).locator('a[href="https://example.com/"]')
    expect(link.locator(MARK)).to_be_visible()  # AC-external-links-006/1
    expect(link).to_have_accessible_name(re.compile(f"^(?=.*kedi)(?=.*{NEW_TAB_TEXT})"))  # AC-external-links-006/2


# Sitenin kendi linkleri aynı kalır


def test_site_link_opens_in_same_tab(page, api, base_url, record_property):
    record_property("wi", "AC-external-links-007")
    article = _create_article(api, _register(api), body="Üye olmak için [kayıt](/register) sayfası.")
    _open_article(page, article["slug"])
    _content(page).get_by_role("link", name="kayıt").click()
    # Kayıt formu makale sayfasında yoktur; aynı sekmede görünmesi sayfanın değiştiğini gösterir.
    expect(page.locator('input[name="username"]')).to_be_visible()
    assert (page.url, len(page.context.pages)) == (_url(base_url, "/register"), 1)  # AC-external-links-007/1


def test_site_links_have_no_mark(page, api, base_url, record_property):
    record_property("wi", "AC-external-links-008")
    body = "\n\n".join(
        [
            "[göreli](/register)",
            "[sayfa içi](#bolum)",
            f"[tam adres]({_url(base_url, '/login')})",
            "[posta](mailto:jake@example.com)",
        ]
    )
    source = {"name": "Site kaynağı", "url": _url(base_url, "/register?kaynak=1")}
    article = _create_article(api, _register(api), body=body, sources=[source])
    _open_article(page, article["slug"])
    links = [_content(page).get_by_role("link", name=name) for name in ("göreli", "sayfa içi", "tam adres", "posta")]
    links.append(page.locator(f'a[href="{source["url"]}"]'))
    for link in links:
        expect(link).to_be_visible()
    page.wait_for_load_state("networkidle")
    assert [link.locator(MARK).count() for link in links] == [0] * 5  # AC-external-links-008/1
    assert "_blank" not in [link.get_attribute("target") for link in links]  # AC-external-links-008/2
    for link in links: expect(link).not_to_have_accessible_name(NEW_TAB_NAME)  # AC-external-links-008/3


# Yazının öteki görünümleri


def test_shared_draft_link(page, api, record_property):
    record_property("wi", "AC-external-links-009")
    token = _register(api)
    draft = _create_article(api, token, draft=True, body=DOCS_BODY)
    status, body = api.post(f"/api/articles/{draft['slug']}/share-link", token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    page.goto(f"/draft/{body['shareLink']['token']}")
    link = page.get_by_role("link", name="belge")
    expect(link).to_be_visible()
    expect(link.locator(MARK)).to_be_visible()  # AC-external-links-009/1
    expect(link).to_have_attribute("target", "_blank")  # AC-external-links-009/2


def test_preview_marks_only_external_link(page, api, record_property):
    record_property("wi", "AC-external-links-010")
    _open_with_token(page, _register(api), "/editor")
    page.fill('textarea[name="body"]', f"[belge]({DOCS_URL})\n\n[kayıt](/register)")
    page.get_by_role("button", name="Önizle", exact=True).click()
    content = page.locator(".editor-preview .article-content")
    external = content.get_by_role("link", name="belge")
    internal = content.get_by_role("link", name="kayıt")
    expect(internal).to_be_visible()
    expect(external.locator(MARK)).to_be_visible()  # AC-external-links-010/1
    expect(internal.locator(MARK)).to_have_count(0)  # AC-external-links-010/2
    expect(internal).to_have_attribute("target", "_blank")  # AC-external-links-010/3


# İşaret kâğıda basılmaz


def test_mark_is_not_printed(page, api, record_property):
    record_property("wi", "AC-external-links-011")
    article = _create_article(api, _register(api), body=DOCS_BODY)
    _open_article(page, article["slug"])
    expect(_content(page).locator(MARK)).to_be_visible()
    page.emulate_media(media="print")
    expect(page.locator(f"{MARK}:visible")).to_have_count(0)  # AC-external-links-011/1
    expect(_content(page).get_by_text("belge")).to_be_visible()  # AC-external-links-011/2
