"""my-notes capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar ve yazılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `A`, `B`, `C` yazıları, başlıkları benzersiz olan yeni makalelerdir.
"""
import re
import uuid
from urllib.parse import parse_qs, quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
NOTES_PATH = "/api/user/notes"
NO_NOTES = {"notes": [], "notesCount": 0}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PARAMS_INVALID = {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}
TOO_LONG = {"errors": {"q": ["is too long (maximum is 100 characters)"]}}
NOTES_LINK = re.compile(r"Notlarım\s*$")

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


def _create_article(api, token, name="Makale"):
    fields = {"title": _unique(name), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _articles(api, *names):
    """Yeni bir yazarın, verilen adlarla yayımlanmış makaleleri."""
    _, author_token = _register(api, "yazar")
    return [_create_article(api, author_token, name) for name in names]


def _save_note(api, token, article, text):
    """Ön koşul: not kaydedilir."""
    status, body = api.put(f"/api/articles/{article['slug']}/note", {"note": {"body": text}}, token=token)
    assert status == 200, f"ön koşul: not kaydedilemedi ({status}, {body})"


def _user_with_notes(api, *texts):
    """Her metin için ayrı bir makaleye sırayla not düşmüş yeni kullanıcı -> (token, makaleler)."""
    names = [chr(ord("A") + index) for index in range(len(texts))]
    articles = _articles(api, *names)
    _, token = _register(api)
    for article, text in zip(articles, texts):
        _save_note(api, token, article, text)
    return token, articles


def _list(api, token, query=""):
    """-> (status, gövde)"""
    path = f"{NOTES_PATH}?{query}" if query else NOTES_PATH
    return api.get(path, token=token)


def _listed(api, token, query=""):
    """Başarılı olması beklenen liste cevabının gövdesi."""
    status, body = _list(api, token, query)
    assert status == 200, f"GET {NOTES_PATH}?{query} başarısız ({status}, {body})"
    return body


def _titles(body):
    return [note["article"]["title"] for note in body["notes"]]


def _bodies(body):
    return [note["body"] for note in body["notes"]]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _title_links(page):
    return page.locator('a[href^="/article/"]')


def _title_link(page, article):
    return page.get_by_role("link", name=article["title"], exact=True)


def _row(page, article):
    """Başlık linkini içeren ve başka yazı linki içermeyen en dıştaki eleman: notun satırı."""
    return _title_link(page, article).locator(
        "xpath=ancestor::*[count(.//a[starts-with(@href, '/article/')]) = 1][last()]"
    )


def _search_box(page):
    name = "Notlarda ara"
    return page.get_by_role("textbox", name=name).or_(page.get_by_role("searchbox", name=name))


def _is_elma_search(response):
    """`q=elma` taşıyan not listesi isteğinin cevabı mı."""
    url = urlsplit(response.url)
    return (
        response.request.method == "GET"
        and url.path.endswith(NOTES_PATH)
        and parse_qs(url.query).get("q") == ["elma"]
    )


# Kendi notlarını listeleme


def test_notes_are_listed_newest_first(api, record_property):
    record_property("wi", "AC-my-notes-001")
    texts = [_unique("not-a"), _unique("not-b"), _unique("not-c")]
    token, (a, b, c) = _user_with_notes(api, *texts)
    status, body = _list(api, token)
    assert status == 200  # AC-my-notes-001/1
    assert _titles(body) == [c["title"], b["title"], a["title"]]  # AC-my-notes-001/2
    assert body["notesCount"] == 3  # AC-my-notes-001/3
    assert _bodies(body) == list(reversed(texts))  # AC-my-notes-001/4
    filled = [
        bool(note["article"]["slug"] and note["article"]["author"]["username"] and note["updatedAt"])
        for note in body["notes"]
    ]
    assert filled == [True, True, True], body  # AC-my-notes-001/5


def test_edited_note_moves_to_top(api, record_property):
    record_property("wi", "AC-my-notes-002")
    token, (a, b) = _user_with_notes(api, "a notu", "b notu")
    new_text = _unique("yeni-metin")
    _save_note(api, token, a, new_text)
    body = _listed(api, token)
    assert _titles(body) == [a["title"], b["title"]]  # AC-my-notes-002/1
    assert body["notes"][0]["body"] == new_text  # AC-my-notes-002/2


def test_deleted_note_is_not_listed(api, record_property):
    record_property("wi", "AC-my-notes-003")
    token, (article,) = _user_with_notes(api, "silinecek not")
    status, body = api.delete(f"/api/articles/{article['slug']}/note", token=token)
    assert status == 204, f"ön koşul: not silinemedi ({status}, {body})"
    assert _listed(api, token) == NO_NOTES  # AC-my-notes-003/1


def test_list_is_paginated(api, record_property):
    record_property("wi", "AC-my-notes-004")
    token, (_a, b, _c) = _user_with_notes(api, "a notu", "b notu", "c notu")
    body = _listed(api, token, "limit=1&offset=1")
    assert _titles(body) == [b["title"]]  # AC-my-notes-004/1
    assert body["notesCount"] == 3  # AC-my-notes-004/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-my-notes-005")
    _, token = _register(api)
    status, body = _list(api, token, "limit=-1&offset=abc")
    assert status == 422  # AC-my-notes-005/1
    assert body == PARAMS_INVALID  # AC-my-notes-005/2


# Not listesi yalnızca sahibinindir


def test_author_and_others_do_not_see_note(api, record_property):
    record_property("wi", "AC-my-notes-006")
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token)
    _, reader_token = _register(api)
    _save_note(api, reader_token, article, _unique("gizli-not"))
    _, third_token = _register(api, "ucuncu")
    responses = [_list(api, token) for token in (author_token, third_token)]
    assert responses == [(200, NO_NOTES), (200, NO_NOTES)]  # AC-my-notes-006/1


def test_list_requires_token(api, record_property):
    record_property("wi", "AC-my-notes-007")
    status, body = api.get(NOTES_PATH)
    assert status == 401  # AC-my-notes-007/1
    assert body == TOKEN_MISSING  # AC-my-notes-007/2


# Silinen yazının notu listede görünmez


def test_note_of_deleted_article_is_hidden_until_restore(api, record_property):
    record_property("wi", "AC-my-notes-008")
    _, author_token = _register(api, "yazar")
    article = _create_article(api, author_token)
    _, token = _register(api)
    text = _unique("kalici-not")
    _save_note(api, token, article, text)

    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert _list(api, token) == (200, NO_NOTES)  # AC-my-notes-008/1

    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert _bodies(_listed(api, token)) == [text]  # AC-my-notes-008/2


# Notların içinde arama


def test_search_requires_all_words_in_note_text(api, record_property):
    record_property("wi", "AC-my-notes-009")
    both = "bir elma ve bir armut"
    token, (a, b) = _user_with_notes(api, both, "yalnızca elma")
    (c,) = _articles(api, "armut")
    _save_note(api, token, c, "kiraz")
    body = _listed(api, token, "q=ARMUT%20ELMA")
    assert [(note["article"]["title"], note["body"]) for note in body["notes"]] == [(a["title"], both)]  # AC-my-notes-009/1
    assert body["notesCount"] == 1  # AC-my-notes-009/2


def test_search_treats_special_characters_as_text(api, record_property):
    record_property("wi", "AC-my-notes-010")
    token, _ = _user_with_notes(api, "indirim 50%_ oldu", "kod 50ab oldu")
    body = _listed(api, token, f"q={quote('50%_', safe='')}")
    assert _bodies(body) == ["indirim 50%_ oldu"]  # AC-my-notes-010/1


# Not arama metninin sınırları


def test_blank_search_does_not_filter(api, record_property):
    record_property("wi", "AC-my-notes-011")
    token, _ = _user_with_notes(api, "ilk not", "ikinci not")
    body = _listed(api, token, "q=%20%20%20")
    assert body["notesCount"] == 2  # AC-my-notes-011/1


def test_search_length_limit_and_nul_character(api, record_property):
    record_property("wi", "AC-my-notes-012")
    token, _ = _user_with_notes(api, "bir not")
    too_long, longest, nul = [_list(api, token, f"q={value}") for value in ("a" * 101, "a" * 100, "%00")]
    assert too_long == (422, TOO_LONG)  # AC-my-notes-012/1
    assert longest[0] == 200  # AC-my-notes-012/2
    assert nul == (200, NO_NOTES)  # AC-my-notes-012/3


# Notlarım sayfası


def test_reading_list_links_to_notes(page, api, base_url, record_property):
    record_property("wi", "AC-my-notes-013")
    _, a_author_token = _register(api, "yazar-a")
    _, b_author_token = _register(api, "yazar-b")
    a = _create_article(api, a_author_token, "A")
    b = _create_article(api, b_author_token, "B")
    _, token = _register(api)
    a_text, b_text = _unique("a-notu"), _unique("b-notu")
    _save_note(api, token, a, a_text)
    _save_note(api, token, b, b_text)

    _open_as(page, token, "/reading-list")
    page.get_by_role("link", name=NOTES_LINK).click()
    expect(page).to_have_url(_url(base_url, "/notes"))  # AC-my-notes-013/1
    expect(_title_links(page)).to_have_text([b["title"], a["title"]])  # AC-my-notes-013/2
    for article, text in ((b, b_text), (a, a_text)):
        author = re.escape(article["author"]["username"])
        both = re.compile(rf"(?=.*{author})(?=.*{re.escape(text)})", re.DOTALL)
        expect(_row(page, article)).to_contain_text(both, use_inner_text=True)  # AC-my-notes-013/3


def test_title_link_opens_article(page, api, base_url, record_property):
    record_property("wi", "AC-my-notes-014")
    token, (a,) = _user_with_notes(api, "a notu")
    _open_as(page, token, "/notes")
    _title_link(page, a).click()
    expect(page).to_have_url(_url(base_url, f"/article/{a['slug']}"))  # AC-my-notes-014/1


def test_empty_notes_page(page, api, record_property):
    record_property("wi", "AC-my-notes-015")
    _, token = _register(api)
    _open_as(page, token, "/notes")
    expect(page.locator(".empty-feed-message")).to_have_text("Henüz notunuz yok.")  # AC-my-notes-015/1


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-my-notes-016")
    # Yeni tarayıcı bağlamında `localStorage` boştur: `jwtToken` yoktur.
    page.goto("/notes")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-my-notes-016/1


def test_long_multiline_note_fits_phone(page, api, record_property):
    record_property("wi", "AC-my-notes-017")
    first_line, long_line = _unique("ilk-satir"), "w" * 200
    token, _ = _user_with_notes(api, f"{first_line}\n{long_line}")
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, "/notes")
    expect(page.locator("body")).to_contain_text(long_line)
    # `inner_text` yalnızca ekranda gerçekten ayrılan satırları ayırır; kendiliğinden sarma satır sonu eklemez.
    rendered = page.locator("body").inner_text()
    separate = re.search(rf"{first_line}[ \t]*\n\s*{long_line}", rendered)
    shown = page.evaluate(_FULLY_SHOWN_JS, [first_line, long_line])
    assert separate and shown, (shown, rendered)  # AC-my-notes-017/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-my-notes-017/2


# Notlarım sayfasında arama


def test_typing_filters_notes(page, api, record_property):
    record_property("wi", "AC-my-notes-018")
    token, (a, b) = _user_with_notes(api, "elma", "armut")
    _open_as(page, token, "/notes")
    # Liste yüklenmeden kutuya yazılmasın.
    expect(_title_links(page)).to_have_count(2)
    _search_box(page).fill("elma")
    expect(_title_links(page)).to_have_text([a["title"]])  # AC-my-notes-018/1
    expect(page).to_have_url(re.compile(r"/notes\?(.*&)?q=elma(&|$)"))  # AC-my-notes-018/2
    page.reload()
    expect(_search_box(page)).to_have_value("elma")
    expect(_title_links(page)).to_have_text([a["title"]])  # AC-my-notes-018/3
    _search_box(page).fill("")
    expect(_title_link(page, a)).to_be_visible()
    expect(_title_link(page, b)).to_be_visible()  # AC-my-notes-018/4


def test_search_without_matching_note(page, api, record_property):
    record_property("wi", "AC-my-notes-019")
    token, _ = _user_with_notes(api, "bir not")
    _open_as(page, token, "/notes")
    expect(_title_links(page)).to_have_count(1)
    _search_box(page).fill(_unique("gecmeyen"))
    expect(page.locator(".empty-feed-message")).to_have_text("Aramanızla eşleşen not yok.")  # AC-my-notes-019/1


# Notlarım sayfasında sayfalama


def test_second_page_and_search(page, api, base_url, record_property):
    record_property("wi", "AC-my-notes-020")
    token, articles = _user_with_notes(api, "elma", *[f"baska not {number}" for number in range(20)])
    first = articles[0]
    _open_as(page, token, "/notes")
    page.locator(".pagination").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/notes?page=2"))
    expect(_title_links(page)).to_have_text([first["title"]])  # AC-my-notes-020/1
    # Eski ikinci sayfa da yalnızca ilk notu gösterir: önce aramanın kendi cevabı beklenir.
    with page.expect_response(_is_elma_search) as search:
        _search_box(page).fill("elma")
    expect(page).not_to_have_url(re.compile(r"[?&]page="))  # AC-my-notes-020/2
    found = search.value
    assert found.status == 200 and _titles(found.json()) == [first["title"]], found.url
    # Cevabın ekrana işlenmesi için iki kare beklenir.
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
    expect(_title_links(page)).to_have_text([first["title"]])  # AC-my-notes-020/3
    expect(page.locator(".empty-feed-message")).to_be_hidden()
