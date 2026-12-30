"""article-highlights capability acceptance test'leri (black-box).

Senaryolardaki `ali` ve `veli` kullanıcıları her testte benzersiz bir son ekle üretilir;
testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
TEXT_BLANK = {"errors": {"text": ["can't be blank"]}}
TEXT_INVALID = {"errors": {"text": ["is invalid"]}}
TEXT_TOO_LONG = {"errors": {"text": ["is too long (maximum is 1000 characters)"]}}
OCCURRENCE_INVALID = {"errors": {"occurrence": ["is invalid"]}}
LIMIT_REACHED = {"errors": {"highlights": ["limit reached"]}}

SENTENCE = "Birinci cümle."
OTHER_SENTENCE = "İkinci cümle burada durur."
BODY = f"{SENTENCE}\n\n{OTHER_SENTENCE}"
SAVE_BUTTON = "Sakla"
REMOVE_BUTTON = "Kaldır"
HEADING = "Sakladığım cümleler"
GONE_NOTE = "Yazıda artık yok"
MIN_CONTRAST = 4.5
TRANSPARENT = "rgba(0, 0, 0, 0)"
PHONE = {"width": 360, "height": 740}

# Verilen iki öğe arasında, `first` metninin başından `last` metninin sonuna kadar seçer ve
# fare/dokunma bırakma olaylarını gönderir (`selectionchange` tarayıcıdan kendiliğinden gelir).
_SELECT_JS = """
([startElement, first, endElement, last]) => {
    const locate = (element, offset, isEnd) => {
        const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
        let remaining = offset;
        for (let node = walker.nextNode(); node; node = walker.nextNode()) {
            if (remaining < node.length || (isEnd && remaining === node.length)) return [node, remaining];
            remaining -= node.length;
        }
        throw new Error('seçilecek yer bulunamadı');
    };
    const from = startElement.textContent.indexOf(first);
    const to = endElement.textContent.indexOf(last);
    if (from < 0 || to < 0) throw new Error('seçilecek metin bulunamadı');
    const [startNode, startOffset] = locate(startElement, from, false);
    const [endNode, endOffset] = locate(endElement, to + last.length, true);
    window.getSelection().removeAllRanges();
    window.getSelection().setBaseAndExtent(startNode, startOffset, endNode, endOffset);
    endElement.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
    endElement.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
}
"""

# Gövdenin boşluk olmayan karakterlerini `mark.highlight` içinde olanlar ve olmayanlar diye ayırır.
_MARKED_JS = """
body => {
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    let marked = '', unmarked = '';
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const text = node.textContent.replace(/\\s+/g, '');
        if (node.parentElement.closest('mark.highlight')) marked += text;
        else unmarked += text;
    }
    return [marked, unmarked];
}
"""

# İşaretli metnin rengini, işaret zeminini ve işaretin arkasındaki sayfa zeminini ata zeminleriyle boyayarak okur.
_MARK_COLORS_JS = """
mark => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = color => {
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const backdrop = element => {
        const chain = [];
        for (let node = element; node; node = node.parentElement) chain.unshift(node);
        paint('#ffffff');
        for (const node of chain) paint(getComputedStyle(node).backgroundColor);
    };
    backdrop(mark.parentElement);
    const page = pixel();
    backdrop(mark);
    const background = pixel();
    paint(getComputedStyle(mark).color);
    return { page, background, color: pixel() };
}
"""

# Butonun görünüm alanında olduğunu ve ortası ile kenarlarında üstünün başka öğeyle örtülmediğini okur.
_UNCOVERED_JS = """
button => {
    const rect = button.getBoundingClientRect();
    const inside = rect.width > 0 && rect.height > 0 && rect.left >= 0 && rect.top >= 0
        && rect.right <= window.innerWidth && rect.bottom <= window.innerHeight;
    const x = rect.left + rect.width / 2, y = rect.top + rect.height / 2;
    const points = [[x, y], [x, rect.top + 3], [x, rect.bottom - 3], [rect.left + 3, y], [rect.right - 3, y]];
    const uncovered = points.every(([px, py]) => button.contains(document.elementFromPoint(px, py)));
    return [inside, uncovered];
}
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="ali"):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": BODY}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published_article(api, **overrides):
    """-> (yazarın token'ı, makale)"""
    token = _register(api, "veli")
    return token, _create_article(api, token, **overrides)


def _update_article(api, token, slug, **fields):
    status, body = api.put(f"/api/articles/{slug}", {"article": fields}, token=token)
    assert status == 200, f"ön koşul: makale güncellenemedi ({status}, {body})"
    return body["article"]


def _path(slug):
    return f"/api/articles/{slug}/highlights"


def _payload(text, occurrence=0):
    return {"highlight": {"text": text, "occurrence": occurrence}}


def _post(api, token, slug, text, occurrence=0):
    """-> (status, gövde)"""
    return api.post(_path(slug), _payload(text, occurrence), token=token)


def _save(api, token, slug, text):
    """Ön koşul: cümle saklanır -> kaydın id'si."""
    status, body = _post(api, token, slug, text)
    assert status == 201, f"ön koşul: cümle saklanamadı ({status}, {body})"
    return body["highlight"]["id"]


def _list(api, token, slug):
    """Ön koşul: liste 200 döner -> `highlights`."""
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"saklanan cümleler okunamadı ({status}, {body})"
    return body["highlights"]


def _texts(items):
    return [item["text"] for item in items]


def _user_with_highlight(api, text=SENTENCE, **overrides):
    """-> (kullanıcının token'ı, yazarın token'ı, makale, kayıt id'si)"""
    author_token, article = _published_article(api, **overrides)
    token = _register(api)
    return token, author_token, article, _save(api, token, article["slug"], text)


# Tarayıcı yardımcıları


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _eventually(page, read, done):
    """Renk geçişleri ve gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_as(page, token, slug):
    """Token'ı localStorage'a yazıp makale sayfasını açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    expect(page.locator(".navbar").get_by_role("link", name="Ayarlar")).to_be_visible()
    _wait_for_article(page)


def _paragraph(page, index):
    return page.locator(".article-content p").nth(index)


def _select(page, start, first, end=None, last=None):
    """`start` öğesindeki `first` metninden `end` öğesindeki `last` metninin sonuna kadar seçer."""
    end_handle = (end or start).element_handle()
    page.evaluate(_SELECT_JS, [start.element_handle(), first, end_handle, last or first])


def _save_button(page):
    return page.get_by_role("button", name=SAVE_BUTTON, exact=True)


def _click_save(page):
    """`Sakla` butonu görününce basar ve kayıt isteğinin cevabını bekler."""
    expect(_save_button(page)).to_be_visible()
    with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/highlights")):
        _save_button(page).click()


def _marks(page):
    return page.locator(".article-content mark.highlight")


def _mark(page, text):
    return _marks(page).filter(has_text=text)


def _marked(page):
    """-> (işaretli karakterler, işaretsiz karakterler); boşluklar atılır."""
    return page.locator(".article-content").evaluate(_MARKED_JS)


def _squash(text):
    return re.sub(r"\s+", "", text)


def _section(page):
    return page.locator(".article-highlights")


def _item(page, text):
    return _section(page).get_by_role("listitem").filter(has_text=text)


def _error(page, text):
    return _section(page).locator(".error-messages li").filter(has_text=_exact(text))


# Cümle saklama ve kaldırma


def test_sentence_is_saved_and_listed(api, record_property):
    record_property("wi", "AC-article-highlights-001")
    _, article = _published_article(api)
    token = _register(api)
    status, body = _post(api, token, article["slug"], SENTENCE)
    assert status == 201  # AC-article-highlights-001/1
    saved = body["highlight"]
    assert (saved.get("id") is not None, saved.get("text"), saved.get("occurrence")) == (True, SENTENCE, 0)  # AC-article-highlights-001/2
    listed = [(h.get("id"), h.get("text"), h.get("occurrence")) for h in _list(api, token, article["slug"])]
    assert listed == [(saved["id"], SENTENCE, 0)]  # AC-article-highlights-001/3


def test_same_sentence_is_not_saved_twice(api, record_property):
    record_property("wi", "AC-article-highlights-002")
    token, _, article, first_id = _user_with_highlight(api)
    status, body = _post(api, token, article["slug"], SENTENCE)
    assert (status, body["highlight"]["id"]) == (200, first_id)  # AC-article-highlights-002/1
    assert len(_list(api, token, article["slug"])) == 1  # AC-article-highlights-002/2


def test_remove_can_be_repeated(api, record_property):
    record_property("wi", "AC-article-highlights-003")
    token, _, article, highlight_id = _user_with_highlight(api)
    path = f"{_path(article['slug'])}/{highlight_id}"
    statuses = [api.delete(path, token=token)[0] for _number in range(2)]
    assert statuses == [204, 204]  # AC-article-highlights-003/1
    assert api.get(_path(article["slug"]), token=token) == (200, {"highlights": []})  # AC-article-highlights-003/2


# Saklanan cümle yalnızca sahibine aittir


def test_author_cannot_see_or_remove_highlight(api, record_property):
    record_property("wi", "AC-article-highlights-004")
    ali_token, veli_token, article, highlight_id = _user_with_highlight(api)
    veli_list = api.get(_path(article["slug"]), token=veli_token)
    delete_status, _body = api.delete(f"{_path(article['slug'])}/{highlight_id}", token=veli_token)
    assert veli_list == (200, {"highlights": []})  # AC-article-highlights-004/1
    assert delete_status == 204  # AC-article-highlights-004/2
    assert _texts(_list(api, ali_token, article["slug"])) == [SENTENCE]  # AC-article-highlights-004/3


def test_highlights_require_token(api, record_property):
    record_property("wi", "AC-article-highlights-005")
    _, article = _published_article(api)
    path = _path(article["slug"])
    responses = [api.get(path), api.post(path, _payload(SENTENCE)), api.delete(f"{path}/1")]
    assert [status for status, _body in responses] == [401, 401, 401]  # AC-article-highlights-005/1
    assert [body for _status, body in responses] == [TOKEN_MISSING] * 3  # AC-article-highlights-005/2


# Saklanan cümlenin sınırları


def test_blank_and_non_string_text_are_rejected(api, record_property):
    record_property("wi", "AC-article-highlights-006")
    _, article = _published_article(api)
    token = _register(api)
    path = _path(article["slug"])
    empty = api.post(path, {}, token=token)
    blank = api.post(path, _payload("   \n  "), token=token)
    number = api.post(path, _payload(5), token=token)
    assert [empty, blank] == [(422, TEXT_BLANK)] * 2  # AC-article-highlights-006/1
    assert number == (422, TEXT_INVALID)  # AC-article-highlights-006/2


def test_text_length_limit(api, record_property):
    record_property("wi", "AC-article-highlights-007")
    _, article = _published_article(api)
    token = _register(api)
    first_status, _body = _post(api, token, article["slug"], "a" * 1000)
    second = _post(api, token, article["slug"], "b" * 1001)
    assert first_status == 201  # AC-article-highlights-007/1
    assert second == (422, TEXT_TOO_LONG)  # AC-article-highlights-007/2


def test_nul_character_and_negative_occurrence_are_rejected(api, record_property):
    record_property("wi", "AC-article-highlights-008")
    _, article = _published_article(api)
    token = _register(api)
    nul = _post(api, token, article["slug"], "Birinci\u0000cümle.")
    negative = _post(api, token, article["slug"], SENTENCE, -1)
    assert nul == (422, TEXT_INVALID)  # AC-article-highlights-008/1
    assert negative == (422, OCCURRENCE_INVALID)  # AC-article-highlights-008/2


def test_highlight_count_limit(api, record_property):
    record_property("wi", "AC-article-highlights-009")
    _, article = _published_article(api)
    token = _register(api)
    for number in range(100):
        _save(api, token, article["slug"], f"Cümle {number}.")
    response = _post(api, token, article["slug"], "Cümle 100.")
    assert response == (422, LIMIT_REACHED)  # AC-article-highlights-009/1
    assert len(_list(api, token, article["slug"])) == 100  # AC-article-highlights-009/2


# Saklanan cümle makale değişse de korunur


def test_draft_and_missing_article_are_not_found(api, record_property):
    record_property("wi", "AC-article-highlights-010")
    token = _register(api, "veli")
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    responses = [_post(api, token, slug, SENTENCE) for slug in (draft["slug"], _unique("olmayan"))]
    assert [status for status, _body in responses] == [404, 404]  # AC-article-highlights-010/1
    assert [body for _status, body in responses] == [ARTICLE_NOT_FOUND] * 2  # AC-article-highlights-010/2


def test_highlight_survives_title_and_body_change(api, record_property):
    record_property("wi", "AC-article-highlights-011")
    token, author_token, article, _ = _user_with_highlight(api)
    updated = _update_article(
        api, author_token, article["slug"], title=_unique("Yeni başlık"), body="Bambaşka bir gövde."
    )
    assert updated["slug"] != article["slug"], "ön koşul: slug değişmedi"
    assert _texts(_list(api, token, updated["slug"])) == [SENTENCE]  # AC-article-highlights-011/1


def test_highlight_survives_restore(api, record_property):
    record_property("wi", "AC-article-highlights-012")
    token, author_token, article, _ = _user_with_highlight(api)
    status, body = api.delete(f"/api/articles/{article['slug']}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.get(_path(article["slug"]), token=token)
    assert status == 404, f"ön koşul: silinen makalenin liste adresi 404 dönmedi ({status}, {body})"
    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=author_token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert _texts(_list(api, token, body["article"]["slug"])) == [SENTENCE]  # AC-article-highlights-012/1


# Yazıda seçip saklama


def test_save_sentence_on_page(page, api, record_property):
    record_property("wi", "AC-article-highlights-013")
    _, article = _published_article(api)
    token = _register(api)
    _open_as(page, token, article["slug"])
    _select(page, _paragraph(page, 0), SENTENCE)
    _click_save(page)
    expect(_mark(page, SENTENCE)).to_be_visible()  # AC-article-highlights-013/1
    expect(_section(page).get_by_text(HEADING, exact=True)).to_be_visible()
    expect(_section(page).get_by_text(SENTENCE)).to_be_visible()  # AC-article-highlights-013/2
    page.reload()
    expect(_mark(page, SENTENCE)).to_be_visible()  # AC-article-highlights-013/3


def test_no_save_button_outside_body_or_for_visitor(page, api, record_property):
    record_property("wi", "AC-article-highlights-014")
    token, _, article, _ = _user_with_highlight(api)
    _open_as(page, token, article["slug"])
    # Ön koşul: gövdedeki seçimde buton çıkar; yoksa sonraki satırlar boş yere geçerdi.
    expect(_mark(page, SENTENCE)).to_be_visible()
    _select(page, _paragraph(page, 1), OTHER_SENTENCE)
    expect(_save_button(page)).to_be_visible()
    page.reload()
    _wait_for_article(page)
    expect(_mark(page, SENTENCE)).to_be_visible()
    _select(page, page.locator(".article-page h1"), article["title"])
    page.wait_for_timeout(1000)  # geç çıkan bir buton da yakalansın
    after_title = _save_button(page).locator("visible=true").count()
    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    _select(page, _paragraph(page, 1), OTHER_SENTENCE)
    page.wait_for_timeout(1000)
    for_visitor = _save_button(page).locator("visible=true").count()
    assert [after_title, for_visitor] == [0, 0]  # AC-article-highlights-014/1
    assert [page.locator("mark.highlight").count(), _section(page).count()] == [0, 0]  # AC-article-highlights-014/2


def test_formatted_selection_across_paragraphs(page, api, record_property):
    record_property("wi", "AC-article-highlights-015")
    body = "Elma bahçede **olgun kırmızı** duruyor akşamüstü.\n\nArmut sepette bekliyor sabahtan beri."
    _, article = _published_article(api, body=body)
    token = _register(api)
    _open_as(page, token, article["slug"])
    _select(page, _paragraph(page, 0), "bahçede", _paragraph(page, 1), "Armut sepette")
    _click_save(page)
    expect(_marks(page).first).to_be_visible()
    page.reload()
    _wait_for_article(page)
    expected = _squash("bahçede olgun kırmızı duruyor akşamüstü. Armut sepette")
    marked, unmarked = _eventually(page, lambda: _marked(page), lambda value: value[0] == expected)
    assert marked == expected  # AC-article-highlights-015/1
    assert unmarked == _squash("Elma bekliyor sabahtan beri.")  # AC-article-highlights-015/2


def test_selected_occurrence_is_marked(page, api, record_property):
    record_property("wi", "AC-article-highlights-016")
    repeated = "Aynı cümle burada."
    body = f"Üstteki paragraf başlar. {repeated}\n\nAlttaki paragraf başlar. {repeated}"
    _, article = _published_article(api, body=body)
    token = _register(api)
    _open_as(page, token, article["slug"])
    _select(page, _paragraph(page, 1), repeated)
    _click_save(page)
    expect(_marks(page).first).to_be_visible()
    page.reload()
    _wait_for_article(page)
    expect(_paragraph(page, 1).locator("mark.highlight")).to_have_text(repeated)  # AC-article-highlights-016/1
    expect(_paragraph(page, 0).locator("mark.highlight")).to_have_count(0)  # AC-article-highlights-016/2


# Saklanan cümleleri kaldırma ve bulunamayanlar


def test_remove_sentence_on_page(page, api, record_property):
    record_property("wi", "AC-article-highlights-017")
    token, _, article, _ = _user_with_highlight(api)
    _open_as(page, token, article["slug"])
    expect(_mark(page, SENTENCE)).to_be_visible()
    with page.expect_response(lambda r: r.request.method == "DELETE" and "/highlights/" in r.url):
        _section(page).get_by_role("button", name=REMOVE_BUTTON, exact=True).click()
    expect(_marks(page)).to_have_count(0)  # AC-article-highlights-017/1
    expect(_section(page)).to_be_hidden()  # AC-article-highlights-017/2
    with page.expect_response(lambda r: r.request.method == "GET" and r.url.endswith("/highlights")):
        page.reload()
    _wait_for_article(page)
    expect(_marks(page)).to_have_count(0)  # AC-article-highlights-017/3


def test_removed_sentence_stays_in_list(page, api, record_property):
    record_property("wi", "AC-article-highlights-018")
    token, author_token, article, _ = _user_with_highlight(api)
    _save(api, token, article["slug"], OTHER_SENTENCE)
    _update_article(api, author_token, article["slug"], body=f"Yeni eklenen paragraf.\n\n{OTHER_SENTENCE}")
    _open_as(page, token, article["slug"])
    removed, kept = _item(page, SENTENCE), _item(page, OTHER_SENTENCE)
    expect(removed).to_be_visible()
    expect(removed.get_by_role("button", name=REMOVE_BUTTON, exact=True)).to_be_visible()
    expect(removed.get_by_text(GONE_NOTE)).to_be_visible()  # AC-article-highlights-018/1
    expect(_mark(page, OTHER_SENTENCE)).to_be_visible()  # AC-article-highlights-018/2
    expect(kept).to_be_visible()
    expect(kept.get_by_text(GONE_NOTE)).to_have_count(0)  # AC-article-highlights-018/3


# Saklama hataları


def test_too_long_selection_shows_error(page, api, record_property):
    record_property("wi", "AC-article-highlights-019")
    long_text = "x" + ("kelime " * 143).strip()
    assert len(long_text) == 1001, "ön koşul: seçilecek metin 1001 karakter değil"
    _, article = _published_article(api, body=f"{long_text} Devam eden metin.")
    token = _register(api)
    _open_as(page, token, article["slug"])
    _select(page, _paragraph(page, 0), long_text)
    expect(_save_button(page)).to_be_visible()
    _save_button(page).click()
    expect(_error(page, "Cümle en fazla 1000 karakter olabilir")).to_be_visible()  # AC-article-highlights-019/1
    expect(_marks(page)).to_have_count(0)  # AC-article-highlights-019/2


def test_list_load_failure(page, api, record_property):
    record_property("wi", "AC-article-highlights-020")
    _, article = _published_article(api)
    token = _register(api)
    page.route(
        re.compile(rf"/api/articles/{re.escape(article['slug'])}/highlights(\?.*)?$"),
        lambda route: route.fulfill(status=500, body="error"),
    )
    _open_as(page, token, article["slug"])
    expect(_error(page, "İstek tamamlanamadı")).to_be_visible()  # AC-article-highlights-020/1
    expect(_paragraph(page, 0)).to_be_visible()  # AC-article-highlights-020/2


# İşaretin görünümü


def test_save_on_phone(page, api, base_url, record_property):
    record_property("wi", "AC-article-highlights-021")
    target = "Telefonda saklanacak cümle."
    filler = [f"Dolgu paragrafı {number}." for number in range(24)]
    _, article = _published_article(api, body="\n\n".join(filler[:12] + [target] + filler[12:]))
    token = _register(api)
    context = page.context.browser.new_context(base_url=base_url, viewport=PHONE, has_touch=True, is_mobile=True)
    try:
        phone = context.new_page()
        phone.goto("/")
        phone.evaluate("token => localStorage.setItem('jwtToken', token)", token)
        phone.goto(f"/article/{article['slug']}")
        _wait_for_article(phone)
        paragraph = phone.locator(".article-content p").filter(has_text=target)
        paragraph.evaluate(
            "el => window.scrollBy({ top: el.getBoundingClientRect().top - innerHeight * 0.7, behavior: 'instant' })"
        )
        box = paragraph.bounding_box()
        assert PHONE["height"] / 2 < box["y"] < PHONE["height"], f"ön koşul: cümle alt yarıda değil ({box})"
        _select(phone, paragraph, target)
        button = _save_button(phone)
        expect(button).to_be_visible()
        placement = _eventually(phone, lambda: button.evaluate(_UNCOVERED_JS), lambda value: value == [True, True])
        assert placement == [True, True]  # AC-article-highlights-021/1
        button.tap()
        expect(_mark(phone, target)).to_be_visible()  # AC-article-highlights-021/2
    finally:
        context.close()


def test_mark_is_readable_in_dark_theme(page, api, record_property):
    record_property("wi", "AC-article-highlights-022")
    token, _, article, _ = _user_with_highlight(api)
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    _open_as(page, token, article["slug"])
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    mark = _mark(page, SENTENCE)
    expect(mark).to_be_visible()

    def contrast():
        colors = mark.evaluate(_MARK_COLORS_JS)
        low, high = sorted((_luminance(colors["color"]), _luminance(colors["background"])))
        return (high + 0.05) / (low + 0.05)

    assert _eventually(page, contrast, lambda value: value >= MIN_CONTRAST) >= MIN_CONTRAST  # AC-article-highlights-022/1
    colors = mark.evaluate(_MARK_COLORS_JS)
    assert colors["background"] != colors["page"]  # AC-article-highlights-022/2


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def test_mark_is_not_printed(page, api, record_property):
    record_property("wi", "AC-article-highlights-023")
    token, _, article, _ = _user_with_highlight(api)
    _open_as(page, token, article["slug"])
    expect(_mark(page, SENTENCE)).to_be_visible()
    expect(_section(page)).to_be_visible()
    page.emulate_media(media="print")
    expect(_mark(page, SENTENCE)).to_have_css("background-color", TRANSPARENT)  # AC-article-highlights-023/1
    expect(_section(page)).to_be_hidden()  # AC-article-highlights-023/2
