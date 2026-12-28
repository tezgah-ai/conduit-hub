"""article-series capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Senaryolardaki `A`, `B` ve `C` makaleleri benzersiz başlıklarla oluşturulur.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
SERIES = "Go dersleri"
OTHER_SERIES = "Rust notları"
TURKISH_SERIES = "İleri Go"
# Boşluksuz, 100 karakterlik sözcük: sınırdaki en geniş seri adı.
LONG_SERIES = "uzunseriadi" * 9 + "x"
PUBLISH_BUTTON = "Makaleyi Yayımla"
PHONE = {"width": 360, "height": 740}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
TOO_LONG = {"errors": {"series": ["is too long (maximum is 100 characters)"]}}
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5
# "Olmaz" bekleyen satırlardan önce geç gelen istek ve gezinmeler için bekleme (ms).
SETTLE_MS = 1000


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


def _fields(**overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    fields.update(overrides)
    return fields


def _post_article(api, token, **overrides):
    """-> (status, gövde)."""
    return api.post("/api/articles", {"article": _fields(**overrides)}, token=token)


def _create_article(api, token, **overrides):
    status, body = _post_article(api, token, **overrides)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_in_series(api, token, name=SERIES, **overrides):
    """Seride olduğu doğrulanmış bir makale oluşturur."""
    article = _create_article(api, token, series=name, **overrides)
    assert article.get("series") is not None, f"ön koşul: makale seriye eklenmedi ({article})"
    return article


def _article(api, slug, token=None):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _series_path(slug):
    return f"/api/articles/{slug}/series"


def _series(api, slug):
    """200 dönen seri cevabındaki `series` nesnesi."""
    status, body = api.get(_series_path(slug))
    assert status == 200 and body.get("series"), f"GET {_series_path(slug)} seri döndürmedi ({status}, {body})"
    return body["series"]


def _ref(article):
    return {"slug": article["slug"], "title": article["title"]}


def _delete(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _restore(api, token, slug):
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"


def _series_names(api, token):
    status, body = api.get("/api/user/series", token=token)
    assert status == 200, f"GET /api/user/series başarısız ({status}, {body})"
    return body


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a yazıp adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _series_input(page):
    field = page.locator('input[name="series"]')
    expect(field).to_be_visible()
    return field


def _open_new_editor(page, token):
    """`/editor` sayfasını açar -> görünen seri alanı."""
    _open_with_token(page, token, "/editor")
    expect(page.locator('input[name="title"]')).to_be_visible()
    return _series_input(page)


def _fill_required(page):
    page.fill('input[name="title"]', _unique("Makale"))
    page.fill('input[name="description"]', "Ever wonder how?")
    page.fill('textarea[name="body"]', "It takes a Jacobian")


def _publish(page):
    page.get_by_role("button", name=PUBLISH_BUTTON).click()


def _section(page):
    return page.locator(".article-series")


def _suggestions(page):
    return page.locator(".series-suggestions")


def _options(page):
    return page.locator('.series-suggestions [role="option"]')


def _scroll_width(page):
    return page.evaluate("() => document.documentElement.scrollWidth")


# Makaleye seri adı verme


def test_create_article_with_series(api, record_property):
    record_property("wi", "AC-article-series-001")
    token = _register(api)
    status, body = _post_article(api, token, series="  Go   dersleri ")
    assert status == 201  # AC-article-series-001/1
    assert body["article"].get("series") == SERIES  # AC-article-series-001/2
    assert _article(api, body["article"]["slug"]).get("series") == SERIES  # AC-article-series-001/3


def test_create_article_without_series(api, record_property):
    record_property("wi", "AC-article-series-002")
    token = _register(api)
    status, body = _post_article(api, token)
    assert status == 201  # AC-article-series-002/1
    assert body["article"].get("series", "alan yok") is None  # AC-article-series-002/2


def test_update_without_series_keeps_it(api, record_property):
    record_property("wi", "AC-article-series-003")
    token = _register(api)
    article = _create_in_series(api, token)
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"body": "yeni"}}, token=token)
    assert status == 200  # AC-article-series-003/1
    assert body["article"].get("series") == SERIES  # AC-article-series-003/2


def test_blank_series_removes_article_from_series(api, record_property):
    record_property("wi", "AC-article-series-004")
    token = _register(api)
    article = _create_in_series(api, token)
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"series": "   "}}, token=token)
    assert status == 200  # AC-article-series-004/1
    assert body["article"].get("series", "alan yok") is None  # AC-article-series-004/2
    _, series_body = api.get(_series_path(body["article"]["slug"]))
    assert series_body == {"series": None}  # AC-article-series-004/3


# Seri adı doğrulaması


def test_non_string_series_is_rejected(api, record_property):
    record_property("wi", "AC-article-series-005")
    token = _register(api)
    article = _create_in_series(api, token)
    status, body = api.put(f"/api/articles/{article['slug']}", {"article": {"series": 5, "body": "yeni"}}, token=token)
    assert status == 422  # AC-article-series-005/1
    assert body == {"errors": {"series": ["is invalid"]}}  # AC-article-series-005/2
    current = _article(api, article["slug"])
    assert (current["body"], current.get("series")) == (article["body"], SERIES)  # AC-article-series-005/3


def test_series_length_limit(api, record_property):
    record_property("wi", "AC-article-series-006")
    token = _register(api)
    first_status, _ = _post_article(api, token, series="a" * 100)
    second_status, second_body = _post_article(api, token, series="a" * 101)
    assert first_status == 201  # AC-article-series-006/1
    assert second_status == 422  # AC-article-series-006/2
    assert second_body == TOO_LONG  # AC-article-series-006/3


# Serinin bölümlerini okuma


def test_parts_are_returned_in_publish_order(api, record_property):
    record_property("wi", "AC-article-series-007")
    token = _register(api)
    a, b, c = [_create_article(api, token, series=SERIES) for _ in range(3)]
    status, body = api.get(_series_path(b["slug"]))
    assert status == 200  # AC-article-series-007/1
    assert body["series"]["name"] == SERIES  # AC-article-series-007/2
    assert body["series"]["articles"] == [_ref(a), _ref(b), _ref(c)]  # AC-article-series-007/3


def test_article_without_series_has_null_series(api, record_property):
    record_property("wi", "AC-article-series-008")
    article = _create_article(api, _register(api))
    status, body = api.get(_series_path(article["slug"]))
    assert status == 200  # AC-article-series-008/1
    assert body == {"series": None}  # AC-article-series-008/2


def test_published_draft_is_appended(api, record_property):
    record_property("wi", "AC-article-series-009")
    token = _register(api)
    a = _create_article(api, token, series=SERIES, draft=True)
    b = _create_article(api, token, series=SERIES)
    first = _series(api, b["slug"])
    status, body = api.put(f"/api/articles/{a['slug']}", {"article": {"draft": False}}, token=token)
    assert status == 200, f"ön koşul: taslak yayımlanamadı ({status}, {body})"
    a = body["article"]
    second = _series(api, b["slug"])
    assert first["articles"] == [_ref(b)]  # AC-article-series-009/1
    assert second["articles"] == [_ref(b), _ref(a)]  # AC-article-series-009/2


def test_same_name_of_another_author_is_separate(api, record_property):
    record_property("wi", "AC-article-series-010")
    first = _create_article(api, _register(api), series=SERIES)
    _create_article(api, _register(api), series=SERIES)
    assert _series(api, first["slug"])["articles"] == [_ref(first)]  # AC-article-series-010/1


def test_letter_case_does_not_split_series(api, record_property):
    record_property("wi", "AC-article-series-011")
    token = _register(api)
    a = _create_article(api, token, series=TURKISH_SERIES)
    b = _create_article(api, token, series="ileri  go")
    series = _series(api, b["slug"])
    assert series["articles"] == [_ref(a), _ref(b)]  # AC-article-series-011/1
    assert series["name"] == "ileri go"  # AC-article-series-011/2


def test_deleted_article_leaves_and_returns(api, record_property):
    record_property("wi", "AC-article-series-012")
    token = _register(api)
    a, b, c = [_create_article(api, token, series=SERIES) for _ in range(3)]
    _delete(api, token, b["slug"])
    first = _series(api, a["slug"])
    _restore(api, token, b["slug"])
    second = _series(api, a["slug"])
    assert first["articles"] == [_ref(a), _ref(c)]  # AC-article-series-012/1
    assert second["articles"] == [_ref(a), _ref(b), _ref(c)]  # AC-article-series-012/2


def test_series_of_draft_is_not_readable(api, record_property):
    record_property("wi", "AC-article-series-013")
    draft = _create_in_series(api, _register(api), draft=True)
    status, body = api.get(_series_path(draft["slug"]))
    assert status == 404  # AC-article-series-013/1
    assert body == ARTICLE_NOT_FOUND  # AC-article-series-013/2


# Editor'de seri alanı


def test_add_to_series_while_writing(page, api, record_property):
    record_property("wi", "AC-article-series-014")
    field = _open_new_editor(page, _register(api))
    _fill_required(page)
    field.fill(SERIES)
    _publish(page)
    expect(_section(page)).to_contain_text(SERIES)  # AC-article-series-014/1


def test_remove_from_series_while_editing(page, api, base_url, record_property):
    record_property("wi", "AC-article-series-015")
    token = _register(api)
    article = _create_in_series(api, token)
    _open_with_token(page, token, f"/editor/{article['slug']}")
    field = _series_input(page)
    expect(field).to_have_value(SERIES)
    field.fill("")
    _publish(page)
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_timeout(SETTLE_MS)
    expect(_section(page)).to_have_count(0)  # AC-article-series-015/1
    assert _article(api, article["slug"]).get("series", "alan yok") is None  # AC-article-series-015/2


def test_too_long_series_name_in_editor(page, api, base_url, record_property):
    record_property("wi", "AC-article-series-016")
    field = _open_new_editor(page, _register(api))
    _fill_required(page)
    field.fill("a" * 101)
    _publish(page)
    error = page.locator(".error-messages li").filter(has_text="Seri en fazla 100 karakter olabilir")
    expect(error).to_be_visible()  # AC-article-series-016/1
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-article-series-016/2


# Makale sayfasında seri bölümü


def test_reader_sees_position_and_changes_part(page, api, base_url, record_property):
    record_property("wi", "AC-article-series-017")
    token = _register(api)
    a, b, c = [_create_article(api, token, series=SERIES) for _ in range(3)]
    page.goto(f"/article/{b['slug']}")
    section = _section(page)
    expect(section).to_contain_text("Serinin 2. yazısı (toplam 3 yazı)")  # AC-article-series-017/1
    titles = [re.compile(re.escape(article["title"])) for article in (a, b, c)]
    expect(section.locator("li")).to_have_text(titles)  # AC-article-series-017/2
    current = page.locator('.article-series [aria-current="page"]').evaluate_all(
        "els => els.map(el => [el.textContent.trim(), !!(el.closest('a') || el.querySelector('a'))])"
    )
    assert current == [[b["title"], False]]  # AC-article-series-017/3
    section.get_by_role("link", name=c["title"]).click()
    expect(page).to_have_url(_url(base_url, f"/article/{c['slug']}"))  # AC-article-series-017/4
    expect(section).to_contain_text("Serinin 3. yazısı (toplam 3 yazı)")  # AC-article-series-017/5


def test_series_section_is_above_body(page, api, record_property):
    record_property("wi", "AC-article-series-018")
    article = _create_article(api, _register(api), series=SERIES)
    page.goto(f"/article/{article['slug']}")
    section, content = _section(page), page.locator(".article-content")
    expect(section).to_be_visible()
    expect(content).to_be_visible()
    page.wait_for_load_state("networkidle")
    section_box, content_box = section.bounding_box(), content.bounding_box()
    assert section_box["y"] + section_box["height"] <= content_box["y"] + EPSILON  # AC-article-series-018/1


def test_single_part_series(page, api, record_property):
    record_property("wi", "AC-article-series-019")
    article = _create_article(api, _register(api), series=SERIES)
    page.goto(f"/article/{article['slug']}")
    expect(_section(page)).to_contain_text("Serinin 1. yazısı (toplam 1 yazı)")  # AC-article-series-019/1


def test_article_without_series_has_no_section(page, api, record_property):
    record_property("wi", "AC-article-series-020")
    article = _create_article(api, _register(api))
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(SETTLE_MS)
    expect(_section(page)).to_have_count(0)  # AC-article-series-020/1


def test_long_series_name_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-article-series-021")
    article = _create_article(api, _register(api), series=LONG_SERIES)
    page.set_viewport_size(PHONE)
    page.goto(f"/article/{article['slug']}")
    expect(_section(page)).to_contain_text(LONG_SERIES)
    page.wait_for_load_state("networkidle")
    assert _scroll_width(page) <= PHONE["width"]  # AC-article-series-021/1


# Yazarın seri adlarını listeleme


def test_used_names_are_listed_once(api, record_property):
    record_property("wi", "AC-article-series-022")
    token = _register(api)
    _create_article(api, token, series=TURKISH_SERIES)
    _create_article(api, token, series=OTHER_SERIES, draft=True)
    _create_article(api, token, series="ileri go")
    _create_article(api, token)
    status, body = api.get("/api/user/series", token=token)
    assert status == 200  # AC-article-series-022/1
    assert body == {"series": ["ileri go", OTHER_SERIES]}  # AC-article-series-022/2


def test_names_of_others_are_not_listed(api, record_property):
    record_property("wi", "AC-article-series-023")
    _create_article(api, _register(api), series=SERIES)
    token = _register(api)
    status, body = api.get("/api/user/series", token=token)
    assert status == 200  # AC-article-series-023/1
    assert body == {"series": []}  # AC-article-series-023/2


def test_name_of_deleted_article_is_not_listed(api, record_property):
    record_property("wi", "AC-article-series-024")
    token = _register(api)
    article = _create_article(api, token, series=SERIES)
    _delete(api, token, article["slug"])
    first = _series_names(api, token)
    _restore(api, token, article["slug"])
    second = _series_names(api, token)
    assert first == {"series": []}  # AC-article-series-024/1
    assert second == {"series": [SERIES]}  # AC-article-series-024/2


def test_series_names_require_token(api, record_property):
    record_property("wi", "AC-article-series-025")
    status, body = api.get("/api/user/series")
    assert status == 401  # AC-article-series-025/1
    assert body == TOKEN_MISSING  # AC-article-series-025/2


# Editor'de seri adı önerileri


def test_pick_suggestion(page, api, record_property):
    record_property("wi", "AC-article-series-026")
    token = _register(api)
    _create_article(api, token, series=SERIES)
    _create_article(api, token, series=OTHER_SERIES)
    field = _open_new_editor(page, token)
    _fill_required(page)
    field.click()
    expect(_options(page)).to_have_text([OTHER_SERIES, SERIES])  # AC-article-series-026/1
    _options(page).filter(has_text=SERIES).click()
    expect(field).to_have_value(SERIES)  # AC-article-series-026/2
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-026/3
    _publish(page)
    expect(_section(page)).to_contain_text("Serinin 2. yazısı (toplam 2 yazı)")  # AC-article-series-026/4


def test_suggestions_narrow_while_typing(page, api, record_property):
    record_property("wi", "AC-article-series-027")
    token = _register(api)
    _create_article(api, token, series=TURKISH_SERIES)
    _create_article(api, token, series=OTHER_SERIES)
    field = _open_new_editor(page, token)
    field.click()
    field.fill("ileri")
    expect(_options(page)).to_have_text([TURKISH_SERIES])  # AC-article-series-027/1
    field.fill("Python")
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-027/2
    expect(field).to_have_value("Python")  # AC-article-series-027/3


def test_author_without_series_sees_no_suggestions(page, api, record_property):
    record_property("wi", "AC-article-series-028")
    field = _open_new_editor(page, _register(api))
    field.click()
    page.wait_for_timeout(SETTLE_MS)
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-028/1


def test_long_suggestion_fits_on_phone(page, api, record_property):
    record_property("wi", "AC-article-series-029")
    token = _register(api)
    _create_article(api, token, series=LONG_SERIES)
    page.set_viewport_size(PHONE)
    field = _open_new_editor(page, token)
    field.click()
    expect(_options(page).filter(has_text=LONG_SERIES)).to_be_visible()  # AC-article-series-029/1
    assert _scroll_width(page) <= PHONE["width"]  # AC-article-series-029/2


# Seri önerilerinin klavyeyle kullanımı


def test_pick_suggestion_with_keyboard(page, api, base_url, record_property):
    record_property("wi", "AC-article-series-030")
    token = _register(api)
    _create_article(api, token, series=SERIES)
    field = _open_new_editor(page, token)
    _fill_required(page)
    field.focus()
    expect(_options(page)).to_have_text([SERIES])
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    expect(field).to_have_value(SERIES)  # AC-article-series-030/1
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-030/2
    page.wait_for_timeout(SETTLE_MS)
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-article-series-030/3


def test_enter_does_not_publish_escape_and_tab_close(page, api, base_url, record_property):
    record_property("wi", "AC-article-series-031")
    token = _register(api)
    _create_article(api, token, series=SERIES)
    field = _open_new_editor(page, token)
    _fill_required(page)
    field.fill("Go")
    expect(_options(page)).to_have_text([SERIES])
    page.keyboard.press("Enter")
    page.wait_for_timeout(SETTLE_MS)
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-article-series-031/1
    page.keyboard.press("Escape")
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-031/2
    field.fill("Go d")
    # Ön koşul: liste yeniden açılmış olmalı; yoksa `Tab` satırı boş yere geçerdi.
    expect(_options(page)).to_have_text([SERIES])
    page.keyboard.press("Tab")
    expect(_suggestions(page)).to_be_hidden()  # AC-article-series-031/3


# Telefonda seri önerilerinin görünürlüğü

# Seri alanı ile yayımla çubuğunun ekrandaki dikey konumları.
_POSITIONS_JS = """
() => {
    const field = document.querySelector('input[name="series"]').getBoundingClientRect();
    const bar = document.querySelector('.publish-bar').getBoundingClientRect();
    return {
        fieldBottom: field.bottom,
        fieldMiddle: field.top + field.height / 2,
        barTop: bar.top,
        barMiddle: bar.top + bar.height / 2,
    };
}
"""

# Öğenin tamamı ekranın içinde mi.
_ON_SCREEN_JS = """
el => {
    const r = el.getBoundingClientRect();
    const width = document.documentElement.clientWidth;
    const height = document.documentElement.clientHeight;
    return r.width > 0 && r.height > 0 && r.top >= -0.5 && r.left >= -0.5
        && r.bottom <= height + 0.5 && r.right <= width + 0.5;
}
"""

# Öğenin orta noktasında en üstte öğenin kendisi (ya da alt öğesi) mi var.
_ON_TOP_JS = """
el => {
    const r = el.getBoundingClientRect();
    const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return top !== null && el.contains(top);
}
"""


def _open_phone_editor_with_three_series(page, api):
    """Üç serisi olan yazar için telefonda `/editor` sayfasını açar -> görünen seri alanı."""
    token = _register(api)
    for name in (SERIES, OTHER_SERIES, TURKISH_SERIES):
        _create_article(api, token, series=name)
    page.set_viewport_size(PHONE)
    field = _open_new_editor(page, token)
    expect(page.locator(".publish-bar")).to_be_visible()
    page.wait_for_load_state("networkidle")
    return field


def _scroll_editor(page, field_edge, bar_edge):
    """Sayfayı, alanın `field_edge` konumu çubuğun `bar_edge` konumuna gelecek biçimde kaydırır."""

    def distance():
        positions = page.evaluate(_POSITIONS_JS)
        return positions[field_edge] - positions[bar_edge]

    def scroll():
        page.evaluate("top => window.scrollBy({ top, behavior: 'instant' })", distance())

    scroll()
    if distance() < -1:
        # Alan yukarıda kalıyor ve sayfa daha geri kaydırılamıyor: metin alanı, yazarın büyüttüğü gibi uzatılır.
        page.locator('textarea[name="body"]').evaluate(
            "(el, extra) => { el.style.height = `${el.offsetHeight + extra}px` }", -distance()
        )
        scroll()
    assert abs(distance()) <= 1, f"ön koşul: sayfa istenen konuma kaydırılamadı ({page.evaluate(_POSITIONS_JS)})"


def _eventually_true(page, read):
    """Liste açılışındaki yerleşim ve kaydırma için: `read` doğru olana kadar en çok 5 sn okur."""
    for _ in range(50):
        if read():
            return True
        page.wait_for_timeout(100)
    return bool(read())


def _covered_options(page):
    """Orta noktasında en üstte kendisi olmayan önerilerin metinleri."""
    options = _options(page)
    return [options.nth(i).inner_text() for i in range(options.count()) if not options.nth(i).evaluate(_ON_TOP_JS)]


def test_suggestions_for_field_just_above_publish_bar(page, api, record_property):
    record_property("wi", "AC-article-series-032")
    field = _open_phone_editor_with_three_series(page, api)
    _scroll_editor(page, "fieldBottom", "barTop")
    box = field.bounding_box()
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    expect(_options(page)).to_have_count(3)
    page.wait_for_timeout(SETTLE_MS)
    suggestions = _suggestions(page)
    assert _eventually_true(  # AC-article-series-032/1
        page, lambda: field.evaluate(_ON_SCREEN_JS) and suggestions.evaluate(_ON_SCREEN_JS)
    )
    assert field.evaluate(_ON_TOP_JS)  # AC-article-series-032/2
    assert _covered_options(page) == []  # AC-article-series-032/3


def test_suggestions_for_focused_field_behind_publish_bar(page, api, record_property):
    record_property("wi", "AC-article-series-033")
    field = _open_phone_editor_with_three_series(page, api)
    _scroll_editor(page, "fieldMiddle", "barMiddle")
    assert not field.evaluate(_ON_TOP_JS), "ön koşul: alan yayımla çubuğunun arkasında değil"
    field.focus()
    expect(_options(page)).to_have_count(3)
    page.wait_for_timeout(SETTLE_MS)
    assert _eventually_true(page, lambda: field.evaluate(_ON_TOP_JS))  # AC-article-series-033/1
    assert _eventually_true(page, lambda: _suggestions(page).evaluate(_ON_SCREEN_JS))  # AC-article-series-033/2
    assert _covered_options(page) == []  # AC-article-series-033/3
