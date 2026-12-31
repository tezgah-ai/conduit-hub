"""editor capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import itertools
import re
import time
import uuid
from datetime import datetime, timedelta, timezone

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


def _preview_button(page):
    return page.get_by_role("button", name="Önizle", exact=True)


def _layout_buttons(page):
    """Alt çubuğun dört butonu: `_buttons` ve ardından `Önizle`."""
    buttons = [*_buttons(page), _preview_button(page)]
    expect(buttons[-1]).to_be_visible()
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
    buttons = _layout_buttons(page)
    boxes = [button.bounding_box() for button in buttons]
    publish, draft, schedule, preview = boxes
    assert publish["x"] < draft["x"] < schedule["x"] < preview["x"]  # AC-editor-007/1
    gaps = [right["x"] - (left["x"] + left["width"]) for left, right in zip(boxes, boxes[1:])]
    assert min(gaps) >= 8 - EPSILON, gaps  # AC-editor-007/2
    assert min(box["height"] for box in boxes) >= 44 - EPSILON, boxes  # AC-editor-007/3
    primary = [button.evaluate("el => el.classList.contains('btn-primary')") for button in buttons]
    assert primary == [True, False, False, False]  # AC-editor-007/4


def test_narrow_screen_buttons_do_not_touch(page, api, record_property):
    record_property("wi", "AC-editor-008")
    page.set_viewport_size(NARROW)
    _open_new_editor(page, _register(api))
    boxes = [button.bounding_box() for button in _layout_buttons(page)]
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


# Yazının önizlemesi


RAW_HTML = '<b id="ham">metin</b>'
# Pencereden uzun bir gövde.
LONG_BODY = "\n\n".join(f"Paragraf {n}" for n in range(1, 61))


def _preview(page):
    return page.locator(".editor-preview")


def _visible_text(container, text):
    """`container` içinde `text` metnini ekranda görünür halde taşıyan ilk öğe."""
    return container.get_by_text(text).locator("visible=true").first


def _back_button(page):
    return page.get_by_role("button", name="Yazmaya dön", exact=True)


def _open_preview(page):
    """`Önizle` butonuna basar ve önizleme görünene kadar bekler."""
    _preview_button(page).click()
    expect(_preview(page)).to_be_visible()


def _cover_paths(cover):
    """Kapaktaki `path` öğelerinin `d` değerleri; kapak görünene kadar bekler."""
    expect(cover).to_be_visible()
    paths = cover.locator("svg path")
    expect(paths.first).to_be_attached()
    return paths.evaluate_all("elements => elements.map(el => el.getAttribute('d'))")


def _cover_background(cover):
    expect(cover).to_be_visible()
    return cover.evaluate(_BACKGROUND_JS)


def _scroll_y(page):
    return page.evaluate("() => window.scrollY")


def test_preview_shows_text_like_article(page, api, base_url, record_property):
    record_property("wi", "AC-editor-022")
    user, token = _register_user(api)
    tag = f"etiket-{uuid.uuid4().hex[:10]}"
    _open_new_editor(page, token)
    page.fill('input[name="title"]', TITLE)
    page.fill('input[name="description"]', DESCRIPTION)
    page.fill('textarea[name="body"]', "## Ara başlık\n\n**kalın**")
    _add_tag(page, tag)
    _preview_button(page).click()
    banner = page.locator(".editor-preview .banner")
    expect(banner.locator("h1")).to_have_text(TITLE)
    expect(banner.locator("h1")).to_be_visible()
    expect(_visible_text(banner, DESCRIPTION)).to_be_visible()
    expect(_visible_text(banner, user["username"])).to_be_visible()  # AC-editor-022/1
    expect(_visible_text(banner, "1 dk okuma")).to_be_visible()  # AC-editor-022/2
    content = page.locator(".editor-preview .article-content")
    expect(content.locator("h2")).to_have_text("Ara başlık")
    expect(content.locator("h2")).to_be_visible()
    expect(content.locator("strong")).to_have_text("kalın")
    expect(content.locator("strong")).to_be_visible()  # AC-editor-022/3
    expect(_visible_text(page.locator(".editor-preview .tag-list"), tag)).to_be_visible()  # AC-editor-022/4
    expect(_field(page, "title")).to_be_hidden()
    expect(_field(page, "body")).to_be_hidden()  # AC-editor-022/5
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-editor-022/6


def test_preview_cover_matches_published_cover(page, api, record_property):
    record_property("wi", "AC-editor-023")
    _open_new_editor(page, _register(api))
    page.fill('input[name="title"]', f"Önizlenen kapak {uuid.uuid4().hex[:10]}")
    page.fill('input[name="description"]', DESCRIPTION)
    page.fill('textarea[name="body"]', BODY)
    _add_tag(page, _tag_with_index(1))
    _open_preview(page)
    preview_cover = page.locator(".editor-preview .banner .cover")
    paths, color = _cover_paths(preview_cover), _cover_background(preview_cover)
    assert paths and color is not None, "ön koşul: önizlemedeki kapağın deseni ve zemin rengi olmalı"
    _back_button(page).click()
    _publish_button(page).click()
    expect(page).to_have_url(re.compile(r"/article/[^/]+$"))
    expect(_preview(page)).to_have_count(0)
    cover = page.locator(".banner .cover")
    assert _eventually(page, lambda: _cover_paths(cover), lambda value: value == paths) == paths  # AC-editor-023/1
    assert _eventually(page, lambda: _cover_background(cover), lambda value: value == color) == color  # AC-editor-023/2


def test_preview_shows_cover_when_covers_are_hidden(page, api, record_property):
    record_property("wi", "AC-editor-024")
    user, token = _register_user(api)
    status, body = api.put("/api/user", {"user": {"hideCovers": True}}, token=token)
    assert status == 200 and body["user"].get("hideCovers") is True, f"ön koşul: kapaklar gizlenemedi ({status}, {body})"
    _open_new_editor(page, token)
    expect(page.locator(".navbar")).to_contain_text(user["username"])
    page.fill('input[name="title"]', TITLE)
    _preview_button(page).click()
    expect(page.locator(".editor-preview .banner .cover")).to_be_visible()  # AC-editor-024/1


def test_preview_shows_raw_html_as_text(page, api, record_property):
    record_property("wi", "AC-editor-025")
    _open_new_editor(page, _register(api))
    page.fill('textarea[name="body"]', RAW_HTML)
    _preview_button(page).click()
    expect(_visible_text(page.locator(".editor-preview .article-content"), RAW_HTML)).to_be_visible()  # AC-editor-025/1
    expect(page.locator("#ham")).to_have_count(0)  # AC-editor-025/2


def test_empty_form_can_be_previewed(page, api, record_property):
    record_property("wi", "AC-editor-026")
    _open_new_editor(page, _register(api))
    _preview_button(page).click()
    expect(_preview(page).get_by_role("button", name="Yazmaya dön", exact=True)).to_be_visible()
    expect(page.locator(".editor-preview .cover")).to_be_visible()  # AC-editor-026/1
    expect(page.locator(".error-messages:visible")).to_have_count(0)  # AC-editor-026/2


def test_preview_is_disabled_while_copy_waits(page, api, record_property):
    record_property("wi", "AC-editor-027")
    _open_editor_with_notice(page, _register(api))
    expect(_preview_button(page)).to_be_disabled()  # AC-editor-027/1


def test_preview_link_opens_in_new_tab(page, api, base_url, record_property):
    record_property("wi", "AC-editor-028")
    target = _url(base_url, "/register")
    _open_new_editor(page, _register(api))
    page.fill('textarea[name="body"]', f"[örnek bağlantı]({target})")
    _open_preview(page)
    with page.context.expect_page() as opened:
        page.locator(".editor-preview .article-content").get_by_role("link", name="örnek bağlantı").click()
    expect(opened.value).to_have_url(target)  # AC-editor-028/1
    expect(_preview(page)).to_be_visible()  # AC-editor-028/2


# Önizlemeden yazmaya dönüş


def test_back_to_writing_keeps_everything(page, api, record_property):
    record_property("wi", "AC-editor-029")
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
    tag_input = page.locator('input[placeholder="Etiket girin"]')
    tag_input.fill("yarım")
    _open_preview(page)
    _back_button(page).click()
    for name, value in values.items():
        expect(_field(page, name), name).to_be_visible()
        expect(_field(page, name), name).to_have_value(value)  # AC-editor-029/1
    expect(page.locator(".editor-page .tag-list:visible")).to_contain_text(tag)  # AC-editor-029/2
    expect(tag_input).to_have_value("yarım")  # AC-editor-029/3
    expect(_preview(page)).to_be_hidden()  # AC-editor-029/4


def test_back_to_writing_restores_scroll_position(page, api, record_property):
    record_property("wi", "AC-editor-030")
    page.set_viewport_size(WIDE)
    _open_new_editor(page, _register(api))
    page.fill('textarea[name="body"]', LONG_BODY)
    body = _field(page, "body")
    # Kullanıcının metin alanını büyütmesiyle aynı sonuç.
    body.evaluate("el => { el.style.height = '1500px'; }")
    assert body.bounding_box()["height"] > WIDE["height"], "ön koşul: gövde pencereden uzun olmalı"
    page.evaluate("() => window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })")
    before = _scroll_y(page)
    assert before > 0, "ön koşul: sayfa en alta kaydırılmalı"
    _open_preview(page)
    expect(_back_button(page)).to_be_in_viewport(ratio=1)
    _back_button(page).click()
    after = _eventually(page, lambda: _scroll_y(page), lambda value: abs(value - before) <= 1)
    assert abs(after - before) <= 1, (before, after)  # AC-editor-030/1


# Önizleme hiçbir şeyi kaydetmez


def test_previewing_new_text_creates_no_article(page, api, record_property):
    record_property("wi", "AC-editor-031")
    user, token = _register_user(api)
    title = f"Yalnızca önizlenen {uuid.uuid4().hex[:10]}"
    _open_new_editor(page, token)
    writes = []

    def note_write(request):
        if request.method in ("POST", "PUT") and "/api/articles" in request.url:
            writes.append(f"{request.method} {request.url}")

    page.on("request", note_write)
    page.fill('input[name="title"]', title)
    page.fill('input[name="description"]', DESCRIPTION)
    page.fill('textarea[name="body"]', BODY)
    _open_preview(page)
    _back_button(page).click()
    expect(_field(page, "title")).to_be_visible()
    _wait_for_save(page)
    assert writes == []  # AC-editor-031/1
    page.goto(f"/profile/{user['username']}")
    expect(page.locator(".profile-page")).to_contain_text(user["username"])
    page.wait_for_load_state("networkidle")
    expect(page.locator(".article-preview").filter(has_text=title)).to_have_count(0)  # AC-editor-031/2


def test_previewing_edit_does_not_change_article(page, api, record_property):
    record_property("wi", "AC-editor-032")
    token = _register(api)
    article = _create_published(api, token)
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(_field(page, "body")).to_have_value(article["body"])
    _field(page, "body").fill(NEW_BODY)
    _preview_button(page).click()
    expect(_visible_text(page.locator(".editor-preview .article-content"), NEW_BODY)).to_be_visible()  # AC-editor-032/1
    _wait_for_save(page)
    status, body = api.get(f"/api/articles/{article['slug']}", token=token)
    assert status == 200 and body["article"]["body"] == article["body"], (status, body)  # AC-editor-032/2


# Biçimlendirme düğmeleri


FORMAT_NAMES = ("Kalın", "Eğik", "Başlık", "Liste", "Link")
SENTENCE = "Bu kedi güzel"


def _toolbar(page):
    return page.get_by_role("toolbar", name="Biçimlendirme")


def _format_button(page, name):
    button = _toolbar(page).get_by_role("button", name=name, exact=True)
    expect(button).to_be_visible()
    return button


def _press(page, name):
    _format_button(page, name).click()


def _select(page, start, end):
    """Gövde alanına odaklanıp verilen aralığı seçer; `start == end` ise imleci koyar."""
    _field(page, "body").evaluate(
        "(el, range) => { el.focus(); el.setSelectionRange(range[0], range[1]); }", [start, end]
    )


def _select_text(page, text):
    """Gövdede `text` metninin ilk geçtiği yeri seçer."""
    start = _field(page, "body").input_value().index(text)
    _select(page, start, start + len(text))


def _selected(page):
    return _field(page, "body").evaluate("el => el.value.substring(el.selectionStart, el.selectionEnd)")


def _selected_after(page, expected):
    """Seçili metin `expected` olana kadar bekler ve son değeri döner."""
    return _eventually(page, lambda: _selected(page), lambda value: value == expected)


def _open_editor_with_body(page, api, text):
    _open_new_editor(page, _register(api))
    _field(page, "body").fill(text)


def _click_empty_body(page, api):
    _open_new_editor(page, _register(api))
    _field(page, "body").click()


def _type_body(page, api, text):
    """Gövdeyi kullanıcı gibi klavyeden yazar; geri alma geçmişi oluşur."""
    _click_empty_body(page, api)
    page.keyboard.type(text)
    expect(_field(page, "body")).to_have_value(text)


def test_format_buttons_are_above_body(page, api, record_property):
    record_property("wi", "AC-editor-033")
    page.set_viewport_size(WIDE)
    _open_new_editor(page, _register(api))
    lefts = [_format_button(page, name).bounding_box()["x"] for name in FORMAT_NAMES]
    assert lefts == sorted(set(lefts)), lefts  # AC-editor-033/1
    toolbar, body = _toolbar(page).bounding_box(), _field(page, "body").bounding_box()
    assert toolbar["y"] + toolbar["height"] <= body["y"] + EPSILON, (toolbar, body)  # AC-editor-033/2


def test_format_buttons_fit_phone_on_edit_page(page, api, record_property):
    record_property("wi", "AC-editor-034")
    token = _register(api)
    article = _create_published(api, token)
    page.set_viewport_size(NARROW)
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(_field(page, "body")).to_have_value(article["body"])
    boxes = [_format_button(page, name).bounding_box() for name in FORMAT_NAMES]
    assert all(box["x"] >= -EPSILON and box["x"] + box["width"] <= NARROW["width"] + EPSILON for box in boxes), boxes  # AC-editor-034/1
    assert all(min(box["width"], box["height"]) >= 44 - EPSILON for box in boxes), boxes  # AC-editor-034/2
    gaps = [_gap(first, second) for first, second in itertools.combinations(boxes, 2)]
    assert min(gaps) >= 8 - EPSILON, boxes  # AC-editor-034/3


def test_format_buttons_are_disabled_while_copy_waits(page, api, record_property):
    record_property("wi", "AC-editor-035")
    _open_editor_with_notice(page, _register(api))
    for name in FORMAT_NAMES:
        expect(_format_button(page, name), name).to_be_disabled()  # AC-editor-035/1


# Kalın ve eğik


def test_bold_wraps_selected_word(page, api, base_url, record_property):
    record_property("wi", "AC-editor-036")
    _open_new_editor(page, _register(api))
    # Diğer alanlar dolu: düğme formu gönderseydi makale yayımlanır ve adres değişirdi.
    page.fill('input[name="title"]', TITLE)
    page.fill('input[name="description"]', DESCRIPTION)
    _field(page, "body").fill(SENTENCE)
    _select_text(page, "kedi")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("Bu **kedi** güzel")  # AC-editor-036/1
    assert _selected_after(page, "kedi") == "kedi"  # AC-editor-036/2
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    expect(page).to_have_url(_url(base_url, "/editor"))  # AC-editor-036/3


def test_second_bold_press_reverts(page, api, record_property):
    record_property("wi", "AC-editor-037")
    _open_editor_with_body(page, api, SENTENCE)
    _select_text(page, "kedi")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("Bu **kedi** güzel")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value(SENTENCE)  # AC-editor-037/1
    assert _selected_after(page, "kedi") == "kedi"  # AC-editor-037/2


def test_bold_removes_marks_inside_selection(page, api, record_property):
    record_property("wi", "AC-editor-038")
    _open_editor_with_body(page, api, "Bu **kedi** güzel")
    _select_text(page, "**kedi**")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value(SENTENCE)  # AC-editor-038/1


def test_italic_toggles_without_breaking_bold(page, api, record_property):
    record_property("wi", "AC-editor-039")
    _open_editor_with_body(page, api, "Bu **kedi** güzel")
    _select_text(page, "kedi")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("Bu ***kedi*** güzel")  # AC-editor-039/1
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("Bu **kedi** güzel")  # AC-editor-039/2


def test_bold_keeps_selected_space_outside(page, api, record_property):
    record_property("wi", "AC-editor-040")
    _open_editor_with_body(page, api, SENTENCE)
    _select_text(page, "kedi ")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("Bu **kedi** güzel")  # AC-editor-040/1


def test_bold_marks_each_paragraph(page, api, record_property):
    record_property("wi", "AC-editor-041")
    text = "bir\n\niki"
    _open_editor_with_body(page, api, text)
    _select(page, 0, len(text))
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("**bir**\n\n**iki**")  # AC-editor-041/1
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-041/2


# Yazarın düz yıldızları


def _open_editor_with_all_selected(page, api, text):
    _open_editor_with_body(page, api, text)
    _select(page, 0, len(text))


def test_italic_keeps_multiplication_sign(page, api, record_property):
    record_property("wi", "AC-editor-064")
    _open_editor_with_all_selected(page, api, "5 * 3")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*5 * 3*")  # AC-editor-064/1
    assert _selected_after(page, "5 * 3") == "5 * 3"  # AC-editor-064/2
    _open_preview(page)
    emphasis = page.locator(".editor-preview .article-content em")
    expect(emphasis).to_be_visible()
    expect(emphasis).to_have_text("5 * 3")  # AC-editor-064/3


def test_second_italic_press_keeps_multiplication_sign(page, api, record_property):
    record_property("wi", "AC-editor-065")
    _open_editor_with_all_selected(page, api, "5 * 3")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*5 * 3*")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("5 * 3")  # AC-editor-065/1
    assert _selected_after(page, "5 * 3") == "5 * 3"  # AC-editor-065/2


def test_italic_keeps_escaped_asterisks(page, api, record_property):
    record_property("wi", "AC-editor-066")
    text = r"\*yıldız\*"
    _open_editor_with_all_selected(page, api, text)
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value(r"*\*yıldız\**")  # AC-editor-066/1
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-066/2


def test_italic_merges_marks_and_keeps_plain_asterisk(page, api, record_property):
    record_property("wi", "AC-editor-067")
    _open_editor_with_all_selected(page, api, "*kedi* ve 5 * 3")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*kedi ve 5 * 3*")  # AC-editor-067/1


def test_bold_keeps_spaced_double_asterisk(page, api, record_property):
    record_property("wi", "AC-editor-068")
    text = "2 ** 3"
    _open_editor_with_all_selected(page, api, text)
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("**2 ** 3**")  # AC-editor-068/1
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-068/2


def test_italic_keeps_unpaired_adjacent_asterisk(page, api, record_property):
    record_property("wi", "AC-editor-069")
    text = "5*3"
    _open_editor_with_all_selected(page, api, text)
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*5*3*")  # AC-editor-069/1
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-069/2


def test_italic_leaves_edge_asterisk_outside(page, api, record_property):
    record_property("wi", "AC-editor-070")
    _open_editor_with_body(page, api, "5 * 3")
    _select_text(page, "5 *")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*5* * 3")  # AC-editor-070/1
    assert _selected_after(page, "5") == "5"  # AC-editor-070/2


def test_italic_keeps_asterisks_in_inline_code(page, api, record_property):
    record_property("wi", "AC-editor-071")
    _open_editor_with_all_selected(page, api, "`a*b*c` notu")
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("*`a*b*c` notu*")  # AC-editor-071/1


# Seçim yokken kalın ve eğik


def test_bold_on_empty_body_inserts_replaceable_text(page, api, record_property):
    record_property("wi", "AC-editor-042")
    _click_empty_body(page, api)
    _press(page, "Kalın")
    # Yazmadan önce düğmenin eklediği metin seçilmiş olmalı.
    expect(_field(page, "body")).not_to_have_value("")
    expect(_field(page, "body")).to_be_focused()
    _eventually(page, lambda: _selected(page), bool)
    page.keyboard.type("merhaba")
    expect(_field(page, "body")).to_have_value("**merhaba**")  # AC-editor-042/1


def test_italic_marks_word_at_cursor(page, api, record_property):
    record_property("wi", "AC-editor-043")
    _open_editor_with_body(page, api, SENTENCE)
    cursor = SENTENCE.index("di")
    _select(page, cursor, cursor)
    _press(page, "Eğik")
    expect(_field(page, "body")).to_have_value("Bu *kedi* güzel")  # AC-editor-043/1


# Başlık ve liste


def test_heading_toggles_current_line(page, api, record_property):
    record_property("wi", "AC-editor-044")
    _open_editor_with_body(page, api, "Giriş\nmetin")
    _select_text(page, "ri")
    _press(page, "Başlık")
    expect(_field(page, "body")).to_have_value("## Giriş\nmetin")  # AC-editor-044/1
    _press(page, "Başlık")
    expect(_field(page, "body")).to_have_value("Giriş\nmetin")  # AC-editor-044/2


def test_heading_removes_other_level(page, api, record_property):
    record_property("wi", "AC-editor-045")
    text = "### Alt başlık"
    _open_editor_with_body(page, api, text)
    cursor = text.index("başlık")
    _select(page, cursor, cursor)
    _press(page, "Başlık")
    expect(_field(page, "body")).to_have_value("Alt başlık")  # AC-editor-045/1


def test_list_toggles_selected_lines(page, api, record_property):
    record_property("wi", "AC-editor-046")
    text = "elma\narmut"
    _open_editor_with_body(page, api, text)
    _select(page, 0, len(text))
    _press(page, "Liste")
    expect(_field(page, "body")).to_have_value("- elma\n- armut")  # AC-editor-046/1
    _press(page, "Liste")
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-046/2


def test_list_completes_partial_list(page, api, record_property):
    record_property("wi", "AC-editor-047")
    text = "- elma\narmut"
    _open_editor_with_body(page, api, text)
    _select(page, 0, len(text))
    _press(page, "Liste")
    expect(_field(page, "body")).to_have_value("- elma\n- armut")  # AC-editor-047/1


def test_list_mark_replaces_heading(page, api, record_property):
    record_property("wi", "AC-editor-048")
    text = "## Meyveler"
    _open_editor_with_body(page, api, text)
    cursor = text.index("veler")
    _select(page, cursor, cursor)
    _press(page, "Liste")
    expect(_field(page, "body")).to_have_value("- Meyveler")  # AC-editor-048/1


def test_list_on_empty_line_inserts_replaceable_text(page, api, record_property):
    record_property("wi", "AC-editor-049")
    _click_empty_body(page, api)
    _press(page, "Liste")
    expect(_field(page, "body")).not_to_have_value("")
    expect(_field(page, "body")).to_be_focused()
    _eventually(page, lambda: _selected(page), bool)
    page.keyboard.type("elma")
    expect(_field(page, "body")).to_have_value("- elma")  # AC-editor-049/1


# Link


def test_link_wraps_selection_and_selects_address(page, api, record_property):
    record_property("wi", "AC-editor-050")
    _open_editor_with_body(page, api, "Belgeye bak")
    _select_text(page, "Belgeye")
    _press(page, "Link")
    expect(_field(page, "body")).not_to_have_value("Belgeye bak")
    expect(_field(page, "body")).to_be_focused()
    _selected_after(page, "https://")
    page.keyboard.type("https://example.com")
    expect(_field(page, "body")).to_have_value("[Belgeye](https://example.com) bak")  # AC-editor-050/1


def test_second_link_press_removes_link(page, api, record_property):
    record_property("wi", "AC-editor-051")
    _open_editor_with_body(page, api, "Belgeye bak")
    _select_text(page, "Belgeye")
    _press(page, "Link")
    expect(_field(page, "body")).to_have_value("[Belgeye](https://) bak")
    _press(page, "Link")
    expect(_field(page, "body")).to_have_value("Belgeye bak")  # AC-editor-051/1
    assert _selected_after(page, "Belgeye") == "Belgeye"  # AC-editor-051/2


def test_link_without_selection_inserts_template(page, api, record_property):
    record_property("wi", "AC-editor-052")
    _click_empty_body(page, api)
    _press(page, "Link")
    expect(_field(page, "body")).to_have_value("[link metni](https://)")  # AC-editor-052/1
    assert _selected_after(page, "link metni") == "link metni"  # AC-editor-052/2


def test_link_ignores_multiline_selection(page, api, record_property):
    record_property("wi", "AC-editor-053")
    text = "bir\niki"
    _open_editor_with_body(page, api, text)
    _select(page, 0, len(text))
    _press(page, "Link")
    # Değişiklik olmaması beklendiği için olası gecikmeli güncellemeye süre tanınır.
    page.wait_for_timeout(500)
    expect(_field(page, "body")).to_have_value(text)  # AC-editor-053/1


# Köşeli parantezli ve resimli linkler


def _press_link_inside(page, api, text, word):
    """Gövdeye `text` yazar, imleci `word` metninin ortasına koyar ve `Link` butonuna basar."""
    _open_editor_with_body(page, api, text)
    cursor = text.index(word) + len(word) // 2
    _select(page, cursor, cursor)
    _press(page, "Link")


def test_link_with_brackets_returns_to_text(page, api, record_property):
    record_property("wi", "AC-editor-061")
    _press_link_inside(page, api, "Bak [[1] kaynak](https://a.com) burada", "kaynak")
    expect(_field(page, "body")).to_have_value("Bak [1] kaynak burada")  # AC-editor-061/1
    assert _selected_after(page, "[1] kaynak") == "[1] kaynak"  # AC-editor-061/2


def test_link_on_address_of_image_link_keeps_image(page, api, record_property):
    record_property("wi", "AC-editor-062")
    _press_link_inside(page, api, "[![kedi](r.png)](https://b.com)", "https://b.com")
    expect(_field(page, "body")).to_have_value("![kedi](r.png)")  # AC-editor-062/1
    assert _selected_after(page, "![kedi](r.png)") == "![kedi](r.png)"  # AC-editor-062/2


def test_link_on_image_of_image_link_keeps_image(page, api, record_property):
    record_property("wi", "AC-editor-063")
    _press_link_inside(page, api, "[![kedi](r.png)](https://b.com)", "kedi")
    expect(_field(page, "body")).to_have_value("![kedi](r.png)")  # AC-editor-063/1
    assert _selected_after(page, "![kedi](r.png)") == "![kedi](r.png)"  # AC-editor-063/2


# Düğmeyle yapılan değişiklik yazmak gibidir


def test_undo_reverts_button_change(page, api, record_property):
    record_property("wi", "AC-editor-054")
    _type_body(page, api, SENTENCE)
    _select_text(page, "kedi")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("Bu **kedi** güzel")
    page.keyboard.press("Control+z")
    expect(_field(page, "body")).to_have_value(SENTENCE)  # AC-editor-054/1


def test_preview_and_stored_copy_see_button_change(page, api, record_property):
    record_property("wi", "AC-editor-055")
    _type_body(page, api, "kedi")
    _select_text(page, "kedi")
    _press(page, "Kalın")
    expect(_field(page, "body")).to_have_value("**kedi**")
    _preview_button(page).click()
    strong = page.locator(".editor-preview .article-content strong").filter(has_text=re.compile(r"^kedi$"))
    expect(strong).to_be_visible()  # AC-editor-055/1
    _wait_for_save(page)
    page.reload()
    _restore_button(page).click()
    expect(_field(page, "body")).to_have_value("**kedi**")  # AC-editor-055/2


# Yayımlanan yazının saklanan kopyası


# Zamanlanmış yazıyı yayın zamanından önce düzenleyebilmek için tanınan süre.
SOON_SECONDS = 15


def _create_unpublished(api, token, **extra):
    """Taslak ya da (`publishAt` verilirse) zamanlanmış yazı oluşturur."""
    fields = {"title": f"Makale {uuid.uuid4().hex[:10]}", "description": DESCRIPTION, "body": "Kayıtlı gövde", **extra}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201 and body["article"].get("draft") is True, f"ön koşul: taslak oluşturulamadı ({status}, {body})"
    return body["article"]


def _publish_with_api(api, token, slug):
    status, body = api.put(f"/api/articles/{slug}", {"article": {"draft": False}}, token=token)
    assert status == 200 and body["article"].get("draft") is False, f"ön koşul: yayımlanamadı ({status}, {body})"


def _open_edit_page(page, token, article):
    _open_with_token(page, token, f"/editor/{article['slug']}")
    expect(_field(page, "body")).to_have_value(article["body"])


def _open_published_with_notice(page, api):
    """Taslağın gövdesini değiştirip kapatır, yayımlar ve editörü yeniden açar -> (sekme, makale)."""
    token = _register(api)
    article = _create_unpublished(api, token, draft=True)
    _open_edit_page(page, token, article)
    _field(page, "body").fill(NEW_BODY)
    _wait_for_save(page)
    context = page.context
    page.close()
    _publish_with_api(api, token, article["slug"])
    reopened = context.new_page()
    reopened.goto(f"/editor/{article['slug']}")
    return reopened, article


def test_manually_published_draft_text_comes_back(page, api, record_property):
    record_property("wi", "AC-editor-056")
    reopened, article = _open_published_with_notice(page, api)
    expect(_notice(reopened)).to_be_visible()  # AC-editor-056/1
    expect(_field(reopened, "body")).to_have_value(article["body"])  # AC-editor-056/2
    _restore_button(reopened).click()
    expect(_field(reopened, "body")).to_have_value(NEW_BODY)  # AC-editor-056/3


def test_text_of_due_scheduled_article_comes_back(page, api, record_property):
    record_property("wi", "AC-editor-057")
    token = _register(api)
    due = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=SOON_SECONDS)
    article = _create_unpublished(api, token, publishAt=due.strftime("%Y-%m-%dT%H:%M:%SZ"))
    _open_edit_page(page, token, article)
    _field(page, "title").fill(OTHER_TITLE)
    _field(page, "body").fill(NEW_BODY)
    _wait_for_save(page)
    assert datetime.now(timezone.utc) < due, "ön koşul: yazı yayın zamanından önce düzenlenmeli"
    context = page.context
    page.close()
    time.sleep(max((due - datetime.now(timezone.utc)).total_seconds(), 0) + 2)
    status, body = api.get(f"/api/articles/{article['slug']}")
    assert status == 200 and body["article"].get("draft") is False, f"ön koşul: yazı yayımlanmadı ({status}, {body})"
    reopened = context.new_page()
    reopened.goto(f"/editor/{article['slug']}")
    _restore_button(reopened).click()
    expect(_field(reopened, "title")).to_have_value(OTHER_TITLE)
    expect(_field(reopened, "body")).to_have_value(NEW_BODY)  # AC-editor-057/1
    expect(_field(reopened, "publishAt")).to_be_hidden()
    expect(reopened.get_by_role("button", name="Taslak Kaydet")).to_be_hidden()  # AC-editor-057/2


def test_restored_text_is_saved_to_published_article(page, api, record_property):
    record_property("wi", "AC-editor-058")
    reopened, article = _open_published_with_notice(page, api)
    _restore_button(reopened).click()
    expect(_field(reopened, "body")).to_have_value(NEW_BODY)
    _publish_button(reopened).click()
    expect(reopened).to_have_url(re.compile(r"/article/[^/]+$"))
    expect(reopened.locator(".article-content").get_by_text(NEW_BODY)).to_be_visible()  # AC-editor-058/1
    reopened.goto(f"/editor/{article['slug']}")
    _wait_for_open_editor(reopened)
    expect(_notice(reopened)).to_have_count(0)  # AC-editor-058/2


def test_discard_keeps_published_text(page, api, record_property):
    record_property("wi", "AC-editor-059")
    reopened, article = _open_published_with_notice(page, api)
    expect(_notice(reopened)).to_be_visible()
    _discard_button(reopened).click()
    expect(_notice(reopened)).to_have_count(0)
    expect(_field(reopened, "body")).to_have_value(article["body"])
    expect(_field(reopened, "body")).to_be_editable()  # AC-editor-059/1
    reopened.reload()
    _wait_for_open_editor(reopened)
    expect(_notice(reopened)).to_have_count(0)  # AC-editor-059/2


def test_publish_time_difference_alone_shows_no_notice(page, api, record_property):
    record_property("wi", "AC-editor-060")
    token = _register(api)
    article = _create_unpublished(api, token, publishAt="2099-01-15T12:30:00Z")
    path = f"/editor/{article['slug']}"
    _open_edit_page(page, token, article)
    _field(page, "publishAt").fill("2099-02-20T10:00")
    _wait_for_save(page)
    _assert_copy_is_stored(page, path)
    context = page.context
    page.close()
    _publish_with_api(api, token, article["slug"])
    reopened = context.new_page()
    reopened.goto(path)
    expect(_field(reopened, "body")).to_have_value(article["body"])
    # Geç çizilen bir uyarıya süre tanır.
    reopened.wait_for_timeout(500)
    expect(_notice(reopened)).to_have_count(0)  # AC-editor-060/1
    expect(_field(reopened, "body")).to_be_editable()  # AC-editor-060/2
