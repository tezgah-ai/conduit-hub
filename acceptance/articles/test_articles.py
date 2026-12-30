"""articles capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import time
import uuid
from datetime import datetime

from playwright.sync_api import expect

PASSWORD = "jakejake"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}(:?\d{2})?)?$")
INVALID_TOKEN = "abc.def.ghi"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token)."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _register_with_profile(api):
    """`bio` ve `image` değerleri dolu bir kullanıcı -> (bilgiler, token)."""
    user, token = _register(api)
    profile = {"bio": "I work at statefarm", "image": f"https://example.com/{user['username']}.png"}
    status, body = api.put("/api/user", {"user": profile}, token=token)
    assert status == 200, f"ön koşul: bio ve image yazılamadı ({status}, {body})"
    return {**user, **profile}, token


def _fields(**overrides):
    """Geçerli ve benzersiz başlıklı makale alanları."""
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    return fields


def _post_article(api, token, fields):
    return api.post("/api/articles", {"article": fields}, token=token)


def _create_article(api, token, **overrides):
    status, body = _post_article(api, token, _fields(**overrides))
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_article(api, **overrides):
    """-> (yazar, token, makale)"""
    user, token = _register(api)
    return user, token, _create_article(api, token, **overrides)


def _path(slug):
    return f"/api/articles/{slug}"


def _get_article(api, slug):
    status, body = api.get(_path(slug))
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["article"]


def _time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_new_editor(page, token):
    """`/editor` sayfasını açar ve form görünene kadar bekler."""
    _open_with_token(page, token, "/editor")
    expect(page.locator('input[name="title"]')).to_be_visible()


def _open_edit_editor(page, token, article):
    """`/editor/<slug>` sayfasını açar ve form makaleyle dolana kadar bekler."""
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(page.locator('input[name="title"]')).to_have_value(article["title"])


def _fill_required(page, fields):
    page.fill('input[name="title"]', fields["title"])
    page.fill('input[name="description"]', fields["description"])
    page.fill('textarea[name="body"]', fields["body"])


def _add_tag(page, tag):
    tag_input = page.locator('input[placeholder="Etiket girin"]')
    tag_input.fill(tag)
    tag_input.press("Enter")


def _tag_pills(page):
    return page.locator(".tag-list .tag-pill")


def _publish(page):
    page.get_by_role("button", name="Makaleyi Yayımla").click()


def _publish_new(page):
    """`Makaleyi Yayımla` butonuna basar ve `POST /api/articles` cevabındaki slug'ı döner."""
    with page.expect_response(lambda r: r.url.endswith("/api/articles") and r.request.method == "POST") as info:
        _publish(page)
    response = info.value
    assert response.status == 201, f"makale oluşturulamadı ({response.status})"
    return response.json()["article"]["slug"]


def _on_article_page(page, text):
    return page.locator(".article-page").get_by_text(text, exact=True).first


def _edit_link(page):
    return page.get_by_role("link", name="Makaleyi Düzenle")


def _delete_button(page):
    return page.get_by_role("button", name="Makaleyi Sil")


# Makale oluşturma


def test_create_article(api, record_property):
    record_property("wi", "AC-articles-001")
    user, token = _register_with_profile(api)
    fields = {
        "title": "How to train your dragon",
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
        "tagList": ["dragons", "training"],
    }
    status, body = _post_article(api, token, fields)
    assert status == 201  # AC-articles-001/1
    article = body["article"]
    assert article["title"] == "How to train your dragon"  # AC-articles-001/2
    assert article["description"] == "Ever wonder how?"  # AC-articles-001/3
    assert article["body"] == "It takes a Jacobian"  # AC-articles-001/4
    assert article["tagList"] == ["dragons", "training"]  # AC-articles-001/5
    assert SLUG.match(article["slug"])  # AC-articles-001/6
    assert ISO_DATETIME.match(article["createdAt"])  # AC-articles-001/7
    assert ISO_DATETIME.match(article["updatedAt"])  # AC-articles-001/8
    assert article["favorited"] is False  # AC-articles-001/9
    assert article["favoritesCount"] == 0  # AC-articles-001/10
    author = article["author"]
    assert author["username"] == user["username"]  # AC-articles-001/11
    assert author["bio"] == user["bio"]  # AC-articles-001/12
    assert author["image"] == user["image"]  # AC-articles-001/13
    assert author["following"] is False  # AC-articles-001/14


def test_create_without_tags(api, record_property):
    record_property("wi", "AC-articles-002")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields())
    assert status == 201  # AC-articles-002/1
    assert body["article"]["tagList"] == []  # AC-articles-002/2


def test_create_with_repeated_tag(api, record_property):
    record_property("wi", "AC-articles-003")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(tagList=["b", "a", "b"]))
    assert status == 201  # AC-articles-003/1
    assert body["article"]["tagList"] == ["b", "a"]  # AC-articles-003/2


def test_same_title_gets_different_slug(api, record_property):
    record_property("wi", "AC-articles-004")
    _, _, first = _author_with_article(api, title="Dragons")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(title="Dragons"))
    assert status == 201  # AC-articles-004/1
    assert body["article"]["slug"] != first["slug"]  # AC-articles-004/2


def test_unsluggable_title(api, record_property):
    record_property("wi", "AC-articles-005")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(title="!!!"))
    assert status == 201  # AC-articles-005/1
    assert SLUG.match(body["article"]["slug"])  # AC-articles-005/2


def test_reserved_slug_is_not_used(api, record_property):
    record_property("wi", "AC-articles-006")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(title="Feed"))
    assert status == 201  # AC-articles-006/1
    assert body["article"]["slug"] != "feed"  # AC-articles-006/2


def test_create_without_token(api, record_property):
    record_property("wi", "AC-articles-007")
    status, body = api.post("/api/articles", {"article": {}})
    assert status == 401  # AC-articles-007/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-articles-007/2


# Makale alan doğrulaması


def test_create_with_missing_fields(api, record_property):
    record_property("wi", "AC-articles-008")
    _, token = _register(api)
    status, body = _post_article(api, token, {})
    assert status == 422  # AC-articles-008/1
    assert body == {"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["can't be blank"]}}  # AC-articles-008/2


def test_create_with_blank_null_and_non_string_fields(api, record_property):
    record_property("wi", "AC-articles-009")
    _, token = _register(api)
    status, body = _post_article(api, token, {"title": "", "description": None, "body": 5})
    assert status == 422  # AC-articles-009/1
    assert body == {"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["is invalid"]}}  # AC-articles-009/2


def test_create_with_invalid_tag_list(api, record_property):
    record_property("wi", "AC-articles-010")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(tagList=["a", ""]))
    assert status == 422  # AC-articles-010/1
    assert body == {"errors": {"tagList": ["is invalid"]}}  # AC-articles-010/2


# Makale okuma


def test_read_without_session(api, record_property):
    record_property("wi", "AC-articles-011")
    _, _, created = _author_with_article(api, tagList=["dragons"])
    status, body = api.get(_path(created["slug"]))
    assert status == 200  # AC-articles-011/1
    assert body["article"] == created  # AC-articles-011/2


def test_read_with_invalid_token(api, record_property):
    record_property("wi", "AC-articles-012")
    _, _, article = _author_with_article(api)
    status, _body = api.get(_path(article["slug"]), token=INVALID_TOKEN)
    assert status == 200  # AC-articles-012/1


def test_read_missing_article(api, record_property):
    record_property("wi", "AC-articles-013")
    status, body = api.get("/api/articles/no-such-article")
    assert status == 404  # AC-articles-013/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-articles-013/2


# Makale güncelleme


def test_update_only_sent_field(api, record_property):
    record_property("wi", "AC-articles-014")
    _, token, before = _author_with_article(api, tagList=["dragons", "training"])
    time.sleep(1.1)  # `updatedAt` saniye hassasiyetinde olsa da ilerlesin
    status, body = api.put(_path(before["slug"]), {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200  # AC-articles-014/1
    article = body["article"]
    assert article["body"] == "yeni gövde"  # AC-articles-014/2
    kept = ("title", "description", "tagList")
    assert {f: article[f] for f in kept} == {f: before[f] for f in kept}  # AC-articles-014/3
    assert article["createdAt"] == before["createdAt"]  # AC-articles-014/4
    assert _time(article["updatedAt"]) > _time(before["updatedAt"])  # AC-articles-014/5


def test_update_title_renews_slug(api, record_property):
    record_property("wi", "AC-articles-015")
    _, token, before = _author_with_article(api)
    suffix = uuid.uuid4().hex[:10]
    title = f"Yeni Ejderha {suffix}"
    status, body = api.put(_path(before["slug"]), {"article": {"title": title}}, token=token)
    assert status == 200, f"güncelleme başarısız ({status}, {body})"
    assert body["article"]["title"] == title  # AC-articles-015/1
    assert body["article"]["slug"] == f"yeni-ejderha-{suffix}"  # AC-articles-015/2
    assert _get_article(api, before["slug"])["title"] == title  # AC-articles-015/3


def test_update_replaces_tags(api, record_property):
    record_property("wi", "AC-articles-016")
    _, token, article = _author_with_article(api, tagList=["a", "b"])
    status, _body = api.put(_path(article["slug"]), {"article": {"tagList": []}}, token=token)
    assert status == 200  # AC-articles-016/1
    assert _get_article(api, article["slug"])["tagList"] == []  # AC-articles-016/2


def test_rejected_update_is_not_partially_applied(api, record_property):
    record_property("wi", "AC-articles-017")
    _, token, before = _author_with_article(api)
    fields = {"body": "yeni", "title": "", "tagList": None}
    status, body = api.put(_path(before["slug"]), {"article": fields}, token=token)
    assert status == 422  # AC-articles-017/1
    assert body == {"errors": {"title": ["can't be blank"], "tagList": ["is invalid"]}}  # AC-articles-017/2
    assert _get_article(api, before["slug"])["body"] == before["body"]  # AC-articles-017/3


# Makale silme


def test_author_deletes_article(api, record_property):
    record_property("wi", "AC-articles-018")
    _, token, article = _author_with_article(api, tagList=["dragons"])
    status, body = api.delete(_path(article["slug"]), token=token)
    assert status == 204  # AC-articles-018/1
    assert body is None  # AC-articles-018/2
    assert api.get(_path(article["slug"]))[0] == 404  # AC-articles-018/3


# Makaleyi yalnızca yazarı değiştirir


def test_update_by_other_user(api, record_property):
    record_property("wi", "AC-articles-019")
    _, _, article = _author_with_article(api)
    _, other_token = _register(api)
    status, body = api.put(_path(article["slug"]), {"article": {"title": ""}}, token=other_token)
    assert status == 403  # AC-articles-019/1
    assert body == {"errors": {"article": ["forbidden"]}}  # AC-articles-019/2
    assert _get_article(api, article["slug"])["title"] == article["title"]  # AC-articles-019/3


def test_delete_by_other_user(api, record_property):
    record_property("wi", "AC-articles-020")
    _, _, article = _author_with_article(api)
    _, other_token = _register(api)
    status, body = api.delete(_path(article["slug"]), token=other_token)
    assert status == 403  # AC-articles-020/1
    assert body == {"errors": {"article": ["forbidden"]}}  # AC-articles-020/2
    assert api.get(_path(article["slug"]))[0] == 200  # AC-articles-020/3


def test_update_without_token(api, record_property):
    record_property("wi", "AC-articles-021")
    _, _, article = _author_with_article(api)
    status, body = api.put(_path(article["slug"]), {"article": {"title": "Yeni başlık"}})
    assert status == 401  # AC-articles-021/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-articles-021/2


def test_delete_without_token(api, record_property):
    record_property("wi", "AC-articles-022")
    _, _, article = _author_with_article(api)
    status, _body = api.delete(_path(article["slug"]))
    assert status == 401  # AC-articles-022/1
    assert api.get(_path(article["slug"]))[0] == 200  # AC-articles-022/2


def test_update_missing_article(api, record_property):
    record_property("wi", "AC-articles-023")
    _, token = _register(api)
    status, body = api.put("/api/articles/no-such-article", {"article": {"title": "Yeni başlık"}}, token=token)
    assert status == 404  # AC-articles-023/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-articles-023/2


def test_delete_missing_article(api, record_property):
    record_property("wi", "AC-articles-024")
    _, token = _register(api)
    status, body = api.delete("/api/articles/no-such-article", token=token)
    assert status == 404  # AC-articles-024/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-articles-024/2


# Editor ile makale yayımlama


def test_publish_through_form(page, api, base_url, record_property):
    record_property("wi", "AC-articles-025")
    _, token = _register(api)
    fields = _fields()
    _open_new_editor(page, token)
    _fill_required(page, fields)
    slug = _publish_new(page)
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-articles-025/1
    expect(_on_article_page(page, fields["title"])).to_be_visible()  # AC-articles-025/2


# Editor'de etiket ekleme ve çıkarma


def test_add_and_remove_tag(page, api, record_property):
    record_property("wi", "AC-articles-026")
    _, token = _register(api)
    _open_new_editor(page, token)
    _fill_required(page, _fields())
    _add_tag(page, "a")
    _add_tag(page, "b")
    _tag_pills(page).filter(has_text=re.compile(r"^\s*a\s*$")).locator(".ion-close-round").click()
    slug = _publish_new(page)
    assert _get_article(api, slug)["tagList"] == ["b"]  # AC-articles-026/1


def test_enter_does_not_submit_form(page, api, base_url, record_property):
    record_property("wi", "AC-articles-027")
    _, token = _register(api)
    _open_new_editor(page, token)
    _add_tag(page, "a")
    expect(page.locator(".tag-list").get_by_text("a", exact=True)).to_be_visible()  # AC-articles-027/1
    expect(page.locator('input[placeholder="Etiket girin"]')).to_have_value("")  # AC-articles-027/2
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-articles-027/3


# Editor'de API hataları


def test_empty_form_shows_api_errors(page, api, base_url, record_property):
    record_property("wi", "AC-articles-028")
    _, token = _register(api)
    _open_new_editor(page, token)
    _publish(page)
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Başlık boş bırakılamaz\s*$"))).to_be_visible()  # AC-articles-028/1
    expect(errors.filter(has_text=re.compile(r"^\s*Açıklama boş bırakılamaz\s*$"))).to_be_visible()  # AC-articles-028/2
    expect(errors.filter(has_text=re.compile(r"^\s*Metin boş bırakılamaz\s*$"))).to_be_visible()  # AC-articles-028/3
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-articles-028/4


# Editor ile makale düzenleme


def test_edit_form_is_prefilled(page, api, record_property):
    record_property("wi", "AC-articles-029")
    _, token, article = _author_with_article(api, tagList=["dragons", "training"])
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(page.locator('input[name="title"]')).to_have_value(article["title"])  # AC-articles-029/1
    expect(page.locator('input[name="description"]')).to_have_value(article["description"])  # AC-articles-029/2
    expect(page.locator('textarea[name="body"]')).to_have_value(article["body"])  # AC-articles-029/3
    expect(_tag_pills(page)).to_have_text(article["tagList"])  # AC-articles-029/4


def test_save_edit(page, api, base_url, record_property):
    record_property("wi", "AC-articles-030")
    _, token, article = _author_with_article(api, tagList=["dragons", "training"])
    slug = article["slug"]
    _open_edit_editor(page, token, article)
    expect(_tag_pills(page)).to_have_count(2)
    page.fill('textarea[name="body"]', "Düzenlenmiş gövde")
    for remaining in (1, 0):
        page.locator(".tag-list .ion-close-round").first.click()
        expect(_tag_pills(page)).to_have_count(remaining)
    with page.expect_response(lambda r: r.url.endswith(_path(slug)) and r.request.method == "PUT"):
        _publish(page)
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-articles-030/1
    expect(page.locator(".article-content")).to_contain_text("Düzenlenmiş gövde")  # AC-articles-030/2
    assert _get_article(api, slug)["tagList"] == []  # AC-articles-030/3


def test_non_author_is_redirected_from_editor(page, api, base_url, record_property):
    record_property("wi", "AC-articles-031")
    _, _, article = _author_with_article(api)
    _, other_token = _register(api)
    _open_with_token(page, other_token, f"/editor/{article['slug']}")
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-articles-031/1


def test_editor_for_missing_article(page, api, record_property):
    record_property("wi", "AC-articles-032")
    _, token = _register(api)
    _open_with_token(page, token, "/editor/no-such-article")
    expect(page.get_by_text("Makale bulunamadı").first).to_be_visible()  # AC-articles-032/1
    expect(page.locator('input[name="title"]')).to_have_count(0)  # AC-articles-032/2


# Editor sayfasına erişim


def test_visitor_new_editor_redirects_to_login(page, base_url, record_property):
    record_property("wi", "AC-articles-033")
    page.goto("/editor")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-articles-033/1


def test_visitor_edit_editor_redirects_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-articles-034")
    _, _, article = _author_with_article(api)
    page.goto(f"/editor/{article['slug']}")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-articles-034/1


def test_reload_keeps_editor(page, api, base_url, record_property):
    record_property("wi", "AC-articles-035")
    _, token = _register(api)
    _open_new_editor(page, token)
    page.reload()
    expect(page.locator('input[name="title"]')).to_be_visible()  # AC-articles-035/2
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-articles-035/1


def test_navbar_new_article_link(page, api, base_url, record_property):
    record_property("wi", "AC-articles-036")
    _, token = _register(api)
    _open_with_token(page, token, "/")
    page.locator(".navbar").get_by_role("link", name="Yeni Makale").click()
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-articles-036/1


# Makale sayfası


def test_markdown_body(page, api, record_property):
    record_property("wi", "AC-articles-037")
    user, _, article = _author_with_article(api, body="## Başlık\n\n**kalın**", tagList=["dragons"])
    page.goto(f"/article/{article['slug']}")
    content = page.locator(".article-content")
    heading = content.locator("h2").filter(has_text=re.compile(r"^\s*Başlık\s*$"))
    expect(heading).to_be_visible()  # AC-articles-037/1
    strong = content.locator("strong").filter(has_text=re.compile(r"^\s*kalın\s*$"))
    expect(strong).to_be_visible()  # AC-articles-037/2
    expect(_on_article_page(page, article["title"])).to_be_visible()  # AC-articles-037/3
    expect(_on_article_page(page, user["username"])).to_be_visible()  # AC-articles-037/4
    expect(_on_article_page(page, "dragons")).to_be_visible()  # AC-articles-037/5


def test_html_and_script_in_body_do_not_run(page, api, record_property):
    record_property("wi", "AC-articles-038")
    text = "güvenli metin"
    markdown = f'{text}\n\n<script>window.__xss = 1</script>\n\n<img src="x" onerror="window.__xss = 2">'
    _, _, article = _author_with_article(api, body=markdown)
    page.goto(f"/article/{article['slug']}")
    content = page.locator(".article-content")
    # Kontrol adımı: gövde çizilmeden "yok" satırları boş yere geçerdi.
    expect(content).to_contain_text(text)
    page.wait_for_load_state("networkidle")
    page.wait_for_function("() => [...document.querySelectorAll('.article-content img')].every(i => i.complete)")
    page.wait_for_timeout(500)  # `onerror` asenkron çalışır
    assert page.evaluate("() => typeof window.__xss") == "undefined"  # AC-articles-038/1
    expect(content.locator("script")).to_have_count(0)  # AC-articles-038/2
    expect(content.locator("[onerror]")).to_have_count(0)  # AC-articles-038/3


def test_javascript_link_is_inert(page, api, record_property):
    record_property("wi", "AC-articles-039")
    _, _, article = _author_with_article(api, body="[tıkla](javascript:window.__xss=3)")
    page.goto(f"/article/{article['slug']}")
    content = page.locator(".article-content")
    expect(content).to_contain_text("tıkla")
    expect(content.locator('a[href^="javascript:" i]')).to_have_count(0)  # AC-articles-039/1


def test_missing_article_page(page, record_property):
    record_property("wi", "AC-articles-040")
    page.goto("/article/no-such-article")
    not_found = page.locator(".not-found-page")
    expect(not_found.get_by_text("Sayfa bulunamadı", exact=True)).to_be_visible()  # AC-articles-040/1
    expect(not_found.get_by_role("link", name="Ana sayfaya dön", exact=True)).to_be_visible()  # AC-articles-040/2


# Makale sayfasında yazar işlemleri


def test_author_opens_editor_from_article(page, api, base_url, record_property):
    record_property("wi", "AC-articles-041")
    _, token, article = _author_with_article(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(_edit_link(page).first).to_be_visible()
    _edit_link(page).first.click()
    expect(page).to_have_url(_url(base_url, f"/editor/{article['slug']}"))  # AC-articles-041/1


def test_author_deletes_from_article_page(page, api, base_url, record_property):
    record_property("wi", "AC-articles-042")
    _, token, article = _author_with_article(api)
    slug = article["slug"]
    _open_with_token(page, token, f"/article/{slug}")
    page.get_by_role("button", name="Diğer işlemler").click()
    _delete_button(page).first.click()
    confirm = page.get_by_role("dialog").get_by_role("button", name="Makaleyi Sil")
    with page.expect_response(lambda r: r.url.endswith(_path(slug)) and r.request.method == "DELETE"):
        confirm.click()
    expect(page).to_have_url(_url(base_url, "/"))  # AC-articles-042/1
    assert api.get(_path(slug))[0] == 404  # AC-articles-042/2


def test_other_user_sees_no_author_actions(page, api, record_property):
    record_property("wi", "AC-articles-043")
    _, _, article = _author_with_article(api)
    other, other_token = _register(api)
    _open_with_token(page, other_token, f"/article/{article['slug']}")
    # Kontrol adımı: makale ve oturum yüklenmeden "bulunmaz" satırları boş yere geçerdi.
    expect(_on_article_page(page, article["title"])).to_be_visible()
    expect(page.locator(".navbar")).to_contain_text(other["username"])
    expect(_edit_link(page)).to_have_count(0)  # AC-articles-043/1
    expect(_delete_button(page)).to_have_count(0)  # AC-articles-043/2


def test_visitor_sees_no_author_actions(page, api, record_property):
    record_property("wi", "AC-articles-044")
    _, _, article = _author_with_article(api)
    page.goto(f"/article/{article['slug']}")
    expect(_on_article_page(page, article["title"])).to_be_visible()
    expect(_edit_link(page)).to_have_count(0)  # AC-articles-044/1
    expect(_delete_button(page)).to_have_count(0)  # AC-articles-044/2


# Uzun gövdeli makale sayfası

PAGE_LIMIT_SECONDS = 5


def _remaining_ms(start):
    """`start` anından itibaren sınırdan kalan süre. Playwright'ta 0 "sınırsız" demek olduğu için en az 1."""
    return max(1, int((start + PAGE_LIMIT_SECONDS - time.monotonic()) * 1000))


def _open_timed(page, article):
    """Makale adresini açar -> sürenin başladığı an."""
    start = time.monotonic()
    page.goto(f"/article/{article['slug']}", wait_until="commit")
    return start


def _click_home(page, start):
    page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True).click(timeout=_remaining_ms(start))


def test_repeated_bold_marker_does_not_freeze_page(page, api, base_url, record_property):
    record_property("wi", "AC-articles-045")
    _, _, article = _author_with_article(api, body="**a " * 102400)
    start = _open_timed(page, article)
    title = _on_article_page(page, article["title"])
    expect(title).to_be_visible(timeout=_remaining_ms(start))  # AC-articles-045/1
    _click_home(page, start)
    expect(page).to_have_url(_url(base_url, "/"), timeout=_remaining_ms(start))  # AC-articles-045/2


def test_repeated_half_link_does_not_freeze_page(page, api, base_url, record_property):
    record_property("wi", "AC-articles-046")
    _, _, article = _author_with_article(api, body="[a](b" * 81920)
    start = _open_timed(page, article)
    title = _on_article_page(page, article["title"])
    expect(title).to_be_visible(timeout=_remaining_ms(start))  # AC-articles-046/1
    _click_home(page, start)
    expect(page).to_have_url(_url(base_url, "/"), timeout=_remaining_ms(start))  # AC-articles-046/2


def test_deeply_nested_quote(page, api, record_property):
    record_property("wi", "AC-articles-047")
    _, _, article = _author_with_article(api, body="> " * 102400)
    start = _open_timed(page, article)
    title = _on_article_page(page, article["title"])
    expect(title).to_be_visible(timeout=_remaining_ms(start))  # AC-articles-047/1
    expect(page.locator(".article-content blockquote").first).to_be_attached()  # AC-articles-047/2


# Makale gövdesinde Markdown öğeleri


def _open_article_with_body(page, api, body):
    """Verilen gövdeli makaleyi açar, sayfa yüklenince `.article-content` locator'ını döner."""
    _, _, article = _author_with_article(api, body=body)
    page.goto(f"/article/{article['slug']}")
    expect(_on_article_page(page, article["title"])).to_be_visible()
    return page.locator(".article-content")


def test_supported_markdown_elements(page, api, record_property):
    record_property("wi", "AC-articles-048")
    parts = [
        "*eğik*",
        "~~silik~~",
        "[belge](https://example.com/docs)",
        "- madde",
        "> alıntı",
        "```\nkod satırı\n```",
    ]
    content = _open_article_with_body(page, api, "\n\n".join(parts))
    em = content.locator("em").filter(has_text=re.compile(r"^\s*eğik\s*$"))
    expect(em).to_be_visible()  # AC-articles-048/1
    deleted = content.locator("del").filter(has_text=re.compile(r"^\s*silik\s*$"))
    expect(deleted).to_be_visible()  # AC-articles-048/2
    link = content.locator('a[href="https://example.com/docs"]').filter(has_text=re.compile(r"^\s*belge\s*$"))
    expect(link).to_be_visible()  # AC-articles-048/3
    item = content.locator("ul li").filter(has_text=re.compile(r"^\s*madde\s*$"))
    expect(item).to_be_visible()  # AC-articles-048/4
    expect(content.locator("blockquote").filter(has_text="alıntı")).to_be_visible()  # AC-articles-048/5
    expect(content.locator("pre code").filter(has_text="kod satırı")).to_be_visible()  # AC-articles-048/6


def test_table_syntax_becomes_table(page, api, record_property):
    record_property("wi", "AC-articles-049")
    content = _open_article_with_body(page, api, "| Alan | Uzunluk |\n|---|---|\n| ad | 20 |")
    expect(content.locator("table th")).to_have_text(["Alan", "Uzunluk"])  # AC-articles-049/1
    expect(content.locator("table td")).to_have_text(["ad", "20"])  # AC-articles-049/2
    expect(content).not_to_contain_text("|")  # AC-articles-049/3


# Tablo hücresinde güvenli gösterim


def test_table_cells_show_unsafe_content_as_text(page, api, record_property):
    record_property("wi", "AC-articles-069")
    body = "| Bir | İki |\n|---|---|\n| <b>ham</b> | [tıkla](javascript:window.__xss=3) |"
    content = _open_article_with_body(page, api, body)
    cells = content.locator("table td")
    expect(cells.nth(0)).to_have_text("<b>ham</b>")  # AC-articles-069/1
    expect(cells.nth(1)).to_have_text("tıkla")  # AC-articles-069/2
    expect(content.locator("table a, table b")).to_have_count(0)  # AC-articles-069/3


# Tablo satırları yatay çizgilerle ayrılır

LINE_TABLE = "| Alan | Uzunluk |\n|---|---|\n| ad | 20 |\n| soyad | 30 |\n| sehir | 40 |"

# Hücre yazıları boyanmaz; ekran görüntüsünde yalnızca zemin ve çizgiler kalır. `color` değişmediği için
# `currentColor` kullanan çizgiler etkilenmez.
_HIDE_TEXT_CSS = """
.article-content, .article-content * {
    -webkit-text-fill-color: transparent !important;
    text-shadow: none !important;
    text-decoration: none !important;
}
"""

_TABLE_GEOMETRY_JS = """
table => {
    const box = el => {
        const r = el.getBoundingClientRect();
        return { left: r.left, right: r.right, top: r.top, bottom: r.bottom,
                 x: Math.round((r.left + r.right) / 2), y: Math.round((r.top + r.bottom) / 2) };
    };
    return { table: box(table), rows: [...table.querySelectorAll('tr')].map(tr => [...tr.cells].map(box)) };
}
"""

# Ekran görüntüsünde verilen doğru parçaları boyunca, zeminden farklı renkteki kesintisiz piksel
# dizilerinin uzunluklarını döner. `zemin`, sayfanın tablo dışındaki bir noktasıdır.
_LINE_RUNS_JS = """
async ({ image, zemin, segments }) => {
    const picture = new Image();
    picture.src = `data:image/png;base64,${image}`;
    await picture.decode();
    const canvas = Object.assign(document.createElement('canvas'), { width: picture.width, height: picture.height });
    const context = canvas.getContext('2d', { willReadFrequently: true });
    context.drawImage(picture, 0, 0);
    const pixel = (x, y) => context.getImageData(x, y, 1, 1).data;
    const base = pixel(zemin[0], zemin[1]);
    return segments.map(([x0, y0, x1, y1]) => {
        const runs = [];
        let length = 0;
        for (let x = x0, y = y0; x <= x1 && y <= y1; x0 === x1 ? y++ : x++) {
            const color = pixel(x, y);
            if ([0, 1, 2].some(i => Math.abs(color[i] - base[i]) > 3)) length++;
            else if (length) { runs.push(length); length = 0; }
        }
        if (length) runs.push(length);
        return runs;
    });
}
"""

_SIDE_BORDERS_JS = """
table => [table, ...table.querySelectorAll('th, td')].flatMap(el => {
    const style = getComputedStyle(el);
    return ['Left', 'Right'].filter(side =>
        !['none', 'hidden'].includes(style[`border${side}Style`])
        && parseFloat(style[`border${side}Width`]) > 0
        && !/^rgba\\(.*, 0\\)$/.test(style[`border${side}Color`])
    ).map(side => `${el.tagName.toLowerCase()} "${el.textContent.trim().slice(0, 20)}": ${side}`);
})
"""

# Her öğenin yazı rengini, ata zeminleriyle birlikte boyanmış zeminin üstünde döner.
_TEXT_COLORS_JS = """
elements => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = color => { context.fillStyle = color; context.fillRect(0, 0, 1, 1); };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    return elements.map(el => {
        const chain = [];
        for (let node = el; node; node = node.parentElement) chain.unshift(node);
        paint('#ffffff');
        for (const node of chain) paint(getComputedStyle(node).backgroundColor);
        const background = pixel();
        paint(getComputedStyle(el).color);
        return { background, color: pixel() };
    });
}
"""


def _contrast(first, second):
    """WCAG kontrast oranı."""

    def luminance(rgb):
        channels = [c / 255 for c in rgb]
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _measure_table(page, theme, slug):
    """Makaleyi verilen temada açar ve tablonun çizgilerini, yazı kalınlıklarını ve kontrastını ölçer."""
    page.goto("/")
    page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
    page.goto(f"/article/{slug}")
    expect(page.locator("html")).to_have_attribute("data-theme", theme)
    table = page.locator(".article-content table")
    expect(table.locator("td")).to_have_count(6)
    page.wait_for_load_state("networkidle")

    weights = {
        tag: table.locator(tag).evaluate_all("els => els.map(el => Number(getComputedStyle(el).fontWeight))")
        for tag in ("th", "td")
    }
    colors = table.locator("th, td").evaluate_all(_TEXT_COLORS_JS)
    side_borders = table.evaluate(_SIDE_BORDERS_JS)

    page.add_style_tag(content=_HIDE_TEXT_CSS)
    table.evaluate("el => el.scrollIntoView({ block: 'center' })")
    page.wait_for_timeout(500)  # tema ve kaydırma geçişleri
    geometry = table.evaluate(_TABLE_GEOMETRY_JS)
    image = base64.b64encode(page.screenshot(scale="css", animations="disabled")).decode()

    box, rows = geometry["table"], geometry["rows"]
    left, right = int(box["left"]) - 8, int(box["right"]) + 8
    top, bottom = int(box["top"]) - 8, int(box["bottom"]) + 8
    header, last = rows[0], rows[-1]
    segments = {
        "gövde": [
            [upper["x"], upper["y"], upper["x"], lower["y"]]
            for above, below in zip(rows[1:], rows[2:])
            for upper, lower in zip(above, below)
        ],
        "başlık": [[upper["x"], upper["y"], upper["x"], lower["y"]] for upper, lower in zip(header, rows[1])],
        "dış": [[cell["x"], top, cell["x"], cell["y"]] for cell in header]
        + [[cell["x"], cell["y"], cell["x"], bottom] for cell in last],
        "yatay": [[left, row[0]["y"], right, row[0]["y"]] for row in rows],
    }
    zemin = [left, int((box["top"] + box["bottom"]) / 2)]
    runs = {
        name: page.evaluate(_LINE_RUNS_JS, {"image": image, "zemin": zemin, "segments": lines})
        for name, lines in segments.items()
    }
    return {
        "runs": runs,
        "side_borders": side_borders,
        # Dar diziler dikey çizgidir; geniş diziler çizgi değil, dolgu zeminidir.
        "vertical_lines": [run for line in runs["yatay"] for run in line if run <= 4],
        "weights": weights,
        "contrasts": [_contrast(item["color"], item["background"]) for item in colors],
    }


def test_table_lines_in_light_and_dark_theme(page, api, record_property):
    record_property("wi", "AC-articles-070")
    _, _, article = _author_with_article(api, body=f"Tablodan önceki paragraf.\n\n{LINE_TABLE}\n\nSonraki paragraf.")
    light, dark = (_measure_table(page, theme, article["slug"]) for theme in ("light", "dark"))
    both = (light, dark)

    assert all(line == [1] for m in both for line in m["runs"]["gövde"]), [m["runs"]["gövde"] for m in both]  # AC-articles-070/1
    assert all(len(line) == 1 and line[0] >= 2 for m in both for line in m["runs"]["başlık"]), [m["runs"]["başlık"] for m in both]  # AC-articles-070/2
    assert [(m["side_borders"], m["vertical_lines"]) for m in both] == [([], [])] * 2  # AC-articles-070/3
    assert all(line == [] for m in both for line in m["runs"]["dış"]), [m["runs"]["dış"] for m in both]  # AC-articles-070/4
    assert all(min(m["weights"]["th"]) >= 700 and set(m["weights"]["td"]) == {400} for m in both), [m["weights"] for m in both]  # AC-articles-070/5
    assert min(ratio for m in both for ratio in m["contrasts"]) >= 4.5  # AC-articles-070/6


# Geniş tablo kendi içinde kayar

# Her hücre yazısının kaç satıra yayıldığı.
_LINE_COUNTS_JS = """
cells => cells.map(cell => {
    const range = document.createRange();
    range.selectNodeContents(cell);
    return new Set([...range.getClientRects()].map(r => Math.round(r.top))).size;
})
"""

_PAGE_WIDTH_JS = "() => document.documentElement.scrollWidth"


def _wide_table(columns, rows=2):
    """Her hücresinde 12 harfli tek bir sözcük olan tablo."""
    line = "|" + "abcdefghijkl|" * columns
    return "\n".join([line, "|" + "---|" * columns, *[line] * rows])


def _open_table(page, api, body, width, height):
    """Verilen ekran boyutunda makaleyi açar -> `.table-scroll` locator'ı."""
    page.set_viewport_size({"width": width, "height": height})
    content = _open_article_with_body(page, api, body)
    scroller = content.locator(".table-scroll")
    expect(scroller.locator("table")).to_be_visible()
    page.wait_for_load_state("networkidle")
    return scroller


def _widths(scroller):
    """-> (scrollWidth, clientWidth)"""
    return scroller.evaluate("el => [el.scrollWidth, el.clientWidth]")


def test_wide_table_on_phone(page, api, record_property):
    record_property("wi", "AC-articles-071")
    scroller = _open_table(page, api, _wide_table(8), 360, 740)
    scroller.evaluate("el => { el.scrollLeft = el.scrollWidth; }")
    assert page.evaluate(_PAGE_WIDTH_JS) <= 360  # AC-articles-071/1
    left, right = scroller.evaluate("el => [el.getBoundingClientRect().left, el.getBoundingClientRect().right]")
    last_cells = scroller.locator("tr > :last-child").evaluate_all(
        "cells => cells.map(c => [c.getBoundingClientRect().left, c.getBoundingClientRect().right])"
    )
    # 1 px: alt piksel yuvarlaması.
    assert len(last_cells) == 3 and all(a >= left - 1 and b <= right + 1 for a, b in last_cells), last_cells  # AC-articles-071/2
    assert scroller.locator("th, td").evaluate_all(_LINE_COUNTS_JS) == [1] * 24  # AC-articles-071/3


def test_fitting_table_does_not_scroll(page, api, record_property):
    record_property("wi", "AC-articles-072")
    scroller = _open_table(page, api, "| Alan | Boy |\n|---|---|\n| ad | 20 |", 360, 740)
    scroll, client = _widths(scroller)
    assert scroll <= client  # AC-articles-072/1


def test_many_columns_on_wide_screen(page, api, record_property):
    record_property("wi", "AC-articles-073")
    scroller = _open_table(page, api, _wide_table(20), 1280, 720)
    assert page.evaluate(_PAGE_WIDTH_JS) <= 1280  # AC-articles-073/1
    scroll, client = _widths(scroller)
    assert scroll > client  # AC-articles-073/2


# Çok büyük tablo sayfayı kilitlemez

TABLE_LIMIT_SECONDS = 10


def test_huge_table_does_not_freeze_page(page, api, base_url, record_property):
    record_property("wi", "AC-articles-074")
    body = "\n".join(["|" + "h|" * 200, "|" + "---|" * 200, *["|a|"] * 5000])
    _, _, article = _author_with_article(api, body=body)
    start = time.monotonic()

    def remaining_ms():
        # Playwright'ta 0 "sınırsız" demek olduğu için en az 1.
        return max(1, int((start + TABLE_LIMIT_SECONDS - time.monotonic()) * 1000))

    page.goto(f"/article/{article['slug']}", wait_until="commit")
    title = _on_article_page(page, article["title"])
    expect(title).to_be_visible(timeout=remaining_ms())  # AC-articles-074/1
    page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True).click(timeout=remaining_ms())
    expect(page).to_have_url(_url(base_url, "/"), timeout=remaining_ms())  # AC-articles-074/2


# Güvenli olmayan gövde içeriğinin gösterimi


def test_raw_html_is_shown_as_text(page, api, record_property):
    record_property("wi", "AC-articles-050")
    content = _open_article_with_body(page, api, "<b>ham</b>")
    expect(content.get_by_text("<b>ham</b>")).to_be_visible()  # AC-articles-050/1
    expect(content.locator("b")).to_have_count(0)  # AC-articles-050/2


def test_javascript_link_shows_only_text(page, api, record_property):
    record_property("wi", "AC-articles-051")
    content = _open_article_with_body(page, api, "[tıkla](javascript:window.__xss=3)")
    expect(content).to_have_text("tıkla")  # AC-articles-051/1
    expect(content.locator("a")).to_have_count(0)  # AC-articles-051/2


def test_disallowed_scheme_shows_only_text(page, api, record_property):
    record_property("wi", "AC-articles-052")
    content = _open_article_with_body(page, api, "[dosya](ftp://example.com/x)")
    expect(content).to_have_text("dosya")  # AC-articles-052/1
    expect(content.locator("a")).to_have_count(0)  # AC-articles-052/2


# Makale sayfasında okuma süresi


def _words(count):
    """Boşlukla ayrılmış `count` sözcük."""
    return " ".join(["kelime"] * count)


def _reading_time(page, api, body):
    """Verilen gövdeli makaleyi açar, `.article-meta` içindeki okuma süresi locator'ını döner."""
    _open_article_with_body(page, api, body)
    return page.locator(".article-meta .reading-time").first


def test_reading_time_of_long_article(page, api, record_property):
    record_property("wi", "AC-articles-053")
    reading_time = _reading_time(page, api, _words(450))
    expect(reading_time).to_have_text("3 dk okuma")  # AC-articles-053/1


def test_reading_time_of_exactly_200_words(page, api, record_property):
    record_property("wi", "AC-articles-054")
    reading_time = _reading_time(page, api, _words(200))
    expect(reading_time).to_have_text("1 dk okuma")  # AC-articles-054/1


def test_reading_time_of_201_words(page, api, record_property):
    record_property("wi", "AC-articles-055")
    reading_time = _reading_time(page, api, _words(201))
    expect(reading_time).to_have_text("2 dk okuma")  # AC-articles-055/1


def test_markdown_markers_are_not_counted_as_words(page, api, record_property):
    record_property("wi", "AC-articles-056")
    body = f"## {_words(100)}\n\n- {_words(50)}\n\n> {_words(50)}"
    reading_time = _reading_time(page, api, body)
    expect(reading_time).to_have_text("1 dk okuma")  # AC-articles-056/1


def test_reading_time_of_body_without_words(page, api, record_property):
    record_property("wi", "AC-articles-057")
    reading_time = _reading_time(page, api, "***")
    expect(reading_time).to_have_text("1 dk okuma")  # AC-articles-057/1


# Başlık değişince slug


def _unique(prefix):
    """Daha önce kullanılmamış bir başlık."""
    return f"{prefix} {uuid.uuid4().hex[:10]}"


def _rename(api, token, slug, title):
    """Başlığı değiştirir -> güncel makale."""
    status, body = api.put(_path(slug), {"article": {"title": title}}, token=token)
    assert status == 200, f"ön koşul: başlık değiştirilemedi ({status}, {body})"
    return body["article"]


def _renamed_article(api, **overrides):
    """Başlığı bir kez değiştirilmiş makale -> (token, ilk makale, güncel makale)."""
    _, token, before = _author_with_article(api, **overrides)
    after = _rename(api, token, before["slug"], _unique("Yeni Ejderha"))
    # Kontrol adımı: `slug` yenilenmeden "eski adres" ile güncel adres aynı olurdu.
    assert after["slug"] != before["slug"], f"ön koşul: başlık değişince slug yenilenmedi ({after['slug']})"
    return token, before, after


def test_punctuation_fix_keeps_slug(api, record_property):
    record_property("wi", "AC-articles-058")
    suffix = uuid.uuid4().hex[:10]
    _, token, created = _author_with_article(api)
    before = _rename(api, token, created["slug"], f"dragons {suffix}")
    # Kontrol adımı: `slug` başlığı izlemeden "değişmez" satırı boş yere geçerdi.
    assert before["slug"] == f"dragons-{suffix}", f"ön koşul: slug başlıktan üretilmedi ({before['slug']})"
    title = f"Dragons {suffix}!"
    status, body = api.put(_path(before["slug"]), {"article": {"title": title}}, token=token)
    assert status == 200, f"güncelleme başarısız ({status}, {body})"
    assert body["article"]["title"] == title  # AC-articles-058/1
    assert body["article"]["slug"] == before["slug"]  # AC-articles-058/2


def test_rename_to_title_of_another_article(api, record_property):
    record_property("wi", "AC-articles-059")
    _, token, a = _author_with_article(api, title=_unique("A"))
    b = _create_article(api, token, title=_unique("B"))
    status, body = api.put(_path(b["slug"]), {"article": {"title": a["title"]}}, token=token)
    assert status == 200  # AC-articles-059/1
    new_slug = body["article"]["slug"]
    # Kontrol adımı: `slug` yenilenmeden aşağıdaki "farklıdır" satırı boş yere geçerdi.
    assert new_slug != b["slug"], f"slug yenilenmedi ({new_slug})"
    assert new_slug != a["slug"]  # AC-articles-059/2
    status, body = api.get(_path(a["slug"]))
    assert (status, body["article"]["slug"], body["article"]["title"]) == (200, a["slug"], a["title"])  # AC-articles-059/3


def test_rename_to_reserved_slug(api, record_property):
    record_property("wi", "AC-articles-060")
    _, token, before = _author_with_article(api)
    status, body = api.put(_path(before["slug"]), {"article": {"title": "Feed"}}, token=token)
    assert status == 200  # AC-articles-060/1
    slug = body["article"]["slug"]
    # Kontrol adımı: `slug` yenilenmeden aşağıdaki "farklıdır" satırı boş yere geçerdi.
    assert slug != before["slug"], f"slug yenilenmedi ({slug})"
    assert slug != "feed"  # AC-articles-060/2


# Eski makale adresleri


def test_old_slug_is_not_given_to_new_article(api, record_property):
    record_property("wi", "AC-articles-061")
    old_title = _unique("Eski")
    token, before, after = _renamed_article(api, title=old_title)
    _, other_token = _register(api)
    created = _create_article(api, other_token, title=old_title)
    assert created["slug"] != before["slug"]  # AC-articles-061/1
    assert _get_article(api, before["slug"])["title"] == after["title"]  # AC-articles-061/2


def test_rename_back_to_first_title(api, record_property):
    record_property("wi", "AC-articles-062")
    token, before, middle = _renamed_article(api)
    article = _rename(api, token, middle["slug"], before["title"])
    assert article["slug"] == before["slug"]  # AC-articles-062/1
    status, body = api.get(_path(middle["slug"]))
    assert status == 200  # AC-articles-062/2
    assert body["article"]["slug"] == before["slug"]  # AC-articles-062/3


def test_actions_through_old_slug(api, record_property):
    record_property("wi", "AC-articles-063")
    _, token, before = _author_with_article(api)
    comments_path = f"{_path(before['slug'])}/comments"
    status, body = api.post(comments_path, {"comment": {"body": "Harika yazı"}}, token=token)
    assert status == 201, f"ön koşul: yorum eklenemedi ({status}, {body})"
    status, listed = api.get(comments_path, token=token)
    assert status == 200 and len(listed["comments"]) == 1, f"ön koşul: yorum okunamadı ({status}, {listed})"
    after = _rename(api, token, before["slug"], _unique("Yeni Ejderha"))
    # Kontrol adımı: `slug` yenilenmeden "eski adres" ile güncel adres aynı olurdu.
    assert after["slug"] != before["slug"], f"ön koşul: başlık değişince slug yenilenmedi ({after['slug']})"
    status, body = api.get(comments_path, token=token)
    assert (status, body) == (200, listed)  # AC-articles-063/1
    status, body = api.post(f"{_path(before['slug'])}/favorite", token=token)
    assert status == 200 and body["article"]["slug"] == after["slug"], f"{status}, {body}"  # AC-articles-063/2
    status, body = api.put(_path(before["slug"]), {"article": {"body": "yeni gövde"}}, token=token)
    assert status == 200 and body["article"]["slug"] == after["slug"], f"{status}, {body}"  # AC-articles-063/3


def test_deleted_article_addresses(api, record_property):
    record_property("wi", "AC-articles-064")
    token, before, after = _renamed_article(api)
    status, _body = api.delete(_path(before["slug"]), token=token)
    assert status == 204  # AC-articles-064/1
    assert api.get(_path(before["slug"]))[0] == 404  # AC-articles-064/2
    assert api.get(_path(after["slug"]))[0] == 404  # AC-articles-064/3


def test_old_slug_of_draft_is_hidden_from_others(api, record_property):
    record_property("wi", "AC-articles-065")
    token, before, _after = _renamed_article(api, draft=True)
    # Kontrol adımı: eski adres yazarı için de çözülmüyorsa 404 satırları boş yere geçerdi.
    status, body = api.get(_path(before["slug"]), token=token)
    assert status == 200, f"ön koşul: yazar taslağını eski adresle okuyamadı ({status}, {body})"
    status, body = api.get(_path(before["slug"]))
    assert status == 404  # AC-articles-065/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-articles-065/2


# Web'de güncel makale adresi


def test_old_article_link(page, api, base_url, record_property):
    record_property("wi", "AC-articles-066")
    _, before, after = _renamed_article(api)
    page.goto(f"/article/{before['slug']}")
    expect(_on_article_page(page, after["title"])).to_be_visible()  # AC-articles-066/1
    expect(page).to_have_url(_url(base_url, f"/article/{after['slug']}"))  # AC-articles-066/2


def test_old_editor_link(page, api, base_url, record_property):
    record_property("wi", "AC-articles-067")
    token, before, after = _renamed_article(api)
    _open_with_token(page, token, f"/editor/{before['slug']}")
    expect(page.locator('input[name="title"]')).to_have_value(after["title"])  # AC-articles-067/1
    expect(page).to_have_url(_url(base_url, f"/editor/{after['slug']}"))  # AC-articles-067/2


def test_change_title_in_editor(page, api, base_url, record_property):
    record_property("wi", "AC-articles-068")
    _, token, article = _author_with_article(api)
    _open_edit_editor(page, token, article)
    title = _unique("Yeni Ejderha")
    page.fill('input[name="title"]', title)
    with page.expect_response(lambda r: r.url.endswith(_path(article["slug"])) and r.request.method == "PUT") as info:
        _publish(page)
    response = info.value
    assert response.status == 200, f"makale güncellenemedi ({response.status})"
    slug = response.json()["article"]["slug"]
    # Kontrol adımı: `slug` yenilenmeden eski adres "yeni adres" sayılırdı.
    assert slug != article["slug"], f"slug yenilenmedi ({slug})"
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-articles-068/1
    expect(_on_article_page(page, title)).to_be_visible()  # AC-articles-068/2


# Makale gövdesinde kod zemini

CODE_BODY = "Paragrafta `satir ici` kod vardır.\n\n```\nblok satiri\n```"
TRANSPARENT = "rgba(0, 0, 0, 0)"
LIGHT_CODE_BACKGROUND = "rgb(241, 243, 240)"  # #f1f3f0
DARK_CODE_BACKGROUND = "rgb(29, 33, 31)"  # #1d211f
PAPER_CODE_BACKGROUND = "rgb(235, 226, 205)"  # #ebe2cd


def _background(locator):
    return locator.evaluate("el => getComputedStyle(el).backgroundColor")


def _code_backgrounds(page, expected):
    """`pre` ve satır içi `code` zeminleri; ikisi de `expected` olana kadar en çok 5 sn okur."""
    elements = (page.locator(".article-content pre"), page.locator(".article-content p code"))
    colors = [_background(element) for element in elements]
    for _ in range(50):
        if colors == [expected] * 2:
            break
        page.wait_for_timeout(100)
        colors = [_background(element) for element in elements]
    return colors


def _code_contrasts(page):
    """Kod bloğu yazısının ve satır içi kodun, arkasındaki zemine kontrast oranları."""
    ratios = []
    for selector in (".article-content pre code", ".article-content p code"):
        items = page.locator(selector).evaluate_all(_TEXT_COLORS_JS)
        assert len(items) == 1, f"ön koşul: {selector} bulunamadı ({len(items)})"
        ratios.append(_contrast(items[0]["color"], items[0]["background"]))
    return ratios


def _measure_code(page, theme, slug, expected):
    """Makaleyi verilen temada açar ve kodun zeminlerini ve kontrastını ölçer."""
    page.goto("/")
    page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
    page.goto(f"/article/{slug}")
    expect(page.locator("html")).to_have_attribute("data-theme", theme)
    expect(page.locator(".article-content pre code")).to_be_visible()
    page.wait_for_load_state("networkidle")
    backgrounds = _code_backgrounds(page, expected)
    page.wait_for_timeout(500)  # tema geçişleri
    return {
        "backgrounds": backgrounds,
        "contrasts": _code_contrasts(page),
        "block_code": _background(page.locator(".article-content pre code")),
    }


def test_code_background_in_light_and_dark_theme(page, api, record_property):
    record_property("wi", "AC-articles-075")
    _, _, article = _author_with_article(api, body=CODE_BODY)
    light = _measure_code(page, "light", article["slug"], LIGHT_CODE_BACKGROUND)
    dark = _measure_code(page, "dark", article["slug"], DARK_CODE_BACKGROUND)

    assert light["backgrounds"] == [LIGHT_CODE_BACKGROUND] * 2  # AC-articles-075/1
    assert dark["backgrounds"] == [DARK_CODE_BACKGROUND] * 2  # AC-articles-075/2
    assert min(light["contrasts"] + dark["contrasts"]) >= 4.5, (light["contrasts"], dark["contrasts"])  # AC-articles-075/3
    assert [light["block_code"], dark["block_code"]] == [TRANSPARENT] * 2  # AC-articles-075/4


def test_code_background_on_paper(page, api, record_property):
    record_property("wi", "AC-articles-076")
    _, _, article = _author_with_article(api, body=CODE_BODY)
    page.emulate_media(color_scheme="light")
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content pre code")).to_be_visible()
    page.get_by_role("button", name="Okuma ayarları", exact=True).click()
    paper = page.get_by_role("group", name="Zemin", exact=True).get_by_role("button", name="Kâğıt", exact=True)
    paper.click()
    assert _code_backgrounds(page, PAPER_CODE_BACKGROUND) == [PAPER_CODE_BACKGROUND] * 2  # AC-articles-076/1
    page.wait_for_timeout(500)  # zemin geçişleri
    contrasts = _code_contrasts(page)
    assert min(contrasts) >= 4.5, contrasts  # AC-articles-076/2


# Uzun kod ekranın içinde kalır

# Öğe yazısının kaç satıra yayıldığı; satır sonu karakterinin genişliksiz kutuları sayılmaz.
_TEXT_LINES_JS = """
element => {
    const range = document.createRange();
    range.selectNodeContents(element);
    return new Set([...range.getClientRects()].filter(r => r.width > 0).map(r => Math.round(r.top))).size;
}
"""


def test_long_code_line_scrolls_inside_block(page, api, record_property):
    record_property("wi", "AC-articles-077")
    line = "const jacobian = 1; " * 15
    page.set_viewport_size({"width": 1280, "height": 720})
    content = _open_article_with_body(page, api, f"```\n{line}\n```")
    code = content.locator("pre code")
    expect(code).to_be_visible()
    page.wait_for_load_state("networkidle")
    scroll, client = _widths(content.locator("pre"))
    assert scroll > client  # AC-articles-077/1
    assert code.evaluate(_TEXT_LINES_JS) == 1  # AC-articles-077/2
    assert page.evaluate(_PAGE_WIDTH_JS) <= 1280  # AC-articles-077/3


def test_long_inline_code_wraps_on_phone(page, api, record_property):
    record_property("wi", "AC-articles-078")
    word = "x" * 200
    page.set_viewport_size({"width": 360, "height": 740})
    content = _open_article_with_body(page, api, f"Uzun kod: `{word}` burada biter.")
    code = content.locator("p code")
    expect(code).to_have_text(word)
    page.wait_for_load_state("networkidle")
    assert code.evaluate(_TEXT_LINES_JS) > 1  # AC-articles-078/1
    assert page.evaluate(_PAGE_WIDTH_JS) <= 360  # AC-articles-078/2


# Kendi eski adresinin yeniden kullanılması


def _same_title_pair(api):
    """Aynı benzersiz başlıkla önce `A`, sonra `B` -> (token, A, B); `B`'nin adresi ek almıştır."""
    title = _unique("Ikiz")
    _, token, a = _author_with_article(api, title=title, description="A makalesi")
    b = _create_article(api, token, title=title, description="B makalesi")
    assert b["slug"] != a["slug"], f"ön koşul: ikinci makale ek almadı ({b['slug']})"
    return token, a, b


def _retitle_once(api, token, article):
    """Başlığı benzersiz bir başlıkla değiştirir -> güncel makale."""
    after = _rename(api, token, article["slug"], _unique("Ara"))
    assert after["slug"] != article["slug"], f"ön koşul: başlık değişince slug yenilenmedi ({after['slug']})"
    return after


def test_suffixed_first_slug_comes_back(api, record_property):
    record_property("wi", "AC-articles-079")
    token, a, b = _same_title_pair(api)
    middle = _retitle_once(api, token, b)
    article = _rename(api, token, middle["slug"], b["title"])
    assert article["slug"] == b["slug"]  # AC-articles-079/1
    status, body = api.get(_path(middle["slug"]))
    assert (status, ((body or {}).get("article") or {}).get("slug")) == (200, b["slug"])  # AC-articles-079/2
    status, body = api.get(_path(a["slug"]))
    found = (body or {}).get("article") or {}
    assert (status, found.get("slug"), found.get("description")) == (200, a["slug"], a["description"])  # AC-articles-079/3


def test_suffixed_reserved_slug_comes_back(api, record_property):
    record_property("wi", "AC-articles-080")
    _, token, first = _author_with_article(api, title="Feed")
    assert first["slug"] != "feed", "ön koşul: ayrılmış slug ek almadı"
    middle = _retitle_once(api, token, first)
    article = _rename(api, token, middle["slug"], "Feed")
    assert article["slug"] == first["slug"]  # AC-articles-080/1


def test_own_slug_is_preferred_over_freed_plain_slug(api, record_property):
    record_property("wi", "AC-articles-081")
    token, a, b = _same_title_pair(api)
    middle = _retitle_once(api, token, b)
    status, body = api.delete(_path(a["slug"]), token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.delete(f"/api/user/deleted-articles/{a['slug']}", token=token)
    assert status == 204, f"ön koşul: makale kalıcı silinemedi ({status}, {body})"
    article = _rename(api, token, middle["slug"], b["title"])
    assert article["slug"] == b["slug"]  # AC-articles-081/1


def test_version_restore_brings_back_suffixed_slug(api, record_property):
    record_property("wi", "AC-articles-082")
    token, _a, b = _same_title_pair(api)
    middle = _retitle_once(api, token, b)
    versions_path = f"{_path(middle['slug'])}/versions"
    status, body = api.get(versions_path, token=token)
    assert status == 200 and len(body["versions"]) == 1, f"ön koşul: ilk sürüm bulunamadı ({status}, {body})"
    status, body = api.post(f"{versions_path}/{body['versions'][0]['id']}/restore", token=token)
    assert status == 200, f"ön koşul: sürüme dönülemedi ({status}, {body})"
    assert body["article"]["slug"] == b["slug"]  # AC-articles-082/1


# Makalenin değişmeyen kimliği


def test_each_article_has_its_own_id(api, record_property):
    record_property("wi", "AC-articles-083")
    _, token = _register(api)
    created = [_create_article(api, token), _create_article(api, token)]
    ids = [_get_article(api, article["slug"]).get("id") for article in created]
    assert all(type(value) is int for value in ids) and ids == [article.get("id") for article in created], ids  # AC-articles-083/1
    assert ids[0] != ids[1]  # AC-articles-083/2


def test_id_survives_publishing_and_title_change(api, record_property):
    record_property("wi", "AC-articles-084")
    _, token, draft = _author_with_article(api, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    # Yayım anının oluşturma anından ayırt edilebilmesi için.
    time.sleep(1.1)
    fields = {"title": _unique("Yeni Ejderha"), "draft": False}
    status, body = api.put(_path(draft["slug"]), {"article": fields}, token=token)
    assert status == 200, f"ön koşul: taslak yayımlanamadı ({status}, {body})"
    published = body["article"]
    assert type(published.get("id")) is int and published["id"] == draft.get("id"), (draft, published)  # AC-articles-084/1
    assert published["createdAt"] != draft["createdAt"] and published["slug"] != draft["slug"], (draft, published)  # AC-articles-084/2
