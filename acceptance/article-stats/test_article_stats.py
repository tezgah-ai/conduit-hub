"""article-stats capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
STATS_PATH = "/api/user/article-stats"
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
EMPTY_STATS = {"articles": [], "articlesCount": 0}
EMPTY_TEXT = "Henüz yayımlanmış yazın yok."
LINK_NAME = "İstatistikler"
PHONE = {"width": 360, "height": 740}

# Öğenin kutusu ve içindeki metin parçaları yatayda ekranın içinde mi.
_INSIDE_JS = """
el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [el.getBoundingClientRect(), ...range.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    const width = document.documentElement.clientWidth;
    return rects.length > 0 && rects.every(r => r.left >= -0.5 && r.right <= width + 0.5);
}
"""


# API yardımcıları


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _record_read(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


def _favorite(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
    assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"


def _comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _reply(api, token, slug, comment_id):
    path = f"/api/articles/{slug}/comments/{comment_id}/replies"
    status, body = api.post(path, {"comment": {"body": "Katılıyorum"}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"


def _stats(api, token):
    status, body = api.get(STATS_PATH, token=token)
    assert status == 200, f"GET {STATS_PATH} başarısız ({status}, {body})"
    return body


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _log_in(page, token):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    _log_in(page, token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _header_cells(page):
    return page.locator("table tr").first.locator("th, td")


def _article_rows(page):
    """Tablonun yazı satırları: en az bir `td` taşıyan satırlar."""
    return page.locator("table tr").filter(has=page.locator("td"))


def _cells(row):
    return row.locator("th, td")


def _stats_link(page):
    return page.get_by_role("link", name=LINK_NAME, exact=True)


# Yazı istatistikleri listesi


def test_article_counts(api, record_property):
    record_property("wi", "AC-article-stats-001")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    slug = article["slug"]
    _, first_token = _register(api)
    _, second_token = _register(api)
    _record_read(api, first_token, slug)
    _record_read(api, second_token, slug)
    _favorite(api, first_token, slug)
    for number in range(3):
        _comment(api, second_token, slug, f"yorum {number}")
    status, body = api.get(STATS_PATH, token=author_token)
    assert status == 200  # AC-article-stats-001/1
    assert body["articlesCount"] == 1  # AC-article-stats-001/2
    item = body["articles"][0]
    assert (item["slug"], item["title"]) == (slug, article["title"])  # AC-article-stats-001/3
    assert item["readCount"] == 2  # AC-article-stats-001/4
    assert item["favoritesCount"] == 1  # AC-article-stats-001/5
    assert item["commentsCount"] == 3  # AC-article-stats-001/6


def test_only_own_published_articles_are_listed(api, record_property):
    record_property("wi", "AC-article-stats-002")
    _, author_token = _register(api)
    published = _create_article(api, author_token)
    draft = _create_article(api, author_token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    deleted = _create_article(api, author_token)
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    _, other_token = _register(api)
    _create_article(api, other_token)
    stats = _stats(api, author_token)
    assert [item["slug"] for item in stats["articles"]] == [published["slug"]]  # AC-article-stats-002/1
    assert stats["articlesCount"] == 1  # AC-article-stats-002/2


def test_user_without_published_articles_gets_empty_list(api, record_property):
    record_property("wi", "AC-article-stats-003")
    _, token = _register(api)
    status, body = api.get(STATS_PATH, token=token)
    assert status == 200  # AC-article-stats-003/1
    assert body == EMPTY_STATS  # AC-article-stats-003/2


def test_stats_require_token(api, record_property):
    record_property("wi", "AC-article-stats-004")
    status, body = api.get(STATS_PATH)
    assert status == 401  # AC-article-stats-004/1
    assert body == TOKEN_MISSING  # AC-article-stats-004/2


# İstatistiklerin sırası


def test_most_read_article_is_first(api, record_property):
    record_property("wi", "AC-article-stats-005")
    _, author_token = _register(api)
    a, b, c = [_create_article(api, author_token) for _ in range(3)]
    _, first_token = _register(api)
    _, second_token = _register(api)
    _record_read(api, first_token, a["slug"])
    _record_read(api, second_token, a["slug"])
    _record_read(api, first_token, b["slug"])
    _record_read(api, first_token, c["slug"])
    slugs = [item["slug"] for item in _stats(api, author_token)["articles"]]
    assert slugs == [a["slug"], c["slug"], b["slug"]]  # AC-article-stats-005/1


# Sayılan yorumlar


def test_replies_are_counted_and_hidden_comments_are_not(api, record_property):
    record_property("wi", "AC-article-stats-006")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    replied = _comment(api, token, slug, "cevaplanan yorum")
    hidden = _comment(api, token, slug, "gizlenecek yorum")
    _reply(api, token, slug, replied["id"])
    status, body = api.post(f"/api/articles/{slug}/comments/{hidden['id']}/hide", token=author_token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    item = _stats(api, author_token)["articles"][0]
    assert item["commentsCount"] == 2  # AC-article-stats-006/1


# İstatistikler sayfası


def test_table_shows_counts(page, api, record_property):
    record_property("wi", "AC-article-stats-007")
    author, author_token = _register(api)
    a = _create_article(api, author_token)
    b = _create_article(api, author_token)
    _, first_token = _register(api)
    _, second_token = _register(api)
    _record_read(api, first_token, a["slug"])
    _record_read(api, second_token, a["slug"])
    _favorite(api, first_token, a["slug"])
    _comment(api, first_token, a["slug"])
    _open_as(page, author, author_token, "/stats")
    rows = _article_rows(page)
    expect(_header_cells(page)).to_have_text(["Yazı", "Okunma", "Beğeni", "Yorum"])  # AC-article-stats-007/1
    expect(_cells(rows.nth(0))).to_have_text([a["title"], "2", "1", "1"])  # AC-article-stats-007/2
    expect(_cells(rows.nth(1))).to_have_text([b["title"], "0", "0", "0"])  # AC-article-stats-007/3


def test_title_leads_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-article-stats-008")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    _create_article(api, author_token)
    _open_as(page, author, author_token, "/stats")
    page.locator("table").get_by_role("link", name=article["title"], exact=True).click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-article-stats-008/1


def test_more_than_twenty_articles_are_on_one_page(page, api, record_property):
    record_property("wi", "AC-article-stats-009")
    author, author_token = _register(api)
    for _ in range(21):
        _create_article(api, author_token)
    _open_as(page, author, author_token, "/stats")
    expect(_article_rows(page)).to_have_count(21)  # AC-article-stats-009/1


def test_user_without_articles_sees_empty_message(page, api, record_property):
    record_property("wi", "AC-article-stats-010")
    username, token = _register(api)
    _open_as(page, username, token, "/stats")
    expect(page.get_by_text(EMPTY_TEXT, exact=True)).to_be_visible()  # AC-article-stats-010/1
    expect(page.locator("table")).to_have_count(0)  # AC-article-stats-010/2


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-article-stats-011")
    page.goto("/")
    assert page.evaluate("() => localStorage.getItem('jwtToken')") is None, "ön koşul: oturum açık"
    page.goto("/stats")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-article-stats-011/1


def test_table_fits_phone(page, api, record_property):
    record_property("wi", "AC-article-stats-012")
    _, author_token = _register(api)
    title = "".join(uuid.uuid4().hex for _ in range(4))[:100]
    _create_article(api, author_token, title=title)
    page.set_viewport_size(PHONE)
    _log_in(page, author_token)
    page.goto("/stats")
    expect(_article_rows(page)).to_have_count(1)
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate(
        "() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)"
    )
    assert overflow == 0  # AC-article-stats-012/1
    outside = []
    for name in ("Okunma", "Beğeni", "Yorum"):
        header = _header_cells(page).filter(has_text=re.compile(rf"^\s*{name}\s*$"))
        if not (header.count() == 1 and header.is_visible() and header.evaluate(_INSIDE_JS)):
            outside.append(name)
    assert outside == []  # AC-article-stats-012/2


# Öğedeki metnin kapladığı satır sayısı: aynı satırdaki parçalar bir kez sayılır.
_LINE_COUNT_JS = """
el => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const rects = [];
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        rects.push(...[...range.getClientRects()].filter(r => r.width > 0 && r.height > 0));
    }
    rects.sort((a, b) => a.top - b.top);
    let lines = 0;
    let bottom = -Infinity;
    for (const r of rects) {
        if (r.top + r.height / 2 > bottom) {
            lines += 1;
            bottom = r.bottom;
        }
    }
    return lines;
}
"""


def test_headers_are_single_line_on_phone(page, api, record_property):
    record_property("wi", "AC-article-stats-018")
    _, author_token = _register(api)
    title = "".join(uuid.uuid4().hex for _ in range(4))[:100]
    _create_article(api, author_token, title=title)
    page.set_viewport_size(PHONE)
    _log_in(page, author_token)
    page.goto("/stats")
    expect(_article_rows(page)).to_have_count(1)
    page.wait_for_load_state("networkidle")
    lines = {}
    for name in ("Yazı", "Okunma", "Beğeni", "Yorum"):
        header = _header_cells(page).filter(has_text=re.compile(rf"^\s*{name}\s*$"))
        lines[name] = header.evaluate(_LINE_COUNT_JS) if header.count() == 1 and header.is_visible() else None
    assert lines == {"Yazı": 1, "Okunma": 1, "Beğeni": 1, "Yorum": 1}  # AC-article-stats-018/1
    overflow = page.evaluate(
        "() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)"
    )
    assert overflow == 0  # AC-article-stats-018/2


# Profilden istatistiklere geçiş


def test_own_profile_link_opens_stats(page, api, base_url, record_property):
    record_property("wi", "AC-article-stats-013")
    username, token = _register(api)
    _open_as(page, username, token, f"/profile/{username}")
    _stats_link(page).click()
    expect(page).to_have_url(_url(base_url, "/stats"))  # AC-article-stats-013/1


def test_other_profile_has_no_stats_link(page, api, record_property):
    record_property("wi", "AC-article-stats-014")
    username, token = _register(api)
    other, _ = _register(api)
    # Kontrol adımı: link kendi profilinde görünür; yoksa "bulunmaz" satırı boş yere geçerdi.
    _open_as(page, username, token, f"/profile/{username}")
    expect(_stats_link(page)).to_be_visible()
    page.goto(f"/profile/{other}")
    expect(page.locator(".navbar")).to_contain_text(username)
    expect(page.locator(".user-info")).to_contain_text(other)
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(_stats_link(page)).to_have_count(0)  # AC-article-stats-014/1


# Seri bölümünden istatistiklere geçiş


def _create_series_article(api, token):
    """Seride olduğu doğrulanmış, yayımlanmış bir makale oluşturur."""
    article = _create_article(api, token, series="Go dersleri")
    assert article.get("series") is not None, f"ön koşul: makale seriye eklenmedi ({article})"
    return article


def test_series_section_link_opens_stats(page, api, base_url, record_property):
    record_property("wi", "AC-article-stats-015")
    author, author_token = _register(api)
    article = _create_series_article(api, author_token)
    _open_as(page, author, author_token, f"/article/{article['slug']}")
    page.locator(".article-series").get_by_role("link", name=LINK_NAME, exact=True).click()
    expect(page).to_have_url(_url(base_url, "/stats"))  # AC-article-stats-015/1


def test_others_do_not_see_series_section_link(page, api, record_property):
    record_property("wi", "AC-article-stats-016")
    _, author_token = _register(api)
    path = f"/article/{_create_series_article(api, author_token)['slug']}"
    other, other_token = _register(api)
    # Önce oturumsuz ziyaretçi (None), sonra giriş yapmış başka kullanıcı.
    for viewer in (None, (other, other_token)):
        if viewer is None:
            page.goto(path)
        else:
            _open_as(page, *viewer, path)
        expect(page.locator(".article-series")).to_be_visible()  # AC-article-stats-016/1
        # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
        page.wait_for_load_state("networkidle")
        expect(_stats_link(page)).to_have_count(0)  # AC-article-stats-016/2


def test_article_without_series_has_no_stats_link(page, api, record_property):
    record_property("wi", "AC-article-stats-017")
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    _open_as(page, author, author_token, f"/article/{article['slug']}")
    expect(page.locator(".article-page h1").first).to_have_text(article["title"])
    # "Bulunmaz" satırından önce sayfanın istekleri bitmiş olmalı.
    page.wait_for_load_state("networkidle")
    expect(_stats_link(page)).to_have_count(0)  # AC-article-stats-017/1
