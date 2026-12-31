"""draft-links capability acceptance test'leri (black-box).

Kullanıcılar, makaleler ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Pano, tarayıcının gerçek Clipboard API'siyle okunur.
"""
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
TOKEN_FORMAT = re.compile(r"[A-Za-z0-9_-]{22,}")
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
ARTICLE_FORBIDDEN = {"errors": {"article": ["forbidden"]}}
DRAFT_INVALID = {"errors": {"draft": ["is invalid"]}}
SHARE_LINK_NOT_FOUND = {"errors": {"shareLink": ["not found"]}}
SOON_SECONDS = 8
# `Favorilerden Çıkar` ile eşleşmez.
FAVORITE_NAME = re.compile(r"Favorilere Ekle")
# Kopyalamadan önce panoya yazılır; böylece panonun gerçekten değiştiği anlaşılır.
SENTINEL = "pano-henuz-degismedi"
NOINDEX_META = 'meta[name="robots"][content*="noindex"]'


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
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


def _share_path(slug):
    return f"/api/articles/{slug}/share-link"


def _read_path(link_token):
    return f"/api/draft-links/{link_token}"


def _create_link(api, token, slug):
    """Paylaşım linki oluşturur -> link token'ı."""
    status, body = api.post(_share_path(slug), token=token)
    assert status == 200, f"ön koşul: paylaşım linki oluşturulamadı ({status}, {body})"
    return body["shareLink"]["token"]


def _author_with_link(api, **overrides):
    """-> (yazar, token, taslak, link token'ı)"""
    username, token, draft = _author_with_draft(api, **overrides)
    return username, token, draft, _create_link(api, token, draft["slug"])


def _update(api, token, slug, fields):
    status, body = api.put(f"/api/articles/{slug}", {"article": fields}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _delete_article(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _shared(api, link_token):
    """200 dönen linkle okuma cevabındaki `article` alanı."""
    status, body = api.get(_read_path(link_token))
    assert status == 200, f"linkle okuma başarısız ({status}, {body})"
    return body["article"]


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _share_url(page, link_token):
    """Sitenin adresi ile `/draft/<token>` yolundan oluşan tam adres."""
    return f"{page.evaluate('() => window.location.origin')}/draft/{link_token}"


def _create_button(page):
    return page.get_by_role("button", name="Paylaşım Linki Oluştur")


def _copy_button(page):
    return page.get_by_role("button", name="Paylaşım Linkini Kopyala")


def _cancel_button(page):
    return page.get_by_role("button", name="Paylaşım Linkini İptal Et")


def _link_field(page):
    return page.get_by_role("textbox", name="Paylaşım linki", exact=True)


def _open_linked_draft_page(page, api):
    """Linkli taslağın sayfasını yazar olarak açar -> link token'ı."""
    username, token, draft, link_token = _author_with_link(api)
    _open_as(page, username, token, f"/article/{draft['slug']}")
    expect(_link_field(page)).to_have_value(_share_url(page, link_token))
    return link_token


def _exact_text(page, text):
    return page.get_by_text(text, exact=True).first


def _clipboard_text(page):
    """Pano değişene kadar en çok 5 saniye bekler ve panodaki metni döndürür."""
    text = SENTINEL
    for _ in range(50):
        text = page.evaluate("() => navigator.clipboard.readText()")
        if text != SENTINEL:
            break
        page.wait_for_timeout(100)
    return text


# Paylaşım linki oluşturma


def test_create_share_link(api, record_property):
    record_property("wi", "AC-draft-links-001")
    _, token, draft = _author_with_draft(api)
    status, body = api.post(_share_path(draft["slug"]), token=token)
    assert status == 200  # AC-draft-links-001/1
    assert TOKEN_FORMAT.fullmatch(body["shareLink"]["token"])  # AC-draft-links-001/2


def test_second_request_returns_same_link(api, record_property):
    record_property("wi", "AC-draft-links-002")
    _, token, draft, link_token = _author_with_link(api)
    posted = api.post(_share_path(draft["slug"]), token=token)[1]
    read = api.get(_share_path(draft["slug"]), token=token)[1]
    assert [body["shareLink"]["token"] for body in (posted, read)] == [link_token] * 2  # AC-draft-links-002/1


def test_draft_without_link(api, record_property):
    record_property("wi", "AC-draft-links-003")
    _, token, draft = _author_with_draft(api)
    status, body = api.get(_share_path(draft["slug"]), token=token)
    assert status == 200  # AC-draft-links-003/1
    assert body == {"shareLink": None}  # AC-draft-links-003/2


# Paylaşım linkini yalnızca yazar yönetir


def test_manage_link_without_session(api, record_property):
    record_property("wi", "AC-draft-links-010")
    _, _, draft = _author_with_draft(api)
    path = _share_path(draft["slug"])
    responses = [api.get(path), api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401] * 3  # AC-draft-links-010/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 3  # AC-draft-links-010/2


def test_other_user_cannot_manage_draft_link(api, record_property):
    record_property("wi", "AC-draft-links-011")
    _, _, draft, link_token = _author_with_link(api)
    _, other_token = _register(api)
    path = _share_path(draft["slug"])
    responses = [
        api.get(path, token=other_token),
        api.post(path, token=other_token),
        api.delete(path, token=other_token),
    ]
    assert [status for status, _ in responses] == [404] * 3  # AC-draft-links-011/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND] * 3  # AC-draft-links-011/2
    assert api.get(_read_path(link_token))[0] == 200  # AC-draft-links-011/3


def test_other_user_on_published_article(api, record_property):
    record_property("wi", "AC-draft-links-012")
    _, token = _register(api)
    article = _create_article(api, token)
    _, other_token = _register(api)
    status, body = api.post(_share_path(article["slug"]), token=other_token)
    assert status == 403  # AC-draft-links-012/1
    assert body == ARTICLE_FORBIDDEN  # AC-draft-links-012/2


def test_no_link_for_published_article(api, record_property):
    record_property("wi", "AC-draft-links-013")
    _, token = _register(api)
    article = _create_article(api, token)
    status, body = api.post(_share_path(article["slug"]), token=token)
    assert status == 422  # AC-draft-links-013/1
    assert body == DRAFT_INVALID  # AC-draft-links-013/2


# Linkle taslak okuma


def test_read_without_session(page, api, record_property):
    record_property("wi", "AC-draft-links-004")
    title, text = _unique("Taslak Yazısı"), _unique("Gövde")
    author, _, _, link_token = _author_with_link(api, title=title, body=text)
    # Cevap header'ı gerektiği için `page.request` kullanılır; `Authorization` header'ı gönderilmez.
    response = page.request.get(_read_path(link_token))
    assert response.status == 200  # AC-draft-links-004/1
    article = response.json()["article"]
    assert (article["title"], article["body"]) == (title, text)  # AC-draft-links-004/2
    assert article["author"]["username"] == author  # AC-draft-links-004/3
    assert article["draft"] is True  # AC-draft-links-004/4
    assert "noindex" in response.headers.get("x-robots-tag", "")  # AC-draft-links-004/5


def test_session_does_not_affect_reading(api, record_property):
    record_property("wi", "AC-draft-links-005")
    _, _, _, link_token = _author_with_link(api)
    _, other_token = _register(api)
    responses = [api.get(_read_path(link_token), token=token) for token in (INVALID_TOKEN, other_token)]
    assert [status for status, _ in responses] == [200, 200]  # AC-draft-links-005/1


def test_link_shows_current_version(api, record_property):
    record_property("wi", "AC-draft-links-006")
    _, token, draft, link_token = _author_with_link(api)
    title, text = _unique("Yeni Başlık"), _unique("Yeni gövde")
    _update(api, token, draft["slug"], {"title": title, "body": text})
    article = _shared(api, link_token)
    assert article["title"] == title  # AC-draft-links-006/1
    assert article["body"] == text  # AC-draft-links-006/2


# Paylaşılan taslakta yazı kimliği


def test_article_id_is_stable_across_publishing(api, record_property):
    record_property("wi", "AC-draft-links-030")
    _, token, draft, link_token = _author_with_link(api)
    assert isinstance(draft.get("id"), int), f"ön koşul: oluşturma cevabında `id` yok ({draft})"
    before = _shared(api, link_token)
    _update(api, token, draft["slug"], {"draft": False})
    after = _shared(api, link_token)
    assert before.get("id") == draft["id"]  # AC-draft-links-030/1
    assert after.get("id") == draft["id"]  # AC-draft-links-030/2


# Paylaşım linkini iptal etme


def test_cancel_link(api, record_property):
    record_property("wi", "AC-draft-links-007")
    _, token, draft, link_token = _author_with_link(api)
    statuses = [api.delete(_share_path(draft["slug"]), token=token)[0] for _ in range(2)]
    assert statuses == [204, 204]  # AC-draft-links-007/1
    assert api.get(_read_path(link_token)) == (404, SHARE_LINK_NOT_FOUND)  # AC-draft-links-007/2


def test_new_link_after_cancel(api, record_property):
    record_property("wi", "AC-draft-links-008")
    _, token, draft, old_token = _author_with_link(api)
    status, body = api.delete(_share_path(draft["slug"]), token=token)
    assert status == 204, f"ön koşul: link iptal edilemedi ({status}, {body})"
    new_token = _create_link(api, token, draft["slug"])
    assert new_token != old_token  # AC-draft-links-008/1
    assert api.get(_read_path(old_token))[0] == 404  # AC-draft-links-008/2


def test_unknown_token(api, record_property):
    record_property("wi", "AC-draft-links-009")
    responses = [api.get(_read_path(value)) for value in (uuid.uuid4().hex, "a" * 1000)]
    assert [status for status, _ in responses] == [404, 404]  # AC-draft-links-009/1
    assert [body for _, body in responses] == [SHARE_LINK_NOT_FOUND] * 2  # AC-draft-links-009/2


# Yayımlanan ve listelenen yazıda link


def test_link_of_published_article(api, record_property):
    record_property("wi", "AC-draft-links-014")
    _, token, draft, link_token = _author_with_link(api)
    published = _update(api, token, draft["slug"], {"title": _unique("Yayımlanan"), "draft": False})
    article = _shared(api, link_token)
    assert article["draft"] is False  # AC-draft-links-014/1
    assert article["slug"] == published["slug"]  # AC-draft-links-014/2


def test_link_of_due_article(api, record_property):
    record_property("wi", "AC-draft-links-015")
    _, token = _register(api)
    moment = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    scheduled = _create_article(api, token, publishAt=moment.strftime("%Y-%m-%dT%H:%M:%SZ"))
    assert scheduled.get("draft") is True, f"ön koşul: zamanlanmış makale taslak olmalı ({scheduled})"
    link_token = _create_link(api, token, scheduled["slug"])
    # Arada makale `slug` ile okunmaz: yayımlamayı linkle okuma tetiklemelidir.
    time.sleep(max((moment - datetime.now(timezone.utc)).total_seconds(), 0) + 2)
    article = _shared(api, link_token)
    assert article["draft"] is False  # AC-draft-links-015/1


def test_linked_draft_is_not_listed(api, record_property):
    record_property("wi", "AC-draft-links-018")
    tag = _unique("t")
    author, _, _, _ = _author_with_link(api, tagList=[tag])
    status, listed = api.get(f"/api/articles?author={author}")
    assert status == 200, f"liste okunamadı ({status}, {listed})"
    status, tags = api.get("/api/tags")
    assert status == 200, f"etiketler okunamadı ({status}, {tags})"
    assert listed["articlesCount"] == 0  # AC-draft-links-018/1
    assert tag not in tags["tags"]  # AC-draft-links-018/2


# Silinen yazıda link


def test_link_of_deleted_draft(api, record_property):
    record_property("wi", "AC-draft-links-016")
    _, token, draft, link_token = _author_with_link(api)
    _delete_article(api, token, draft["slug"])
    status, _body = api.get(_read_path(link_token))
    assert status == 404  # AC-draft-links-016/1


def test_link_of_restored_draft(api, record_property):
    record_property("wi", "AC-draft-links-017")
    _, token, draft, link_token = _author_with_link(api)
    _delete_article(api, token, draft["slug"])
    status, body = api.post(f"/api/user/deleted-articles/{draft['slug']}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    status, _body = api.get(_read_path(link_token))
    assert status == 200  # AC-draft-links-017/1


def test_link_of_deleted_account(api, record_property):
    record_property("wi", "AC-draft-links-019")
    _, token, _, link_token = _author_with_link(api)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    status, _body = api.get(_read_path(link_token))
    assert status == 404  # AC-draft-links-019/1


# Taslak sayfasında paylaşım linki


def test_author_creates_link_from_page(page, api, record_property):
    record_property("wi", "AC-draft-links-020")
    username, token, draft = _author_with_draft(api)
    _open_as(page, username, token, f"/article/{draft['slug']}")
    _create_button(page).click()
    expect(_link_field(page)).to_be_visible()
    page.reload()
    expect(_link_field(page)).to_be_visible()
    status, body = api.get(_share_path(draft["slug"]), token=token)
    assert status == 200 and body["shareLink"], f"link okunamadı ({status}, {body})"
    expect(_link_field(page)).to_have_value(_share_url(page, body["shareLink"]["token"]))  # AC-draft-links-020/1
    expect(_create_button(page)).to_have_count(0)  # AC-draft-links-020/2


def test_copy_link(page, api, record_property):
    record_property("wi", "AC-draft-links-021")
    _open_linked_draft_page(page, api)
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.evaluate("text => navigator.clipboard.writeText(text)", SENTINEL)
    _copy_button(page).click()
    assert _clipboard_text(page) == _link_field(page).input_value()  # AC-draft-links-021/1


def test_cancel_link_from_page(page, api, record_property):
    record_property("wi", "AC-draft-links-022")
    link_token = _open_linked_draft_page(page, api)
    with page.expect_response(lambda r: r.url.endswith("/share-link") and r.request.method == "DELETE"):
        _cancel_button(page).click()
    expect(_create_button(page)).to_be_visible()  # AC-draft-links-022/1
    expect(_link_field(page)).to_have_count(0)  # AC-draft-links-022/2
    page.goto(f"/draft/{link_token}")
    expect(page.locator(".not-found-page")).to_be_visible()  # AC-draft-links-022/3


def test_link_is_not_printed(page, api, record_property):
    record_property("wi", "AC-draft-links-028")
    _open_linked_draft_page(page, api)
    page.emulate_media(media="print")
    expect(_link_field(page)).to_be_hidden()  # AC-draft-links-028/1


def test_published_article_has_no_share_link(page, api, record_property):
    record_property("wi", "AC-draft-links-029")
    username, token, draft = _author_with_draft(api)
    article = _create_article(api, token)
    # Kontrol adımı: buton taslakta görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, f"/article/{draft['slug']}")
    expect(_create_button(page)).to_be_visible()
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-page").get_by_text(article["title"], exact=True).first).to_be_visible()
    expect(page.locator(".navbar")).to_contain_text(username)
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(_create_button(page)).to_have_count(0)  # AC-draft-links-029/1


# Paylaşılan taslak sayfası


def test_visitor_reads_draft(page, api, record_property):
    record_property("wi", "AC-draft-links-023")
    heading = _unique("Ara başlık")
    author, _, draft, link_token = _author_with_link(api, body=f"## {heading}\n\nIt takes a Jacobian")
    page.goto(f"/draft/{link_token}")
    expect(_exact_text(page, draft["title"])).to_be_visible()
    expect(_exact_text(page, author)).to_be_visible()  # AC-draft-links-023/1
    expect(page.get_by_role("heading", name=heading)).to_be_visible()  # AC-draft-links-023/2
    expect(_exact_text(page, "Taslak")).to_be_visible()  # AC-draft-links-023/3
    # "Bulunmaz" satırlarından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(page.locator('textarea[placeholder="Yorum yazın..."]')).to_have_count(0)  # AC-draft-links-023/4
    expect(page.get_by_role("button", name=FAVORITE_NAME)).to_have_count(0)  # AC-draft-links-023/5


def test_shared_page_is_noindex(page, api, record_property):
    record_property("wi", "AC-draft-links-024")
    _, _, _, link_token = _author_with_link(api)
    page.goto(f"/draft/{link_token}")
    expect(page.locator(NOINDEX_META)).not_to_have_count(0)  # AC-draft-links-024/1


def test_published_link_redirects_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-draft-links-025")
    _, token, draft, link_token = _author_with_link(api)
    published = _update(api, token, draft["slug"], {"draft": False})
    page.goto(f"/draft/{link_token}")
    expect(page).to_have_url(f"{base_url.rstrip('/')}/article/{published['slug']}")  # AC-draft-links-025/1
    expect(page.locator(".article-page").get_by_text(published["title"], exact=True).first).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(page.locator(NOINDEX_META)).to_have_count(0)  # AC-draft-links-025/2


def test_unknown_link_page(page, record_property):
    record_property("wi", "AC-draft-links-026")
    page.goto(f"/draft/{uuid.uuid4().hex}")
    not_found = page.locator(".not-found-page").get_by_text("Sayfa bulunamadı", exact=True)
    expect(not_found).to_be_visible()  # AC-draft-links-026/1


def test_shared_draft_on_phone(page, api, record_property):
    record_property("wi", "AC-draft-links-027")
    title = (uuid.uuid4().hex * 4)[:100]
    _, _, _, link_token = _author_with_link(api, title=title)
    page.set_viewport_size({"width": 360, "height": 740})
    page.goto(f"/draft/{link_token}")
    expect(_exact_text(page, title)).to_be_visible()
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-draft-links-027/1
