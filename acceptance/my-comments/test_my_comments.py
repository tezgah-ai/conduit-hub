"""my-comments capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar ve yazılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `A`, `B`, `C` yazıları, başlıkları benzersiz olan yeni makalelerdir.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
COMMENTS_PATH = "/api/user/comments"
NO_COMMENTS = {"comments": [], "commentsCount": 0}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PARAMS_INVALID = {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}
COMMENTS_LINK = re.compile(r"Yorumlarım\s*$")
GO_TEXT = "Yoruma git"
HIDDEN_LABEL = re.compile(r"\bGizli\b")
TARGET_CLASS = re.compile(r"(^|\s)comment-target(\s|$)")
COMMENT_CARDS = ".card:not(.comment-form)"
REPLY_CARDS = ".card.comment-reply"
# Ekrandan uzun yazı gövdesi: yorumlar kaydırmadan görünmez.
LONG_BODY = "\n\n".join(["Uzun yazının bir paragrafı; ekranı doldurmak için yinelenir."] * 60)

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


def _create_article(api, token, name="Makale", **overrides):
    fields = {"title": _unique(name), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_article(api, name="Makale", **overrides):
    """Yeni bir yazarın yayımlanmış makalesi -> (makale, yazarın token'ı)."""
    _, author_token = _register(api, "yazar")
    return _create_article(api, author_token, name, **overrides), author_token


def _comments_path(article):
    return f"/api/articles/{article['slug']}/comments"


def _comment(api, token, article, text=None):
    """Ön koşul: yorum yazılır -> yazılırken dönen Comment."""
    text = text or _unique("yorum")
    status, body = api.post(_comments_path(article), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum yazılamadı ({status}, {body})"
    return body["comment"]


def _reply(api, token, article, parent, text=None):
    """Ön koşul: yoruma cevap yazılır -> yazılırken dönen Comment."""
    text = text or _unique("cevap")
    path = f"{_comments_path(article)}/{parent['id']}/replies"
    status, body = api.post(path, {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: cevap yazılamadı ({status}, {body})"
    return body["comment"]


def _delete_comment(api, token, article, comment):
    status, body = api.delete(f"{_comments_path(article)}/{comment['id']}", token=token)
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"


def _hide_comment(api, author_token, article, comment):
    status, body = api.post(f"{_comments_path(article)}/{comment['id']}/hide", token=author_token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"


def _listed(api, token, query=""):
    """Başarılı olması beklenen liste cevabının gövdesi."""
    path = f"{COMMENTS_PATH}?{query}" if query else COMMENTS_PATH
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _titles(body):
    return [comment["article"]["title"] for comment in body["comments"]]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _target_path(article, comment):
    return f"/article/{article['slug']}#yorum_{comment['id']}"


def _open_as(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _go_links(page):
    return page.get_by_role("link", name=GO_TEXT, exact=True)


def _title_link(page, article):
    return page.get_by_role("link", name=article["title"], exact=True)


def _title_links(page):
    return page.locator('a[href^="/article/"]').filter(has_not_text=GO_TEXT)


def _row(page, article):
    """Başlık linkini içeren ve tek `Yoruma git` linki olan en dıştaki eleman: yorumun satırı."""
    return _title_link(page, article).locator(
        f"xpath=ancestor::*[count(.//a[normalize-space()='{GO_TEXT}']) = 1][last()]"
    )


def _card(page, comment, cards=COMMENT_CARDS):
    return page.locator(cards).filter(has_text=comment["body"])


def _shown_date(page, created_at):
    """Uygulamanın tarih biçimi (`15 Ocak 2026`), tarayıcının saat diliminde."""
    return page.evaluate(
        "value => new Date(value).toLocaleDateString('tr-TR', {day: 'numeric', month: 'long', year: 'numeric'})",
        created_at,
    )


# Kendi yorumlarını listeleme


def test_comments_and_replies_are_listed_newest_first(api, record_property):
    record_property("wi", "AC-my-comments-001")
    a, _ = _new_article(api, "A")
    b, _ = _new_article(api, "B")
    c, _ = _new_article(api, "C")
    _, other_token = _register(api, "baska")
    parent = _comment(api, other_token, b)
    _, token = _register(api)
    written = [_comment(api, token, a), _reply(api, token, b, parent), _comment(api, token, c)]

    status, body = api.get(COMMENTS_PATH, token=token)
    assert status == 200  # AC-my-comments-001/1
    assert _titles(body) == [c["title"], b["title"], a["title"]]  # AC-my-comments-001/2
    assert body["commentsCount"] == 3  # AC-my-comments-001/3
    listed = [(item["id"], item["body"]) for item in body["comments"]]
    assert listed == [(item["id"], item["body"]) for item in reversed(written)]  # AC-my-comments-001/4
    filled = [
        bool(item["createdAt"] and item["article"]["slug"] and item["article"]["author"]["username"])
        for item in body["comments"]
    ]
    assert filled == [True, True, True], body  # AC-my-comments-001/5
    assert [item["hidden"] is False for item in body["comments"]] == [True, True, True]  # AC-my-comments-001/6


def test_editing_does_not_change_order(api, record_property):
    record_property("wi", "AC-my-comments-002")
    a, _ = _new_article(api, "A")
    b, _ = _new_article(api, "B")
    _, token = _register(api)
    on_a = _comment(api, token, a)
    _comment(api, token, b)
    new_text = _unique("yeni-metin")
    status, body = api.put(f"{_comments_path(a)}/{on_a['id']}", {"comment": {"body": new_text}}, token=token)
    assert status == 200, f"ön koşul: yorum düzenlenemedi ({status}, {body})"

    body = _listed(api, token)
    assert _titles(body) == [b["title"], a["title"]]  # AC-my-comments-002/1
    assert body["comments"][1]["body"] == new_text  # AC-my-comments-002/2


def test_deleted_comments_are_not_listed(api, record_property):
    record_property("wi", "AC-my-comments-003")
    article, author_token = _new_article(api)
    _, token = _register(api)
    first = _comment(api, token, article)
    second = _comment(api, token, article)
    _delete_comment(api, token, article, first)
    _delete_comment(api, author_token, article, second)
    assert _listed(api, token) == NO_COMMENTS  # AC-my-comments-003/1


def test_hidden_comment_stays_in_owners_list(api, record_property):
    record_property("wi", "AC-my-comments-004")
    article, author_token = _new_article(api)
    _, token = _register(api)
    comment = _comment(api, token, article)
    _hide_comment(api, author_token, article, comment)

    body = _listed(api, token)
    assert [item["body"] for item in body["comments"]] == [comment["body"]]  # AC-my-comments-004/1
    assert body["comments"][0]["hidden"] is True  # AC-my-comments-004/2


def test_list_is_paginated(api, record_property):
    record_property("wi", "AC-my-comments-005")
    articles = [_new_article(api, name)[0] for name in ("A", "B", "C")]
    _, token = _register(api)
    for article in articles:
        _comment(api, token, article)

    body = _listed(api, token, "limit=1&offset=1")
    assert _titles(body) == [articles[1]["title"]]  # AC-my-comments-005/1
    assert body["commentsCount"] == 3  # AC-my-comments-005/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-my-comments-006")
    _, token = _register(api)
    status, body = api.get(f"{COMMENTS_PATH}?limit=-1&offset=abc", token=token)
    assert status == 422  # AC-my-comments-006/1
    assert body == PARAMS_INVALID  # AC-my-comments-006/2


# Yorum listesi yalnızca sahibinindir


def test_author_and_others_do_not_see_comment(api, record_property):
    record_property("wi", "AC-my-comments-007")
    article, author_token = _new_article(api)
    _, reader_token = _register(api)
    _comment(api, reader_token, article)
    _, third_token = _register(api, "ucuncu")
    responses = [api.get(COMMENTS_PATH, token=token) for token in (author_token, third_token)]
    assert responses == [(200, NO_COMMENTS), (200, NO_COMMENTS)]  # AC-my-comments-007/1


def test_list_requires_token(api, record_property):
    record_property("wi", "AC-my-comments-008")
    status, body = api.get(COMMENTS_PATH)
    assert status == 401  # AC-my-comments-008/1
    assert body == TOKEN_MISSING  # AC-my-comments-008/2


# Silinen yazıdaki yorum listede görünmez


def test_comment_of_deleted_article_is_hidden_until_restore(api, record_property):
    record_property("wi", "AC-my-comments-009")
    article, author_token = _new_article(api)
    _, token = _register(api)
    comment = _comment(api, token, article)

    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert api.get(COMMENTS_PATH, token=token) == (200, NO_COMMENTS)  # AC-my-comments-009/1

    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert [item["body"] for item in _listed(api, token)["comments"]] == [comment["body"]]  # AC-my-comments-009/2


# Yorumlarım sayfası


def test_reading_list_links_to_comments(page, api, base_url, record_property):
    record_property("wi", "AC-my-comments-010")
    a, _ = _new_article(api, "A")
    b, _ = _new_article(api, "B")
    _, token = _register(api)
    on_a = _comment(api, token, a)
    on_b = _comment(api, token, b)

    _open_as(page, token, "/reading-list")
    page.get_by_role("link", name=COMMENTS_LINK).click()
    expect(page).to_have_url(_url(base_url, "/comments"))  # AC-my-comments-010/1
    expect(_title_links(page)).to_have_text([b["title"], a["title"]])  # AC-my-comments-010/2
    for article, comment in ((b, on_b), (a, on_a)):
        row = _row(page, article)
        expect(row.get_by_text(article["author"]["username"]).first).to_be_visible()
        expect(row.get_by_text(_shown_date(page, comment["createdAt"])).first).to_be_visible()
        expect(row.get_by_text(comment["body"])).to_be_visible()
        expect(row.get_by_role("link", name=GO_TEXT, exact=True)).to_be_visible()  # AC-my-comments-010/3


def test_hidden_comment_is_marked(page, api, record_property):
    record_property("wi", "AC-my-comments-011")
    a, a_author_token = _new_article(api, "A")
    b, _ = _new_article(api, "B")
    _, token = _register(api)
    hidden = _comment(api, token, a)
    _comment(api, token, b)
    _hide_comment(api, a_author_token, a, hidden)

    _open_as(page, token, "/comments")
    expect(_row(page, a).get_by_text(HIDDEN_LABEL)).to_be_visible()  # AC-my-comments-011/1
    expect(_title_link(page, b)).to_be_visible()
    expect(_row(page, b).get_by_text(HIDDEN_LABEL)).to_have_count(0)  # AC-my-comments-011/2


def test_long_multiline_comment_fits_phone(page, api, record_property):
    record_property("wi", "AC-my-comments-012")
    first_line, long_line = _unique("ilk-satir"), "w" * 200
    article, _ = _new_article(api)
    _, token = _register(api)
    _comment(api, token, article, f"{first_line}\n{long_line}")

    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, "/comments")
    expect(page.locator("body")).to_contain_text(long_line)
    # `inner_text` yalnızca ekranda gerçekten ayrılan satırları ayırır; kendiliğinden sarma satır sonu eklemez.
    rendered = page.locator("body").inner_text()
    separate = re.search(rf"{first_line}[ \t]*\n\s*{long_line}", rendered)
    shown = page.evaluate(_FULLY_SHOWN_JS, [first_line, long_line])
    assert separate and shown, (shown, rendered)  # AC-my-comments-012/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-my-comments-012/2


# Yorumlarım sayfasının boş ve oturumsuz hali


def test_empty_comments_page(page, api, record_property):
    record_property("wi", "AC-my-comments-013")
    _, token = _register(api)
    _open_as(page, token, "/comments")
    message = page.locator(".empty-feed-message")
    expect(message).to_be_visible()
    expect(message).to_have_text("Henüz yorumunuz yok.")  # AC-my-comments-013/1


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-my-comments-014")
    # Yeni tarayıcı bağlamında `localStorage` boştur: `jwtToken` yoktur.
    page.goto("/comments")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-my-comments-014/1


# Yorumlarım sayfasında sayfalama


def test_second_page(page, api, base_url, record_property):
    record_property("wi", "AC-my-comments-015")
    article, _ = _new_article(api)
    _, token = _register(api)
    first = _comment(api, token, article, _unique("ilk-yorum"))
    for _number in range(20):
        _comment(api, token, article)

    _open_as(page, token, "/comments")
    expect(_go_links(page)).to_have_count(20)
    page.locator(".pagination").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/comments?page=2"))  # AC-my-comments-015/1
    expect(_go_links(page)).to_have_count(1)
    expect(page.get_by_text(first["body"], exact=True)).to_be_visible()  # AC-my-comments-015/2


# Listeden yoruma gitme


def test_go_link_scrolls_to_comment(page, api, base_url, record_property):
    record_property("wi", "AC-my-comments-016")
    article, _ = _new_article(api, body=LONG_BODY)
    _, token = _register(api)
    own = _comment(api, token, article)
    _, other_token = _register(api, "baska")
    for _number in range(10):
        _comment(api, other_token, article)

    _open_as(page, token, "/comments")
    _go_links(page).click()
    expect(page).to_have_url(_url(base_url, _target_path(article, own)))  # AC-my-comments-016/1
    # Bütün yorumlar yüklendikten sonraki konum doğrulanır.
    expect(page.locator(COMMENT_CARDS)).to_have_count(11)
    expect(_card(page, own)).to_be_in_viewport()  # AC-my-comments-016/2
    expect(_card(page, own)).to_have_class(TARGET_CLASS)
    expect(page.locator(".comment-target")).to_have_count(1)  # AC-my-comments-016/3


def test_title_link_scrolls_to_reply(page, api, base_url, record_property):
    record_property("wi", "AC-my-comments-017")
    article, _ = _new_article(api, body=LONG_BODY)
    _, other_token = _register(api, "baska")
    parent = _comment(api, other_token, article)
    _, token = _register(api)
    reply = _reply(api, token, article, parent)

    _open_as(page, token, "/comments")
    _title_link(page, article).click()
    expect(page).to_have_url(_url(base_url, _target_path(article, reply)))
    card = _card(page, reply, REPLY_CARDS)
    expect(card).to_be_in_viewport()  # AC-my-comments-017/1
    expect(card).to_have_class(TARGET_CLASS)  # AC-my-comments-017/2


# Uyarılı yazıda ve bulunamayan yorumda davranış


def test_warned_article_scrolls_after_read_button(page, api, record_property):
    record_property("wi", "AC-my-comments-018")
    article, _ = _new_article(api, body=LONG_BODY, contentWarning=_unique("uyari"))
    _, token = _register(api)
    own = _comment(api, token, article)

    # Yeni tarayıcı bağlamında uyarı onayı kaydı yoktur.
    _open_as(page, token, _target_path(article, own))
    page.get_by_role("button", name="Yine de oku", exact=True).click()
    expect(_card(page, own)).to_be_in_viewport()  # AC-my-comments-018/1


def test_address_of_deleted_comment_opens_article(page, api, record_property):
    record_property("wi", "AC-my-comments-019")
    article, _ = _new_article(api)
    _, token = _register(api)
    deleted = _comment(api, token, article)
    _, other_token = _register(api, "baska")
    remaining = _comment(api, other_token, article)
    _delete_comment(api, token, article, deleted)

    _open_as(page, token, _target_path(article, deleted))
    # Yorumlar yüklenmeden "bulunmaz" satırları boş yere geçmesin: kalan yorum beklenir.
    expect(_card(page, remaining)).to_be_visible()
    page.wait_for_load_state("networkidle")
    title = page.locator(".article-page").get_by_text(article["title"], exact=True).first
    expect(title).to_be_visible()  # AC-my-comments-019/1
    expect(page.locator(".comment-target")).to_have_count(0)  # AC-my-comments-019/2
    expect(page.locator(".error-messages")).to_have_count(0)  # AC-my-comments-019/3
