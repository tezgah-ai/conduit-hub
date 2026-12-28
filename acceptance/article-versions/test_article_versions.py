"""article-versions capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve başlıklar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from playwright.sync_api import expect

PASSWORD = "jakejake"
DELETED_PATH = "/api/user/deleted-articles"
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
ARTICLE_FORBIDDEN = {"errors": {"article": ["forbidden"]}}
VERSION_NOT_FOUND = {"errors": {"version": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}

istanbul = pytest.mark.browser_context_args(timezone_id="Europe/Istanbul")
ISTANBUL_TIME = timezone(timedelta(hours=3))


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
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _author_with_article(api, **overrides):
    """-> (yazarın token'ı, makalesi)."""
    token = _register(api)
    return token, _create_article(api, token, **overrides)


def _update(api, token, slug, **fields):
    """Ön koşul: güncelleme 200 döner -> makale."""
    status, body = api.put(f"/api/articles/{slug}", {"article": fields}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _versions_path(slug):
    return f"/api/articles/{slug}/versions"


def _version_path(slug, version_id):
    return f"{_versions_path(slug)}/{version_id}"


def _restore_path(slug, version_id):
    return f"{_version_path(slug, version_id)}/restore"


def _versions(api, token, slug):
    """Ön koşul: sürüm listesi 200 döner -> gövde."""
    status, body = api.get(_versions_path(slug), token=token)
    assert status == 200, f"sürüm listesi alınamadı ({status}, {body})"
    return body


def _version(api, token, slug, version_id):
    status, body = api.get(_version_path(slug, version_id), token=token)
    assert status == 200, f"sürüm okunamadı ({status}, {body})"
    return body["version"]


def _restore(api, token, slug, version_id):
    """Ön koşul: geri dönüş 200 döner -> makale."""
    status, body = api.post(_restore_path(slug, version_id), token=token)
    assert status == 200, f"sürüme dönülemedi ({status}, {body})"
    return body["article"]


def _article(api, slug, token=None):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"makale okunamadı ({status}, {body})"
    return body["article"]


def _delete(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _updated_once(api, **overrides):
    """Gövdesi bir kez değiştirilmiş makale -> (token, slug, sürüm id'si)."""
    token, article = _author_with_article(api, **overrides)
    slug = _update(api, token, article["slug"], body=_unique("yeni"))["slug"]
    return token, slug, _versions(api, token, slug)["versions"][0]["id"]


def _call_all(api, slug, version_id, token=None):
    """Sürüm listesi, sürüm okuma ve `restore` istekleri."""
    return [
        api.get(_versions_path(slug), token=token),
        api.get(_version_path(slug, version_id), token=token),
        api.post(_restore_path(slug, version_id), token=token),
    ]


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _open_as(page, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()


def _choose_versions_in_menu(page):
    page.get_by_role("button", name="Diğer işlemler").click()
    page.get_by_text("Eski Sürümler", exact=True).click()


def _items(page):
    return page.locator(".version-list .version-item")


def _content(page):
    return page.locator(".version-content")


def _restore_button(page):
    return page.get_by_role("button", name="Bu Sürüme Dön", exact=True)


def _open_first_version(page):
    expect(_items(page).first).to_be_visible()
    _items(page).first.click()


# Kaydederken önceki sürüm saklanır


def test_update_keeps_previous_state(api, record_property):
    record_property("wi", "AC-article-versions-001")
    token, article = _author_with_article(api, tagList=["a", "b"])
    slug = _update(api, token, article["slug"], body=_unique("yeni"))["slug"]
    status, body = api.get(_versions_path(slug), token=token)
    assert status == 200  # AC-article-versions-001/1
    assert body["versionsCount"] == 1  # AC-article-versions-001/2
    first = body["versions"][0]
    assert _instant(first["savedAt"]) == _instant(article["updatedAt"])  # AC-article-versions-001/3
    assert first["title"] == article["title"]  # AC-article-versions-001/4
    assert type(first.get("id")) is int  # AC-article-versions-001/5


def test_versions_are_newest_first(api, record_property):
    record_property("wi", "AC-article-versions-002")
    suffix = _unique("ek")
    token, article = _author_with_article(api, title=f"Bir {suffix}")
    slug = _update(api, token, article["slug"], title=f"İki {suffix}")["slug"]
    slug = _update(api, token, slug, title=f"Üç {suffix}")["slug"]
    body = _versions(api, token, slug)
    assert body["versionsCount"] == 2  # AC-article-versions-002/1
    assert [v["title"] for v in body["versions"]] == [f"İki {suffix}", f"Bir {suffix}"]  # AC-article-versions-002/2


def test_unchanged_content_creates_no_version(api, record_property):
    record_property("wi", "AC-article-versions-003")
    token, draft = _author_with_article(api, draft=True, tagList=[_unique("t")])
    same = {field: draft[field] for field in ("title", "description", "body", "tagList")}
    path = f"/api/articles/{draft['slug']}"
    statuses = [
        api.put(path, {"article": fields}, token=token)[0]
        for fields in (same, {"series": "Dersler"}, {"draft": False})
    ]
    assert statuses == [200, 200, 200]  # AC-article-versions-003/1
    _, body = api.get(_versions_path(draft["slug"]), token=token)
    assert body == {"versions": [], "versionsCount": 0}  # AC-article-versions-003/2


def test_rejected_update_creates_no_version(api, record_property):
    record_property("wi", "AC-article-versions-004")
    token, article = _author_with_article(api)
    status, _body = api.put(f"/api/articles/{article['slug']}", {"article": {"body": "yeni", "title": ""}}, token=token)
    assert status == 422  # AC-article-versions-004/1
    _, body = api.get(_versions_path(article["slug"]), token=token)
    assert body.get("versionsCount") == 0  # AC-article-versions-004/2


def test_draft_keeps_previous_state(api, record_property):
    record_property("wi", "AC-article-versions-005")
    token, draft = _author_with_article(api, draft=True)
    slug = _update(api, token, draft["slug"], body=_unique("yeni"))["slug"]
    _, body = api.get(_versions_path(slug), token=token)
    assert body.get("versionsCount") == 1  # AC-article-versions-005/1


# Eski bir sürümü okuma


def test_version_content(api, record_property):
    record_property("wi", "AC-article-versions-006")
    token, article = _author_with_article(api, tagList=["a", "b"])
    slug = _update(
        api,
        token,
        article["slug"],
        title=_unique("Yeni"),
        description=_unique("aciklama"),
        body=_unique("govde"),
        tagList=[_unique("t")],
    )["slug"]
    version_id = _versions(api, token, slug)["versions"][0]["id"]
    status, body = api.get(_version_path(slug, version_id), token=token)
    assert status == 200  # AC-article-versions-006/1
    fields = ("title", "description", "body")
    assert {f: body["version"][f] for f in fields} == {f: article[f] for f in fields}  # AC-article-versions-006/2
    assert body["version"]["tagList"] == ["a", "b"]  # AC-article-versions-006/3


def test_version_of_another_article(api, record_property):
    record_property("wi", "AC-article-versions-007")
    token, first = _author_with_article(api)
    second = _create_article(api, token)
    first_slug = _update(api, token, first["slug"], body=_unique("yeni"))["slug"]
    second_slug = _update(api, token, second["slug"], body=_unique("yeni"))["slug"]
    other_id = _versions(api, token, second_slug)["versions"][0]["id"]
    responses = [
        api.get(_version_path(first_slug, version_id), token=token)
        for version_id in (other_id, "abc", "999999999999999999999")
    ]
    assert [status for status, _ in responses] == [404, 404, 404]  # AC-article-versions-007/1
    assert [body for _, body in responses] == [VERSION_NOT_FOUND] * 3  # AC-article-versions-007/2


# Eski bir sürüme dönme


def test_restore_keeps_current_state(api, record_property):
    record_property("wi", "AC-article-versions-008")
    token, article = _author_with_article(api, body="birinci")
    slug = _update(api, token, article["slug"], body="ikinci")["slug"]
    version_id = _versions(api, token, slug)["versions"][0]["id"]
    status, body = api.post(_restore_path(slug, version_id), token=token)
    assert status == 200  # AC-article-versions-008/1
    assert body["article"]["body"] == "birinci"  # AC-article-versions-008/2
    listed = _versions(api, token, body["article"]["slug"])
    assert listed["versionsCount"] == 2  # AC-article-versions-008/3
    newest = _version(api, token, body["article"]["slug"], listed["versions"][0]["id"])
    assert newest["body"] == "ikinci"  # AC-article-versions-008/4


def test_restore_brings_title_and_slug_back(api, record_property):
    record_property("wi", "AC-article-versions-009")
    token, article = _author_with_article(api, title=_unique("Ilk"))
    renamed = _update(api, token, article["slug"], title=_unique("Ikinci"))
    version_id = _versions(api, token, renamed["slug"])["versions"][0]["id"]
    restored = _restore(api, token, renamed["slug"], version_id)
    assert restored["title"] == article["title"]  # AC-article-versions-009/1
    assert restored["slug"] == article["slug"]  # AC-article-versions-009/2
    assert api.get(f"/api/articles/{renamed['slug']}")[0] == 200  # AC-article-versions-009/3


def test_restore_keeps_publication_and_series(api, record_property):
    record_property("wi", "AC-article-versions-010")
    token, draft = _author_with_article(api, draft=True, body="eski govde")
    slug = _update(api, token, draft["slug"], body="yeni govde")["slug"]
    _update(api, token, slug, draft=False)
    before = _update(api, token, slug, series="Dersler")
    version_id = _versions(api, token, slug)["versions"][0]["id"]
    restored = _restore(api, token, slug, version_id)
    assert restored["draft"] is False  # AC-article-versions-010/1
    assert restored["series"] == "Dersler"  # AC-article-versions-010/2
    assert restored["createdAt"] == before["createdAt"]  # AC-article-versions-010/3


def test_restore_same_version_twice(api, record_property):
    record_property("wi", "AC-article-versions-011")
    token, slug, version_id = _updated_once(api)
    first = _restore(api, token, slug, version_id)
    count = _versions(api, token, slug)["versionsCount"]
    status, body = api.post(_restore_path(slug, version_id), token=token)
    assert status == 200  # AC-article-versions-011/1
    assert body["article"]["updatedAt"] == first["updatedAt"]  # AC-article-versions-011/2
    assert _versions(api, token, slug)["versionsCount"] == count  # AC-article-versions-011/3


# Sürümler yalnızca yazara açıktır


def test_versions_require_token(api, record_property):
    record_property("wi", "AC-article-versions-012")
    _, slug, version_id = _updated_once(api)
    responses = _call_all(api, slug, version_id)
    assert [status for status, _ in responses] == [401, 401, 401]  # AC-article-versions-012/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 3  # AC-article-versions-012/2


def test_versions_are_forbidden_to_others(api, record_property):
    record_property("wi", "AC-article-versions-013")
    token, article = _author_with_article(api)
    updated = _update(api, token, article["slug"], body=_unique("yeni"))
    slug = updated["slug"]
    version_id = _versions(api, token, slug)["versions"][0]["id"]
    responses = _call_all(api, slug, version_id, token=_register(api))
    assert [status for status, _ in responses] == [403, 403, 403]  # AC-article-versions-013/1
    assert [body for _, body in responses] == [ARTICLE_FORBIDDEN] * 3  # AC-article-versions-013/2
    assert _article(api, slug)["body"] == updated["body"]  # AC-article-versions-013/3


def test_versions_of_others_draft_are_not_found(api, record_property):
    record_property("wi", "AC-article-versions-014")
    _, slug, _version_id = _updated_once(api, draft=True)
    status, body = api.get(_versions_path(slug), token=_register(api))
    assert status == 404  # AC-article-versions-014/1
    assert body == ARTICLE_NOT_FOUND  # AC-article-versions-014/2


# Silinen makalenin sürümleri


def test_versions_follow_delete_and_restore(api, record_property):
    record_property("wi", "AC-article-versions-015")
    token, article = _author_with_article(api)
    slug = _update(api, token, article["slug"], body=_unique("yeni"))["slug"]
    _delete(api, token, slug)
    first_status, _body = api.get(_versions_path(slug), token=token)
    status, body = api.post(f"{DELETED_PATH}/{slug}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    _, listed = api.get(_versions_path(slug), token=token)
    assert first_status == 404  # AC-article-versions-015/1
    assert listed.get("versionsCount") == 1  # AC-article-versions-015/2


# Web'de sürüm listesi ve okuma


@istanbul
def test_version_list_from_menu(page, api, base_url, record_property):
    record_property("wi", "AC-article-versions-016")
    first_title, second_title = _unique("Bir"), _unique("Iki")
    token, article = _author_with_article(api, title=first_title)
    slug = _update(api, token, article["slug"], title=second_title)["slug"]
    slug = _update(api, token, slug, title=_unique("Uc"))["slug"]
    _open_as(page, token, f"/article/{slug}")
    _choose_versions_in_menu(page)
    expect(page).to_have_url(_url(base_url, f"/article/{slug}/versions"))  # AC-article-versions-016/1
    # Liste verilen `to_have_text` öğe sayısını (tam iki) ve sırayı birlikte doğrular.
    titles = [re.compile(re.escape(title)) for title in (second_title, first_title)]
    expect(_items(page)).to_have_text(titles)  # AC-article-versions-016/2
    times = page.locator(".version-list .version-item time")
    expect(times).to_have_count(2)
    saved = [_instant(v["savedAt"]) for v in _versions(api, token, slug)["versions"]]
    shown = [_instant(value) for value in times.evaluate_all("els => els.map(e => e.getAttribute('datetime'))")]
    assert shown == saved  # AC-article-versions-016/3
    local = [moment.astimezone(ISTANBUL_TIME) for moment in saved]
    texts = times.all_inner_texts()
    assert all(f"{m:%Y}" in text and f"{m:%H:%M}" in text for m, text in zip(local, texts)), texts  # AC-article-versions-016/4


def test_open_and_read_version(page, api, record_property):
    record_property("wi", "AC-article-versions-017")
    old = {
        "title": _unique("Eski"),
        "description": _unique("aciklama"),
        "body": "## Ara başlık\n\n<b>ham</b>",
        "tagList": [_unique("t"), _unique("t")],
    }
    token, article = _author_with_article(api, **old)
    slug = _update(
        api,
        token,
        article["slug"],
        title=_unique("Yeni"),
        description=_unique("yeni-aciklama"),
        body="yeni govde",
        tagList=[_unique("y")],
    )["slug"]
    _open_as(page, token, f"/article/{slug}/versions")
    _open_first_version(page)
    content = _content(page)
    expect(content.locator("h2").filter(has_text=_exact("Ara başlık"))).to_be_visible()  # AC-article-versions-017/1
    expect(content.get_by_text("<b>ham</b>")).to_be_visible()  # AC-article-versions-017/2
    text = content.inner_text()
    assert all(value in text for value in (old["title"], old["description"], *old["tagList"])), text  # AC-article-versions-017/3


def test_article_without_versions(page, api, record_property):
    record_property("wi", "AC-article-versions-018")
    token, draft = _author_with_article(api, draft=True)
    _open_as(page, token, f"/article/{draft['slug']}")
    _choose_versions_in_menu(page)
    expect(page.get_by_text("Henüz eski sürüm yok")).to_be_visible()  # AC-article-versions-018/1


def test_version_page_redirects_non_authors(page, api, base_url, record_property):
    record_property("wi", "AC-article-versions-019")
    _, slug, _version_id = _updated_once(api)
    path = f"/article/{slug}/versions"
    # Önce oturumsuz ziyaretçi (boş localStorage), sonra yazar olmayan oturumlu kullanıcı.
    page.goto(path)
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-article-versions-019/2
    _open_as(page, _register(api), path)
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-article-versions-019/1


def test_reading_version_on_phone(page, api, record_property):
    record_property("wi", "AC-article-versions-020")
    page.set_viewport_size({"width": 360, "height": 740})
    word = "a" * 200
    token, article = _author_with_article(api, body=word)
    slug = _update(api, token, article["slug"], body="kisa govde")["slug"]
    _open_as(page, token, f"/article/{slug}/versions")
    _open_first_version(page)
    expect(_content(page)).to_contain_text(word)
    assert page.evaluate("document.documentElement.scrollWidth") <= 360  # AC-article-versions-020/1


# Web'de eski sürüme dönme


def test_restore_from_version_page(page, api, base_url, record_property):
    record_property("wi", "AC-article-versions-021")
    kept, removed = _unique("kalan"), _unique("silinen")
    token, article = _author_with_article(api, body=f"{kept}\n\n{removed}")
    slug = _update(api, token, article["slug"], body=kept)["slug"]
    _open_as(page, token, f"/article/{slug}/versions")
    _open_first_version(page)
    _restore_button(page).click()
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-article-versions-021/1
    expect(page.locator(".article-content")).to_contain_text(removed)  # AC-article-versions-021/2


def test_restore_failure(page, api, base_url, record_property):
    record_property("wi", "AC-article-versions-022")
    token, slug, _version_id = _updated_once(api)
    _open_as(page, token, f"/article/{slug}/versions")
    _open_first_version(page)
    expect(_restore_button(page)).to_be_visible()
    _delete(api, token, slug)
    _restore_button(page).click()
    error = page.locator(".error-messages li").filter(has_text=_exact("İstek tamamlanamadı"))
    expect(error).to_be_visible()  # AC-article-versions-022/1
    expect(page).to_have_url(_url(base_url, f"/article/{slug}/versions"))  # AC-article-versions-022/2


# Dönüş butonu etiketlerden ayrı satırda


def test_restore_button_is_below_tags(page, api, record_property):
    record_property("wi", "AC-article-versions-023")
    tags = ["a", "b"]
    token, slug, _version_id = _updated_once(api, tagList=tags)
    _open_as(page, token, f"/article/{slug}/versions")
    gaps = {}
    for width, height in ((1280, 800), (360, 740)):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(f"/article/{slug}/versions")
        _open_first_version(page)
        expect(_restore_button(page)).to_be_visible()
        pills = [_content(page).get_by_text(tag, exact=True) for tag in tags]
        for pill in pills:
            expect(pill).to_be_visible()
        boxes = [pill.bounding_box() for pill in pills]
        lowest_bottom = max(box["y"] + box["height"] for box in boxes)
        gaps[width] = _restore_button(page).bounding_box()["y"] - lowest_bottom
    # Kayan nokta yuvarlama farkı tam 8 px'lik boşluğu düşürmesin.
    assert all(round(gap, 2) >= 8 for gap in gaps.values()), gaps  # AC-article-versions-023/1
