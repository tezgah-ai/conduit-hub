"""drafts capability acceptance test'leri (black-box).

Kullanıcılar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid
from datetime import datetime

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
# `Favorilerden Çıkar` ile eşleşmez.
FAVORITE_NAME = re.compile(r"Favorilere Ekle")
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
DRAFT_INVALID = {"errors": {"draft": ["is invalid"]}}
EMPTY_LIST = {"articles": [], "articlesCount": 0}


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _fields(**overrides):
    """Geçerli ve benzersiz başlıklı makale alanları."""
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    return fields


def _post_article(api, token, fields):
    return api.post("/api/articles", {"article": fields}, token=token)


def _create_article(api, token, **overrides):
    """Yayımlanmış makale (`draft` alanı gönderilmez)."""
    status, body = _post_article(api, token, _fields(**overrides))
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_draft(api, token, **overrides):
    article = _create_article(api, token, draft=True, **overrides)
    assert article.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({article})"
    return article


def _author_with_draft(api, **overrides):
    """-> (yazar, token, taslak)"""
    username, token = _register(api)
    return username, token, _create_draft(api, token, **overrides)


def _path(slug):
    return f"/api/articles/{slug}"


def _read(api, slug, token=None):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["article"]


def _get_ok(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _titles(articles):
    return [article["title"] for article in articles]


def _time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_as(page, username, token, path):
    """Oturumlu kullanıcı olarak adresi açar ve oturum yüklenene kadar bekler."""
    _open_with_token(page, token, path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _open_new_editor(page, token):
    """`/editor` sayfasını açar ve form görünene kadar bekler."""
    _open_with_token(page, token, "/editor")
    expect(page.locator('input[name="title"]')).to_be_visible()


def _open_edit_editor(page, token, article):
    """`/editor/<slug>` sayfasını açar ve form makaleyle dolana kadar bekler."""
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(page.locator('input[name="title"]')).to_have_value(article["title"])


def _publish_button(page):
    return page.get_by_role("button", name="Makaleyi Yayımla")


def _save_draft_button(page):
    return page.get_by_role("button", name="Taslak Kaydet")


def _click_save_draft(page):
    button = _save_draft_button(page)
    expect(button).to_be_visible()
    button.click()


def _draft_mark(page):
    return page.locator(".article-page").get_by_text("Taslak", exact=True)


def _article_title(page, article):
    return page.locator(".article-page").get_by_text(article["title"], exact=True).first


def _drafts_link(page):
    return page.get_by_role("link", name="Taslaklar", exact=True)


def _cards(page):
    return page.locator(".article-preview")


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


# Taslak oluşturma ve draft alanı


def test_create_draft(api, record_property):
    record_property("wi", "AC-drafts-001")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(draft=True))
    assert status == 201  # AC-drafts-001/1
    assert body["article"].get("draft") is True  # AC-drafts-001/2


def test_create_without_draft_field_publishes(api, record_property):
    record_property("wi", "AC-drafts-002")
    username, token = _register(api)
    status, body = _post_article(api, token, _fields())
    assert status == 201  # AC-drafts-002/1
    assert body["article"].get("draft") is False  # AC-drafts-002/2
    assert _get_ok(api, f"/api/articles?author={username}")["articlesCount"] == 1  # AC-drafts-002/3


def test_create_with_draft_false(api, record_property):
    record_property("wi", "AC-drafts-003")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(draft=False))
    assert status == 201  # AC-drafts-003/1
    assert body["article"].get("draft") is False  # AC-drafts-003/2


def test_create_with_invalid_draft_value(api, record_property):
    record_property("wi", "AC-drafts-004")
    _, token = _register(api)
    responses = [_post_article(api, token, _fields(draft=value)) for value in ("true", None)]
    assert [status for status, _ in responses] == [422, 422]  # AC-drafts-004/1
    assert [body for _, body in responses] == [DRAFT_INVALID, DRAFT_INVALID]  # AC-drafts-004/2


def test_create_blank_draft_is_rejected(api, record_property):
    record_property("wi", "AC-drafts-005")
    _, token = _register(api)
    # Kontrol adımı: `draft` tanınmadan aynı cevap yayımlanan makale doğrulamasından da gelirdi.
    _create_draft(api, token)
    status, body = _post_article(api, token, {"draft": True})
    assert status == 422  # AC-drafts-005/1
    assert body == {"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["can't be blank"]}}  # AC-drafts-005/2


def test_list_and_feed_items_have_draft_field(api, record_property):
    record_property("wi", "AC-drafts-006")
    author, author_token = _register(api)
    _create_article(api, author_token)
    _, token = _register(api)
    status, body = api.post(f"/api/profiles/{author}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    bodies = [_get_ok(api, path, token) for path in (f"/api/articles?author={author}", "/api/articles/feed")]
    assert [body["articles"][0].get("draft") for body in bodies] == [False, False]  # AC-drafts-006/1


def test_drafts_slug_is_reserved(api, record_property):
    record_property("wi", "AC-drafts-007")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(title="Drafts"))
    assert status == 201  # AC-drafts-007/1
    assert body["article"]["slug"] != "drafts"  # AC-drafts-007/2


# Taslağın listelerden gizlenmesi


def test_draft_is_hidden_from_list_for_author(api, record_property):
    record_property("wi", "AC-drafts-008")
    username, token = _register(api)
    _create_article(api, token, title="A")
    _create_draft(api, token, title="B")
    body = _get_ok(api, f"/api/articles?author={username}", token)
    assert _titles(body["articles"]) == ["A"]  # AC-drafts-008/1
    assert body["articlesCount"] == 1  # AC-drafts-008/2


def test_draft_tag_is_hidden(api, record_property):
    record_property("wi", "AC-drafts-009")
    tag = _unique("t")
    _, token, _draft = _author_with_draft(api, tagList=[tag])
    listed = _get_ok(api, f"/api/articles?tag={tag}", token)
    tags = _get_ok(api, "/api/tags", token)["tags"]
    assert listed == EMPTY_LIST  # AC-drafts-009/1
    assert tag not in tags  # AC-drafts-009/2


def test_draft_is_hidden_from_feed(api, record_property):
    record_property("wi", "AC-drafts-010")
    author, _, _draft = _author_with_draft(api)
    _, token = _register(api)
    status, body = api.post(f"/api/profiles/{author}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    feed = _get_ok(api, "/api/articles/feed", token)
    assert feed == EMPTY_LIST  # AC-drafts-010/1


# Taslağa erişim


def test_author_reads_draft(api, record_property):
    record_property("wi", "AC-drafts-011")
    _, token, draft = _author_with_draft(api)
    status, body = api.get(_path(draft["slug"]), token=token)
    assert status == 200  # AC-drafts-011/1
    assert body["article"].get("draft") is True  # AC-drafts-011/2


def test_others_cannot_read_draft(api, record_property):
    record_property("wi", "AC-drafts-012")
    _, _, draft = _author_with_draft(api)
    _, other_token = _register(api)
    responses = [api.get(_path(draft["slug"]), token=token) for token in (None, INVALID_TOKEN, other_token)]
    assert [status for status, _ in responses] == [404, 404, 404]  # AC-drafts-012/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND] * 3  # AC-drafts-012/2


def test_other_user_cannot_update_draft(api, record_property):
    record_property("wi", "AC-drafts-013")
    _, token, draft = _author_with_draft(api)
    _, other_token = _register(api)
    fields = {"title": "", "draft": False}
    status, body = api.put(_path(draft["slug"]), {"article": fields}, token=other_token)
    assert status == 404  # AC-drafts-013/1
    assert body == ARTICLE_NOT_FOUND  # AC-drafts-013/2
    assert _read(api, draft["slug"], token).get("draft") is True  # AC-drafts-013/3


def test_other_user_cannot_delete_draft(api, record_property):
    record_property("wi", "AC-drafts-014")
    _, token, draft = _author_with_draft(api)
    _, other_token = _register(api)
    status, _body = api.delete(_path(draft["slug"]), token=other_token)
    assert status == 404  # AC-drafts-014/1
    assert api.get(_path(draft["slug"]), token=token)[0] == 200  # AC-drafts-014/2


def test_change_draft_without_token(api, record_property):
    record_property("wi", "AC-drafts-015")
    _, _, draft = _author_with_draft(api)
    responses = [
        api.put(_path(draft["slug"]), {"article": {"body": "yeni"}}),
        api.delete(_path(draft["slug"])),
    ]
    assert [status for status, _ in responses] == [401, 401]  # AC-drafts-015/1
    assert [body for _, body in responses] == [TOKEN_MISSING, TOKEN_MISSING]  # AC-drafts-015/2


def test_author_edits_draft(api, record_property):
    record_property("wi", "AC-drafts-016")
    _, token, draft = _author_with_draft(api)
    status, body = api.put(_path(draft["slug"]), {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200  # AC-drafts-016/1
    assert body["article"]["body"] == "yeni gövde"  # AC-drafts-016/2
    assert body["article"].get("draft") is True  # AC-drafts-016/3


def test_author_deletes_draft(api, record_property):
    record_property("wi", "AC-drafts-017")
    _, token, draft = _author_with_draft(api)
    status, _body = api.delete(_path(draft["slug"]), token=token)
    assert status == 204  # AC-drafts-017/1
    assert api.get(_path(draft["slug"]), token=token)[0] == 404  # AC-drafts-017/2


# Taslakta favori ve yorum yoktur


def test_draft_cannot_be_favorited(api, record_property):
    record_property("wi", "AC-drafts-018")
    _, token, draft = _author_with_draft(api)
    _, other_token = _register(api)
    responses = [api.post(f"{_path(draft['slug'])}/favorite", token=t) for t in (token, other_token)]
    assert [status for status, _ in responses] == [404, 404]  # AC-drafts-018/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND, ARTICLE_NOT_FOUND]  # AC-drafts-018/2


def test_draft_cannot_be_unfavorited(api, record_property):
    record_property("wi", "AC-drafts-019")
    _, token, draft = _author_with_draft(api)
    status, body = api.delete(f"{_path(draft['slug'])}/favorite", token=token)
    assert status == 404  # AC-drafts-019/1
    assert body == ARTICLE_NOT_FOUND  # AC-drafts-019/2


def test_draft_takes_no_comment(api, record_property):
    record_property("wi", "AC-drafts-020")
    _, token, draft = _author_with_draft(api)
    _, other_token = _register(api)
    path = f"{_path(draft['slug'])}/comments"
    responses = [api.post(path, {"comment": {"body": "x"}}, token=t) for t in (token, other_token)]
    assert [status for status, _ in responses] == [404, 404]  # AC-drafts-020/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND, ARTICLE_NOT_FOUND]  # AC-drafts-020/2


def test_draft_comments_cannot_be_read(api, record_property):
    record_property("wi", "AC-drafts-021")
    _, token, draft = _author_with_draft(api)
    status, body = api.get(f"{_path(draft['slug'])}/comments", token=token)
    assert status == 404  # AC-drafts-021/1
    assert body == ARTICLE_NOT_FOUND  # AC-drafts-021/2


# Taslak listesi


def test_draft_list_has_own_drafts_last_updated_first(api, record_property):
    record_property("wi", "AC-drafts-022")
    _, token = _register(api)
    first = _create_draft(api, token, title="A")
    _create_draft(api, token, title="B")
    time.sleep(1.1)  # `updatedAt` saniye hassasiyetinde olsa da ilerlesin
    status, body = api.put(_path(first["slug"]), {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200, f"ön koşul: taslak güncellenemedi ({status}, {body})"
    _create_article(api, token)
    _author_with_draft(api)
    status, body = api.get("/api/articles/drafts", token=token)
    assert status == 200  # AC-drafts-022/1
    assert _titles(body["articles"]) == ["A", "B"]  # AC-drafts-022/2
    assert body["articlesCount"] == 2  # AC-drafts-022/3
    assert [article.get("draft") for article in body["articles"]] == [True, True]  # AC-drafts-022/4
    assert all("body" not in article for article in body["articles"])  # AC-drafts-022/5


def test_draft_list_limit_and_offset(api, record_property):
    record_property("wi", "AC-drafts-023")
    _, token = _register(api)
    for title in ("A", "B", "C"):
        _create_draft(api, token, title=title)
    body = _get_ok(api, "/api/articles/drafts?limit=1&offset=1", token)
    assert _titles(body["articles"]) == ["B"]  # AC-drafts-023/1
    assert body["articlesCount"] == 3  # AC-drafts-023/2


def test_draft_list_default_limit(api, record_property):
    record_property("wi", "AC-drafts-024")
    _, token = _register(api)
    for _ in range(21):
        _create_draft(api, token)
    body = _get_ok(api, "/api/articles/drafts", token)
    assert len(body["articles"]) == 20  # AC-drafts-024/1
    assert body["articlesCount"] == 21  # AC-drafts-024/2


def test_draft_list_invalid_parameters(api, record_property):
    record_property("wi", "AC-drafts-025")
    _, token = _register(api)
    status, body = api.get("/api/articles/drafts?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-drafts-025/1
    assert body == {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}  # AC-drafts-025/2


def test_draft_list_without_token(api, record_property):
    record_property("wi", "AC-drafts-026")
    status, body = api.get("/api/articles/drafts?limit=abc")
    assert status == 401  # AC-drafts-026/1
    assert body == TOKEN_MISSING  # AC-drafts-026/2


def test_draft_list_with_invalid_token(api, record_property):
    record_property("wi", "AC-drafts-027")
    status, body = api.get("/api/articles/drafts", token=INVALID_TOKEN)
    assert status == 401  # AC-drafts-027/1
    assert body == {"errors": {"token": ["is invalid"]}}  # AC-drafts-027/2


def test_draft_list_of_user_without_drafts(api, record_property):
    record_property("wi", "AC-drafts-028")
    _, token = _register(api)
    status, body = api.get("/api/articles/drafts", token=token)
    assert status == 200  # AC-drafts-028/1
    assert body == EMPTY_LIST  # AC-drafts-028/2


# Taslağı yayımlama


def test_publish_draft(api, record_property):
    record_property("wi", "AC-drafts-029")
    _, token, draft = _author_with_draft(api)
    time.sleep(1.1)  # `createdAt` saniye hassasiyetinde olsa da ilerlesin
    status, body = api.put(_path(draft["slug"]), {"article": {"draft": False}}, token=token)
    assert status == 200  # AC-drafts-029/1
    article = body["article"]
    assert article.get("draft") is False  # AC-drafts-029/2
    assert _time(article["createdAt"]) > _time(draft["createdAt"])  # AC-drafts-029/3
    assert article["slug"] == draft["slug"]  # AC-drafts-029/4
    assert api.get(_path(draft["slug"]))[0] == 200  # AC-drafts-029/5


def test_published_draft_is_first_in_list(api, record_property):
    record_property("wi", "AC-drafts-030")
    username, token = _register(api)
    draft = _create_draft(api, token, title="A")
    _create_article(api, token, title="B")
    status, body = api.put(_path(draft["slug"]), {"article": {"draft": False}}, token=token)
    assert status == 200, f"yayımlama başarısız ({status}, {body})"
    listed = _get_ok(api, f"/api/articles?author={username}")
    assert _titles(listed["articles"]) == ["A", "B"]  # AC-drafts-030/1


def test_published_article_cannot_become_draft(api, record_property):
    record_property("wi", "AC-drafts-031")
    _, token = _register(api)
    before = _create_article(api, token)
    fields = {"body": "yeni", "draft": True}
    status, body = api.put(_path(before["slug"]), {"article": fields}, token=token)
    assert status == 422  # AC-drafts-031/1
    assert body == DRAFT_INVALID  # AC-drafts-031/2
    after = _read(api, before["slug"])
    assert after["body"] == before["body"]  # AC-drafts-031/3
    assert after.get("draft") is False  # AC-drafts-031/4


def test_draft_false_on_published_article(api, record_property):
    record_property("wi", "AC-drafts-032")
    _, token = _register(api)
    before = _create_article(api, token)
    # Kontrol adımı: `draft` tanınmadan alan yok sayılır ve aşağıdaki satırlar boş yere geçerdi.
    assert before.get("draft") is False, f"ön koşul: makale `draft: false` taşımalı ({before})"
    time.sleep(1.1)  # `createdAt` yanlışlıkla yenilenirse fark görünsün
    status, body = api.put(_path(before["slug"]), {"article": {"draft": False}}, token=token)
    assert status == 200  # AC-drafts-032/1
    assert body["article"]["createdAt"] == before["createdAt"]  # AC-drafts-032/2


def test_update_with_invalid_draft_value(api, record_property):
    record_property("wi", "AC-drafts-033")
    _, token, draft = _author_with_draft(api)
    status, body = api.put(_path(draft["slug"]), {"article": {"draft": None}}, token=token)
    assert status == 422  # AC-drafts-033/1
    assert body == DRAFT_INVALID  # AC-drafts-033/2


def test_publish_with_invalid_field(api, record_property):
    record_property("wi", "AC-drafts-034")
    _, token, draft = _author_with_draft(api)
    fields = {"title": "", "draft": False}
    status, _body = api.put(_path(draft["slug"]), {"article": fields}, token=token)
    assert status == 422  # AC-drafts-034/1
    assert _read(api, draft["slug"], token).get("draft") is True  # AC-drafts-034/2


# Editor'de taslak kaydetme


def test_save_new_article_as_draft(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-035")
    _, token = _register(api)
    fields = _fields()
    _open_new_editor(page, token)
    page.fill('input[name="title"]', fields["title"])
    page.fill('input[name="description"]', fields["description"])
    page.fill('textarea[name="body"]', fields["body"])
    expect(_save_draft_button(page)).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith("/api/articles") and r.request.method == "POST") as info:
        _save_draft_button(page).click()
    response = info.value
    assert response.status == 201, f"taslak oluşturulamadı ({response.status})"
    slug = response.json()["article"]["slug"]
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-drafts-035/1
    expect(_draft_mark(page).first).to_be_visible()  # AC-drafts-035/2
    assert api.get(_path(slug))[0] == 404  # AC-drafts-035/3


def test_save_draft_again(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-036")
    _, token, draft = _author_with_draft(api)
    slug = draft["slug"]
    _open_edit_editor(page, token, draft)
    page.fill('textarea[name="body"]', "Düzenlenmiş gövde")
    expect(_save_draft_button(page)).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith(_path(slug)) and r.request.method == "PUT"):
        _save_draft_button(page).click()
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-drafts-036/1
    expect(page.locator(".article-content")).to_contain_text("Düzenlenmiş gövde")  # AC-drafts-036/2
    assert _read(api, slug, token).get("draft") is True  # AC-drafts-036/3


def test_publish_draft_from_editor(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-037")
    _, token, draft = _author_with_draft(api)
    slug = draft["slug"]
    _open_edit_editor(page, token, draft)
    with page.expect_response(lambda r: r.url.endswith(_path(slug)) and r.request.method == "PUT"):
        _publish_button(page).click()
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-drafts-037/1
    assert _read(api, slug).get("draft") is False  # AC-drafts-037/2


def test_published_article_editor_has_no_save_draft(page, api, record_property):
    record_property("wi", "AC-drafts-038")
    _, token = _register(api)
    article = _create_article(api, token)
    # Kontrol adımı: düğme yeni makalede görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_new_editor(page, token)
    expect(_save_draft_button(page)).to_be_visible()
    _open_edit_editor(page, token, article)
    expect(_publish_button(page)).to_be_visible()  # AC-drafts-038/1
    expect(_save_draft_button(page)).to_have_count(0)  # AC-drafts-038/2


def test_save_empty_form_as_draft(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-039")
    _, token = _register(api)
    _open_new_editor(page, token)
    _click_save_draft(page)
    error = page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*Başlık boş bırakılamaz\s*$"))
    expect(error).to_be_visible()  # AC-drafts-039/1
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-drafts-039/2


# Taslağın makale sayfası


def test_author_sees_draft_page(page, api, record_property):
    record_property("wi", "AC-drafts-040")
    username, token, draft = _author_with_draft(api)
    _open_as(page, username, token, f"/article/{draft['slug']}")
    expect(_draft_mark(page).first).to_be_visible()  # AC-drafts-040/1
    # "Bulunmaz" satırlarından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    expect(page.locator('textarea[placeholder="Yorum yazın..."]')).to_have_count(0)  # AC-drafts-040/2
    expect(page.get_by_role("button", name=FAVORITE_NAME)).to_have_count(0)  # AC-drafts-040/3
    expect(page.locator(".error-messages")).to_have_count(0)  # AC-drafts-040/4
    expect(page.get_by_text("İstek tamamlanamadı")).to_have_count(0)  # AC-drafts-040/5


def test_others_cannot_open_draft_page(page, api, record_property):
    record_property("wi", "AC-drafts-041")
    _, _, draft = _author_with_draft(api)
    other, other_token = _register(api)
    path = f"/article/{draft['slug']}"
    for viewer in (None, (other, other_token)):
        if viewer is None:
            page.goto(path)
        else:
            _open_as(page, viewer[0], viewer[1], path)
        expect(page.locator(".not-found-page").get_by_text("Sayfa bulunamadı", exact=True)).to_be_visible()  # AC-drafts-041/1
        expect(page.get_by_text(draft["title"])).to_have_count(0)  # AC-drafts-041/2


def test_published_article_page_has_no_draft_mark(page, api, record_property):
    record_property("wi", "AC-drafts-042")
    username, token, draft = _author_with_draft(api)
    article = _create_article(api, token)
    # Kontrol adımı: işaret taslakta görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, f"/article/{draft['slug']}")
    expect(_draft_mark(page).first).to_be_visible()
    page.goto(f"/article/{article['slug']}")
    expect(_article_title(page, article)).to_be_visible()
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(_draft_mark(page)).to_have_count(0)  # AC-drafts-042/1


# Profilde Drafts sekmesi


def test_drafts_tab_shows_drafts(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-043")
    username, token = _register(api)
    a = _create_draft(api, token, title=_unique("A"))
    b = _create_draft(api, token, title=_unique("B"))
    _create_article(api, token)
    _open_as(page, username, token, f"/profile/{username}")
    link = _drafts_link(page)
    link.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/drafts"))  # AC-drafts-043/1
    expect(link).to_have_class(ACTIVE)  # AC-drafts-043/2
    expect(_cards(page)).to_have_text(_card_texts([b, a]))  # AC-drafts-043/3
    expect(_cards(page).locator("button")).to_have_count(0)  # AC-drafts-043/4


def test_others_do_not_see_drafts_tab(page, api, record_property):
    record_property("wi", "AC-drafts-044")
    author, author_token, _draft = _author_with_draft(api)
    other, other_token = _register(api)
    path = f"/profile/{author}"
    # Kontrol adımı: sekme yazara görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, author, author_token, path)
    expect(_drafts_link(page)).to_be_visible()
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    for viewer in (None, (other, other_token)):
        if viewer is None:
            page.goto(path)
        else:
            _open_as(page, viewer[0], viewer[1], path)
        expect(page.locator(".user-info").get_by_text(author, exact=True).first).to_be_visible()
        expect(_drafts_link(page)).to_have_count(0)  # AC-drafts-044/1


def test_others_are_redirected_from_drafts_page(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-045")
    author, _, draft = _author_with_draft(api)
    other, other_token = _register(api)
    path = f"/profile/{author}/drafts"
    for viewer in (None, (other, other_token)):
        if viewer is None:
            page.goto(path)
        else:
            _open_as(page, viewer[0], viewer[1], path)
        expect(page).to_have_url(_url(base_url, f"/profile/{author}"))  # AC-drafts-045/1
        # Liste yüklenmeden "görünmez" satırı boş yere geçerdi; yazarın yayımlanmış makalesi yoktur.
        expect(page.locator(".empty-feed-message")).to_be_visible()
        expect(page.get_by_text(draft["title"])).to_have_count(0)  # AC-drafts-045/2


def test_reload_keeps_drafts_page(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-046")
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{username}/drafts")
    expect(_drafts_link(page)).to_have_class(ACTIVE)
    page.reload()
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(_drafts_link(page)).to_have_class(ACTIVE)  # AC-drafts-046/2
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/drafts"))  # AC-drafts-046/1


def test_empty_drafts_page(page, api, record_property):
    record_property("wi", "AC-drafts-047")
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{username}/drafts")
    # Kontrol adımı: boş liste mesajı Drafts sayfasında aranmalı.
    expect(_drafts_link(page)).to_have_class(ACTIVE)
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-drafts-047/1


def test_drafts_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-drafts-048")
    username, token = _register(api)
    drafts = [_create_draft(api, token) for _ in range(21)]
    _open_as(page, username, token, f"/profile/{username}/drafts")
    second = page.locator(".pagination .page-item").get_by_text("2", exact=True)
    expect(second).to_be_visible()
    second.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}/drafts?page=2"))  # AC-drafts-048/1
    expect(_cards(page)).to_have_text(_card_texts([drafts[0]]))  # AC-drafts-048/2
