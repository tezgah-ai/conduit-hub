"""editor capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import itertools
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
WIDE = {"width": 1280, "height": 720}
NARROW = {"width": 360, "height": 740}
TITLE = "Okunabilir kod incelemesi"
OTHER_TITLE = "Kuyruklar yalan söylemez"
# `docs/design/kanal.html`'deki `PAL` listesinin her girdisinin ilk rengi.
PAL = ["#0d5c3a", "#1d3bc1", "#e8502f", "#571b45", "#f3b62a", "#0a4a57"]
BUTTON_NAMES = ("Makaleyi Yayımla", "Taslak Kaydet", "Makaleyi Zamanla")
# Ölçümlerde alt piksel yuvarlama payı.
EPSILON = 0.01

# `.cover` ile alt öğeleri arasında saydam olmayan ilk zemin rengi.
_BACKGROUND_JS = """
cover => [cover, ...cover.querySelectorAll('*')]
    .map(el => getComputedStyle(el).backgroundColor)
    .find(color => color !== 'rgba(0, 0, 0, 0)' && color !== 'transparent') ?? null
"""

# Öğenin merkezi ve kenar ortaları ekranda en üstte duran öğe mi?
_UNCOVERED_JS = """
el => {
    const r = el.getBoundingClientRect();
    const x = r.left + r.width / 2;
    const y = r.top + r.height / 2;
    return [[x, y], [x, r.top + 3], [x, r.bottom - 3], [r.left + 12, y], [r.right - 12, y]]
        .every(([px, py]) => el.contains(document.elementFromPoint(px, py)));
}
"""


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_new_editor(page, token):
    """`/editor` sayfasını açar ve form görünene kadar bekler."""
    _open_with_token(page, token, "/editor")
    expect(page.locator('input[name="title"]')).to_be_visible()


def _cover(page):
    return page.locator(".editor-page .cover")


def _paths(page):
    """Kapaktaki `path` öğelerinin `d` değerleri; kapak görünene kadar bekler."""
    expect(_cover(page)).to_be_visible()
    paths = page.locator(".editor-page .cover svg path")
    expect(paths.first).to_be_attached()
    return paths.evaluate_all("elements => elements.map(el => el.getAttribute('d'))")


def _eventually(page, read, done):
    """Gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur ve son değeri döner."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _rgb(color):
    return "rgb({}, {}, {})".format(*(int(color[i : i + 2], 16) for i in (1, 3, 5)))


def _background(page):
    expect(_cover(page)).to_be_visible()
    return _cover(page).evaluate(_BACKGROUND_JS)


def _background_after(page, expected):
    """Kapağın zemin rengi `expected` olana kadar bekler ve son değeri döner."""
    return _eventually(page, lambda: _background(page), lambda color: color == expected)


def _pal_index(tag):
    """`kanal.html`'deki `hash(etiket) % 6`."""
    value = 2166136261
    for char in tag:
        value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
    value ^= value >> 15
    value = (value * 2246822519) & 0xFFFFFFFF
    return (value ^ (value >> 13)) % 6


def _tag_with_index(index):
    """`PAL` sırası `index` olan bir etiket."""
    return next(tag for tag in (f"etiket{n}" for n in itertools.count()) if _pal_index(tag) == index)


def _add_tag(page, tag):
    tag_input = page.locator('input[placeholder="Etiket girin"]')
    tag_input.fill(tag)
    tag_input.press("Enter")


def _remove_tag(page, tag):
    pill = page.locator(".tag-list .tag-pill").filter(has_text=re.compile(rf"^\s*{re.escape(tag)}\s*$"))
    pill.locator(".ion-close-round").click()
    expect(pill).to_have_count(0)


def _buttons(page):
    """`Makaleyi Yayımla`, `Taslak Kaydet`, `Makaleyi Zamanla` butonları, bu sırayla."""
    buttons = [page.get_by_role("button", name=name) for name in BUTTON_NAMES]
    for button in buttons:
        expect(button).to_be_visible()
    return buttons


def _gap(first, second):
    """İki kutu arasındaki boşluk; üst üste biniyorlarsa negatiftir."""
    horizontal = max(second["x"] - (first["x"] + first["width"]), first["x"] - (second["x"] + second["width"]))
    vertical = max(second["y"] - (first["y"] + first["height"]), first["y"] - (second["y"] + second["height"]))
    return max(horizontal, vertical)


# Editörde kapak önizlemesi


def test_new_article_shows_cover(page, api, record_property):
    record_property("wi", "AC-editor-001")
    page.set_viewport_size(WIDE)
    _open_new_editor(page, _register(api))
    expect(_cover(page)).to_be_visible()
    cover, title = _cover(page).bounding_box(), page.locator('input[name="title"]').bounding_box()
    assert cover["y"] + cover["height"] <= title["y"] + EPSILON  # AC-editor-001/1
    assert abs(cover["height"] - 220) <= 0.5  # AC-editor-001/2
    expect(page.locator('.editor-page .cover[aria-hidden="true"] svg')).to_have_count(1)  # AC-editor-001/3
    assert _background_after(page, _rgb(PAL[0])) == _rgb(PAL[0])  # AC-editor-001/4


def test_pattern_follows_title(page, api, base_url, record_property):
    record_property("wi", "AC-editor-002")
    _open_new_editor(page, _register(api))
    empty = _paths(page)
    page.fill('input[name="title"]', TITLE)
    before = _eventually(page, lambda: _paths(page), lambda value: value != empty)
    page.fill('input[name="title"]', OTHER_TITLE)
    after = _eventually(page, lambda: _paths(page), lambda value: value != before)
    assert after != before  # AC-editor-002/1
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-editor-002/2


def test_same_title_gives_same_cover(page, api, record_property):
    record_property("wi", "AC-editor-003")
    token = _register(api)
    fields = {"title": TITLE, "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    slug = body["article"]["slug"]
    _open_new_editor(page, token)
    empty = _paths(page)
    page.fill('input[name="title"]', TITLE)
    seen = _eventually(page, lambda: _paths(page), lambda value: value != empty)
    assert seen != empty, "ön koşul: kapak deseni başlıkla değişmeli"
    page.goto(f"/editor/{slug}")
    expect(page.locator('input[name="title"]')).to_have_value(TITLE)
    assert _eventually(page, lambda: _paths(page), lambda value: value == seen) == seen  # AC-editor-003/1


def test_cover_stays_with_empty_title(page, api, record_property):
    record_property("wi", "AC-editor-004")
    _open_new_editor(page, _register(api))
    empty = _paths(page)
    page.fill('input[name="title"]', TITLE)
    typed = _eventually(page, lambda: _paths(page), lambda value: value != empty)
    assert typed != empty, "ön koşul: kapak deseni başlıkla değişmeli"
    page.fill('input[name="title"]', "")
    expect(page.locator(".editor-page .cover:visible svg")).to_have_count(1)  # AC-editor-004/1
    assert _eventually(page, lambda: _paths(page), lambda value: value == empty) == empty  # AC-editor-004/2


# Kapağın rengi ilk etiketten gelir


def test_first_tag_sets_color(page, api, record_property):
    record_property("wi", "AC-editor-005")
    _open_new_editor(page, _register(api))
    _add_tag(page, _tag_with_index(1))
    assert _background_after(page, _rgb(PAL[1])) == _rgb(PAL[1])  # AC-editor-005/1


def test_removing_first_tag_uses_next_tag_color(page, api, record_property):
    record_property("wi", "AC-editor-006")
    _open_new_editor(page, _register(api))
    first, second = _tag_with_index(1), _tag_with_index(2)
    _add_tag(page, first)
    _add_tag(page, second)
    assert _background_after(page, _rgb(PAL[1])) == _rgb(PAL[1]), "ön koşul: kapağın rengi ilk etiketin olmalı"
    _remove_tag(page, first)
    assert _background_after(page, _rgb(PAL[2])) == _rgb(PAL[2])  # AC-editor-006/1
    _remove_tag(page, second)
    assert _background_after(page, _rgb(PAL[0])) == _rgb(PAL[0])  # AC-editor-006/2


# Editör butonlarının yerleşimi


def test_wide_screen_buttons_are_apart(page, api, record_property):
    record_property("wi", "AC-editor-007")
    page.set_viewport_size(WIDE)
    _open_new_editor(page, _register(api))
    buttons = _buttons(page)
    boxes = [button.bounding_box() for button in buttons]
    publish, draft, schedule = boxes
    assert publish["x"] < draft["x"] < schedule["x"]  # AC-editor-007/1
    gaps = [right["x"] - (left["x"] + left["width"]) for left, right in zip(boxes, boxes[1:])]
    assert min(gaps) >= 8 - EPSILON, gaps  # AC-editor-007/2
    assert min(box["height"] for box in boxes) >= 44 - EPSILON, boxes  # AC-editor-007/3
    primary = [button.evaluate("el => el.classList.contains('btn-primary')") for button in buttons]
    assert primary == [True, False, False]  # AC-editor-007/4


def test_narrow_screen_buttons_do_not_touch(page, api, record_property):
    record_property("wi", "AC-editor-008")
    page.set_viewport_size(NARROW)
    _open_new_editor(page, _register(api))
    boxes = [button.bounding_box() for button in _buttons(page)]
    gaps = [_gap(first, second) for first, second in itertools.combinations(boxes, 2)]
    assert min(gaps) >= 8 - EPSILON, boxes  # AC-editor-008/1
    assert all(box["x"] >= -EPSILON and box["x"] + box["width"] <= NARROW["width"] + EPSILON and box["height"] >= 44 - EPSILON for box in boxes), boxes  # AC-editor-008/2
    publish, *others = boxes
    assert publish["y"] + publish["height"] <= min(box["y"] for box in others) + EPSILON, boxes  # AC-editor-008/3


def test_long_body_keeps_buttons_reachable(page, api, record_property):
    record_property("wi", "AC-editor-009")
    page.set_viewport_size(WIDE)
    _open_new_editor(page, _register(api))
    body = page.locator('textarea[name="body"]')
    # Kullanıcının metin alanını büyütmesiyle aynı sonuç.
    body.evaluate("el => { el.style.height = '1500px'; }")
    assert body.bounding_box()["height"] > WIDE["height"], "ön koşul: metin alanı pencereden büyük olmalı"
    publish = _buttons(page)[0]
    page.evaluate("() => window.scrollTo({ top: 0, behavior: 'instant' })")

    def publish_is_on_screen():
        box = publish.bounding_box()
        inside = box["y"] >= -EPSILON and box["y"] + box["height"] <= WIDE["height"] + EPSILON
        return inside and publish.evaluate(_UNCOVERED_JS)

    assert _eventually(page, publish_is_on_screen, bool)  # AC-editor-009/1
    page.evaluate("() => window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })")
    publish_at = page.locator('input[name="publishAt"]')

    def publish_at_is_above_buttons():
        field = publish_at.bounding_box()
        bottom = field["y"] + field["height"]
        inside = field["y"] >= -EPSILON and bottom <= WIDE["height"] + EPSILON
        above = bottom <= publish.bounding_box()["y"] + EPSILON
        return inside and above and publish_at.evaluate(_UNCOVERED_JS)

    assert _eventually(page, publish_at_is_above_buttons, bool)  # AC-editor-009/2


# Yazılanın tarayıcıda saklanması


NOTICE = "Kaydedilmemiş yazın var"
# Yazılan en geç bu süre içinde saklanır (ms).
SAVE_DELAY = 1000
DESCRIPTION = "Ever wonder how?"
BODY = "Kaydedilmeden yazılan gövde"
NEW_BODY = "Düzenlenirken değiştirilen gövde"


def _register_user(api):
    """Yeni bir kullanıcı kaydeder -> (gönderilen bilgiler, token); giriş formunu kullanan testler için."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return user, body["user"]["token"]


def _create_published(api, token):
    fields = {"title": f"Makale {uuid.uuid4().hex[:10]}", "description": DESCRIPTION, "body": "Kayıtlı gövde"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _field(page, name):
    selector = f'textarea[name="{name}"]' if name == "body" else f'input[name="{name}"]'
    return page.locator(selector)


def _notice(page):
    return page.get_by_text(NOTICE)


def _restore_button(page):
    return page.get_by_role("button", name="Geri getir", exact=True)


def _discard_button(page):
    return page.get_by_role("button", name="At", exact=True)


def _publish_button(page):
    return page.get_by_role("button", name="Makaleyi Yayımla")


def _wait_for_save(page):
    page.wait_for_timeout(SAVE_DELAY)


def _wait_for_open_editor(page):
    """Form açılıp yazılabilir olana kadar bekler; geç çizilen bir uyarıya da süre tanır."""
    expect(_field(page, "title")).to_be_editable()
    page.wait_for_timeout(500)


def _fill_required(page):
    page.fill('input[name="title"]', TITLE)
    page.fill('input[name="description"]', DESCRIPTION)
    page.fill('textarea[name="body"]', BODY)


def _assert_copy_is_stored(page, path):
    """Ön koşul: aynı tarayıcıda ikinci bir sekme uyarıyı görür; seçim yapılmadığı için kopya değişmez.

    Bu adım olmadan "uyarı görünmez" satırları, hiç kopya saklanmasa da geçerdi.
    """
    other = page.context.new_page()
    other.goto(path)
    expect(_notice(other), "ön koşul: yazılan kopya saklanmalı").to_be_visible()
    other.close()


def _open_editor_with_notice(page, token):
    """`/editor` sayfasında yazıp yeniler; uyarı görünür halde bırakır."""
    _open_new_editor(page, token)
    _fill_required(page)
    _wait_for_save(page)
    page.reload()
    expect(_notice(page)).to_be_visible()


def _log_out(page):
    page.goto("/settings")
    page.get_by_role("button", name="Çıkış Yap").click()
    expect(page.locator(".navbar").get_by_role("link", name="Giriş Yap")).to_be_visible()


def _log_in(page, user):
    page.goto("/login")
    page.fill('input[name="email"]', user["email"])
    page.fill('input[name="password"]', user["password"])
    page.get_by_role("button", name="Giriş Yap", exact=True).click()
    expect(page.locator(".navbar")).to_contain_text(user["username"])


def test_closed_tab_shows_notice(page, api, record_property):
    record_property("wi", "AC-editor-010")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _wait_for_save(page)
    context = page.context
    page.close()
    reopened = context.new_page()
    reopened.goto("/editor")
    expect(_notice(reopened)).to_be_visible()
    expect(_restore_button(reopened)).to_be_visible()
    expect(_discard_button(reopened)).to_be_visible()  # AC-editor-010/1
    expect(_field(reopened, "title")).to_have_value("")  # AC-editor-010/2
    expect(_field(reopened, "title")).to_be_disabled()
    expect(_field(reopened, "body")).to_be_disabled()
    expect(_publish_button(reopened)).to_be_disabled()  # AC-editor-010/3


def test_restore_fills_all_fields(page, api, record_property):
    record_property("wi", "AC-editor-011")
    _open_new_editor(page, _register(api))
    tag, series = f"etiket-{uuid.uuid4().hex[:10]}", f"Seri {uuid.uuid4().hex[:10]}"
    values = {
        "title": TITLE,
        "description": DESCRIPTION,
        "body": BODY,
        "series": series,
        "publishAt": "2099-01-15T15:30",
    }
    _fill_required(page)
    _add_tag(page, tag)
    _field(page, "series").fill(series)
    _field(page, "publishAt").fill(values["publishAt"])
    _wait_for_save(page)
    page.reload()
    _restore_button(page).click()
    for name, value in values.items():
        expect(_field(page, name), name).to_have_value(value)  # AC-editor-011/1
    expect(page.locator(".editor-page .tag-list")).to_contain_text(tag)  # AC-editor-011/2
    expect(_notice(page)).to_have_count(0)
    for name in values:
        expect(_field(page, name), name).to_be_editable()
    expect(page.locator('input[placeholder="Etiket girin"]')).to_be_editable()  # AC-editor-011/3


def test_discard_removes_copy(page, api, record_property):
    record_property("wi", "AC-editor-012")
    _open_editor_with_notice(page, _register(api))
    _discard_button(page).click()
    expect(_notice(page)).to_have_count(0)
    for name in ("title", "description", "body"):
        expect(_field(page, name), name).to_have_value("")
        expect(_field(page, name), name).to_be_editable()  # AC-editor-012/1
    page.reload()
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-012/2


def test_leaving_without_choice_keeps_copy(page, api, record_property):
    record_property("wi", "AC-editor-013")
    _open_editor_with_notice(page, _register(api))
    page.reload()
    expect(_notice(page)).to_be_visible()  # AC-editor-013/1
    _restore_button(page).click()
    expect(_field(page, "body")).to_have_value(BODY)  # AC-editor-013/2


def test_emptied_form_is_not_stored(page, api, record_property):
    record_property("wi", "AC-editor-014")
    _open_new_editor(page, _register(api))
    page.fill('input[name="title"]', TITLE)
    _wait_for_save(page)
    _assert_copy_is_stored(page, "/editor")
    page.fill('input[name="title"]', "")
    _wait_for_save(page)
    page.reload()
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-014/1


def test_edited_article_has_its_own_copy(page, api, record_property):
    record_property("wi", "AC-editor-015")
    token = _register(api)
    article = _create_published(api, token)
    path = f"/editor/{article['slug']}"
    _open_with_token(page, token, path)
    expect(_field(page, "body")).to_have_value(article["body"])
    _field(page, "body").fill(NEW_BODY)
    _wait_for_save(page)
    context = page.context
    page.close()
    reopened = context.new_page()
    reopened.goto(path)
    expect(_notice(reopened)).to_be_visible()
    expect(_field(reopened, "body")).to_have_value(article["body"])  # AC-editor-015/1
    _restore_button(reopened).click()
    expect(_field(reopened, "body")).to_have_value(NEW_BODY)  # AC-editor-015/2
    reopened.goto("/editor")
    _wait_for_open_editor(reopened)
    expect(_notice(reopened)).to_have_count(0)  # AC-editor-015/3


# Kaydedilen yazının kopyasının silinmesi


def test_published_article_leaves_no_copy(page, api, record_property):
    record_property("wi", "AC-editor-016")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _wait_for_save(page)
    _assert_copy_is_stored(page, "/editor")
    _publish_button(page).click()
    expect(page).to_have_url(re.compile(r"/article/[^/]+$"))
    page.goto("/editor")
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-016/1
    expect(_field(page, "title")).to_have_value("")  # AC-editor-016/2


def test_saved_draft_leaves_no_copy(page, api, record_property):
    record_property("wi", "AC-editor-017")
    _open_new_editor(page, _register(api))
    _fill_required(page)
    _wait_for_save(page)
    _assert_copy_is_stored(page, "/editor")
    page.get_by_role("button", name="Taslak Kaydet").click()
    expect(page).to_have_url(re.compile(r"/article/[^/]+$"))
    page.goto("/editor")
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-017/1


def test_saved_edit_leaves_no_copy(page, api, record_property):
    record_property("wi", "AC-editor-018")
    token = _register(api)
    article = _create_published(api, token)
    path = f"/editor/{article['slug']}"
    _open_with_token(page, token, path)
    expect(_field(page, "body")).to_have_value(article["body"])
    _field(page, "body").fill(NEW_BODY)
    _wait_for_save(page)
    _assert_copy_is_stored(page, path)
    _publish_button(page).click()
    expect(page).to_have_url(re.compile(r"/article/[^/]+$"))
    page.goto(path)
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-018/1
    expect(_field(page, "body")).to_have_value(NEW_BODY)  # AC-editor-018/2


def test_rejected_save_keeps_copy(page, api, record_property):
    record_property("wi", "AC-editor-019")
    _open_new_editor(page, _register(api))
    page.fill('input[name="title"]', TITLE)
    page.fill('textarea[name="body"]', BODY)
    _wait_for_save(page)
    _publish_button(page).click()
    expect(page.locator(".error-messages")).to_be_visible()
    page.reload()
    expect(_notice(page)).to_be_visible()  # AC-editor-019/1


# Saklanan kopya yalnızca yazan hesaba aittir


def test_other_account_does_not_see_copy(page, api, record_property):
    record_property("wi", "AC-editor-020")
    other_user, _ = _register_user(api)
    _open_new_editor(page, _register(api))
    page.fill('input[name="title"]', TITLE)
    _wait_for_save(page)
    _assert_copy_is_stored(page, "/editor")
    _log_out(page)
    _log_in(page, other_user)
    page.goto("/editor")
    _wait_for_open_editor(page)
    expect(_notice(page)).to_have_count(0)  # AC-editor-020/1
    expect(_field(page, "title")).to_have_value("")  # AC-editor-020/2


def test_author_finds_copy_after_login(page, api, record_property):
    record_property("wi", "AC-editor-021")
    user, token = _register_user(api)
    _open_new_editor(page, token)
    page.fill('input[name="title"]', TITLE)
    _wait_for_save(page)
    _log_out(page)
    _log_in(page, user)
    page.goto("/editor")
    expect(_notice(page)).to_be_visible()  # AC-editor-021/1
