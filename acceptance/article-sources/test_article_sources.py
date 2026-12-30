"""article-sources capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PHONE = {"width": 360, "height": 740}
BODY = "Kaynaklı makalenin gövdesi."
HEADING = "Kaynaklar"
ADD_SOURCE = "Kaynak ekle"
MOVE_UP = "Yukarı taşı"
REMOVE_SOURCE = "Kaynağı sil"
NAME_FIELD = "Kaynak adı"
URL_FIELD = "Kaynak adresi"
PUBLISH = "Makaleyi Yayımla"
# Bütün test adresleri bu önekle başlar; kaynak listesi sayfada bununla bulunur.
URL_PREFIX = "https://ornek.test/"
# Yazılan kopya en geç bu süre içinde saklanır (ms).
SAVE_DELAY = 1000
ARTICLE_URL = re.compile(r"/article/[^/]+$")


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


def _source(name, path=None):
    return {"name": name, "url": URL_PREFIX + (path or uuid.uuid4().hex[:10])}


def _sources(*names):
    return [_source(name) for name in names]


def _fields(**overrides):
    fields = {"title": _unique("Makale"), "description": "Açıklama", "body": BODY}
    fields.update(overrides)
    return fields


def _post(api, token, **overrides):
    """`POST /api/articles` -> (status, cevap gövdesi)."""
    return api.post("/api/articles", {"article": _fields(**overrides)}, token=token)


def _create_article(api, token, **overrides):
    status, body = _post(api, token, **overrides)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _put(api, token, slug, fields):
    """`PUT /api/articles/<slug>` -> (status, cevap gövdesi)."""
    return api.put(f"/api/articles/{slug}", {"article": fields}, token=token)


def _update(api, token, slug, fields):
    status, body = _put(api, token, slug, fields)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _read(api, slug):
    status, body = api.get(f"/api/articles/{slug}")
    assert status == 200, f"makale okunamadı ({status}, {body})"
    return body["article"]


def _listed(article):
    """Cevaptaki kaynaklar, sırasıyla (name, url) çiftleri; alan yoksa `alan yok`."""
    if "sources" not in article:
        return "alan yok"
    return [(item.get("name"), item.get("url")) for item in article["sources"]]


def _pairs(sources):
    return [(item["name"], item["url"]) for item in sources]


def _article_with_sources(api, *names):
    """-> (token, makale, gönderilen kaynaklar)"""
    token = _register(api)
    sources = _sources(*names)
    return token, _create_article(api, token, sources=sources), sources


# Tarayıcı yardımcıları


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _names(page):
    return page.get_by_label(NAME_FIELD, exact=True)


def _urls(page):
    return page.get_by_label(URL_FIELD, exact=True)


def _heading(container):
    return container.get_by_role("heading", name=HEADING, exact=True)


def _items(container):
    """Numaralı kaynak listesinin öğeleri."""
    return container.locator("ol").filter(has_text=URL_PREFIX).get_by_role("listitem")


def _expect_sources(container, *names):
    """`Kaynaklar` başlığı ve altında, verilen sırayla yalnızca bu adları taşıyan numaralı liste görünür."""
    expect(_heading(container)).to_be_visible()
    items = _items(container)
    expect(items).to_have_count(len(names))
    expect(items).to_contain_text(list(names))
    for index in range(len(names)):
        expect(items.nth(index)).to_be_visible()


def _expect_below_body(page, *names):
    _expect_sources(page, *names)
    body = page.locator(".article-content").first.bounding_box()
    assert _heading(page).bounding_box()["y"] >= body["y"] + body["height"]


def _expect_links(page, sources):
    for index, source in enumerate(sources):
        link = _items(page).nth(index).get_by_role("link")
        expect(link).to_be_visible()
        expect(link).to_have_text(source["url"])
        expect(link).to_have_attribute("href", source["url"])


def _open_article(page, slug):
    """Makale sayfasını açar ve gövde görünene kadar bekler."""
    page.goto(f"/article/{slug}")
    expect(page.locator(".article-content p").first).to_be_visible()


def _open_with_token(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_new_editor(page, token):
    _open_with_token(page, token, "/editor")
    expect(page.locator('input[name="title"]')).to_be_visible()


def _open_edit_page(page, token, slug, *names):
    """Makalenin editörünü açar ve kayıtlı kaynak satırları dolana kadar bekler."""
    _open_with_token(page, token, f"/editor/{slug}")
    expect(_names(page)).to_have_count(len(names))
    for index, name in enumerate(names):
        expect(_names(page).nth(index)).to_have_value(name)


def _fill_required(page):
    page.fill('input[name="title"]', _unique("Makale"))
    page.fill('input[name="description"]', "Açıklama")
    page.fill('textarea[name="body"]', BODY)


def _add_row(page, name="", url=""):
    """`Kaynak ekle` ile yeni satır açar ve verilen değerleri yazar."""
    index = _names(page).count()
    _button(page, ADD_SOURCE).click()
    expect(_names(page)).to_have_count(index + 1)
    if name:
        _names(page).nth(index).fill(name)
    if url:
        _urls(page).nth(index).fill(url)


def _publish(page):
    """Yayımlar ve makale sayfasının gövdesi görünene kadar bekler."""
    _button(page, PUBLISH).click()
    expect(page).to_have_url(ARTICLE_URL)
    expect(page.locator(".article-content p").first).to_be_visible()


def _expect_ten_rows(page):
    expect(_names(page)).to_have_count(10)
    expect(_urls(page)).to_have_count(10)
    expect(_names(page).nth(9)).to_be_visible()


def _expect_row_values(page, name, url):
    """Tek kaynak satırının alanları verilen değerleri gösterir."""
    expect(_names(page)).to_have_value(name)
    expect(_urls(page)).to_have_value(url)


def _expect_url_error_and_kept_name(page, name):
    expect(page.get_by_text("Kaynak adresi boş bırakılamaz", exact=True)).to_be_visible()
    assert name in [field.input_value() for field in _names(page).all()]


# Kaynakların kaydedilmesi


def test_create_with_sources(api, record_property):
    record_property("wi", "AC-article-sources-001")
    token = _register(api)
    sources = _sources("Vikipedi", "Arşiv")
    created_status, created = _post(api, token, sources=sources)
    assert created_status == 201, f"ön koşul: makale oluşturulamadı ({created_status}, {created})"
    read_status, read = api.get(f"/api/articles/{created['article']['slug']}")
    assert [created_status, read_status] == [201, 200]  # AC-article-sources-001/1
    assert [_listed(created["article"]), _listed(read["article"])] == [_pairs(sources)] * 2  # AC-article-sources-001/2


def test_article_without_sources(api, record_property):
    record_property("wi", "AC-article-sources-002")
    created = _create_article(api, _register(api))
    read = _read(api, created["slug"])
    assert [a.get("sources", "alan yok") for a in (created, read)] == [[], []]  # AC-article-sources-002/1


def test_reorder_sources(api, record_property):
    record_property("wi", "AC-article-sources-003")
    token, article, sources = _article_with_sources(api, "A", "B", "C")
    a, b, c = sources
    status, body = _put(api, token, article["slug"], {"sources": [c, a, b]})
    assert status == 200  # AC-article-sources-003/1
    assert _listed(_read(api, article["slug"])) == _pairs([c, a, b])  # AC-article-sources-003/2


def test_update_without_sources_keeps_them(api, record_property):
    record_property("wi", "AC-article-sources-004")
    token, article, sources = _article_with_sources(api, "A", "B")
    updated = _update(api, token, article["slug"], {"description": "Yeni açıklama"})
    assert _listed(updated) == _pairs(sources)  # AC-article-sources-004/1


def test_remove_all_sources(api, record_property):
    record_property("wi", "AC-article-sources-005")
    token, article, sources = _article_with_sources(api, "A", "B")
    assert _listed(article) == _pairs(sources), "ön koşul: makalede iki kaynak olmalı"
    _update(api, token, article["slug"], {"sources": []})
    assert _read(api, article["slug"]).get("sources", "alan yok") == []  # AC-article-sources-005/1


# Kaynak sayısı ve alanlarının sınırları


def test_ten_source_limit(api, record_property):
    record_property("wi", "AC-article-sources-006")
    token, article, _ = _article_with_sources(api, "A")
    eleven = _sources(*[f"K{number}" for number in range(11)])
    too_many = _put(api, token, article["slug"], {"sources": eleven})
    status, body = _put(api, token, article["slug"], {"sources": eleven[:10]})
    assert too_many == (422, {"errors": {"sources": ["can't have more than 10 items"]}})  # AC-article-sources-006/1
    assert status == 200 and len(body["article"].get("sources", [])) == 10  # AC-article-sources-006/2


def test_blank_and_missing_fields(api, record_property):
    record_property("wi", "AC-article-sources-007")
    token = _register(api)
    slug = _create_article(api, token)["slug"]
    blank_name = _put(api, token, slug, {"sources": [{"name": "   ", "url": URL_PREFIX + "a"}]})
    missing_url = _put(api, token, slug, {"sources": [{"name": "Vikipedi"}]})
    assert blank_name == (422, {"errors": {"sourceName": ["can't be blank"]}})  # AC-article-sources-007/1
    assert missing_url == (422, {"errors": {"sourceUrl": ["can't be blank"]}})  # AC-article-sources-007/2
    assert _read(api, slug).get("sources", "alan yok") == []  # AC-article-sources-007/3


def test_url_must_be_web_address(api, record_property):
    record_property("wi", "AC-article-sources-008")
    token = _register(api)
    urls = ("javascript:alert(1)", "example.com", "https://example.com/a b")
    responses = [_post(api, token, sources=[{"name": "Kaynak", "url": url}]) for url in urls]
    assert responses == [(422, {"errors": {"sourceUrl": ["is invalid"]}})] * 3  # AC-article-sources-008/1


def test_length_limits(api, record_property):
    record_property("wi", "AC-article-sources-009")
    token = _register(api)

    def url(length):
        return URL_PREFIX + "a" * (length - len(URL_PREFIX))

    long_name = _post(api, token, sources=[{"name": "n" * 201, "url": url(100)}])
    long_url = _post(api, token, sources=[{"name": "Kaynak", "url": url(2001)}])
    status, _body = _post(api, token, sources=[{"name": "n" * 200, "url": url(2000)}])
    assert long_name == (422, {"errors": {"sourceName": ["is too long (maximum is 200 characters)"]}})  # AC-article-sources-009/1
    assert long_url == (422, {"errors": {"sourceUrl": ["is too long (maximum is 2000 characters)"]}})  # AC-article-sources-009/2
    assert status == 201  # AC-article-sources-009/3


def test_wrong_types(api, record_property):
    record_property("wi", "AC-article-sources-010")
    token = _register(api)
    slug = _create_article(api, token)["slug"]
    responses = [_put(api, token, slug, {"sources": value}) for value in ("x", None, [1])]
    assert responses == [(422, {"errors": {"sources": ["is invalid"]}})] * 3  # AC-article-sources-010/1


def test_surrounding_space_is_trimmed(api, record_property):
    record_property("wi", "AC-article-sources-011")
    sent = {"name": "  Vikipedi  ", "url": "  https://tr.wikipedia.org/  "}
    article = _create_article(api, _register(api), sources=[sent])
    first = (article.get("sources") or [{}])[0]
    assert first.get("name") == "Vikipedi"  # AC-article-sources-011/1
    assert first.get("url") == "https://tr.wikipedia.org/"  # AC-article-sources-011/2


# Kaynaklar eski sürümlere girmez


def test_sources_and_versions(api, record_property):
    record_property("wi", "AC-article-sources-012")
    token = _register(api)
    slug = _create_article(api, token)["slug"]
    sources = _sources("A", "B")
    _update(api, token, slug, {"sources": sources})
    status, after_sources = api.get(f"/api/articles/{slug}/versions", token=token)
    assert status == 200, f"sürüm listesi alınamadı ({status}, {after_sources})"
    assert after_sources["versionsCount"] == 0  # AC-article-sources-012/1
    _update(api, token, slug, {"body": "Değişen gövde"})
    status, listed = api.get(f"/api/articles/{slug}/versions", token=token)
    assert status == 200 and listed["versions"], f"ön koşul: eski sürüm oluşmalı ({status}, {listed})"
    status, restored = api.post(f"/api/articles/{slug}/versions/{listed['versions'][0]['id']}/restore", token=token)
    assert status == 200, f"sürüme dönülemedi ({status}, {restored})"
    assert _listed(restored["article"]) == _pairs(sources)  # AC-article-sources-012/2


# Paylaşılan taslakta kaynaklar


def test_shared_draft_shows_sources(page, api, record_property):
    record_property("wi", "AC-article-sources-013")
    token = _register(api)
    sources = _sources("Vikipedi", "Arşiv")
    draft = _create_article(api, token, draft=True, sources=sources)
    status, body = api.post(f"/api/articles/{draft['slug']}/share-link", token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    link_token = body["shareLink"]["token"]
    status, shared = api.get(f"/api/draft-links/{link_token}")
    assert status == 200, f"linkle okuma başarısız ({status}, {shared})"
    assert _listed(shared["article"]) == _pairs(sources)  # AC-article-sources-013/1
    page.goto(f"/draft/{link_token}")
    _expect_sources(page, "Vikipedi", "Arşiv")  # AC-article-sources-013/2


# Makale sayfasında kaynak listesi


def test_numbered_list_on_article_page(page, api, record_property):
    record_property("wi", "AC-article-sources-014")
    _, article, sources = _article_with_sources(api, "Vikipedi", "Arşiv")
    _open_article(page, article["slug"])
    _expect_below_body(page, "Vikipedi", "Arşiv")  # AC-article-sources-014/1
    _expect_links(page, sources)  # AC-article-sources-014/2


def test_no_section_without_sources(page, api, record_property):
    record_property("wi", "AC-article-sources-015")
    article = _create_article(api, _register(api))
    _open_article(page, article["slug"])
    page.wait_for_load_state("networkidle")
    expect(_heading(page)).to_have_count(0)  # AC-article-sources-015/1


def test_long_source_on_phone(page, api, record_property):
    record_property("wi", "AC-article-sources-024")
    name = "a" * 100
    article = _create_article(api, _register(api), sources=[_source(name, "b" * 100)])
    page.set_viewport_size(PHONE)
    _open_article(page, article["slug"])
    _expect_sources(page, name)
    page.wait_for_load_state("networkidle")
    assert page.evaluate("() => document.documentElement.scrollWidth") <= PHONE["width"]  # AC-article-sources-024/1


# Editörde kaynak ekleme ve sıralama


def test_add_sources_in_editor(page, api, record_property):
    record_property("wi", "AC-article-sources-016")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _add_row(page, "Vikipedi", URL_PREFIX + "vikipedi")
    _add_row(page, "Arşiv", URL_PREFIX + "arsiv")
    _publish(page)
    _expect_sources(page, "Vikipedi", "Arşiv")  # AC-article-sources-016/1


def test_reorder_in_editor(page, api, record_property):
    record_property("wi", "AC-article-sources-017")
    token, article, _ = _article_with_sources(api, "A", "B")
    _open_edit_page(page, token, article["slug"], "A", "B")
    _button(page, MOVE_UP).nth(1).click()
    _publish(page)
    _expect_sources(page, "B", "A")  # AC-article-sources-017/1


def test_remove_in_editor(page, api, record_property):
    record_property("wi", "AC-article-sources-018")
    token, article, _ = _article_with_sources(api, "Vikipedi")
    _open_edit_page(page, token, article["slug"], "Vikipedi")
    _button(page, REMOVE_SOURCE).click()
    _publish(page)
    page.wait_for_load_state("networkidle")
    expect(_heading(page)).to_have_count(0)  # AC-article-sources-018/1


def test_ten_row_limit_in_editor(page, api, record_property):
    record_property("wi", "AC-article-sources-019")
    _open_new_editor(page, _register(api))
    for _number in range(9):
        _add_row(page)
    _button(page, ADD_SOURCE).click()
    _expect_ten_rows(page)  # AC-article-sources-019/1
    expect(_button(page, ADD_SOURCE)).to_be_disabled()  # AC-article-sources-019/2


def test_empty_and_half_rows(page, api, record_property):
    record_property("wi", "AC-article-sources-020")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _add_row(page)
    _add_row(page, name="Yarım kaynak")
    _button(page, PUBLISH).click()
    _expect_url_error_and_kept_name(page, "Yarım kaynak")  # AC-article-sources-020/1
    index = [field.input_value() for field in _names(page).all()].index("Yarım kaynak")
    _urls(page).nth(index).fill(URL_PREFIX + "yarim")
    _publish(page)
    _expect_sources(page, "Yarım kaynak")  # AC-article-sources-020/2


# Kaynaklar editör kopyasında ve önizlemede


def test_restore_sources_from_copy(page, api, record_property):
    record_property("wi", "AC-article-sources-021")
    url = URL_PREFIX + "vikipedi"
    _open_new_editor(page, _register(api))
    _add_row(page, "Vikipedi", url)
    page.wait_for_timeout(SAVE_DELAY)
    page.goto("/")
    page.goto("/editor")
    _button(page, "Geri getir").click()
    _expect_row_values(page, "Vikipedi", url)  # AC-article-sources-021/1


def test_preview_shows_sources(page, api, record_property):
    record_property("wi", "AC-article-sources-022")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _add_row(page, "Vikipedi", URL_PREFIX + "vikipedi")
    _add_row(page, "Arşiv", URL_PREFIX + "arsiv")
    _button(page, "Önizle").click()
    _expect_sources(page.locator(".editor-preview"), "Vikipedi", "Arşiv")  # AC-article-sources-022/1
