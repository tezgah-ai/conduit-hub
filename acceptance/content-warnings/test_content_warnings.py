"""content-warnings capability acceptance test'leri (black-box).

Kullanıcılar, yazılar, etiketler ve uyarı metinleri her testte benzersiz üretilir; testler birbirinin verisine
dayanmaz.
"""
import re
import uuid
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
HISTORY_PATH = "/api/user/history"
READ_BUTTON = "Yine de oku"
PUBLISH_BUTTON = "Makaleyi Yayımla"
FIELD_PLACEHOLDER = "İçerik uyarısı (isteğe bağlı)"
TOO_LONG = {"errors": {"contentWarning": ["is too long (maximum is 200 characters)"]}}
INVALID = {"errors": {"contentWarning": ["is invalid"]}}
TOO_LONG_MESSAGE = "İçerik uyarısı en fazla 200 karakter olabilir"
# Bir isteğin yanlışlıkla gönderilmesine yetecek bekleme.
WAIT_MS = 3000


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _label(warning):
    return f"İçerik uyarısı: {warning}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _fields(**overrides):
    fields = {"title": _unique("Makale"), "description": _unique("aciklama"), "body": _unique("govde")}
    fields.update(overrides)
    return fields


def _create_article(api, token, **overrides):
    status, body = api.post("/api/articles", {"article": _fields(**overrides)}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_warned(api, token, warning=None, **overrides):
    """Uyarılı makale -> (makale, uyarı metni). Uyarının kaydedildiği doğrulanmaz; testin konusu odur."""
    warning = warning or _unique("uyari")
    return _create_article(api, token, contentWarning=warning, **overrides), warning


def _get(api, slug):
    status, body = api.get(f"/api/articles/{slug}")
    assert status == 200, f"makale okunamadı ({status}, {body})"
    return body["article"]


def _put(api, token, slug, fields):
    """-> (status, gövde)"""
    return api.put(f"/api/articles/{slug}", {"article": fields}, token=token)


def _update(api, token, slug, fields):
    status, body = _put(api, token, slug, fields)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _require_warning(article, warning):
    assert article.get("contentWarning") == warning, f"ön koşul: uyarı kaydedilmedi ({article})"


def _history(api, token):
    status, body = api.get(HISTORY_PATH, token=token)
    assert status == 200, f"GET {HISTORY_PATH} başarısız ({status}, {body})"
    return body


def _record_read(api, token, article):
    status, body = api.post(f"/api/articles/{article['slug']}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _is_request(method, path):
    """Verilen method ve yol ile biten isteğin cevabı mı."""
    return lambda response: response.request.method == method and urlsplit(response.url).path.endswith(path)


def _gate(page):
    return page.locator(".content-warning-gate")


def _note(page):
    return page.locator(".content-warning-note")


def _read_button(page):
    return page.get_by_role("button", name=READ_BUTTON, exact=True)


def _body_text(page, article):
    return page.locator(".article-content").get_by_text(article["body"])


def _accept(page, article):
    """Uyarı ekranındaki `Yine de oku` butonuna basar ve gövdeyi bekler."""
    _read_button(page).click()
    expect(_body_text(page, article)).to_be_visible()


def _accept_shared_draft(page, api, token, draft):
    """Taslağa paylaşım linki oluşturur, `/draft/<token>` adresinde uyarıyı onaylar -> link token'ı."""
    status, body = api.post(f"/api/articles/{draft['slug']}/share-link", token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    link_token = body["shareLink"]["token"]
    page.goto(f"/draft/{link_token}")
    _read_button(page).click()
    expect(page.get_by_text(draft["body"])).to_be_visible()
    return link_token


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


def _row(page, article):
    """Başlık linkini içeren ve başka yazıya link içermeyen en dıştaki eleman: yazının satırı."""
    href = f"/article/{article['slug']}"
    return page.get_by_role("link", name=article["title"]).locator(
        f"xpath=ancestor::*[not(.//a[starts-with(@href, '/article/') and @href != '{href}'])][last()]"
    )


def _open_new_editor(page, username, token):
    """`/editor` sayfasında zorunlu alanları doldurur."""
    _open_as(page, username, token, "/editor")
    fields = _fields()
    page.fill('input[name="title"]', fields["title"])
    page.fill('input[name="description"]', fields["description"])
    page.fill('textarea[name="body"]', fields["body"])


def _publish(page):
    page.get_by_role("button", name=PUBLISH_BUTTON).click()


# Yazıya içerik uyarısı koyma


def test_create_article_with_warning(api, record_property):
    record_property("wi", "AC-content-warnings-001")
    _, token = _register(api)
    fields = _fields(contentWarning="  Kayıp ve   yas anlatılıyor ")
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201  # AC-content-warnings-001/1
    article = _get(api, body["article"]["slug"])
    assert article.get("contentWarning") == "Kayıp ve yas anlatılıyor"  # AC-content-warnings-001/2


def test_missing_and_blank_warning_are_null(api, record_property):
    record_property("wi", "AC-content-warnings-002")
    _, token = _register(api)
    without = _create_article(api, token)
    blank = _create_article(api, token, contentWarning="    ")
    warnings = [article.get("contentWarning", "alan yok") for article in (without, blank)]
    assert warnings == [None, None]  # AC-content-warnings-002/1


def test_omitted_field_keeps_warning(api, record_property):
    record_property("wi", "AC-content-warnings-003")
    _, token = _register(api)
    article, warning = _create_warned(api, token)
    status, body = _put(api, token, article["slug"], {"body": _unique("yeni-govde")})
    assert status == 200  # AC-content-warnings-003/1
    assert body["article"].get("contentWarning") == warning  # AC-content-warnings-003/2


def test_null_and_empty_remove_warning(api, record_property):
    record_property("wi", "AC-content-warnings-004")
    _, token = _register(api)
    responses = []
    for value in (None, ""):
        article, warning = _create_warned(api, token)
        _require_warning(article, warning)
        responses.append(_put(api, token, article["slug"], {"contentWarning": value}))
    assert [status for status, _ in responses] == [200, 200]  # AC-content-warnings-004/1
    warnings = [body["article"].get("contentWarning", "alan yok") for _, body in responses]
    assert warnings == [None, None]  # AC-content-warnings-004/2


def test_warning_length_limit(api, record_property):
    record_property("wi", "AC-content-warnings-005")
    _, token = _register(api)
    article = _create_article(api, token)
    too_long = _put(api, token, article["slug"], {"contentWarning": "a" * 201})
    assert too_long == (422, TOO_LONG)  # AC-content-warnings-005/1
    status, body = _put(api, token, article["slug"], {"contentWarning": "b" * 200})
    assert (status, (body or {}).get("article", {}).get("contentWarning")) == (200, "b" * 200)  # AC-content-warnings-005/2


def test_non_string_warning_is_invalid(api, record_property):
    record_property("wi", "AC-content-warnings-006")
    _, token = _register(api)
    article, warning = _create_warned(api, token)
    response = _put(api, token, article["slug"], {"contentWarning": 5})
    assert response == (422, INVALID)  # AC-content-warnings-006/1
    assert _get(api, article["slug"]).get("contentWarning") == warning  # AC-content-warnings-006/2


def test_list_response_carries_warning(api, record_property):
    record_property("wi", "AC-content-warnings-007")
    username, token = _register(api)
    warned, warning = _create_warned(api, token)
    plain = _create_article(api, token)
    status, body = api.get(f"/api/articles?author={username}")
    assert status == 200, f"ön koşul: liste okunamadı ({status}, {body})"
    listed = {article["slug"]: article for article in body["articles"]}
    assert listed[warned["slug"]].get("contentWarning") == warning  # AC-content-warnings-007/1
    assert listed[plain["slug"]].get("contentWarning", "alan yok") is None  # AC-content-warnings-007/2


# Yazı kartında uyarı etiketi


def test_cards_show_warning_label(page, api, record_property):
    record_property("wi", "AC-content-warnings-008")
    username, token = _register(api)
    tag = _unique("etiket")
    warned, warning = _create_warned(api, token, tagList=[tag])
    plain = _create_article(api, token, tagList=[tag])
    for path in (f"/tag/{tag}", f"/profile/{username}"):
        page.goto(path)
        expect(_card(page, plain)).to_be_visible()
        label = _card(page, warned).locator(".content-warning-label")
        expect(label).to_be_visible()
        expect(label).to_have_text(_label(warning))  # AC-content-warnings-008/1
        expect(_card(page, plain).locator(".content-warning-label")).to_have_count(0)  # AC-content-warnings-008/2


def test_next_article_shows_warning_label(page, api, record_property):
    record_property("wi", "AC-content-warnings-009")
    _, token = _register(api)
    tag = _unique("etiket")
    older, warning = _create_warned(api, token, tagList=[tag])
    current = _create_article(api, token, tagList=[tag])
    page.goto(f"/article/{current['slug']}")
    section = page.locator(".next-article")
    expect(section.get_by_role("link", name=older["title"])).to_be_visible()
    expect(section.get_by_text(_label(warning))).to_be_visible()  # AC-content-warnings-009/1


# Yazıdan önce uyarı ekranı


def test_visitor_sees_gate_first(page, api, record_property):
    record_property("wi", "AC-content-warnings-010")
    username, token = _register(api)
    article, warning = _create_warned(api, token)
    comment = _unique("yorum")
    status, body = api.post(f"/api/articles/{article['slug']}/comments", {"comment": {"body": comment}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    page.goto(f"/article/{article['slug']}")
    gate = _gate(page)
    shown = (
        gate.get_by_text(article["title"]),
        gate.get_by_text(username),
        gate.get_by_text(warning),
        gate.get_by_role("button", name=READ_BUTTON, exact=True),
    )
    for element in shown:
        expect(element.first).to_be_visible()  # AC-content-warnings-010/1
    page.wait_for_timeout(WAIT_MS)  # geç yüklenen yorum da yakalansın
    for hidden in (article["description"], article["body"], comment):
        expect(page.get_by_text(hidden)).to_have_count(0)  # AC-content-warnings-010/2


def test_read_anyway_opens_article(page, api, record_property):
    record_property("wi", "AC-content-warnings-011")
    _, author_token = _register(api, "yazar")
    article, warning = _create_warned(api, author_token)
    username, token = _register(api, "okur")
    _open_as(page, username, token, f"/article/{article['slug']}")
    _read_button(page).click()
    body = _body_text(page, article)
    expect(body).to_be_visible()  # AC-content-warnings-011/1
    note = _note(page)
    expect(note).to_be_visible()
    expect(note).to_have_text(_label(warning))
    assert note.bounding_box()["y"] < body.bounding_box()["y"]  # AC-content-warnings-011/2
    expect(_gate(page)).to_have_count(0)  # AC-content-warnings-011/3


def test_unconfirmed_visit_is_not_counted(page, api, record_property):
    record_property("wi", "AC-content-warnings-012")
    _, author_token = _register(api, "yazar")
    article, _warning = _create_warned(api, author_token)
    page.goto(f"/article/{article['slug']}")
    expect(_gate(page)).to_be_visible()
    page.wait_for_timeout(WAIT_MS)
    status, body = api.get(f"/api/articles/{article['slug']}/reads", token=author_token)
    assert (status, body) == (200, {"readCount": 0})  # AC-content-warnings-012/1


def test_article_without_warning_opens_directly(page, api, record_property):
    record_property("wi", "AC-content-warnings-013")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    expect(_body_text(page, article)).to_be_visible()  # AC-content-warnings-013/1
    for element in (_gate(page), _note(page)):
        expect(element).to_have_count(0)  # AC-content-warnings-013/2


# Okuma geçmişinde uyarılı yazı


def test_history_waits_for_confirmation(page, api, record_property):
    record_property("wi", "AC-content-warnings-023")
    _, author_token = _register(api, "yazar")
    article, _warning = _create_warned(api, author_token)
    username, token = _register(api, "okur")
    _open_as(page, username, token, f"/article/{article['slug']}")
    expect(_gate(page)).to_be_visible()
    page.wait_for_timeout(WAIT_MS)
    assert _history(api, token)["historyCount"] == 0  # AC-content-warnings-023/1
    with page.expect_response(_is_request("POST", f"/api/articles/{article['slug']}/reads")):
        _read_button(page).click()
    slugs = [entry["article"]["slug"] for entry in _history(api, token)["history"]]
    assert slugs == [article["slug"]]  # AC-content-warnings-023/2


def test_history_response_carries_warning(api, record_property):
    record_property("wi", "AC-content-warnings-024")
    _, author_token = _register(api, "yazar")
    warned, warning = _create_warned(api, author_token)
    plain = _create_article(api, author_token)
    _, token = _register(api, "okur")
    for article in (warned, plain):
        _record_read(api, token, article)
    entries = {entry["article"]["slug"]: entry["article"] for entry in _history(api, token)["history"]}
    assert entries[warned["slug"]].get("contentWarning") == warning  # AC-content-warnings-024/1
    assert entries[plain["slug"]].get("contentWarning", "alan yok") is None  # AC-content-warnings-024/2


def test_history_page_shows_warning_label(page, api, record_property):
    record_property("wi", "AC-content-warnings-025")
    _, author_token = _register(api, "yazar")
    warned, warning = _create_warned(api, author_token)
    plain = _create_article(api, author_token)
    username, token = _register(api, "okur")
    for article in (warned, plain):
        _record_read(api, token, article)
    _open_as(page, username, token, "/history")
    expect(page.get_by_role("link", name=plain["title"])).to_be_visible()
    label = _row(page, warned).locator(".content-warning-label")
    expect(label).to_be_visible()
    expect(label).to_have_text(_label(warning))  # AC-content-warnings-025/1
    expect(_row(page, plain).locator(".content-warning-label")).to_have_count(0)  # AC-content-warnings-025/2


# Aynı yazıda bir daha sorulmaz


def test_reload_does_not_ask_again(page, api, record_property):
    record_property("wi", "AC-content-warnings-014")
    _, author_token = _register(api, "yazar")
    article, _warning = _create_warned(api, author_token)
    page.goto(f"/article/{article['slug']}")
    _accept(page, article)
    page.reload()
    expect(_body_text(page, article)).to_be_visible()  # AC-content-warnings-014/1
    expect(_gate(page)).to_have_count(0)  # AC-content-warnings-014/2


def test_title_change_does_not_ask_again(page, api, record_property):
    record_property("wi", "AC-content-warnings-015")
    _, author_token = _register(api, "yazar")
    article, _warning = _create_warned(api, author_token)
    page.goto(f"/article/{article['slug']}")
    _accept(page, article)
    renamed = _update(api, author_token, article["slug"], {"title": _unique("Yeni")})
    assert renamed["slug"] != article["slug"], f"ön koşul: `slug` değişmedi ({renamed['slug']})"
    page.goto(f"/article/{renamed['slug']}")
    expect(_body_text(page, article)).to_be_visible()
    expect(_gate(page)).to_have_count(0)  # AC-content-warnings-015/1


def test_changed_warning_asks_again(page, api, record_property):
    record_property("wi", "AC-content-warnings-016")
    _, author_token = _register(api, "yazar")
    article, _warning = _create_warned(api, author_token)
    page.goto(f"/article/{article['slug']}")
    _accept(page, article)
    changed = _unique("degisen-uyari")
    _update(api, author_token, article["slug"], {"contentWarning": changed})
    page.goto(f"/article/{article['slug']}")
    expect(_gate(page).get_by_text(changed)).to_be_visible()  # AC-content-warnings-016/1


def test_confirmation_is_per_article(page, api, record_property):
    record_property("wi", "AC-content-warnings-017")
    _, author_token = _register(api, "yazar")
    first, warning = _create_warned(api, author_token)
    second, _ = _create_warned(api, author_token, warning=warning)
    page.goto(f"/article/{first['slug']}")
    _accept(page, first)
    page.goto(f"/article/{second['slug']}")
    expect(_gate(page)).to_be_visible()  # AC-content-warnings-017/1


def test_draft_confirmation_survives_publishing(page, api, base_url, record_property):
    record_property("wi", "AC-content-warnings-026")
    _, author_token = _register(api, "yazar")
    draft, warning = _create_warned(api, author_token, draft=True)
    link_token = _accept_shared_draft(page, api, author_token, draft)
    published = _update(api, author_token, draft["slug"], {"title": _unique("Yeni"), "draft": False})
    assert published["slug"] != draft["slug"], f"ön koşul: `slug` değişmedi ({published['slug']})"
    _require_warning(published, warning)
    article_path = f"/article/{published['slug']}"
    for path in (article_path, f"/draft/{link_token}"):
        page.goto(path)
        # Yayımlanmış yazının paylaşım linki makale adresine yönlenir.
        expect(page).to_have_url(_url(base_url, article_path))
        expect(_body_text(page, draft)).to_be_visible()  # AC-content-warnings-026/1
        expect(_gate(page)).to_have_count(0)  # AC-content-warnings-026/2


def test_warning_changed_at_publishing_asks_again(page, api, record_property):
    record_property("wi", "AC-content-warnings-027")
    _, author_token = _register(api, "yazar")
    draft, _warning = _create_warned(api, author_token, draft=True)
    _accept_shared_draft(page, api, author_token, draft)
    changed = _unique("degisen-uyari")
    published = _update(api, author_token, draft["slug"], {"contentWarning": changed, "draft": False})
    page.goto(f"/article/{published['slug']}")
    expect(_gate(page).get_by_text(changed)).to_be_visible()  # AC-content-warnings-027/1


# Yazara kendi yazısında sorulmaz


def test_author_is_not_asked(page, api, record_property):
    record_property("wi", "AC-content-warnings-018")
    username, token = _register(api, "yazar")
    article, warning = _create_warned(api, token)
    _open_as(page, username, token, f"/article/{article['slug']}")
    expect(_body_text(page, article)).to_be_visible()  # AC-content-warnings-018/1
    note = _note(page)
    expect(note).to_be_visible()
    expect(note).to_contain_text(warning)  # AC-content-warnings-018/2
    expect(_read_button(page)).to_have_count(0)  # AC-content-warnings-018/3


# Paylaşılan taslakta uyarı


def test_shared_draft_shows_gate(page, api, record_property):
    record_property("wi", "AC-content-warnings-019")
    _, token = _register(api, "yazar")
    draft, warning = _create_warned(api, token, draft=True)
    status, body = api.post(f"/api/articles/{draft['slug']}/share-link", token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    page.goto(f"/draft/{body['shareLink']['token']}")
    expect(_gate(page).get_by_text(warning)).to_be_visible()
    expect(page.get_by_text(draft["body"])).to_have_count(0)  # AC-content-warnings-019/1
    _read_button(page).click()
    expect(page.get_by_text(draft["body"])).to_be_visible()  # AC-content-warnings-019/2


# Editörde içerik uyarısı


def test_add_warning_in_editor(page, api, record_property):
    record_property("wi", "AC-content-warnings-020")
    username, token = _register(api, "yazar")
    _open_new_editor(page, username, token)
    warning = _unique("uyari")
    page.get_by_placeholder(FIELD_PLACEHOLDER).fill(warning)
    with page.expect_response(_is_request("POST", "/api/articles")) as created:
        _publish(page)
    slug = created.value.json()["article"]["slug"]
    assert _get(api, slug).get("contentWarning") == warning  # AC-content-warnings-020/1


def test_remove_warning_in_editor(page, api, record_property):
    record_property("wi", "AC-content-warnings-021")
    username, token = _register(api, "yazar")
    article, warning = _create_warned(api, token)
    _open_as(page, username, token, f"/editor/{article['slug']}")
    field = page.get_by_placeholder(FIELD_PLACEHOLDER)
    expect(field).to_have_value(warning)
    field.fill("")
    with page.expect_response(_is_request("PUT", f"/api/articles/{article['slug']}")):
        _publish(page)
    assert _get(api, article["slug"]).get("contentWarning", "alan yok") is None  # AC-content-warnings-021/1


def test_long_warning_is_rejected_in_editor(page, api, base_url, record_property):
    record_property("wi", "AC-content-warnings-022")
    username, token = _register(api, "yazar")
    _open_new_editor(page, username, token)
    page.get_by_placeholder(FIELD_PLACEHOLDER).fill("a" * 201)
    _publish(page)
    error = page.locator(".error-messages").get_by_text(TOO_LONG_MESSAGE)
    expect(error).to_be_visible()  # AC-content-warnings-022/1
    expect(page).to_have_url(re.compile(re.escape(_url(base_url, "/editor")) + "$"))  # AC-content-warnings-022/2
