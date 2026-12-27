"""scheduled-publishing capability acceptance test'leri (black-box).

Kullanıcılar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from playwright.sync_api import expect

PASSWORD = "jakejake"
PUBLISH_AT_INVALID = {"errors": {"publishAt": ["is invalid"]}}
# Sabit ileri zaman: `Europe/Istanbul` saatiyle 15:30'dur.
FAR_UTC = "2099-01-15T12:30:00Z"
FAR_LOCAL = "2099-01-15T15:30"
FAR_LABEL = "Zamanlandı: 2099-01-15 15:30"
SOON_SECONDS = 8
CLOCK_SKEW = timedelta(seconds=60)

istanbul = pytest.mark.browser_context_args(timezone_id="Europe/Istanbul")


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _follow(api, author, token):
    status, body = api.post(f"/api/profiles/{author}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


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
    status, body = _post_article(api, token, _fields(**overrides))
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_draft(api, token, **overrides):
    article = _create_article(api, token, draft=True, **overrides)
    assert article.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({article})"
    return article


def _create_scheduled(api, token, publish_at=FAR_UTC, **overrides):
    article = _create_article(api, token, publishAt=publish_at, **overrides)
    assert article.get("draft") is True, f"ön koşul: zamanlanmış makale taslak olmalı ({article})"
    assert _instant(article.get("publishAt")) == _instant(publish_at), f"ön koşul: makale zamanlanmadı ({article})"
    return article


def _path(slug):
    return f"/api/articles/{slug}"


def _put(api, slug, token, fields):
    return api.put(_path(slug), {"article": fields}, token=token)


def _get_ok(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _read(api, slug, token=None):
    return _get_ok(api, _path(slug), token)["article"]


def _titles(articles):
    return [article["title"] for article in articles]


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse `None`."""
    if not isinstance(value, str):
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _utc_text(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _future(**delta):
    """Şimdiden `delta` kadar sonrası, saniye hassasiyetinde UTC metni."""
    return _utc_text(datetime.now(timezone.utc).replace(microsecond=0) + timedelta(**delta))


def _wait_past(publish_at):
    remaining = (_instant(publish_at) - datetime.now(timezone.utc)).total_seconds()
    time.sleep(max(remaining, 0) + 2)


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


def _fill_new_article(page, token):
    """`/editor` sayfasını açıp zorunlu alanları doldurur."""
    fields = _fields()
    _open_new_editor(page, token)
    page.fill('input[name="title"]', fields["title"])
    page.fill('input[name="description"]', fields["description"])
    page.fill('textarea[name="body"]', fields["body"])


def _publish_at_input(page):
    return page.locator('input[name="publishAt"]')


def _schedule_button(page):
    return page.get_by_role("button", name="Makaleyi Zamanla")


def _publish_button(page):
    return page.get_by_role("button", name="Makaleyi Yayımla")


def _save_draft_button(page):
    return page.get_by_role("button", name="Taslak Kaydet")


def _fill_publish_at(page, value):
    field = _publish_at_input(page)
    expect(field).to_be_visible()
    field.fill(value)


def _click(button):
    expect(button).to_be_visible()
    button.click()


def _click_and_wait_update(page, button, slug):
    """Düğmeye basar ve makalenin `PUT` cevabını bekler."""
    expect(button).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith(_path(slug)) and r.request.method == "PUT") as info:
        button.click()
    response = info.value
    assert response.status == 200, f"makale güncellenemedi ({response.status})"


def _publish_at_error(page):
    return page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*Yayın zamanı geçersiz\s*$"))


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


# Makaleyi zamanlama


def test_create_scheduled_article(api, record_property):
    record_property("wi", "AC-scheduled-publishing-001")
    _, token = _register(api)
    status, body = _post_article(api, token, _fields(publishAt="2099-01-15T15:30:00+03:00"))
    assert status == 201  # AC-scheduled-publishing-001/1
    assert body["article"].get("draft") is True  # AC-scheduled-publishing-001/2
    assert body["article"].get("publishAt") == "2099-01-15T12:30:00Z"  # AC-scheduled-publishing-001/3


def test_schedule_with_draft_true(api, record_property):
    record_property("wi", "AC-scheduled-publishing-002")
    _, token = _register(api)
    publish_at = _future(days=30)
    status, body = _post_article(api, token, _fields(draft=True, publishAt=publish_at))
    assert status == 201  # AC-scheduled-publishing-002/1
    assert body["article"].get("draft") is True  # AC-scheduled-publishing-002/2
    assert _instant(body["article"].get("publishAt")) == _instant(publish_at)  # AC-scheduled-publishing-002/3


def test_schedule_existing_draft(api, record_property):
    record_property("wi", "AC-scheduled-publishing-003")
    _, token = _register(api)
    draft = _create_draft(api, token)
    publish_at = _future(days=30)
    status, body = _put(api, draft["slug"], token, {"publishAt": publish_at})
    assert status == 200  # AC-scheduled-publishing-003/1
    assert body["article"].get("draft") is True  # AC-scheduled-publishing-003/2
    assert _instant(body["article"].get("publishAt")) == _instant(publish_at)  # AC-scheduled-publishing-003/3


def test_publish_at_is_null_when_not_scheduled(api, record_property):
    record_property("wi", "AC-scheduled-publishing-004")
    username, token = _register(api)
    draft = _create_article(api, token, draft=True)
    published = _create_article(api, token, publishAt=None)
    listed = _get_ok(api, f"/api/articles?author={username}")["articles"][0]
    assert [("publishAt" in a, a.get("publishAt")) for a in (draft, published)] == [(True, None)] * 2  # AC-scheduled-publishing-004/1
    assert published.get("draft") is False  # AC-scheduled-publishing-004/2
    assert ("publishAt" in listed, listed.get("publishAt")) == (True, None)  # AC-scheduled-publishing-004/3


# Geçersiz yayın zamanı


def test_invalid_publish_at_values(api, record_property):
    record_property("wi", "AC-scheduled-publishing-005")
    _, token = _register(api)
    values = ("2020-01-01T00:00:00Z", "2099-01-01T10:00:00", "2099-01-01", "yarın", "", 5)
    responses = [_post_article(api, token, _fields(publishAt=value)) for value in values]
    assert [status for status, _ in responses] == [422] * len(values)  # AC-scheduled-publishing-005/1
    assert [body for _, body in responses] == [PUBLISH_AT_INVALID] * len(values)  # AC-scheduled-publishing-005/2
    assert _get_ok(api, "/api/articles/drafts", token)["articlesCount"] == 0  # AC-scheduled-publishing-005/3


def test_publish_at_with_draft_false(api, record_property):
    record_property("wi", "AC-scheduled-publishing-006")
    _, token = _register(api)
    draft = _create_draft(api, token)
    status, body = _put(api, draft["slug"], token, {"draft": False, "publishAt": _future(days=30)})
    assert status == 422  # AC-scheduled-publishing-006/1
    assert body == PUBLISH_AT_INVALID  # AC-scheduled-publishing-006/2
    after = _read(api, draft["slug"], token)
    assert after.get("draft") is True  # AC-scheduled-publishing-006/3
    assert ("publishAt" in after, after.get("publishAt")) == (True, None)  # AC-scheduled-publishing-006/4


def test_publish_at_on_published_article(api, record_property):
    record_property("wi", "AC-scheduled-publishing-007")
    _, token = _register(api)
    before = _create_article(api, token)
    status, body = _put(api, before["slug"], token, {"body": "yeni", "publishAt": _future(days=30)})
    assert status == 422  # AC-scheduled-publishing-007/1
    assert body == PUBLISH_AT_INVALID  # AC-scheduled-publishing-007/2
    assert _read(api, before["slug"])["body"] == before["body"]  # AC-scheduled-publishing-007/3


def test_publish_at_null_on_published_article(api, record_property):
    record_property("wi", "AC-scheduled-publishing-008")
    _, token = _register(api)
    before = _create_article(api, token)
    # Kontrol adımı: `publishAt` tanınmadan alan yok sayılır ve aşağıdaki satırlar boş yere geçerdi.
    assert "publishAt" in before, f"ön koşul: makale `publishAt` alanını taşımalı ({before})"
    time.sleep(1.1)  # `createdAt` yanlışlıkla yenilenirse fark görünsün
    status, body = _put(api, before["slug"], token, {"publishAt": None})
    assert status == 200  # AC-scheduled-publishing-008/1
    assert body["article"].get("draft") is False  # AC-scheduled-publishing-008/2
    assert body["article"]["createdAt"] == before["createdAt"]  # AC-scheduled-publishing-008/3


# Zamanı gelmemiş makale taslaktır


def test_scheduled_article_is_hidden_from_others(api, record_property):
    record_property("wi", "AC-scheduled-publishing-009")
    tag = _unique("t")
    author, author_token = _register(api)
    _, token = _register(api)
    _follow(api, author, token)
    article = _create_scheduled(api, author_token, tagList=[tag])
    status, _body = api.get(_path(article["slug"]), token=token)
    listed = _get_ok(api, f"/api/articles?author={author}", token)
    feed = _get_ok(api, "/api/articles/feed", token)
    tags = _get_ok(api, "/api/tags", token)["tags"]
    assert status == 404  # AC-scheduled-publishing-009/1
    assert listed["articlesCount"] == 0  # AC-scheduled-publishing-009/2
    assert feed["articlesCount"] == 0  # AC-scheduled-publishing-009/3
    assert tag not in tags  # AC-scheduled-publishing-009/4


def test_author_sees_scheduled_article_in_drafts(api, record_property):
    record_property("wi", "AC-scheduled-publishing-010")
    _, token = _register(api)
    publish_at = _future(days=30)
    _create_scheduled(api, token, publish_at)
    first = _get_ok(api, "/api/articles/drafts", token)["articles"][0]
    assert first.get("draft") is True  # AC-scheduled-publishing-010/1
    assert _instant(first.get("publishAt")) == _instant(publish_at)  # AC-scheduled-publishing-010/2


# Zamanı gelince yayımlama


def test_due_article_is_visible_to_everyone(api, record_property):
    record_property("wi", "AC-scheduled-publishing-011")
    _, token = _register(api)
    publish_at = _future(seconds=SOON_SECONDS)
    scheduled = _create_scheduled(api, token, publish_at)
    _wait_past(publish_at)
    status, body = api.get(_path(scheduled["slug"]))
    assert status == 200  # AC-scheduled-publishing-011/1
    article = body["article"]
    assert article.get("draft") is False  # AC-scheduled-publishing-011/2
    assert ("publishAt" in article, article.get("publishAt")) == (True, None)  # AC-scheduled-publishing-011/3
    assert _instant(article["createdAt"]) == _instant(publish_at)  # AC-scheduled-publishing-011/4
    assert _instant(article["updatedAt"]) == _instant(publish_at)  # AC-scheduled-publishing-011/5


def test_due_article_is_ordered_by_publish_time(api, record_property):
    record_property("wi", "AC-scheduled-publishing-012")
    author, author_token = _register(api)
    _, token = _register(api)
    _follow(api, author, token)
    publish_at = _future(seconds=SOON_SECONDS)
    _create_scheduled(api, author_token, publish_at, title="A")
    _create_article(api, author_token, title="B")
    assert datetime.now(timezone.utc) < _instant(publish_at), "ön koşul: `B` yayın zamanından önce yayımlanmalı"
    _wait_past(publish_at)
    listed = _get_ok(api, f"/api/articles?author={author}", token)
    feed = _get_ok(api, "/api/articles/feed", token)
    assert _titles(listed["articles"]) == ["A", "B"]  # AC-scheduled-publishing-012/1
    assert _titles(feed["articles"]) == ["A", "B"]  # AC-scheduled-publishing-012/2


def test_due_article_behaves_as_published(api, record_property):
    record_property("wi", "AC-scheduled-publishing-013")
    tag = _unique("t")
    _, author_token = _register(api)
    _, token = _register(api)
    publish_at = _future(seconds=SOON_SECONDS)
    article = _create_scheduled(api, author_token, publish_at, tagList=[tag])
    _wait_past(publish_at)
    status, _body = api.post(f"{_path(article['slug'])}/favorite", token=token)
    drafts = _get_ok(api, "/api/articles/drafts", author_token)["articles"]
    tags = _get_ok(api, "/api/tags")["tags"]
    assert status == 200  # AC-scheduled-publishing-013/1
    assert article["slug"] not in [draft["slug"] for draft in drafts]  # AC-scheduled-publishing-013/2
    assert tag in tags  # AC-scheduled-publishing-013/3


# Zamanlamayı değiştirme ve iptal


def test_change_publish_time(api, record_property):
    record_property("wi", "AC-scheduled-publishing-014")
    _, token = _register(api)
    article = _create_scheduled(api, token, _future(days=30))
    publish_at = _future(days=60)
    status, body = _put(api, article["slug"], token, {"publishAt": publish_at})
    assert status == 200  # AC-scheduled-publishing-014/1
    assert _instant(body["article"].get("publishAt")) == _instant(publish_at)  # AC-scheduled-publishing-014/2
    assert body["article"].get("draft") is True  # AC-scheduled-publishing-014/3


def test_cancel_schedule(api, record_property):
    record_property("wi", "AC-scheduled-publishing-015")
    _, token = _register(api)
    publish_at = _future(seconds=SOON_SECONDS)
    article = _create_scheduled(api, token, publish_at)
    status, body = _put(api, article["slug"], token, {"publishAt": None})
    assert status == 200  # AC-scheduled-publishing-015/1
    updated = body["article"]
    assert ("publishAt" in updated, updated.get("publishAt")) == (True, None)  # AC-scheduled-publishing-015/2
    _wait_past(publish_at)
    assert api.get(_path(article["slug"]))[0] == 404  # AC-scheduled-publishing-015/3


def test_publish_scheduled_article_now(api, record_property):
    record_property("wi", "AC-scheduled-publishing-016")
    _, token = _register(api)
    publish_at = _future(days=30)
    article = _create_scheduled(api, token, publish_at)
    sent = datetime.now(timezone.utc)
    status, body = _put(api, article["slug"], token, {"draft": False})
    received = datetime.now(timezone.utc)
    assert status == 200  # AC-scheduled-publishing-016/1
    updated = body["article"]
    assert updated.get("draft") is False  # AC-scheduled-publishing-016/2
    assert ("publishAt" in updated, updated.get("publishAt")) == (True, None)  # AC-scheduled-publishing-016/3
    assert sent - CLOCK_SKEW <= _instant(updated["createdAt"]) <= received + CLOCK_SKEW < _instant(publish_at)  # AC-scheduled-publishing-016/4


def test_updating_other_field_keeps_schedule(api, record_property):
    record_property("wi", "AC-scheduled-publishing-017")
    _, token = _register(api)
    article = _create_scheduled(api, token, _future(days=30))
    status, body = _put(api, article["slug"], token, {"body": "yeni gövde", "draft": True})
    assert status == 200  # AC-scheduled-publishing-017/1
    assert body["article"].get("publishAt") == article["publishAt"]  # AC-scheduled-publishing-017/2


# Editor'den zamanlama


@istanbul
def test_schedule_from_editor(page, api, base_url, record_property):
    record_property("wi", "AC-scheduled-publishing-018")
    _, token = _register(api)
    _fill_new_article(page, token)
    _fill_publish_at(page, FAR_LOCAL)
    expect(_schedule_button(page)).to_be_visible()
    with page.expect_response(lambda r: r.url.endswith("/api/articles") and r.request.method == "POST") as info:
        _schedule_button(page).click()
    response = info.value
    assert response.status == 201, f"makale zamanlanamadı ({response.status})"
    slug = response.json()["article"]["slug"]
    expect(page).to_have_url(_url(base_url, f"/article/{slug}"))  # AC-scheduled-publishing-018/1
    assert _read(api, slug, token).get("publishAt") == FAR_UTC  # AC-scheduled-publishing-018/2
    assert api.get(_path(slug))[0] == 404  # AC-scheduled-publishing-018/3


def test_schedule_with_empty_time(page, api, base_url, record_property):
    record_property("wi", "AC-scheduled-publishing-019")
    _, token = _register(api)
    _fill_new_article(page, token)
    expect(_publish_at_input(page)).to_have_value("")
    _click(_schedule_button(page))
    expect(_publish_at_error(page)).to_be_visible()  # AC-scheduled-publishing-019/1
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-scheduled-publishing-019/2


def test_schedule_with_past_time(page, api, base_url, record_property):
    record_property("wi", "AC-scheduled-publishing-020")
    _, token = _register(api)
    _fill_new_article(page, token)
    _fill_publish_at(page, "2020-01-01T10:00")
    _click(_schedule_button(page))
    expect(_publish_at_error(page)).to_be_visible()  # AC-scheduled-publishing-020/1
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-scheduled-publishing-020/2


# Editor'de zamanlanmış makaleyi düzenleme


@istanbul
def test_edit_scheduled_article(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-021")
    _, token = _register(api)
    article = _create_scheduled(api, token)
    _open_edit_editor(page, token, article)
    expect(_publish_at_input(page)).to_have_value(FAR_LOCAL)  # AC-scheduled-publishing-021/1
    page.fill('textarea[name="body"]', "Düzenlenmiş gövde")
    _click_and_wait_update(page, _save_draft_button(page), article["slug"])
    assert _read(api, article["slug"], token).get("publishAt") == FAR_UTC  # AC-scheduled-publishing-021/2


def test_cancel_schedule_from_editor(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-022")
    _, token = _register(api)
    article = _create_scheduled(api, token)
    _open_edit_editor(page, token, article)
    # Kontrol adımı: alan dolu açılmadan boşaltmanın anlamı yoktur.
    expect(_publish_at_input(page)).not_to_have_value("")
    _publish_at_input(page).fill("")
    _click_and_wait_update(page, _save_draft_button(page), article["slug"])
    after = _read(api, article["slug"], token)
    assert ("publishAt" in after, after.get("publishAt")) == (True, None)  # AC-scheduled-publishing-022/1
    assert after.get("draft") is True  # AC-scheduled-publishing-022/2


def test_publish_scheduled_article_from_editor(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-023")
    _, token = _register(api)
    article = _create_scheduled(api, token)
    _open_edit_editor(page, token, article)
    _click_and_wait_update(page, _publish_button(page), article["slug"])
    after = _read(api, article["slug"])
    assert after.get("draft") is False  # AC-scheduled-publishing-023/1
    assert ("publishAt" in after, after.get("publishAt")) == (True, None)  # AC-scheduled-publishing-023/2


# Editor'de zamanlama alanı


def test_published_article_editor_has_no_scheduling(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-024")
    _, token = _register(api)
    article = _create_article(api, token)
    # Kontrol adımı: alan ve düğme yeni makalede görünür; yoksa "bulunmaz" satırları boş yere geçerdi.
    _open_new_editor(page, token)
    expect(_publish_at_input(page)).to_be_visible()
    expect(_schedule_button(page)).to_be_visible()
    _open_edit_editor(page, token, article)
    expect(_publish_button(page)).to_be_visible()  # AC-scheduled-publishing-024/1
    expect(_publish_at_input(page)).to_have_count(0)  # AC-scheduled-publishing-024/2
    expect(_schedule_button(page)).to_have_count(0)  # AC-scheduled-publishing-024/3


# Yayın zamanının yazara gösterimi


@istanbul
def test_drafts_tab_shows_publish_time(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-025")
    username, token = _register(api)
    scheduled = _create_scheduled(api, token)
    draft = _create_draft(api, token)
    _open_with_token(page, token, f"/profile/{username}/drafts")
    expect(_card(page, scheduled)).to_contain_text(FAR_LABEL)  # AC-scheduled-publishing-025/1
    expect(_card(page, draft)).to_be_visible()
    expect(_card(page, draft)).not_to_contain_text("Zamanlandı:")  # AC-scheduled-publishing-025/2


@istanbul
def test_article_page_shows_publish_time(page, api, record_property):
    record_property("wi", "AC-scheduled-publishing-026")
    _, token = _register(api)
    article = _create_scheduled(api, token)
    _open_with_token(page, token, f"/article/{article['slug']}")
    expect(page.locator(".article-page").get_by_text(FAR_LABEL).first).to_be_visible()  # AC-scheduled-publishing-026/1
