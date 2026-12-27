"""articles capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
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
    expect(page.get_by_text("Makale bulunamadı").first).to_be_visible()  # AC-articles-040/1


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


def test_table_syntax_stays_plain_text(page, api, record_property):
    record_property("wi", "AC-articles-049")
    content = _open_article_with_body(page, api, "| a | b |\n|---|---|")
    # Kontrol adımı: gövde çizilmeden "bulunmaz" satırı boş yere geçerdi.
    expect(content).to_contain_text("a")
    expect(content.locator("table")).to_have_count(0)  # AC-articles-049/1
    expect(content.get_by_text("| a | b |")).to_be_visible()  # AC-articles-049/2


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
