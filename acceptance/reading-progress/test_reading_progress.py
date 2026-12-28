"""reading-progress capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Uzun makalenin gövdesi eşit uzunlukta paragraflardan oluşur; böylece ortadaki paragraf gövdenin ortasındadır.
"""
import re
import time
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
# Düğmedeki ikon karakteri ada karışabileceği için yalnızca metnin sonu eşleştirilir.
RESUME_BUTTON = re.compile(r"Kaldığın yerden devam et\s*$")
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 390, "height": 844}
PARAGRAPH_COUNT = 81
# Çift sayıda paragrafta gövdenin ortası iki paragrafın arasına düşer; ortadaki paragraf o noktanın hemen üstündekidir.
LINE_PARAGRAPH_COUNT = 200
MIDDLE_LINE_PARAGRAPH = LINE_PARAGRAPH_COUNT // 2 - 1
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
PROGRESS_INVALID = {"errors": {"progress": ["is invalid"]}}
PROGRESS_BLANK = {"errors": {"progress": ["can't be blank"]}}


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
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _new_article(api, **overrides):
    """Yeni bir yazarın makalesi."""
    _, token = _register(api)
    return _create_article(api, token, **overrides)


def _marker(number):
    return f"Bolum-{number:03d}."


def _long_body():
    filler = "Uzun bir yazıyı okurken sayfayı yavaşça aşağı kaydırırız ve her satırı dikkatle okuruz. " * 2
    return "\n\n".join(f"{_marker(number)} {filler}" for number in range(PARAGRAPH_COUNT))


def _long_article(api):
    return _new_article(api, body=_long_body())


def _line_body():
    """Tek satırlık paragraflardan oluşan çok uzun gövde."""
    return "\n\n".join(_marker(number) for number in range(LINE_PARAGRAPH_COUNT))


def _progress_path(slug):
    return f"/api/articles/{slug}/progress"


def _send(api, token, slug, progress):
    """Ön koşul olarak ilerleme kaydeder."""
    status, body = api.put(_progress_path(slug), {"progress": progress}, token=token)
    assert status == 204, f"ön koşul: ilerleme kaydedilemedi ({status}, {body})"


def _read(api, slug, token=None):
    status, body = api.get(f"/api/articles/{slug}", token=token)
    assert status == 200, f"GET /api/articles/{slug} başarısız ({status}, {body})"
    return body["article"]


def _seen(api, slug, token=None):
    """Kullanıcının (token yoksa ziyaretçinin) gördüğü `readingProgress`; alan yoksa `None`."""
    return _read(api, slug, token).get("readingProgress")


def _save_for_later(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/read-later", token=token)
    assert status == 200, f"ön koşul: okuma listesine eklenemedi ({status}, {body})"


# Tarayıcı yardımcıları


def _sign_in(page, username, token):
    """Token'ı localStorage'a yazar; oturum sonraki adres açılışında yüklenir."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/")
    # Dar ekranda profil linkinde username yazmaz; oturum linkin adresinden anlaşılır.
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _open_article(page, article):
    """Makale sayfasını açar ve gövde ile sayfanın istekleri tamamlanana kadar bekler."""
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")


def _scroll_to(page, top):
    page.evaluate("top => window.scrollTo({top, behavior: 'instant'})", top)


def _scroll_body_to_bottom_edge(page, fraction, extra=0):
    """Gövdenin `fraction` oranındaki noktasını ekranın alt kenarına (`extra` px yukarısına) getirir."""
    page.evaluate(
        """([fraction, extra]) => {
            const rect = document.querySelector('.article-content').getBoundingClientRect();
            const top = rect.top + window.scrollY + rect.height * fraction - window.innerHeight + extra;
            window.scrollTo({top, behavior: 'instant'});
        }""",
        [fraction, extra],
    )


def _toolbar_top(page):
    """Dar ekranda alta sabit `İşlemler` çubuğunun üst kenarı."""
    toolbar = page.get_by_role("toolbar", name="İşlemler")
    expect(toolbar).to_be_visible()
    return toolbar.bounding_box()["y"]


def _scroll_body_to_toolbar(page, fraction, extra=0):
    """Gövdenin `fraction` oranındaki noktasını `İşlemler` çubuğunun üst kenarına (`extra` px yukarısına) getirir."""
    page.evaluate(
        """([fraction, edge, extra]) => {
            const rect = document.querySelector('.article-content').getBoundingClientRect();
            const top = rect.top + window.scrollY + rect.height * fraction - edge + extra;
            window.scrollTo({top, behavior: 'instant'});
        }""",
        [fraction, _toolbar_top(page), extra],
    )


def _scroll_y(page):
    return page.evaluate("() => window.scrollY")


def _resume_button(page):
    return page.get_by_role("button", name=RESUME_BUTTON)


def _paragraph(page, number):
    return page.locator(".article-content p").filter(has_text=_marker(number))


def _open_with_resume_button(page, api):
    """İlerlemesi `50` olan kullanıcıyla çok uzun makaleyi açar -> (makale, token)."""
    article = _long_article(api)
    username, token = _register(api)
    _send(api, token, article["slug"], 50)
    page.set_viewport_size(DESKTOP)
    _sign_in(page, username, token)
    _open_article(page, article)
    expect(_resume_button(page)).to_be_visible()
    return article, token


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


# İlerlemenin kaydedilmesi


def test_progress_is_saved(api, record_property):
    record_property("wi", "AC-reading-progress-001")
    before = _new_article(api)
    _, token = _register(api)
    time.sleep(1.1)  # `updatedAt` yanlışlıkla yenilenirse fark görünsün
    status, _body = api.put(_progress_path(before["slug"]), {"progress": 40}, token=token)
    assert status == 204  # AC-reading-progress-001/1
    after = _read(api, before["slug"], token)
    assert after.get("readingProgress") == 40  # AC-reading-progress-001/2
    assert after["updatedAt"] == before["updatedAt"]  # AC-reading-progress-001/3


def test_smaller_value_does_not_lower_progress(api, record_property):
    record_property("wi", "AC-reading-progress-002")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _send(api, token, slug, 60)
    status, _body = api.put(_progress_path(slug), {"progress": 20}, token=token)
    assert status == 204  # AC-reading-progress-002/1
    assert _seen(api, slug, token) == 60  # AC-reading-progress-002/2


# İlerleme kişiye özeldir


def test_others_do_not_see_progress(api, record_property):
    record_property("wi", "AC-reading-progress-003")
    slug = _new_article(api)["slug"]
    _, first_token = _register(api)
    _, second_token = _register(api)
    _send(api, first_token, slug, 40)
    seen = [_seen(api, slug, second_token), _seen(api, slug)]
    assert seen == [0, 0]  # AC-reading-progress-003/1


def test_reading_list_response_has_progress(api, record_property):
    record_property("wi", "AC-reading-progress-004")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _save_for_later(api, token, slug)
    _send(api, token, slug, 40)
    status, body = api.get("/api/user/read-later", token=token)
    assert status == 200, f"GET /api/user/read-later başarısız ({status}, {body})"
    assert [(a["slug"], a.get("readingProgress")) for a in body["articles"]] == [(slug, 40)]  # AC-reading-progress-004/1


# İlerleme isteği kontrolleri


def test_invalid_progress_values(api, record_property):
    record_property("wi", "AC-reading-progress-005")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _send(api, token, slug, 10)
    values = (101, -1, 40.5, "40", True)
    responses = [api.put(_progress_path(slug), {"progress": value}, token=token) for value in values]
    assert [status for status, _ in responses] == [422] * len(values)  # AC-reading-progress-005/1
    assert [body for _, body in responses] == [PROGRESS_INVALID] * len(values)  # AC-reading-progress-005/2
    assert _seen(api, slug, token) == 10  # AC-reading-progress-005/3


def test_missing_progress_value(api, record_property):
    record_property("wi", "AC-reading-progress-006")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    status, body = api.put(_progress_path(slug), {}, token=token)
    assert status == 422  # AC-reading-progress-006/1
    assert body == PROGRESS_BLANK  # AC-reading-progress-006/2


def test_progress_without_token(api, record_property):
    record_property("wi", "AC-reading-progress-007")
    slug = _new_article(api)["slug"]
    status, body = api.put(_progress_path(slug), {"progress": 40})
    assert status == 401  # AC-reading-progress-007/1
    assert body == TOKEN_MISSING  # AC-reading-progress-007/2


def test_progress_for_missing_article_and_draft(api, record_property):
    record_property("wi", "AC-reading-progress-008")
    _, token = _register(api)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    slugs = (draft["slug"], "no-such-article")
    responses = [api.put(_progress_path(slug), {"progress": 40}, token=token) for slug in slugs]
    assert [status for status, _ in responses] == [404, 404]  # AC-reading-progress-008/1
    assert [body for _, body in responses] == [ARTICLE_NOT_FOUND, ARTICLE_NOT_FOUND]  # AC-reading-progress-008/2


# İlerlemesi olan makale ve hesap silinebilir


def test_article_with_progress_can_be_deleted(api, record_property):
    record_property("wi", "AC-reading-progress-009")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    _send(api, token, slug, 40)
    status, _body = api.delete(f"/api/articles/{slug}", token=author_token)
    assert status == 204  # AC-reading-progress-009/1


def test_account_with_progress_can_be_deleted(api, record_property):
    record_property("wi", "AC-reading-progress-010")
    slug = _new_article(api)["slug"]
    _, token = _register(api)
    _send(api, token, slug, 40)
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, token)
    assert status == 204  # AC-reading-progress-010/1


def test_restored_article_keeps_progress(api, record_property):
    record_property("wi", "AC-reading-progress-025")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    _, token = _register(api)
    _send(api, token, slug, 40)
    status, body = api.delete(f"/api/articles/{slug}", token=author_token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=author_token)
    assert status == 200, f"makale geri getirilemedi ({status}, {body})"
    assert _seen(api, slug, token) == 40  # AC-reading-progress-025/1
    status, body = api.get("/api/user/export", token=token)
    assert status == 200, f"GET /api/user/export başarısız ({status}, {body})"
    exported = [item["progress"] for item in body["readingProgress"] if item["slug"] == slug]
    assert exported == [40]  # AC-reading-progress-025/2


# Makale sayfasında ilerlemenin bildirilmesi


def test_half_read_article(page, api, record_property):
    record_property("wi", "AC-reading-progress-011")
    article = _long_article(api)
    username, token = _register(api)
    page.set_viewport_size(PHONE)
    _sign_in(page, username, token)
    _open_article(page, article)
    _scroll_body_to_toolbar(page, 0.5)
    page.wait_for_timeout(5000)
    seen = _seen(api, article["slug"], token)
    assert seen is not None and 45 <= seen <= 55, f"readingProgress: {seen}"  # AC-reading-progress-011/1


def test_fully_read_article(page, api, record_property):
    record_property("wi", "AC-reading-progress-012")
    article = _long_article(api)
    username, token = _register(api)
    for _number in range(10):
        comment = {"comment": {"body": _unique("yorum")}}
        status, body = api.post(f"/api/articles/{article['slug']}/comments", comment, token=token)
        assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    page.set_viewport_size(PHONE)
    _sign_in(page, username, token)
    _open_article(page, article)
    # 2 px'lik pay yalnızca alt piksel yuvarlaması içindir.
    _scroll_body_to_toolbar(page, 1, extra=2)
    page.wait_for_timeout(5000)
    assert _seen(api, article["slug"], token) == 100  # AC-reading-progress-012/1


def test_opening_without_scrolling_saves_nothing(page, api, record_property):
    record_property("wi", "AC-reading-progress-013")
    article = _long_article(api)
    username, token = _register(api)
    _sign_in(page, username, token)
    _open_article(page, article)
    page.wait_for_timeout(5000)
    assert _seen(api, article["slug"], token) == 0  # AC-reading-progress-013/1
    expect(_resume_button(page)).to_have_count(0)  # AC-reading-progress-013/2


def test_article_fitting_screen_counts_as_read(page, api, record_property):
    record_property("wi", "AC-reading-progress-014")
    article = _new_article(api, body="Kısa bir yazı.")
    username, token = _register(api)
    page.set_viewport_size(DESKTOP)
    _sign_in(page, username, token)
    _open_article(page, article)
    expect(page.locator(".article-content")).to_be_in_viewport(ratio=1)
    page.wait_for_timeout(5000)
    assert _seen(api, article["slug"], token) == 100  # AC-reading-progress-014/1


def test_visitor_sends_no_progress(page, api, record_property):
    record_property("wi", "AC-reading-progress-015")
    article = _long_article(api)
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    _open_article(page, article)
    _scroll_body_to_bottom_edge(page, 1, extra=20)
    page.wait_for_timeout(5000)
    assert [url for url in requests if url.split("?")[0].endswith("/progress")] == []  # AC-reading-progress-015/1


# Kaldığı yerden devam butonu


def test_resume_button_on_another_device(page, api, base_url, record_property):
    record_property("wi", "AC-reading-progress-016")
    article = _long_article(api)
    username, token = _register(api)
    page.set_viewport_size(PHONE)
    _sign_in(page, username, token)
    _open_article(page, article)
    _scroll_body_to_bottom_edge(page, 0.5)
    page.wait_for_timeout(5000)
    seen = _seen(api, article["slug"], token)
    assert seen is not None and 1 <= seen <= 99, f"ön koşul: telefonda ilerleme kaydedilmedi ({seen})"
    context = page.context.browser.new_context(base_url=base_url, viewport=DESKTOP)
    try:
        desktop = context.new_page()
        _sign_in(desktop, username, token)
        _open_article(desktop, article)
        desktop.wait_for_timeout(5000)
        button = _resume_button(desktop)
        expect(button).to_be_visible()
        button_box = button.bounding_box()
        title_box = desktop.locator("h1").filter(has_text=article["title"]).first.bounding_box()
        bottom = button_box["y"] + button_box["height"]
        assert button_box["y"] >= 0 and bottom <= DESKTOP["height"] and bottom <= title_box["y"]  # AC-reading-progress-016/1
        assert _scroll_y(desktop) == 0  # AC-reading-progress-016/2
    finally:
        context.close()


def test_finished_article_has_no_resume_button(page, api, record_property):
    record_property("wi", "AC-reading-progress-017")
    article = _long_article(api)
    username, token = _register(api)
    _send(api, token, article["slug"], 100)
    _sign_in(page, username, token)
    _open_article(page, article)
    page.wait_for_timeout(5000)
    expect(_resume_button(page)).to_have_count(0)  # AC-reading-progress-017/1
    assert _scroll_y(page) == 0  # AC-reading-progress-017/2


def test_resume_button_goes_to_last_position(page, api, record_property):
    record_property("wi", "AC-reading-progress-020")
    article = _new_article(api, body=_line_body())
    username, token = _register(api)
    _send(api, token, article["slug"], 50)
    page.set_viewport_size(PHONE)
    _sign_in(page, username, token)
    _open_article(page, article)
    expect(_resume_button(page)).to_be_visible()
    middle = _paragraph(page, MIDDLE_LINE_PARAGRAPH)
    # Kontrol adımı: ortadaki paragraf açılışta ekranda değildir; yoksa sonraki satır boş yere geçerdi.
    expect(middle).not_to_be_in_viewport()
    _resume_button(page).click()
    page.wait_for_timeout(2000)  # yumuşak kaydırma kullanılırsa bitsin
    box, edge = middle.bounding_box(), _toolbar_top(page)
    assert box["y"] >= 0 and box["y"] + box["height"] <= edge + 0.5, f"paragraf: {box}, çubuk: {edge}"  # AC-reading-progress-020/1
    expect(_resume_button(page)).to_have_count(0)  # AC-reading-progress-020/2


def test_resume_button_disappears_when_reading_from_start(page, api, record_property):
    record_property("wi", "AC-reading-progress-021")
    article, token = _open_with_resume_button(page, api)
    _scroll_to(page, int(DESKTOP["height"] * 1.5))
    page.wait_for_timeout(500)
    _scroll_to(page, 0)
    expect(_resume_button(page)).to_have_count(0)  # AC-reading-progress-021/1
    page.wait_for_timeout(5000)
    assert _seen(api, article["slug"], token) == 50  # AC-reading-progress-021/2


def test_small_scroll_keeps_resume_button(page, api, record_property):
    record_property("wi", "AC-reading-progress-022")
    _open_with_resume_button(page, api)
    _scroll_to(page, 100)
    page.wait_for_timeout(500)
    _scroll_to(page, 0)
    page.wait_for_timeout(500)
    expect(_resume_button(page)).to_be_visible()  # AC-reading-progress-022/1


def test_no_resume_button_when_position_is_on_screen(page, api, record_property):
    record_property("wi", "AC-reading-progress-023")
    article = _long_article(api)
    username, token = _register(api)
    _send(api, token, article["slug"], 1)
    page.set_viewport_size(DESKTOP)
    _sign_in(page, username, token)
    _open_article(page, article)
    page.wait_for_timeout(5000)
    point = page.locator(".article-content").evaluate(
        "element => { const rect = element.getBoundingClientRect(); return rect.top + rect.height * 0.01; }"
    )
    assert point < DESKTOP["height"], f"ön koşul: kalınan yer açılışta ekranda değil ({point})"
    expect(_resume_button(page)).to_have_count(0)  # AC-reading-progress-023/1


def test_resume_button_has_site_button_style(page, api, record_property):
    record_property("wi", "AC-reading-progress-024")
    _open_with_resume_button(page, api)
    button = _resume_button(page)
    expect(button).to_have_class(re.compile(r"(^|\s)btn(\s|$)"))  # AC-reading-progress-024/1
    style = button.evaluate(
        """element => {
            const height = element.getBoundingClientRect().height;
            const style = getComputedStyle(element);
            const radius = value => {
                const first = value.split(' ')[0];
                return first.endsWith('%') ? parseFloat(first) * height / 100 : parseFloat(first);
            };
            return {
                height,
                radius: Math.min(...[style.borderTopLeftRadius, style.borderTopRightRadius,
                    style.borderBottomRightRadius, style.borderBottomLeftRadius].map(radius)),
                weight: style.fontWeight,
            };
        }"""
    )
    assert style["height"] >= 44, f"yükseklik: {style['height']}"  # AC-reading-progress-024/2
    assert style["radius"] >= style["height"] / 2 - 0.5, f"yarıçap: {style}"  # AC-reading-progress-024/3
    assert style["weight"] == "700"  # AC-reading-progress-024/4


# Okuma listesinde ilerleme


def test_reading_list_shows_progress(page, api, record_property):
    record_property("wi", "AC-reading-progress-018")
    a = _new_article(api, title=_unique("A"))
    b = _new_article(api, title=_unique("B"))
    username, token = _register(api)
    for article, progress in ((a, 40), (b, 100)):
        _save_for_later(api, token, article["slug"])
        _send(api, token, article["slug"], progress)
    _sign_in(page, username, token)
    page.goto("/reading-list")
    expect(_card(page, a).locator(".reading-progress")).to_have_text("%40 okundu")  # AC-reading-progress-018/1
    expect(_card(page, b).locator(".reading-progress")).to_have_text("Okundu")  # AC-reading-progress-018/2
    # İki kenar aynı anda ölçülür; arada yerleşim kayarsa sonuç etkilenmez.
    gaps = [
        _card(page, article).evaluate(
            """card => card.querySelector('.reading-progress').getBoundingClientRect().top
                - card.querySelector('.article-meta').getBoundingClientRect().bottom"""
        )
        for article in (a, b)
    ]
    assert all(gap >= -0.5 for gap in gaps), f"yazar satırı ile ilerleme arası: {gaps}"  # AC-reading-progress-018/3


def test_reading_list_unread_article(page, api, record_property):
    record_property("wi", "AC-reading-progress-019")
    article = _new_article(api)
    username, token = _register(api)
    _save_for_later(api, token, article["slug"])
    _sign_in(page, username, token)
    page.goto("/reading-list")
    expect(_card(page, article)).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(_card(page, article).locator(".reading-progress")).to_have_count(0)  # AC-reading-progress-019/1


# Devam butonunun çevresinde boşluk

MIN_GAP = 12
# Alt piksel yuvarlamaları için tolerans (px).
EPSILON = 0.5


def _banner(page):
    return page.locator(".article-page .banner")


def _open_resume_view(page, article, viewport):
    page.set_viewport_size(viewport)
    _open_article(page, article)
    expect(_resume_button(page)).to_be_visible()


def _box(locator):
    expect(locator).to_be_visible()
    return locator.bounding_box()


def _gap_below(upper, lower):
    """`upper` kutusunun alt kenarı ile `lower` kutusunun üst kenarı arasındaki boşluk."""
    return lower["y"] - (upper["y"] + upper["height"])


def _narrow(gaps):
    """12 px'ten dar boşluklar; hepsi yeterliyse boş sözlük."""
    return {name: gap for name, gap in gaps.items() if gap < MIN_GAP - EPSILON}


def test_resume_button_does_not_stick_to_title(page, api, record_property):
    record_property("wi", "AC-reading-progress-026")
    article = _long_article(api)
    username, token = _register(api)
    _send(api, token, article["slug"], 50)
    _sign_in(page, username, token)
    below, above_phone, above_desktop = {}, {}, {}
    for viewport in (PHONE, DESKTOP):
        _open_resume_view(page, article, viewport)
        button = _box(_resume_button(page))
        width = viewport["width"]
        below[width] = _gap_below(button, _box(_banner(page).locator("h1")))
        if viewport == PHONE:
            above_phone[width] = _gap_below(_box(_banner(page).locator(".cover")), button)
        else:
            above_desktop[width] = button["y"] - _box(_banner(page))["y"]
    assert _narrow(below) == {}  # AC-reading-progress-026/1
    assert _narrow(above_phone) == {}  # AC-reading-progress-026/2
    assert _narrow(above_desktop) == {}  # AC-reading-progress-026/3


def test_title_stays_when_resume_button_leaves(page, api, record_property):
    record_property("wi", "AC-reading-progress-027")
    article = _long_article(api)
    username, token = _register(api)
    _send(api, token, article["slug"], 50)
    _sign_in(page, username, token)
    remaining, moved = {}, {}
    for viewport in (PHONE, DESKTOP):
        _open_resume_view(page, article, viewport)
        title = _banner(page).locator("h1")

        def position():
            return title.evaluate("el => el.getBoundingClientRect().top + window.scrollY")

        before = position()
        _scroll_to(page, int(viewport["height"] * 0.6))
        page.wait_for_timeout(1000)
        remaining[viewport["width"]] = _resume_button(page).count()
        moved[viewport["width"]] = abs(position() - before)
        _scroll_to(page, 0)  # sonraki görünüm sayfanın başında açılsın
    assert remaining == {PHONE["width"]: 0, DESKTOP["width"]: 0}  # AC-reading-progress-027/1
    assert {width: value for width, value in moved.items() if value > 1} == {}  # AC-reading-progress-027/2


def test_resume_button_has_room_without_covers(page, api, record_property):
    record_property("wi", "AC-reading-progress-028")
    article = _long_article(api)
    username, token = _register(api)
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200, f"ön koşul: kapaklar gizlenemedi ({status}, {body})"
    _send(api, token, article["slug"], 50)
    _sign_in(page, username, token)
    below, above = {}, {}
    for viewport in (PHONE, DESKTOP):
        _open_resume_view(page, article, viewport)
        expect(_banner(page).locator(".cover:visible")).to_have_count(0)
        button = _box(_resume_button(page))
        below[viewport["width"]] = _gap_below(button, _box(_banner(page).locator("h1")))
        above[viewport["width"]] = button["y"] - _box(_banner(page))["y"]
    assert _narrow(below) == {}  # AC-reading-progress-028/1
    assert _narrow(above) == {}  # AC-reading-progress-028/2


# İlerleme yazısının görünümü


# Yazı ve tarih aynı anda okunur; `gap` yazar satırı ile ilerleme yazısı arasındaki dikey boşluktur.
_PROGRESS_STYLE_JS = """
card => {
    const progress = card.querySelector('.reading-progress');
    const date = card.querySelector('.article-meta .date');
    const pick = el => {
        const style = getComputedStyle(el);
        return { size: style.fontSize, weight: style.fontWeight, color: style.color };
    };
    return {
        progress: pick(progress),
        date: pick(date),
        gap: progress.getBoundingClientRect().top - card.querySelector('.article-meta').getBoundingClientRect().bottom,
    };
}
"""


def test_reading_list_progress_looks_like_date(page, api, record_property):
    record_property("wi", "AC-reading-progress-029")
    a = _new_article(api, title=_unique("A"))
    b = _new_article(api, title=_unique("B"))
    username, token = _register(api)
    for article, progress in ((a, 40), (b, 100)):
        _save_for_later(api, token, article["slug"])
        _send(api, token, article["slug"], progress)
    _sign_in(page, username, token)
    measured = {}
    for theme in ("light", "dark"):
        for viewport in ({"width": 360, "height": 740}, DESKTOP):
            page.set_viewport_size(viewport)
            page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
            page.goto("/reading-list")
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            for name, article in (("A", a), ("B", b)):
                expect(_card(page, article).locator(".reading-progress")).to_be_visible()
                expect(_card(page, article).locator(".article-meta .date")).to_be_visible()
            page.wait_for_load_state("networkidle")
            page.evaluate("() => document.fonts.ready.then(() => true)")
            for name, article in (("A", a), ("B", b)):
                key = f"{name} {viewport['width']} {theme}"
                measured[key] = _card(page, article).evaluate(_PROGRESS_STYLE_JS)

    def differences(field):
        """Tarihten farklı olan kartlar -> {kart: (ilerleme, tarih)}."""
        return {
            key: (value["progress"][field], value["date"][field])
            for key, value in measured.items()
            if value["progress"][field] != value["date"][field]
        }

    assert differences("size") == {}  # AC-reading-progress-029/1
    assert differences("weight") == {}  # AC-reading-progress-029/2
    assert differences("color") == {}  # AC-reading-progress-029/3
    narrow = {key: value["gap"] for key, value in measured.items() if value["gap"] < 8 - EPSILON}
    assert narrow == {}  # AC-reading-progress-029/4
