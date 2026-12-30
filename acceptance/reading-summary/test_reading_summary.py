"""reading-summary capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar, yazılar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki etiket ve yazar adları (`x`, `a`, `p` gibi) ortak bir son ekle üretilir; alfabe sırası korunur.
"""
import re
import uuid
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
SUMMARY_PATH = "/api/user/reading-summary"
HISTORY_PATH = "/api/user/history"
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
TURKEY = timezone(timedelta(hours=3))
SUMMARY_LINK = re.compile(r"Okuma Özeti\s*$")
EMPTY_WEEK = "Okuduğunuz yazı yok."
DISABLED_NOTE = "Okuma geçmişi kapalı; yeni okumalar özete girmez."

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


def _suffix():
    return uuid.uuid4().hex[:10]


def _register(api, prefix="okur", username=None):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = username or f"{prefix}-{_suffix()}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, tags=()):
    fields = {
        "title": f"Makale-{_suffix()}",
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
        "tagList": list(tags),
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_article(api, tags=()):
    """Yeni bir yazarın yayımlanmış makalesi -> (yazarın adı, yazarın token'ı, makale)."""
    username, token = _register(api, "yazar")
    return username, token, _create_article(api, token, tags)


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


def _summary(api, token):
    """Başarılı olması beklenen özet cevabının gövdesi."""
    status, body = api.get(SUMMARY_PATH, token=token)
    assert status == 200, f"GET {SUMMARY_PATH} başarısız ({status}, {body})"
    return body


def _disable_history(api, token):
    """Ön koşul: geçmiş tutma kapatılır."""
    status, body = api.put(HISTORY_PATH, {"enabled": False}, token=token)
    assert status == 200, f"ön koşul: geçmiş ayarı kaydedilemedi ({status}, {body})"


def _current_week():
    """Türkiye saatiyle içinde bulunulan haftanın (Pazartesi, Pazar) tarihleri."""
    today = datetime.now(TURKEY).date()
    monday = today - timedelta(days=today.weekday())
    return monday.isoformat(), (monday + timedelta(days=6)).isoformat()


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_article(page, article):
    """Yazının sayfasını açar ve web'in okumayı bildirmesini bekler."""
    path = f"/api/articles/{article['slug']}/reads"
    with page.expect_response(
        lambda response: response.request.method == "POST" and urlsplit(response.url).path.endswith(path)
    ):
        page.goto(f"/article/{article['slug']}")


# Son sekiz haftanın özeti


def test_current_week_and_eight_weeks(api, record_property):
    record_property("wi", "AC-reading-summary-001")
    articles = [_new_article(api)[2] for _number in range(3)]
    token = _reader_of(api, *articles)
    week_before = _current_week()
    status, body = api.get(SUMMARY_PATH, token=token)
    week_after = _current_week()
    assert (status, len((body or {}).get("weeks", []))) == (200, 8)  # AC-reading-summary-001/1
    weeks = body["weeks"]
    assert (weeks[0]["start"], weeks[0]["end"]) in (week_before, week_after)  # AC-reading-summary-001/2
    starts = [date.fromisoformat(week["start"]) for week in weeks]
    assert [previous - following for previous, following in zip(starts, starts[1:])] == [timedelta(days=7)] * 7  # AC-reading-summary-001/3
    assert [week["articlesCount"] for week in weeks] == [3] + [0] * 7  # AC-reading-summary-001/4
    assert [(week["tags"], week["authors"]) for week in weeks[1:]] == [([], [])] * 7  # AC-reading-summary-001/5


def test_reread_article_counts_once(api, record_property):
    record_property("wi", "AC-reading-summary-002")
    x = f"x-{_suffix()}"
    _, _, article = _new_article(api, [x])
    token = _reader_of(api, article)
    _read(api, token, article)
    week = _summary(api, token)["weeks"][0]
    assert week["articlesCount"] == 1  # AC-reading-summary-002/1
    assert week["tags"] == [{"name": x, "count": 1}]  # AC-reading-summary-002/2


# En çok okunan etiketler ve yazarlar


def test_top_three_tags_with_ties(api, record_property):
    record_property("wi", "AC-reading-summary-003")
    suffix = _suffix()
    a, b, c, d = (f"{letter}-{suffix}" for letter in "abcd")
    articles = [_new_article(api, tags)[2] for tags in ([d, c], [d, b], [d, c, a])]
    token = _reader_of(api, *articles)
    tags = _summary(api, token)["weeks"][0]["tags"]
    assert tags == [{"name": d, "count": 3}, {"name": c, "count": 2}, {"name": a, "count": 1}]  # AC-reading-summary-003/1


def test_top_three_authors(api, record_property):
    record_property("wi", "AC-reading-summary-004")
    suffix = _suffix()
    p, q, r, s = (f"{letter}-{suffix}" for letter in "pqrs")
    tokens = {name: _register(api, username=name)[1] for name in (p, q, r, s)}
    articles = [_create_article(api, tokens[name]) for name in (r, q, p, s, s)]
    token = _reader_of(api, *articles)
    authors = _summary(api, token)["weeks"][0]["authors"]
    assert authors == [{"username": s, "count": 2}, {"username": p, "count": 1}, {"username": q, "count": 1}]  # AC-reading-summary-004/1


def test_user_without_reads(api, record_property):
    record_property("wi", "AC-reading-summary-005")
    _, token = _register(api)
    status, body = api.get(SUMMARY_PATH, token=token)
    assert status == 200  # AC-reading-summary-005/1
    weeks = [(week["articlesCount"], week["tags"], week["authors"]) for week in body["weeks"]]
    assert weeks == [(0, [], [])] * 8  # AC-reading-summary-005/2


# Özet okuma geçmişini izler


def test_article_removed_from_history_is_not_counted(api, record_property):
    record_property("wi", "AC-reading-summary-006")
    articles = [_new_article(api)[2] for _number in range(2)]
    token = _reader_of(api, *articles)
    status, body = api.delete(f"{HISTORY_PATH}/{articles[0]['slug']}", token=token)
    assert status == 204, f"ön koşul: geçmişten silinemedi ({status}, {body})"
    assert _summary(api, token)["weeks"][0]["articlesCount"] == 1  # AC-reading-summary-006/1


def test_deleted_article_is_not_counted(api, record_property):
    record_property("wi", "AC-reading-summary-007")
    _, author_token, article = _new_article(api)
    token = _reader_of(api, article)
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    week = _summary(api, token)["weeks"][0]
    assert week["articlesCount"] == 0  # AC-reading-summary-007/1
    assert week["authors"] == []  # AC-reading-summary-007/2


def test_disabled_history_keeps_existing_reads(api, record_property):
    record_property("wi", "AC-reading-summary-008")
    a, b = (_new_article(api)[2] for _number in range(2))
    token = _reader_of(api, a)
    _disable_history(api, token)
    _read(api, token, b)
    body = _summary(api, token)
    assert body["weeks"][0]["articlesCount"] == 1  # AC-reading-summary-008/1
    assert body["enabled"] is False  # AC-reading-summary-008/2


# Özet yalnızca sahibinindir


def test_summary_requires_token(api, record_property):
    record_property("wi", "AC-reading-summary-009")
    status, body = api.get(SUMMARY_PATH)
    assert status == 401  # AC-reading-summary-009/1
    assert body == TOKEN_MISSING  # AC-reading-summary-009/2


def test_author_does_not_see_readers_summary(api, record_property):
    record_property("wi", "AC-reading-summary-010")
    _, author_token, article = _new_article(api)
    _reader_of(api, article)
    assert _summary(api, author_token)["weeks"][0]["articlesCount"] == 0  # AC-reading-summary-010/1


# Okuma Özeti sayfası


def test_history_links_to_summary(page, api, base_url, record_property):
    record_property("wi", "AC-reading-summary-011")
    x = f"x-{_suffix()}"
    author, _, article = _new_article(api, [x])
    _, token = _register(api)
    _open_as(page, token, "/")
    _open_article(page, article)
    page.goto("/history")

    page.get_by_role("link", name=SUMMARY_LINK).click()
    expect(page).to_have_url(_url(base_url, "/reading-summary"))
    weeks = page.locator(".reading-week")
    expect(weeks).to_have_count(8)
    for number in range(8):
        expect(weeks.nth(number)).to_be_visible()  # AC-reading-summary-011/1
    for shown in ("Bu hafta", "1 yazı", f"{x} (1)", f"{author} (1)"):
        expect(weeks.first.get_by_text(shown).first).to_be_visible()  # AC-reading-summary-011/2
    for number in range(1, 8):
        expect(weeks.nth(number).get_by_text(EMPTY_WEEK)).to_be_visible()  # AC-reading-summary-011/3
    weeks.first.get_by_role("link", name=author).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{author}"))  # AC-reading-summary-011/4


# Kapalı geçmiş ve oturumsuz ziyaretçi


def test_disabled_history_note(page, api, record_property):
    record_property("wi", "AC-reading-summary-012")
    _, token = _register(api)
    _disable_history(api, token)
    _open_as(page, token, "/reading-summary")
    expect(page.get_by_text(DISABLED_NOTE)).to_be_visible()  # AC-reading-summary-012/1


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-reading-summary-013")
    # Yeni tarayıcı bağlamında `localStorage` boştur: `jwtToken` yoktur.
    page.goto("/reading-summary")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-reading-summary-013/1


# Dar ekranda özet


def test_long_tag_fits_phone(page, api, record_property):
    record_property("wi", "AC-reading-summary-014")
    tag = _suffix() + "w" * 70
    _, _, article = _new_article(api, [tag])
    token = _reader_of(api, article)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, "/reading-summary")
    expect(page.locator(".reading-week").first.get_by_text(tag).first).to_be_visible()
    assert page.evaluate(_FULLY_SHOWN_JS, [tag])  # AC-reading-summary-014/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-reading-summary-014/2
