"""tag-authors capability acceptance test'leri (black-box).

Senaryolardaki `t` etiketi ve `ali`, `veli`, `ayse` gibi kullanıcılar her testte benzersiz üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
AUTHORS_URL = re.compile(r"/api/tags/[^/?]+/authors(\?.*)?$")
INVALID_TOKEN = "gecersiz.token.degeri"
FAR_FUTURE = "2099-01-01T00:00:00Z"
PHONE = {"width": 360, "height": 740}
HEADING = "En çok yazanlar"


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register_named(api, username):
    """Verilen username ile yeni bir kullanıcı kaydeder -> token."""
    user = {"username": username, "email": f"{uuid.uuid4().hex}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _register(api, prefix="jake"):
    """`prefix` ile başlayan username'li yeni bir kullanıcı -> (username, token)."""
    username = _unique(prefix)
    return username, _register_named(api, username)


def _create_article(api, token, tag, **overrides):
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
        "tagList": [tag],
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author(api, prefix, tag, count=1):
    """`tag` etiketli `count` makalesi olan yeni bir yazar -> (username, token)."""
    username, token = _register(api, prefix)
    for _ in range(count):
        _create_article(api, token, tag)
    return username, token


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


def _authors_path(tag):
    return f"/api/tags/{quote(tag, safe='')}/authors"


def _get_authors(api, tag, token=None):
    status, body = api.get(_authors_path(tag), token=token)
    assert status == 200, f"yazar listesi alınamadı ({status}, {body})"
    return body["authors"]


def _usernames(authors):
    return [author["username"] for author in authors]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _section(page):
    return page.locator(".tag-authors")


def _author_link(page, username):
    return _section(page).locator(f'a[href="/profile/{username}"]').filter(has_text=username)


# Etiketin en çok yazan yazarları


def test_authors_are_ordered_by_article_count(api, record_property):
    record_property("wi", "AC-tag-authors-001")
    tag = _unique("t")
    ali, ali_token = _author(api, "ali", tag, 3)
    veli, _ = _author(api, "veli", tag, 1)
    ayse, _ = _author(api, "ayse", tag, 2)
    image = f"https://example.com/{ali}.png"
    status, body = api.put("/api/user", {"user": {"image": image}}, token=ali_token)
    assert status == 200, f"ön koşul: image yazılamadı ({status}, {body})"
    status, body = api.get(_authors_path(tag))
    assert status == 200  # AC-tag-authors-001/1
    authors = body["authors"]
    assert _usernames(authors) == [ali, ayse, veli]  # AC-tag-authors-001/2
    assert [author["articlesCount"] for author in authors] == [3, 2, 1]  # AC-tag-authors-001/3
    assert [author["image"] for author in authors] == [image, None, None]  # AC-tag-authors-001/4


def test_at_most_five_authors_ties_alphabetical(api, record_property):
    record_property("wi", "AC-tag-authors-002")
    tag = _unique("t")
    # Yayımlama sırası alfabetik sıranın tersidir: ekleme sırası doğru sonucu rastlantıyla vermesin.
    names = {prefix: _author(api, prefix, tag, 2 if prefix == "f" else 1)[0] for prefix in "fedcba"}
    authors = _get_authors(api, tag)
    assert len(authors) == 5  # AC-tag-authors-002/1
    assert _usernames(authors) == [names[prefix] for prefix in "fabcd"]  # AC-tag-authors-002/2


# Sayılan makaleler


def test_draft_scheduled_and_deleted_articles_are_not_counted(api, record_property):
    record_property("wi", "AC-tag-authors-003")
    tag = _unique("t")
    ali, ali_token = _author(api, "ali", tag)
    draft = _create_article(api, ali_token, tag, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olmadı ({draft})"
    scheduled = _create_article(api, ali_token, tag, publishAt=FAR_FUTURE)
    assert scheduled.get("publishAt") is not None, f"ön koşul: makale zamanlanmadı ({scheduled})"
    deleted = _create_article(api, ali_token, tag)
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=ali_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    _create_article(api, ali_token, _unique("baska"))
    _, veli_token = _register(api, "veli")
    _create_article(api, veli_token, tag, draft=True)
    authors = _get_authors(api, tag)
    assert _usernames(authors) == [ali]  # AC-tag-authors-003/1
    assert authors[0]["articlesCount"] == 1  # AC-tag-authors-003/2


def test_unmatched_tags_return_empty_list(api, record_property):
    record_property("wi", "AC-tag-authors-004")
    suffix = uuid.uuid4().hex[:10]
    _author(api, "ali", f"tag-{suffix}")
    paths = [_authors_path(f"TAG-{suffix}"), _authors_path(f"no-tag-{suffix}"), "/api/tags/%00/authors"]
    responses = [api.get(path) for path in paths]
    assert [status for status, _ in responses] == [200, 200, 200]  # AC-tag-authors-004/1
    assert [body for _, body in responses] == [{"authors": []}] * 3  # AC-tag-authors-004/2


def test_tag_with_slash(api, record_property):
    record_property("wi", "AC-tag-authors-005")
    tag = f"a/{uuid.uuid4().hex[:10]}"
    ali, _ = _author(api, "ali", tag)
    status, body = api.get(_authors_path(tag))
    assert status == 200  # AC-tag-authors-005/1
    assert _usernames(body["authors"]) == [ali]  # AC-tag-authors-005/2


# Engellenen yazarlar


def test_blocked_author_is_replaced_by_next(api, record_property):
    record_property("wi", "AC-tag-authors-006")
    tag = _unique("t")
    authors = [_author(api, prefix, tag)[0] for prefix in "abcdef"]
    _, ali_token = _register(api, "ali")
    _block(api, ali_token, authors[0])
    listed = _usernames(_get_authors(api, tag, token=ali_token))
    assert authors[0] not in listed  # AC-tag-authors-006/1
    assert sorted(listed) == sorted(authors[1:])  # AC-tag-authors-006/2


def test_block_does_not_change_other_lists(api, record_property):
    record_property("wi", "AC-tag-authors-007")
    tag = _unique("t")
    veli, veli_token = _author(api, "veli", tag)
    ali, ali_token = _author(api, "ali", tag)
    _block(api, ali_token, veli)
    responses = [api.get(_authors_path(tag), token=token) for token in (veli_token, None, INVALID_TOKEN)]
    assert [status for status, _ in responses] == [200, 200, 200]  # AC-tag-authors-007/1
    listed = [sorted(_usernames(body["authors"])) for _, body in responses]
    assert listed == [sorted([ali, veli])] * 3  # AC-tag-authors-007/2


# Etiket sayfasında en çok yazanlar


def test_tag_page_shows_authors(page, api, record_property):
    record_property("wi", "AC-tag-authors-008")
    tag = _unique("t")
    ali, _ = _author(api, "ali", tag, 2)
    veli, _ = _author(api, "veli", tag, 1)
    page.goto(f"/tag/{tag}")
    section = _section(page)
    expect(section.get_by_text(HEADING, exact=True)).to_be_visible()  # AC-tag-authors-008/1
    expect(_author_link(page, ali)).to_be_visible()
    expect(_author_link(page, veli)).to_be_visible()
    ordered = re.compile(rf"{re.escape(ali)}\W*2 yazı\W+{re.escape(veli)}\W*1 yazı")
    expect(section).to_contain_text(ordered, use_inner_text=True)  # AC-tag-authors-008/2
    expect(section.locator("img:visible")).to_have_count(2)  # AC-tag-authors-008/3


def test_clicking_author_opens_profile(page, api, base_url, record_property):
    record_property("wi", "AC-tag-authors-009")
    tag = _unique("t")
    ali, _ = _author(api, "ali", tag)
    page.goto(f"/tag/{tag}")
    _author_link(page, ali).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{ali}"))  # AC-tag-authors-009/1
    username = page.locator(".profile-page .user-info").get_by_text(ali, exact=True)
    expect(username).to_be_visible()  # AC-tag-authors-009/2


def test_blocked_author_is_not_shown_on_page(page, api, record_property):
    record_property("wi", "AC-tag-authors-010")
    tag = _unique("t")
    veli, _ = _author(api, "veli", tag)
    ayse, _ = _author(api, "ayse", tag)
    ali, ali_token = _register(api, "ali")
    _block(api, ali_token, veli)
    _open_as(page, ali, ali_token, f"/tag/{tag}")
    expect(_author_link(page, ayse)).to_be_visible()  # AC-tag-authors-010/1
    _settle(page)
    expect(_section(page)).not_to_contain_text(veli, use_inner_text=True)  # AC-tag-authors-010/2


# Yazar bölümünün gösterilmediği durumlar


def test_no_section_without_authors_or_on_home(page, record_property):
    record_property("wi", "AC-tag-authors-011")
    page.goto(f"/tag/{_unique('no-tag')}")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-tag-authors-011/1
    _settle(page)
    on_tag_page = _section(page).count()
    page.goto("/")
    expect(page.locator(".sidebar")).to_be_visible()
    _settle(page)
    assert [on_tag_page, _section(page).count()] == [0, 0]  # AC-tag-authors-011/2


def test_failed_author_list_hides_section(page, api, record_property):
    record_property("wi", "AC-tag-authors-012")
    tag = _unique("t")
    _, token = _register(api, "ali")
    article = _create_article(api, token, tag)
    page.route(
        AUTHORS_URL,
        lambda route: route.fulfill(status=500, content_type="application/json", body="{}"),
    )
    # Yazar listesi isteğinin gerçekten 500 aldığından emin olunur.
    with page.expect_response(AUTHORS_URL):
        page.goto(f"/tag/{tag}")
    card = page.locator(".article-preview").filter(has_text=article["title"])
    expect(card).to_be_visible()  # AC-tag-authors-012/1
    _settle(page)
    expect(_section(page)).to_have_count(0)  # AC-tag-authors-012/2


# Dar ekran


def test_long_username_does_not_overflow(page, api, record_property):
    record_property("wi", "AC-tag-authors-013")
    tag = _unique("t")
    username = f"u{uuid.uuid4().hex}".ljust(80, "x")
    token = _register_named(api, username)
    _create_article(api, token, tag)
    page.set_viewport_size(PHONE)
    page.goto(f"/tag/{tag}")
    expect(_author_link(page, username)).to_be_visible()  # AC-tag-authors-013/1
    _settle(page)
    assert page.evaluate("() => document.documentElement.scrollWidth") <= PHONE["width"]  # AC-tag-authors-013/2
