"""comments capability acceptance test'leri (black-box).

Senaryolardaki `jake` kullanıcısı her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}(:?\d{2})?)?$")
INVALID_TOKEN = "abc.def.ghi"
MISSING_ID = 2147483647
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_BODIES = ".card:not(.comment-form) .card-block"
COMMENT_INPUT = 'textarea[placeholder="Write a comment..."]'


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Makale gövdesi",
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_article(api):
    """-> (yazarın username'i, token, makale)"""
    username, token = _register(api)
    return username, token, _create_article(api, token)


def _path(slug):
    return f"/api/articles/{slug}/comments"


def _post_comment(api, token, slug, comment):
    return api.post(_path(slug), {"comment": comment}, token=token)


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = _post_comment(api, token, slug, {"body": text})
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _comments(api, slug):
    status, body = api.get(_path(slug))
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _ids(comments):
    return [comment["id"] for comment in comments]


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _mark_page(page):
    """Sayfa yenilenirse kaybolan bir işaret bırakır."""
    page.evaluate("() => { window.__noReload = 1 }")


def _page_mark(page):
    return page.evaluate("() => window.__noReload")


def _post_button(page):
    return page.get_by_role("button", name="Post Comment")


# Yorum ekleme


def test_add_comment(api, record_property):
    record_property("wi", "AC-comments-001")
    _, _, article = _author_with_article(api)
    username, token = _register(api)
    profile = {"bio": "I work at statefarm", "image": f"https://example.com/{username}.png"}
    status, body = api.put("/api/user", {"user": profile}, token=token)
    assert status == 200, f"ön koşul: bio ve image yazılamadı ({status}, {body})"
    status, body = _post_comment(api, token, article["slug"], {"body": "It takes a Jacobian"})
    assert status == 201  # AC-comments-001/1
    comment = body["comment"]
    assert type(comment["id"]) is int  # AC-comments-001/2
    assert comment["body"] == "It takes a Jacobian"  # AC-comments-001/3
    assert ISO_DATETIME.match(comment["createdAt"])  # AC-comments-001/4
    assert ISO_DATETIME.match(comment["updatedAt"])  # AC-comments-001/5
    author = comment["author"]
    assert author["username"] == username  # AC-comments-001/6
    assert author["bio"] == profile["bio"]  # AC-comments-001/7
    assert author["image"] == profile["image"]  # AC-comments-001/8
    assert author["following"] is False  # AC-comments-001/9


# Yorum ekleme kontrolleri


def test_blank_body(api, record_property):
    record_property("wi", "AC-comments-002")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": ""})
    assert status == 422  # AC-comments-002/1
    assert body == {"errors": {"body": ["can't be blank"]}}  # AC-comments-002/2
    assert _comments(api, article["slug"]) == []  # AC-comments-002/3


def test_missing_body(api, record_property):
    record_property("wi", "AC-comments-003")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {})
    assert status == 422  # AC-comments-003/1
    assert body == {"errors": {"body": ["can't be blank"]}}  # AC-comments-003/2


def test_non_string_body(api, record_property):
    record_property("wi", "AC-comments-004")
    _, token, article = _author_with_article(api)
    status, body = _post_comment(api, token, article["slug"], {"body": 5})
    assert status == 422  # AC-comments-004/1
    assert body == {"errors": {"body": ["is invalid"]}}  # AC-comments-004/2


def test_add_without_token(api, record_property):
    record_property("wi", "AC-comments-005")
    _, _, article = _author_with_article(api)
    status, body = api.post(_path(article["slug"]), {"comment": {"body": "It takes a Jacobian"}})
    assert status == 401  # AC-comments-005/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comments-005/2
    assert _comments(api, article["slug"]) == []  # AC-comments-005/3


def test_add_to_missing_article(api, record_property):
    record_property("wi", "AC-comments-006")
    _, token = _register(api)
    status, body = _post_comment(api, token, "no-such-article", {"body": "x"})
    assert status == 404  # AC-comments-006/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-006/2


# Yorumları okuma


def test_list_without_session_newest_first(api, record_property):
    record_property("wi", "AC-comments-007")
    _, token, article = _author_with_article(api)
    other_article = _create_article(api, token)
    first = _create_comment(api, token, article["slug"], "ilk")
    second = _create_comment(api, token, article["slug"], "ikinci")
    _create_comment(api, token, other_article["slug"], "öteki")
    status, body = api.get(_path(article["slug"]))
    assert status == 200  # AC-comments-007/1
    assert [comment["body"] for comment in body["comments"]] == ["ikinci", "ilk"]  # AC-comments-007/2
    assert body["comments"] == [second, first]  # AC-comments-007/3


def test_article_without_comments(api, record_property):
    record_property("wi", "AC-comments-008")
    _, _, article = _author_with_article(api)
    status, body = api.get(_path(article["slug"]))
    assert status == 200  # AC-comments-008/1
    assert body == {"comments": []}  # AC-comments-008/2


def test_list_with_invalid_token(api, record_property):
    record_property("wi", "AC-comments-009")
    _, _, article = _author_with_article(api)
    status, _body = api.get(_path(article["slug"]), token=INVALID_TOKEN)
    assert status == 200  # AC-comments-009/1


def test_list_of_missing_article(api, record_property):
    record_property("wi", "AC-comments-010")
    status, body = api.get(_path("no-such-article"))
    assert status == 404  # AC-comments-010/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-010/2


# Yorum silme


def test_owner_deletes_comment(api, record_property):
    record_property("wi", "AC-comments-011")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}", token=token)
    assert status == 204  # AC-comments-011/1
    assert body is None  # AC-comments-011/2
    assert comment["id"] not in _ids(_comments(api, article["slug"]))  # AC-comments-011/3


def test_article_author_cannot_delete_others_comment(api, record_property):
    record_property("wi", "AC-comments-012")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}", token=author_token)
    assert status == 403  # AC-comments-012/1
    assert body == {"errors": {"comment": ["forbidden"]}}  # AC-comments-012/2
    assert comment["id"] in _ids(_comments(api, article["slug"]))  # AC-comments-012/3


def test_delete_missing_comment(api, record_property):
    record_property("wi", "AC-comments-013")
    _, token, article = _author_with_article(api)
    status, body = api.delete(f"{_path(article['slug'])}/{MISSING_ID}", token=token)
    assert status == 404  # AC-comments-013/1
    assert body == {"errors": {"comment": ["not found"]}}  # AC-comments-013/2


def test_delete_non_numeric_comment_id(api, record_property):
    record_property("wi", "AC-comments-014")
    _, token, article = _author_with_article(api)
    status, body = api.delete(f"{_path(article['slug'])}/abc", token=token)
    assert status == 404  # AC-comments-014/1
    assert body == {"errors": {"comment": ["not found"]}}  # AC-comments-014/2


def test_delete_comment_through_other_article(api, record_property):
    record_property("wi", "AC-comments-015")
    _, token, article_a = _author_with_article(api)
    article_b = _create_article(api, token)
    comment = _create_comment(api, token, article_a["slug"])
    status, _body = api.delete(f"{_path(article_b['slug'])}/{comment['id']}", token=token)
    assert status == 404  # AC-comments-015/1
    assert comment["id"] in _ids(_comments(api, article_a["slug"]))  # AC-comments-015/2


def test_delete_without_token(api, record_property):
    record_property("wi", "AC-comments-016")
    _, token, article = _author_with_article(api)
    comment = _create_comment(api, token, article["slug"])
    status, body = api.delete(f"{_path(article['slug'])}/{comment['id']}")
    assert status == 401  # AC-comments-016/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comments-016/2
    assert comment["id"] in _ids(_comments(api, article["slug"]))  # AC-comments-016/3


def test_delete_on_missing_article(api, record_property):
    record_property("wi", "AC-comments-017")
    _, token = _register(api)
    status, body = api.delete(f"{_path('no-such-article')}/1", token=token)
    assert status == 404  # AC-comments-017/1
    assert body == {"errors": {"article": ["not found"]}}  # AC-comments-017/2


# Makale silinince yorumların silinmesi


def test_delete_article_with_comments(api, record_property):
    record_property("wi", "AC-comments-018")
    _, author_token, article = _author_with_article(api)
    _, token = _register(api)
    _create_comment(api, token, article["slug"])
    status, _body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204  # AC-comments-018/1
    assert api.get(_path(article["slug"]))[0] == 404  # AC-comments-018/2


# Makale sayfasında yorumları gösterme


def test_visitor_sees_comments(page, api, record_property):
    record_property("wi", "AC-comments-019")
    _, _, article = _author_with_article(api)
    username, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    assert comment["author"]["image"] is None, "ön koşul: yorum sahibinin resmi olmamalı"
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_contain_text(comment["body"])  # AC-comments-019/1
    card = page.locator(COMMENT_CARDS)
    expect(card.get_by_text(username, exact=True).first).to_be_visible()  # AC-comments-019/2
    avatar = card.locator(".comment-author-img")
    expect(avatar).to_have_attribute("src", re.compile(r"default-avatar\.svg"))  # AC-comments-019/3


def test_html_in_comment_does_not_run(page, api, record_property):
    record_property("wi", "AC-comments-020")
    _, token, article = _author_with_article(api)
    text = '<img src="x" onerror="window.__xss = 1">'
    _create_comment(api, token, article["slug"], text)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(text)  # AC-comments-020/1
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)  # `onerror` asenkron çalışır
    assert page.evaluate("() => typeof window.__xss") == "undefined"  # AC-comments-020/2


# Makale sayfasından yorum ekleme


def test_add_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-021")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    expect(comment_input).to_be_visible()
    _mark_page(page)
    comment_input.fill("Harika yazı")
    _post_button(page).click()
    expect(page.locator(COMMENT_BODIES)).to_contain_text("Harika yazı")  # AC-comments-021/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(comment_input).to_have_value("")  # AC-comments-021/2
    assert "Harika yazı" in [c["body"] for c in _comments(api, article["slug"])]  # AC-comments-021/3


def test_empty_comment_shows_api_error(page, api, record_property):
    record_property("wi", "AC-comments-022")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(_post_button(page)).to_be_visible()
    _post_button(page).click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*body can't be blank\s*$"))).to_be_visible()  # AC-comments-022/1
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-022/2


# Makale sayfasından yorum silme


def test_owner_deletes_comment_from_page(page, api, record_property):
    record_property("wi", "AC-comments-023")
    _, _, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    _open_with_token(page, token, f"/article/{article['slug']}")
    trash = page.locator(f"{COMMENT_CARDS} .mod-options .ion-trash-a")
    expect(trash).to_be_visible()
    _mark_page(page)
    with page.expect_response(lambda r: r.url.endswith(f"/comments/{comment['id']}") and r.request.method == "DELETE"):
        trash.click()
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comments-023/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    assert comment["id"] not in _ids(_comments(api, article["slug"]))  # AC-comments-023/2


def test_article_author_sees_no_trash_icon(page, api, record_property):
    record_property("wi", "AC-comments-024")
    author, author_token, article = _author_with_article(api)
    _, token = _register(api)
    comment = _create_comment(api, token, article["slug"])
    _open_with_token(page, author_token, f"/article/{article['slug']}")
    # Kontrol adımı: yorum ve oturum yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(page.locator(COMMENT_BODIES)).to_contain_text(comment["body"])
    expect(page.locator(".navbar")).to_contain_text(author)
    expect(page.locator(f"{COMMENT_CARDS} .ion-trash-a")).to_have_count(0)  # AC-comments-024/1


# Oturumsuz ziyaretçiye yorum formu yerine linkler


def test_visitor_sees_login_and_register_links(page, api, record_property):
    record_property("wi", "AC-comments-025")
    _, _, article = _author_with_article(api)
    page.goto(f"/article/{article['slug']}")
    article_page = page.locator(".article-page")
    expect(article_page.locator('a[href="/login"]')).not_to_have_count(0)  # AC-comments-025/2
    expect(article_page.locator('a[href="/register"]')).not_to_have_count(0)  # AC-comments-025/3
    expect(page.locator(COMMENT_INPUT)).to_have_count(0)  # AC-comments-025/1
