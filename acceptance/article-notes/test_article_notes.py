"""article-notes capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import json
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
BODY_BLANK = {"errors": {"body": ["can't be blank"]}}
BODY_INVALID = {"errors": {"body": ["is invalid"]}}
BODY_TOO_LONG = {"errors": {"body": ["is too long (maximum is 5000 characters)"]}}
PARAGRAPH = "Not alinacak govde paragrafi."


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="ali"):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": PARAGRAPH}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_article(api):
    """-> (yazarın token'ı, makale)"""
    token = _register(api, "veli")
    return token, _create_article(api, token)


def _draft(api):
    """-> (yazarın token'ı, taslak)"""
    token = _register(api, "veli")
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    return token, draft


def _note_path(slug):
    return f"/api/articles/{slug}/note"


def _put(api, token, slug, text):
    """-> (status, gövde)"""
    return api.put(_note_path(slug), {"note": {"body": text}}, token=token)


def _get(api, token, slug):
    """-> (status, gövde)"""
    return api.get(_note_path(slug), token=token)


def _note(text):
    return {"note": {"body": text}}


def _save_note(api, token, slug, text):
    """Ön koşul: not kaydedilir."""
    status, body = _put(api, token, slug, text)
    assert status == 200, f"ön koşul: not kaydedilemedi ({status}, {body})"


def _user_with_note(api, text="ilk not"):
    """Yayımlanmış bir makalede notu olan yeni kullanıcı -> (kullanıcının token'ı, makale)."""
    _, article = _published_article(api)
    token = _register(api)
    _save_note(api, token, article["slug"], text)
    return token, article


# Tarayıcı yardımcıları


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_as(page, token, slug):
    """Token'ı localStorage'a yazıp makale sayfasını açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()
    _wait_for_article(page)


def _section(page):
    return page.locator(".article-note")


def _button(page, name):
    return _section(page).get_by_role("button", name=name, exact=True)


def _field(page):
    return _section(page).get_by_role("textbox", name="Notunuz")


def _shown_text(page, text):
    return _section(page).get_by_text(text, exact=True)


def _error(page, text):
    return _section(page).locator(".error-messages li").filter(has_text=_exact(text))


def _wait_for_saved_view(page):
    """Düzenleme alanı kapanıp kayıtlı not butonlarıyla gösterilene kadar bekler."""
    expect(_field(page)).to_be_hidden()
    expect(_button(page, "Notu Düzenle")).to_be_visible()


# Yazı başına kişisel not


def test_note_is_saved_and_read(api, record_property):
    record_property("wi", "AC-article-notes-001")
    _, article = _published_article(api)
    token = _register(api)
    status, body = _put(api, token, article["slug"], "ilk not")
    assert (status, body) == (200, _note("ilk not"))  # AC-article-notes-001/1
    assert _get(api, token, article["slug"]) == (200, _note("ilk not"))  # AC-article-notes-001/2


def test_missing_note_is_null(api, record_property):
    record_property("wi", "AC-article-notes-002")
    _, article = _published_article(api)
    token = _register(api)
    status, body = _get(api, token, article["slug"])
    assert status == 200  # AC-article-notes-002/1
    assert body == {"note": None}  # AC-article-notes-002/2


def test_second_save_replaces_note(api, record_property):
    record_property("wi", "AC-article-notes-003")
    token, article = _user_with_note(api, "ilk not")
    status, _body = _put(api, token, article["slug"], "yeni not")
    assert status == 200  # AC-article-notes-003/1
    assert _get(api, token, article["slug"]) == (200, _note("yeni not"))  # AC-article-notes-003/2


def test_delete_can_be_repeated(api, record_property):
    record_property("wi", "AC-article-notes-004")
    token, article = _user_with_note(api)
    path = _note_path(article["slug"])
    statuses = [api.delete(path, token=token)[0] for _number in range(2)]
    assert statuses == [204, 204]  # AC-article-notes-004/1
    assert _get(api, token, article["slug"]) == (200, {"note": None})  # AC-article-notes-004/2


# Not yalnızca sahibine görünür


def test_author_cannot_see_note_of_reader(api, record_property):
    record_property("wi", "AC-article-notes-005")
    author_token, article = _published_article(api)
    ali_token = _register(api)
    text = _unique("gizli-not")
    _save_note(api, ali_token, article["slug"], text)
    note_status, note_body = _get(api, author_token, article["slug"])
    article_status, article_body = api.get(f"/api/articles/{article['slug']}", token=author_token)
    assert [note_status, article_status] == [200, 200], f"cevaplar okunamadı ({note_body}, {article_body})"
    assert note_body == {"note": None}  # AC-article-notes-005/1
    assert text not in json.dumps([note_body, article_body], ensure_ascii=False)  # AC-article-notes-005/2


def test_others_cannot_change_note(api, record_property):
    record_property("wi", "AC-article-notes-006")
    _, article = _published_article(api)
    ali_token = _register(api, "ali")
    ayse_token = _register(api, "ayse")
    text = _unique("ali-notu")
    _save_note(api, ali_token, article["slug"], text)
    _save_note(api, ayse_token, article["slug"], _unique("ayse-notu"))
    _save_note(api, ayse_token, article["slug"], _unique("ayse-yeni-notu"))
    status, body = api.delete(_note_path(article["slug"]), token=ayse_token)
    assert status == 204, f"ön koşul: not silinemedi ({status}, {body})"
    assert _get(api, ali_token, article["slug"]) == (200, _note(text))  # AC-article-notes-006/1


def test_note_requires_token(api, record_property):
    record_property("wi", "AC-article-notes-007")
    _, article = _published_article(api)
    path = _note_path(article["slug"])
    responses = [api.get(path), api.put(path, _note("ilk not")), api.delete(path)]
    assert [status for status, _body in responses] == [401, 401, 401]  # AC-article-notes-007/1
    assert [body for _status, body in responses] == [TOKEN_MISSING] * 3  # AC-article-notes-007/2


# Not metninin sınırları


def test_blank_note_is_rejected(api, record_property):
    record_property("wi", "AC-article-notes-008")
    token, article = _user_with_note(api, "ilk not")
    status, body = _put(api, token, article["slug"], "   \n  \n ")
    assert (status, body) == (422, BODY_BLANK)  # AC-article-notes-008/1
    assert _get(api, token, article["slug"]) == (200, _note("ilk not"))  # AC-article-notes-008/2


def test_note_length_limit(api, record_property):
    record_property("wi", "AC-article-notes-009")
    _, article = _published_article(api)
    token = _register(api)
    first_status, _body = _put(api, token, article["slug"], "a" * 5000)
    second = _put(api, token, article["slug"], "b" * 5001)
    assert first_status == 200  # AC-article-notes-009/1
    assert second == (422, BODY_TOO_LONG)  # AC-article-notes-009/2
    assert _get(api, token, article["slug"]) == (200, _note("a" * 5000))  # AC-article-notes-009/3


def test_malformed_body_is_rejected(api, record_property):
    record_property("wi", "AC-article-notes-010")
    _, article = _published_article(api)
    token = _register(api)
    path = _note_path(article["slug"])
    empty = api.put(path, {}, token=token)
    number = api.put(path, {"note": {"body": 5}}, token=token)
    assert empty == (422, BODY_BLANK)  # AC-article-notes-010/1
    assert number == (422, BODY_INVALID)  # AC-article-notes-010/2


# Not yayımlanmış makaleye bağlıdır


def test_draft_and_missing_article_have_no_note(api, record_property):
    record_property("wi", "AC-article-notes-011")
    token, draft = _draft(api)
    responses = [_put(api, token, slug, "ilk not") for slug in (draft["slug"], _unique("olmayan"))]
    assert [status for status, _body in responses] == [404, 404]  # AC-article-notes-011/1
    assert [body for _status, body in responses] == [ARTICLE_NOT_FOUND] * 2  # AC-article-notes-011/2


def test_note_survives_restore(api, record_property):
    record_property("wi", "AC-article-notes-012")
    author_token, article = _published_article(api)
    token = _register(api)
    text = _unique("kalici-not")
    _save_note(api, token, article["slug"], text)
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = _get(api, token, article["slug"])
    assert status == 404, f"ön koşul: silinen makalenin not adresi 404 dönmedi ({status}, {body})"
    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert _get(api, token, body["article"]["slug"]) == (200, _note(text))  # AC-article-notes-012/1


# Yazı sayfasında not alanı


def test_add_note_on_page(page, api, record_property):
    record_property("wi", "AC-article-notes-013")
    _, article = _published_article(api)
    token = _register(api)
    text = _unique("sayfa-notu")
    _open_as(page, token, article["slug"])
    _button(page, "Not Ekle").click()
    _field(page).fill(text)
    _button(page, "Notu Kaydet").click()
    _wait_for_saved_view(page)
    expect(_shown_text(page, text)).to_be_visible()  # AC-article-notes-013/1
    page.reload()
    expect(_shown_text(page, text)).to_be_visible()  # AC-article-notes-013/2


def test_visitor_and_author_do_not_see_note(page, api, record_property):
    record_property("wi", "AC-article-notes-014")
    author_token, article = _published_article(api)
    ali_token = _register(api)
    text = _unique("ali-notu")
    _save_note(api, ali_token, article["slug"], text)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    expect(_section(page)).to_have_count(0)  # AC-article-notes-014/1
    _open_as(page, author_token, article["slug"])
    # Ön koşul: yazarın kendi not alanı yüklendi; yoksa sonraki satır boş yere geçerdi.
    expect(_button(page, "Not Ekle")).to_be_visible()
    expect(page.get_by_text(text)).to_have_count(0)  # AC-article-notes-014/2


def test_draft_has_no_note_area(page, api, record_property):
    record_property("wi", "AC-article-notes-015")
    token, draft = _draft(api)
    _open_as(page, token, draft["slug"])
    expect(_section(page)).to_have_count(0)  # AC-article-notes-015/1


# Notu sayfada düzenleme ve silme


def test_edit_note(page, api, record_property):
    record_property("wi", "AC-article-notes-016")
    old, new = _unique("eski-not"), _unique("yeni-not")
    token, article = _user_with_note(api, old)
    _open_as(page, token, article["slug"])
    _button(page, "Notu Düzenle").click()
    _field(page).fill(new)
    _button(page, "Notu Kaydet").click()
    _wait_for_saved_view(page)
    expect(_shown_text(page, new)).to_be_visible()  # AC-article-notes-016/1
    page.reload()
    expect(_shown_text(page, new)).to_be_visible()  # AC-article-notes-016/2


def test_cancel_keeps_note(page, api, record_property):
    record_property("wi", "AC-article-notes-017")
    old = _unique("eski-not")
    token, article = _user_with_note(api, old)
    _open_as(page, token, article["slug"])
    _button(page, "Notu Düzenle").click()
    _field(page).fill(_unique("atilacak-not"))
    _button(page, "Vazgeç").click()
    _wait_for_saved_view(page)
    expect(_shown_text(page, old)).to_be_visible()  # AC-article-notes-017/1


def test_delete_note_on_page(page, api, record_property):
    record_property("wi", "AC-article-notes-018")
    old = _unique("silinecek-not")
    token, article = _user_with_note(api, old)
    _open_as(page, token, article["slug"])
    expect(_shown_text(page, old)).to_be_visible()
    _button(page, "Notu Sil").click()
    expect(_button(page, "Not Ekle")).to_be_visible()  # AC-article-notes-018/1
    page.reload()
    _wait_for_article(page)
    expect(_button(page, "Not Ekle")).to_be_visible()
    expect(page.get_by_text(old)).to_have_count(0)  # AC-article-notes-018/2


# Not hataları


def test_too_long_note_shows_error(page, api, record_property):
    record_property("wi", "AC-article-notes-019")
    _, article = _published_article(api)
    token = _register(api)
    text = "a" * 5001
    _open_as(page, token, article["slug"])
    _button(page, "Not Ekle").click()
    _field(page).fill(text)
    _button(page, "Notu Kaydet").click()
    expect(_error(page, "Metin en fazla 5000 karakter olabilir")).to_be_visible()  # AC-article-notes-019/1
    expect(_field(page)).to_have_value(text)  # AC-article-notes-019/2


def test_note_load_failure(page, api, record_property):
    record_property("wi", "AC-article-notes-020")
    _, article = _published_article(api)
    token = _register(api)
    page.route(
        re.compile(rf"/api/articles/{re.escape(article['slug'])}/note(\?.*)?$"),
        lambda route: route.fulfill(status=500, body="error"),
    )
    _open_as(page, token, article["slug"])
    expect(_error(page, "İstek tamamlanamadı")).to_be_visible()  # AC-article-notes-020/1
    expect(_button(page, "Not Ekle")).to_have_count(0)  # AC-article-notes-020/2


# Not metninin görünümü


def test_note_is_plain_text(page, api, record_property):
    record_property("wi", "AC-article-notes-021")
    markup, long_line = "<b>kalın</b>", "w" * 300
    token, article = _user_with_note(api, f"{markup}\n{long_line}")
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, article["slug"])
    section = _section(page)
    expect(section).to_contain_text(long_line)
    expect(section).to_contain_text(markup, use_inner_text=True)  # AC-article-notes-021/1
    # `inner_text` yalnızca ekranda gerçekten kırılan satırları ayırır; kendiliğinden sarma satır sonu eklemez.
    rendered = section.inner_text()
    assert re.search(rf"{re.escape(markup)}[ \t]*\n\s*{long_line}", rendered), rendered  # AC-article-notes-021/2
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-article-notes-021/3


def test_note_is_not_printed(page, api, record_property):
    record_property("wi", "AC-article-notes-022")
    text = _unique("basilmayan-not")
    token, article = _user_with_note(api, text)
    _open_as(page, token, article["slug"])
    expect(_shown_text(page, text)).to_be_visible()
    page.emulate_media(media="print")
    expect(_section(page)).to_be_hidden()  # AC-article-notes-022/1
