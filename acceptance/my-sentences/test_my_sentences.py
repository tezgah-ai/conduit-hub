"""my-sentences capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar ve yazılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `A`, `B` yazıları, başlıkları benzersiz olan yeni makalelerdir.
"""
import re
import uuid
from urllib.parse import parse_qs, quote, urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
SENTENCES_PATH = "/api/user/sentences"
NO_SENTENCES = {"sentences": [], "sentencesCount": 0}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PARAMS_INVALID = {"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}
TOO_LONG = {"errors": {"q": ["is too long (maximum is 100 characters)"]}}
SENTENCES_LINK = re.compile(r"Cümlelerim\s*$")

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


def _create_article(api, token, name="Makale", text="It takes a Jacobian"):
    fields = {"title": _unique(name), "description": "Ever wonder how?", "body": text}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_article(api, name="Makale", text="It takes a Jacobian"):
    """Yeni bir yazarın yayımlanmış makalesi -> (yazarın token'ı, makale)."""
    _, author_token = _register(api, "yazar")
    return author_token, _create_article(api, author_token, name, text)


def _save_sentence(api, token, article, text):
    """Ön koşul: cümle saklanır -> kaydın id'si."""
    highlight = {"highlight": {"text": text, "occurrence": 0}}
    status, body = api.post(f"/api/articles/{article['slug']}/highlights", highlight, token=token)
    assert status == 201, f"ön koşul: cümle saklanamadı ({status}, {body})"
    return body["highlight"]["id"]


def _user_with_sentences(api, *texts):
    """Metinleri tek bir yazıdan sırayla saklayan yeni kullanıcı -> (token, makale)."""
    _, article = _new_article(api, "A", "\n\n".join(texts))
    _, token = _register(api)
    for text in texts:
        _save_sentence(api, token, article, text)
    return token, article


def _list(api, token, query=""):
    """-> (status, gövde)"""
    path = f"{SENTENCES_PATH}?{query}" if query else SENTENCES_PATH
    return api.get(path, token=token)


def _listed(api, token, query=""):
    """Başarılı olması beklenen liste cevabının gövdesi."""
    status, body = _list(api, token, query)
    assert status == 200, f"GET {SENTENCES_PATH}?{query} başarısız ({status}, {body})"
    return body


def _texts(body):
    return [sentence["text"] for sentence in body["sentences"]]


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, token, path):
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _sentence_link(page, text):
    return page.get_by_role("link", name=text)


def _sentence_links(page, *texts):
    """Verilen cümlelerden birini taşıyan, ekranda görünen linkler (sayfadaki sırayla)."""
    any_of = re.compile("|".join(re.escape(text) for text in texts))
    return page.get_by_role("link").filter(has_text=any_of)


def _in_order(*texts):
    return [re.compile(re.escape(text)) for text in texts]


def _row(page, article, text):
    """Cümle linkini içeren ve başka yazıya link içermeyen en dıştaki eleman: cümlenin satırı."""
    href = f"/article/{article['slug']}"
    return _sentence_link(page, text).locator(
        f"xpath=ancestor::*[not(.//a[starts-with(@href, '/article/') and @href != '{href}'])][last()]"
    )


def _search_box(page):
    name = "Cümlelerde ara"
    return page.get_by_role("textbox", name=name).or_(page.get_by_role("searchbox", name=name))


def _is_elma_search(response):
    """`q=elma` taşıyan cümle listesi isteğinin cevabı mı."""
    url = urlsplit(response.url)
    return (
        response.request.method == "GET"
        and url.path.endswith(SENTENCES_PATH)
        and parse_qs(url.query).get("q") == ["elma"]
    )


# Saklanan cümleleri listeleme


def test_sentences_are_listed_newest_first(api, record_property):
    record_property("wi", "AC-my-sentences-001")
    first, second, third = _unique("cumle-bir"), _unique("cumle-iki"), _unique("cumle-uc")
    _, a = _new_article(api, "A", f"{first}\n\n{third}")
    _, b = _new_article(api, "B", second)
    _, token = _register(api)
    for article, text in ((a, first), (b, second), (a, third)):
        _save_sentence(api, token, article, text)
    status, body = _list(api, token)
    assert status == 200  # AC-my-sentences-001/1
    assert _texts(body) == [third, second, first]  # AC-my-sentences-001/2
    assert body["sentencesCount"] == 3  # AC-my-sentences-001/3
    sources = [
        (s["article"]["slug"], s["article"]["title"], s["article"]["author"]["username"], bool(s["savedAt"]))
        for s in body["sentences"]
    ]
    expected = [(x["slug"], x["title"], x["author"]["username"], True) for x in (a, b, a)]
    assert sources == expected  # AC-my-sentences-001/4


def test_removed_sentence_is_not_listed(api, record_property):
    record_property("wi", "AC-my-sentences-002")
    _, article = _new_article(api)
    _, token = _register(api)
    highlight_id = _save_sentence(api, token, article, "It takes a Jacobian")
    status, body = api.delete(f"/api/articles/{article['slug']}/highlights/{highlight_id}", token=token)
    assert status == 204, f"ön koşul: cümle kaldırılamadı ({status}, {body})"
    assert _listed(api, token) == NO_SENTENCES  # AC-my-sentences-002/1


def test_list_is_paginated(api, record_property):
    record_property("wi", "AC-my-sentences-003")
    token, _ = _user_with_sentences(api, "Birinci cümle.", "İkinci cümle.", "Üçüncü cümle.")
    body = _listed(api, token, "limit=1&offset=1")
    assert _texts(body) == ["İkinci cümle."]  # AC-my-sentences-003/1
    assert body["sentencesCount"] == 3  # AC-my-sentences-003/2


def test_invalid_limit_and_offset(api, record_property):
    record_property("wi", "AC-my-sentences-004")
    _, token = _register(api)
    status, body = _list(api, token, "limit=-1&offset=abc")
    assert status == 422  # AC-my-sentences-004/1
    assert body == PARAMS_INVALID  # AC-my-sentences-004/2


# Yazı değişse de saklanan cümle listede kalır


def test_sentence_survives_title_and_body_change(api, record_property):
    record_property("wi", "AC-my-sentences-005")
    sentence = _unique("saklanan-cumle")
    author_token, article = _new_article(api, text=sentence)
    _, token = _register(api)
    _save_sentence(api, token, article, sentence)
    changes = {"title": _unique("Yeni başlık"), "body": "Bambaşka bir gövde."}
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": changes}, token=author_token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    updated = body["article"]
    assert updated["slug"] != article["slug"], "ön koşul: slug değişmedi"

    listed = _listed(api, token)
    assert _texts(listed) == [sentence]  # AC-my-sentences-005/1
    source = listed["sentences"][0]["article"]
    assert (source["title"], source["slug"]) == (changes["title"], updated["slug"])  # AC-my-sentences-005/2


# Silinen yazının cümlesi listede görünmez


def test_sentence_of_deleted_article_is_hidden_until_restore(api, record_property):
    record_property("wi", "AC-my-sentences-006")
    sentence = _unique("kalici-cumle")
    author_token, article = _new_article(api, text=sentence)
    _, token = _register(api)
    _save_sentence(api, token, article, sentence)

    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert _list(api, token) == (200, NO_SENTENCES)  # AC-my-sentences-006/1

    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert _texts(_listed(api, token)) == [sentence]  # AC-my-sentences-006/2


# Cümle listesi yalnızca sahibinindir


def test_author_and_others_do_not_see_sentence(api, record_property):
    record_property("wi", "AC-my-sentences-007")
    sentence = _unique("gizli-cumle")
    author_token, article = _new_article(api, text=sentence)
    _, reader_token = _register(api)
    _save_sentence(api, reader_token, article, sentence)
    _, third_token = _register(api, "ucuncu")
    responses = [_list(api, token) for token in (author_token, third_token)]
    assert responses == [(200, NO_SENTENCES), (200, NO_SENTENCES)]  # AC-my-sentences-007/1


def test_list_requires_token(api, record_property):
    record_property("wi", "AC-my-sentences-008")
    status, body = api.get(SENTENCES_PATH)
    assert status == 401  # AC-my-sentences-008/1
    assert body == TOKEN_MISSING  # AC-my-sentences-008/2


# Cümlelerin içinde arama


def test_search_requires_all_words_in_sentence_text(api, record_property):
    record_property("wi", "AC-my-sentences-009")
    both = "bir elma ve bir armut"
    token, _ = _user_with_sentences(api, both, "yalnızca elma")
    _, titled = _new_article(api, "armut", "kiraz dalda")
    _save_sentence(api, token, titled, "kiraz dalda")
    body = _listed(api, token, "q=ARMUT%20ELMA")
    assert _texts(body) == [both]  # AC-my-sentences-009/1
    assert body["sentencesCount"] == 1  # AC-my-sentences-009/2


def test_search_treats_special_characters_as_text(api, record_property):
    record_property("wi", "AC-my-sentences-010")
    token, _ = _user_with_sentences(api, "indirim 50%_ oldu", "kod 50ab oldu")
    body = _listed(api, token, f"q={quote('50%_', safe='')}")
    assert _texts(body) == ["indirim 50%_ oldu"]  # AC-my-sentences-010/1


# Cümle arama metninin sınırları


def test_blank_search_does_not_filter(api, record_property):
    record_property("wi", "AC-my-sentences-011")
    token, _ = _user_with_sentences(api, "ilk cümle", "ikinci cümle")
    body = _listed(api, token, "q=%20%20%20")
    assert body["sentencesCount"] == 2  # AC-my-sentences-011/1


def test_search_length_limit_and_nul_character(api, record_property):
    record_property("wi", "AC-my-sentences-012")
    token, _ = _user_with_sentences(api, "bir cümle")
    too_long, longest, nul = [_list(api, token, f"q={value}") for value in ("a" * 101, "a" * 100, "%00")]
    assert too_long == (422, TOO_LONG)  # AC-my-sentences-012/1
    assert longest[0] == 200  # AC-my-sentences-012/2
    assert nul == (200, NO_SENTENCES)  # AC-my-sentences-012/3


# Cümlelerim sayfası


def test_reading_list_links_to_sentences(page, api, base_url, record_property):
    record_property("wi", "AC-my-sentences-013")
    a_text, b_text = _unique("a-cumlesi"), _unique("b-cumlesi")
    _, a = _new_article(api, "A", a_text)
    _, b = _new_article(api, "B", b_text)
    _, token = _register(api)
    _save_sentence(api, token, a, a_text)
    _save_sentence(api, token, b, b_text)

    _open_as(page, token, "/reading-list")
    page.get_by_role("link", name=SENTENCES_LINK).click()
    expect(page).to_have_url(_url(base_url, "/sentences"))  # AC-my-sentences-013/1
    expect(_sentence_links(page, a_text, b_text)).to_have_text(_in_order(b_text, a_text))  # AC-my-sentences-013/2
    for article, text in ((b, b_text), (a, a_text)):
        row = _row(page, article, text)
        for shown in (article["title"], article["author"]["username"]):
            expect(row.get_by_text(shown).first).to_be_visible()  # AC-my-sentences-013/3


def test_sentence_and_title_open_article(page, api, base_url, record_property):
    record_property("wi", "AC-my-sentences-014")
    sentence = _unique("tiklanan-cumle")
    token, a = _user_with_sentences(api, sentence)
    article_url = _url(base_url, f"/article/{a['slug']}")
    _open_as(page, token, "/sentences")
    _sentence_link(page, sentence).click()
    expect(page).to_have_url(article_url)  # AC-my-sentences-014/1
    page.goto("/sentences")
    expect(page).to_have_url(_url(base_url, "/sentences"))
    page.get_by_role("link", name=a["title"], exact=True).click()
    expect(page).to_have_url(article_url)  # AC-my-sentences-014/2


# Cümlelerim sayfasının boş ve oturumsuz hali


def test_empty_sentences_page(page, api, record_property):
    record_property("wi", "AC-my-sentences-015")
    _, token = _register(api)
    _open_as(page, token, "/sentences")
    message = page.locator(".empty-feed-message")
    expect(message).to_be_visible()
    expect(message).to_have_text("Henüz saklı cümleniz yok.")  # AC-my-sentences-015/1


def test_visitor_is_sent_to_login(page, base_url, record_property):
    record_property("wi", "AC-my-sentences-016")
    # Yeni tarayıcı bağlamında `localStorage` boştur: `jwtToken` yoktur.
    page.goto("/sentences")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-my-sentences-016/1


def test_long_sentence_fits_phone(page, api, record_property):
    record_property("wi", "AC-my-sentences-017")
    sentence = "w" * 200
    token, _ = _user_with_sentences(api, sentence)
    page.set_viewport_size({"width": 360, "height": 740})
    _open_as(page, token, "/sentences")
    expect(_sentence_link(page, sentence)).to_be_visible()
    assert page.evaluate(_FULLY_SHOWN_JS, [sentence])  # AC-my-sentences-017/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-my-sentences-017/2


# Cümlelerim sayfasında arama


def test_typing_filters_sentences(page, api, record_property):
    record_property("wi", "AC-my-sentences-018")
    apple, pear = "Bahçede kırmızı elma durur.", "Sepette sarı armut bekler."
    token, _ = _user_with_sentences(api, apple, pear)
    _open_as(page, token, "/sentences")
    links = _sentence_links(page, apple, pear)
    # Liste yüklenmeden kutuya yazılmasın.
    expect(links).to_have_count(2)
    _search_box(page).fill("elma")
    expect(links).to_have_text(_in_order(apple))  # AC-my-sentences-018/1
    expect(page).to_have_url(re.compile(r"/sentences\?(.*&)?q=elma(&|$)"))  # AC-my-sentences-018/2
    page.reload()
    expect(_search_box(page)).to_have_value("elma")
    expect(links).to_have_text(_in_order(apple))  # AC-my-sentences-018/3
    _search_box(page).fill("")
    for sentence in (apple, pear):
        expect(_sentence_link(page, sentence)).to_be_visible()  # AC-my-sentences-018/4


def test_search_without_matching_sentence(page, api, record_property):
    record_property("wi", "AC-my-sentences-019")
    sentence = "Saklı duran bir cümle."
    token, _ = _user_with_sentences(api, sentence)
    _open_as(page, token, "/sentences")
    expect(_sentence_link(page, sentence)).to_be_visible()
    _search_box(page).fill(_unique("gecmeyen"))
    message = page.locator(".empty-feed-message")
    expect(message).to_be_visible()
    expect(message).to_have_text("Aramanızla eşleşen cümle yok.")  # AC-my-sentences-019/1


# Cümlelerim sayfasında sayfalama


def test_second_page_and_search(page, api, base_url, record_property):
    record_property("wi", "AC-my-sentences-020")
    first = "İlk saklanan elma cümlesi."
    others = [f"Başka cümle {number}." for number in range(20)]
    token, _ = _user_with_sentences(api, first, *others)
    _open_as(page, token, "/sentences")
    links = _sentence_links(page, first, "Başka cümle")
    page.locator(".pagination").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, "/sentences?page=2"))
    expect(links).to_have_text(_in_order(first))  # AC-my-sentences-020/1
    # Eski ikinci sayfa da yalnızca ilk cümleyi gösterir: önce aramanın kendi cevabı beklenir.
    with page.expect_response(_is_elma_search) as search:
        _search_box(page).fill("elma")
    expect(page).not_to_have_url(re.compile(r"[?&]page="))  # AC-my-sentences-020/2
    found = search.value
    assert found.status == 200 and _texts(found.json()) == [first], found.url
    # Cevabın ekrana işlenmesi için iki kare beklenir.
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
    expect(links).to_have_text(_in_order(first))  # AC-my-sentences-020/3
    expect(page.locator(".empty-feed-message")).to_be_hidden()
