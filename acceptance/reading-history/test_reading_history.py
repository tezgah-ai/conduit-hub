"""reading-history capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar ve yazılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `A`, `B` yazıları, başlıkları benzersiz olan yeni makalelerdir.
"""
import json
import re
import uuid
from datetime import datetime
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
HISTORY_PATH = "/api/user/history"
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PARAMS_INVALID = {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}
ENABLED_BLANK = {"errors": {"enabled": ["can't be blank"]}}
ENABLED_INVALID = {"errors": {"enabled": ["is invalid"]}}
HISTORY_LINK = re.compile(r"Okuma Geçmişi\s*$")
CHECKBOX_NAME = "Okuma geçmişimi tut"
EMPTY_MESSAGE = "Okuma geçmişiniz boş."
# Ekranda hangi tarihin gösterildiği ayırt edilsin diye `readAt` yerine verilen an ve beklenen metni.
FIXED_READ_AT = "2025-03-15T12:00:00Z"
FIXED_READ_DATE = "15 Mart 2025"

# Verilen metinlerin her biri ekranda eksiksiz görünüyor mu: görünüm genişliğinden taşmıyor ve
# kırpan (overflow'u `visible` olmayan) bir üst elemanın dışında kalmıyor.
_FULLY_SHOWN_JS = """texts => texts.every(text => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const start = node.textContent.indexOf(text);
        if (start < 0) continue;
        const range = document.createRange();
        range.setStart(node, start);
        range.setEnd(node, start + text.length);
        const rects = Array.from(range.getClientRects()).filter(r => r.width > 0);
        if (!rects.length) return false;
        const width = document.documentElement.clientWidth;
        if (rects.some(r => r.left < -1 || r.right > width + 1)) return false;
        for (let el = node.parentElement; el && el !== document.body; el = el.parentElement) {
            const style = getComputedStyle(el);
            if (style.overflowX === 'visible' && style.overflowY === 'visible') continue;
            const box = el.getBoundingClientRect();
            if (rects.some(r => r.left < box.left - 1 || r.right > box.right + 1
                    || r.top < box.top - 2 || r.bottom > box.bottom + 2)) return false;
        }
        return true;
    }
    return false;
})"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="okur"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, name="Makale", title=None):
    fields = {"title": title or _unique(name), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_articles(api, *names):
    """Yeni bir yazarın yayımlanmış makaleleri -> (yazarın token'ı, makaleler)."""
    _, author_token = _register(api, "yazar")
    return author_token, [_create_article(api, author_token, name) for name in names]


def _read(api, token, article):
    """Ön koşul: okuma kaydedilir."""
    status, body = api.post(f"/api/articles/{article['slug']}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


def _reader_of(api, *articles):
    """Verilen yazıları sırayla okuyan yeni kullanıcı -> token."""
    _, token = _register(api)
    for article in articles:
        _read(api, token, article)
    return token


def _history(api, token, query=""):
    """Başarılı olması beklenen geçmiş cevabının gövdesi."""
    path = f"{HISTORY_PATH}?{query}" if query else HISTORY_PATH
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _slugs(body):
    return [entry["article"]["slug"] for entry in body["history"]]


def _set_enabled(api, token, enabled):
    """Ön koşul: geçmiş ayarı kaydedilir."""
    status, body = api.put(HISTORY_PATH, {"enabled": enabled}, token=token)
    assert status == 200, f"ön koşul: geçmiş ayarı kaydedilemedi ({status}, {body})"


def _read_count(api, author_token, article):
    """Yazarın gördüğü okuyucu sayısı cevabı -> (status, gövde)."""
    return api.get(f"/api/articles/{article['slug']}/reads", token=author_token)


def _delete_article(api, author_token, article):
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse ya da okunamıyorsa `None`."""
    if not isinstance(value, str) or "T" not in value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _is_request(method, path):
    """Verilen method ve yol ile biten isteğin cevabı mı."""
    return lambda response: response.request.method == method and urlsplit(response.url).path.endswith(path)


def _open_article(page, article):
    """Yazının sayfasını açar ve web'in okumayı bildirmesini bekler."""
    with page.expect_response(_is_request("POST", f"/api/articles/{article['slug']}/reads")):
        page.goto(f"/article/{article['slug']}")


def _title_link(page, article):
    return page.get_by_role("link", name=article["title"])


def _title_links(page, *articles):
    """Verilen yazılardan birinin başlığını taşıyan, ekranda görünen linkler (sayfadaki sırayla)."""
    any_of = re.compile("|".join(re.escape(article["title"]) for article in articles))
    return page.get_by_role("link").filter(has_text=any_of)


def _in_order(*articles):
    return [re.compile(re.escape(article["title"])) for article in articles]


def _row(page, article):
    """Başlık linkini içeren ve başka yazıya link içermeyen en dıştaki eleman: yazının satırı."""
    href = f"/article/{article['slug']}"
    return _title_link(page, article).locator(
        f"xpath=ancestor::*[not(.//a[starts-with(@href, '/article/') and @href != '{href}'])][last()]"
    )


def _fix_read_at(route):
    """Geçmiş listesi cevabındaki `readAt` değerlerini sabit bir anla değiştirir."""
    if route.request.method != "GET":
        route.continue_()
        return
    response = route.fetch()
    if response.status != 200:
        route.fulfill(response=response)
        return
    body = response.json()
    for entry in body["history"]:
        entry["readAt"] = FIXED_READ_AT
    route.fulfill(response=response, body=json.dumps(body))


# Okunan yazının geçmişe yazılması


def test_history_lists_newest_first(api, record_property):
    record_property("wi", "AC-reading-history-001")
    _, (a, b) = _new_articles(api, "A", "B")
    token = _reader_of(api, a, b)
    status, body = api.get(HISTORY_PATH, token=token)
    assert status == 200  # AC-reading-history-001/1
    assert _slugs(body) == [b["slug"], a["slug"]]  # AC-reading-history-001/2
    entries = [
        (e["article"]["slug"], e["article"]["title"], e["article"]["author"]["username"], _instant(e.get("readAt")) is not None)
        for e in body["history"]
    ]
    assert entries == [(x["slug"], x["title"], x["author"]["username"], True) for x in (b, a)]  # AC-reading-history-001/3
    assert body["historyCount"] == 2  # AC-reading-history-001/4
    assert body["enabled"] is True  # AC-reading-history-001/5


def test_reread_article_moves_to_top(api, record_property):
    record_property("wi", "AC-reading-history-002")
    _, (a, b) = _new_articles(api, "A", "B")
    token = _reader_of(api, a, b)
    _read(api, token, a)
    body = _history(api, token)
    assert _slugs(body) == [a["slug"], b["slug"]]  # AC-reading-history-002/1
    assert body["historyCount"] == 2  # AC-reading-history-002/2


def test_own_article_is_not_recorded(api, record_property):
    record_property("wi", "AC-reading-history-003")
    _, token = _register(api)
    article = _create_article(api, token)
    status, _body = api.post(f"/api/articles/{article['slug']}/reads", token=token)
    assert status == 204  # AC-reading-history-003/1
    assert _history(api, token)["historyCount"] == 0  # AC-reading-history-003/2


# Geçmiş listesinin sayfalanması ve silinen yazılar


def test_history_is_paginated(api, record_property):
    record_property("wi", "AC-reading-history-004")
    _, (a, b, c) = _new_articles(api, "A", "B", "C")
    token = _reader_of(api, a, b, c)
    body = _history(api, token, "limit=1&offset=1")
    assert _slugs(body) == [b["slug"]]  # AC-reading-history-004/1
    assert body["historyCount"] == 3  # AC-reading-history-004/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-reading-history-005")
    _, token = _register(api)
    status, body = api.get(f"{HISTORY_PATH}?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-reading-history-005/1
    assert body == PARAMS_INVALID  # AC-reading-history-005/2


def test_deleted_article_is_hidden_until_restore(api, record_property):
    record_property("wi", "AC-reading-history-006")
    author_token, (article,) = _new_articles(api, "A")
    token = _reader_of(api, article)
    read_at = _history(api, token)["history"][0]["readAt"]

    _delete_article(api, author_token, article)
    assert _history(api, token)["historyCount"] == 0  # AC-reading-history-006/1

    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    restored = [(e["article"]["slug"], e["readAt"]) for e in _history(api, token)["history"]]
    assert restored == [(article["slug"], read_at)]  # AC-reading-history-006/2


# Geçmişten silme


def test_delete_one_article_from_history(api, record_property):
    record_property("wi", "AC-reading-history-007")
    _, (a, b) = _new_articles(api, "A", "B")
    first, second = _reader_of(api, a, b), _reader_of(api, a, b)
    path = f"{HISTORY_PATH}/{a['slug']}"
    statuses = [api.delete(path, token=first)[0] for _number in range(2)]
    assert statuses == [204, 204]  # AC-reading-history-007/1
    assert _slugs(_history(api, first)) == [b["slug"]]  # AC-reading-history-007/2
    assert _history(api, second)["historyCount"] == 2  # AC-reading-history-007/3


def test_delete_whole_history(api, record_property):
    record_property("wi", "AC-reading-history-008")
    _, (a, b) = _new_articles(api, "A", "B")
    first, second = _reader_of(api, a, b), _reader_of(api, a, b)
    status, _body = api.delete(HISTORY_PATH, token=first)
    assert status == 204  # AC-reading-history-008/1
    assert _history(api, first)["historyCount"] == 0  # AC-reading-history-008/2
    assert _history(api, second)["historyCount"] == 2  # AC-reading-history-008/3


def test_delete_history_keeps_read_count(api, record_property):
    record_property("wi", "AC-reading-history-009")
    author_token, (article,) = _new_articles(api, "A")
    token = _reader_of(api, article)
    status, body = api.delete(HISTORY_PATH, token=token)
    assert status == 204, f"ön koşul: geçmiş silinemedi ({status}, {body})"
    assert _read_count(api, author_token, article) == (200, {"readCount": 1})  # AC-reading-history-009/1


# Geçmiş tutmayı kapatma


def test_disabled_history_records_nothing(api, record_property):
    record_property("wi", "AC-reading-history-010")
    _, (a,) = _new_articles(api, "A")
    b_author_token, (b,) = _new_articles(api, "B")
    token = _reader_of(api, a)
    read_at = _history(api, token)["history"][0]["readAt"]
    _set_enabled(api, token, False)
    _read(api, token, b)
    _read(api, token, a)
    body = _history(api, token)
    assert _slugs(body) == [a["slug"]]  # AC-reading-history-010/1
    assert body["history"][0]["readAt"] == read_at  # AC-reading-history-010/2
    assert body["enabled"] is False  # AC-reading-history-010/3
    status, counted = _read_count(api, b_author_token, b)
    assert (status, counted) == (200, {"readCount": 1})  # AC-reading-history-010/4


def test_enabled_history_records_again(api, record_property):
    record_property("wi", "AC-reading-history-011")
    _, (a, b) = _new_articles(api, "A", "B")
    _, token = _register(api)
    _set_enabled(api, token, False)
    _read(api, token, a)
    status, body = api.put(HISTORY_PATH, {"enabled": True}, token=token)
    assert (status, body) == (200, {"enabled": True})  # AC-reading-history-011/1
    _read(api, token, b)
    assert _slugs(_history(api, token)) == [b["slug"]]  # AC-reading-history-011/2


def test_invalid_enabled_value(api, record_property):
    record_property("wi", "AC-reading-history-012")
    _, token = _register(api)
    blank = api.put(HISTORY_PATH, {}, token=token)
    text = api.put(HISTORY_PATH, {"enabled": "false"}, token=token)
    assert blank == (422, ENABLED_BLANK)  # AC-reading-history-012/1
    assert text == (422, ENABLED_INVALID)  # AC-reading-history-012/2
    assert _history(api, token)["enabled"] is True  # AC-reading-history-012/3


# Geçmiş yalnızca sahibinindir


def test_author_and_others_do_not_see_history(api, record_property):
    record_property("wi", "AC-reading-history-013")
    author_token, (article,) = _new_articles(api, "A")
    _reader_of(api, article)
    _, third_token = _register(api, "ucuncu")
    histories = [_history(api, token)["history"] for token in (author_token, third_token)]
    assert histories == [[], []]  # AC-reading-history-013/1


def test_history_requires_token(api, record_property):
    record_property("wi", "AC-reading-history-014")
    responses = [
        api.get(HISTORY_PATH),
        api.put(HISTORY_PATH, {"enabled": False}),
        api.delete(HISTORY_PATH),
        api.delete(f"{HISTORY_PATH}/x"),
    ]
    assert [status for status, _ in responses] == [401] * 4  # AC-reading-history-014/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 4  # AC-reading-history-014/2


# Geçmişi olan hesap ve yazı silinebilir


def test_account_with_history_can_be_deleted(api, record_property):
    record_property("wi", "AC-reading-history-015")
    _, (article,) = _new_articles(api, "A")
    token = _reader_of(api, article)
    assert _slugs(_history(api, token)) == [article["slug"]], "ön koşul: okuma geçmişe yazılmadı"
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204  # AC-reading-history-015/1


def test_read_article_can_be_purged(api, record_property):
    record_property("wi", "AC-reading-history-016")
    author_token, (article,) = _new_articles(api, "A")
    token = _reader_of(api, article)
    _delete_article(api, author_token, article)
    status, _body = api.delete(f"/api/user/deleted-articles/{article['slug']}", token=author_token)
    assert status == 204  # AC-reading-history-016/1
    assert _history(api, token)["historyCount"] == 0  # AC-reading-history-016/2


# Okuma Geçmişi sayfası


def test_reading_list_links_to_history(page, api, base_url, record_property):
    record_property("wi", "AC-reading-history-017")
    _, (a,) = _new_articles(api, "A")
    _, (b,) = _new_articles(api, "B")
    _, token = _register(api)
    _open_as(page, token, "/")
    for article in (a, b):
        _open_article(page, article)
    page.route(re.compile(r"/api/user/history(\?.*)?$"), _fix_read_at)

    page.goto("/reading-list")
    page.get_by_role("link", name=HISTORY_LINK).click()
    expect(page).to_have_url(_url(base_url, "/history"))  # AC-reading-history-017/1
    expect(_title_links(page, a, b)).to_have_text(_in_order(b, a))  # AC-reading-history-017/2
    for article in (b, a):
        row = _row(page, article)
        for shown in (article["author"]["username"], FIXED_READ_DATE):
            expect(row.get_by_text(shown).first).to_be_visible()  # AC-reading-history-017/3
    _title_link(page, a).click()
    expect(page).to_have_url(_url(base_url, f"/article/{a['slug']}"))  # AC-reading-history-017/4


def test_second_history_page(page, api, base_url, record_property):
    record_property("wi", "AC-reading-history-018")
    _, articles = _new_articles(api, *[f"Makale{number}" for number in range(21)])
    token = _reader_of(api, *articles)
    _open_as(page, token, "/history")
    page.locator(".pagination").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/history?page=2"))  # AC-reading-history-018/1
    expect(_title_links(page, *articles)).to_have_text(_in_order(articles[0]))  # AC-reading-history-018/2


# Sayfadan geçmişi silme


def test_delete_one_article_from_page(page, api, record_property):
    record_property("wi", "AC-reading-history-019")
    _, (a, b) = _new_articles(api, "A", "B")
    token = _reader_of(api, a, b)
    _open_as(page, token, "/history")
    links = _title_links(page, a, b)
    expect(links).to_have_count(2)
    # Sayfa, silme isteği tamamlanmadan yenilenmesin.
    with page.expect_response(_is_request("DELETE", f"{HISTORY_PATH}/{a['slug']}")):
        _row(page, a).get_by_role("button", name="Sil", exact=True).click()
    expect(links).to_have_text(_in_order(b))  # AC-reading-history-019/1
    page.reload()
    expect(links).to_have_text(_in_order(b))  # AC-reading-history-019/2


def test_delete_all_needs_confirmation(page, api, record_property):
    record_property("wi", "AC-reading-history-020")
    _, (a, b) = _new_articles(api, "A", "B")
    token = _reader_of(api, a, b)
    _open_as(page, token, "/history")
    links = _title_links(page, a, b)
    expect(links).to_have_count(2)
    delete_all = page.get_by_role("button", name="Tümünü Sil", exact=True)
    cancel = page.get_by_role("button", name="Vazgeç", exact=True)

    delete_all.click()
    cancel.click()
    expect(cancel).to_be_hidden()
    page.wait_for_timeout(1000)  # yanlışlıkla başlayan bir silme de yakalansın
    expect(links).to_have_text(_in_order(b, a))  # AC-reading-history-020/1

    delete_all.click()
    page.get_by_role("button", name="Evet, Sil", exact=True).click()
    message = page.locator(".empty-feed-message")
    expect(message).to_be_visible()
    expect(message).to_have_text(EMPTY_MESSAGE)  # AC-reading-history-020/2


# Sayfadan geçmiş tutmayı kapatma


def test_disable_history_from_page(page, api, record_property):
    record_property("wi", "AC-reading-history-021")
    _, (article,) = _new_articles(api, "A")
    _, token = _register(api)
    _open_as(page, token, "/history")
    checkbox = page.get_by_role("checkbox", name=CHECKBOX_NAME, exact=True)
    expect(checkbox).to_be_visible()
    expect(checkbox).to_be_checked()

    with page.expect_response(_is_request("PUT", HISTORY_PATH)):
        checkbox.click()
    _open_article(page, article)
    page.goto("/history")
    message = page.locator(".empty-feed-message")
    # Boş mesaj görününce sayfa yüklenmiştir; kutu ondan sonra okunur.
    expect(message).to_be_visible()
    expect(checkbox).not_to_be_checked()  # AC-reading-history-021/1
    expect(message).to_have_text(EMPTY_MESSAGE)  # AC-reading-history-021/2


# Okuma Geçmişi sayfasının oturumsuz ve dar ekran hali


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-reading-history-022")
    # Yeni tarayıcı bağlamında `localStorage` boştur: `jwtToken` yoktur.
    page.goto("/history")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-reading-history-022/1


def test_long_title_fits_phone(page, api, record_property):
    record_property("wi", "AC-reading-history-023")
    title = uuid.uuid4().hex[:10] + "w" * 90
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token, title=title)
    token = _reader_of(api, article)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, "/history")
    expect(_title_link(page, article)).to_be_visible()
    assert page.evaluate(_FULLY_SHOWN_JS, [title])  # AC-reading-history-023/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-reading-history-023/2
