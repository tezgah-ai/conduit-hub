"""reminders capability acceptance test'leri (black-box).

Senaryolardaki `ali` ve `ayse` kullanıcıları, yazarlar ve yazılar her testte benzersiz üretilir; testler
birbirinin verisine dayanmaz. Tarayıcıda gün seçen testler Europe/Istanbul saat diliminde (UTC+3) koşar.
"""
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from playwright.sync_api import expect

PASSWORD = "jakejake"
REMINDERS_PATH = "/api/user/reminders"
NOTIFICATIONS_PATH = "/api/notifications"
INVALID_REMIND_AT = {"errors": {"remindAt": ["is invalid"]}}
BLANK_REMIND_AT = {"errors": {"remindAt": ["can't be blank"]}}
OPEN_BUTTON = "Hatırlat"
TOMORROW_BUTTON = "Yarın"
NEXT_WEEK_BUTTON = "Haftaya"
SET_BUTTON = "Kur"
DELETE_BUTTON = "Hatırlatmayı sil"
SAVED_TEXT = "Hatırlatma kuruldu"
PICK_DAY_TEXT = "Yarın ya da sonrası için bir gün seçin"
ERROR_TEXT = "İstek tamamlanamadı"
PHONE = {"width": 360, "height": 740}
SOON_SECONDS = 8

istanbul = pytest.mark.browser_context_args(timezone_id="Europe/Istanbul")
ISTANBUL_TIME = timezone(timedelta(hours=3))


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": _unique("govde")}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _published(api, **overrides):
    """Yeni bir yazarın yayımlanmış yazısı -> (yazarın token'ı, makale)."""
    _, token = _register(api, "yazar")
    return token, _create_article(api, token, **overrides)


def _delete_article(api, token, slug):
    status, body = api.delete(f"/api/articles/{slug}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"


def _restore_article(api, token, slug):
    status, body = api.post(f"/api/user/deleted-articles/{slug}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"


def _path(slug):
    return f"/api/articles/{slug}/reminder"


def _later(**delta):
    """Şimdiden `delta` sonrası; saniye hassasiyetinde, saat dilimli."""
    return datetime.now(timezone.utc).replace(microsecond=0) + timedelta(**delta)


def _iso(moment):
    return moment.isoformat().replace("+00:00", "Z")


def _instant(value):
    """ISO 8601 metni -> datetime; metin değilse ya da okunamıyorsa `None`."""
    if not isinstance(value, str) or "T" not in value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _put(api, token, slug, remind_at):
    """`remind_at` olduğu gibi gönderilir -> (status, gövde)."""
    return api.put(_path(slug), {"reminder": {"remindAt": remind_at}}, token=token)


def _remind(api, token, article, moment):
    """Ön koşul: hatırlatma kurulur."""
    status, body = _put(api, token, article["slug"], _iso(moment))
    assert status == 200, f"ön koşul: hatırlatma kurulamadı ({status}, {body})"


def _get_ok(api, path, token):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _remind_at(api, token, slug):
    """Yazıdaki hatırlatmanın anı; hatırlatma yoksa `None`."""
    reminder = _get_ok(api, _path(slug), token)["reminder"]
    return None if reminder is None else _instant(reminder["remindAt"])


def _wait_until_after(moment):
    """`moment` geçene kadar bekler (saat farkı için 2 sn pay)."""
    remaining = (moment - datetime.now(timezone.utc)).total_seconds() + 2
    time.sleep(max(0, remaining))


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _date_input(page):
    return page.locator('input[name="remindDate"]')


def _open_panel(page):
    page.get_by_role("toolbar", name="İşlemler").get_by_role("button", name=OPEN_BUTTON, exact=True).click()
    expect(_date_input(page)).to_be_visible()


def _reader_on_article(page, api):
    """Yazar olmayan oturumlu kullanıcı yayımlanmış yazının sayfasındadır -> (token, makale)."""
    _, article = _published(api)
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    return token, article


def _click_and_wait(page, locator, method, slug):
    """Butona basar ve hatırlatma isteğinin cevabını bekler."""
    with page.expect_response(
        lambda response: response.request.method == method and response.url.endswith(_path(slug))
    ):
        locator.click()


def _today():
    return datetime.now(ISTANBUL_TIME).date()


def _nine_o_clock(day):
    return datetime(day.year, day.month, day.day, 9, tzinfo=ISTANBUL_TIME)


# Hatırlatma kurma


def test_set_reminder(api, record_property):
    record_property("wi", "AC-reminders-001")
    _, article = _published(api)
    _, token = _register(api)
    moment = _later(days=1)
    first_status, first_body = api.get(_path(article["slug"]), token=token)
    put_status, put_body = _put(api, token, article["slug"], _iso(moment))
    second_status, second_body = api.get(_path(article["slug"]), token=token)
    assert (first_status, first_body) == (200, {"reminder": None})  # AC-reminders-001/1
    assert (put_status, _instant(put_body["reminder"]["remindAt"])) == (200, moment)  # AC-reminders-001/2
    assert put_body["reminder"]["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-reminders-001/3
    assert second_status == 200, f"ikinci GET başarısız ({second_status}, {second_body})"
    assert _instant(second_body["reminder"]["remindAt"]) == moment  # AC-reminders-001/4


def test_new_reminder_replaces_old(api, record_property):
    record_property("wi", "AC-reminders-002")
    _, article = _published(api)
    _, token = _register(api)
    _remind(api, token, article, _later(days=1))
    second = _later(days=7)
    _remind(api, token, article, second)
    body = _get_ok(api, REMINDERS_PATH, token)
    assert body["remindersCount"] == 1  # AC-reminders-002/1
    assert _instant(body["reminders"][0]["remindAt"]) == second  # AC-reminders-002/2


# Geçersiz hatırlatma isteği


def test_invalid_moment_is_rejected(api, record_property):
    record_property("wi", "AC-reminders-003")
    _, article = _published(api)
    _, token = _register(api)
    first = _later(days=1)
    _remind(api, token, article, first)
    values = [
        _iso(_later(days=-1)),
        _iso(_later(days=400)),
        "yarın",
        _later(days=2).replace(tzinfo=None).isoformat(),
        5,
    ]
    responses = [_put(api, token, article["slug"], value) for value in values]
    assert responses == [(422, INVALID_REMIND_AT)] * len(values)  # AC-reminders-003/1
    assert _remind_at(api, token, article["slug"]) == first  # AC-reminders-003/2


def test_missing_remind_at(api, record_property):
    record_property("wi", "AC-reminders-004")
    _, article = _published(api)
    _, token = _register(api)
    status, body = api.put(_path(article["slug"]), {"reminder": {}}, token=token)
    assert status == 422  # AC-reminders-004/1
    assert body == BLANK_REMIND_AT  # AC-reminders-004/2


def test_unavailable_article(api, record_property):
    record_property("wi", "AC-reminders-005")
    _, token = _register(api)
    draft = _create_article(api, token, draft=True)
    deleted = _create_article(api, token)
    _delete_article(api, token, deleted["slug"])
    moment = _iso(_later(days=1))
    slugs = (draft["slug"], deleted["slug"], _unique("olmayan"))
    statuses = [_put(api, token, slug, moment)[0] for slug in slugs]
    assert statuses == [404, 404, 404]  # AC-reminders-005/1


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-reminders-006")
    _, article = _published(api)
    path = _path(article["slug"])
    statuses = [
        api.get(path)[0],
        api.put(path, {"reminder": {"remindAt": _iso(_later(days=1))}})[0],
        api.delete(path)[0],
        api.get(REMINDERS_PATH)[0],
    ]
    assert statuses == [401, 401, 401, 401]  # AC-reminders-006/1


# Listeleme ve silme


def test_list_order_ownership_and_paging(api, record_property):
    record_property("wi", "AC-reminders-007")
    _, a = _published(api, title=_unique("A"))
    _, b = _published(api, title=_unique("B"))
    _, ali = _register(api, "ali")
    _, ayse = _register(api, "ayse")
    _remind(api, ali, a, _later(days=7))
    _remind(api, ali, b, _later(days=1))
    _remind(api, ayse, a, _later(days=2))
    full = _get_ok(api, REMINDERS_PATH, ali)
    page_two = _get_ok(api, f"{REMINDERS_PATH}?limit=1&offset=1", ali)
    titles = [item["article"]["title"] for item in full["reminders"]]
    assert (titles, full["remindersCount"]) == ([b["title"], a["title"]], 2)  # AC-reminders-007/1
    paged = [item["article"]["title"] for item in page_two["reminders"]]
    assert (paged, page_two["remindersCount"]) == ([a["title"]], 2)  # AC-reminders-007/2


def test_delete_reminder(api, record_property):
    record_property("wi", "AC-reminders-008")
    _, article = _published(api)
    _, ali = _register(api, "ali")
    _, ayse = _register(api, "ayse")
    _remind(api, ali, article, _later(days=1))
    _remind(api, ayse, article, _later(days=1))
    statuses = [api.delete(_path(article["slug"]), token=ali)[0] for _ in range(2)]
    assert statuses == [204, 204]  # AC-reminders-008/1
    assert _get_ok(api, REMINDERS_PATH, ali)["remindersCount"] == 0  # AC-reminders-008/2
    assert _get_ok(api, REMINDERS_PATH, ayse)["remindersCount"] == 1  # AC-reminders-008/3


# Zamanı gelen hatırlatmanın bildirimi


def test_due_reminder_is_notified(api, record_property):
    record_property("wi", "AC-reminders-009")
    _, article = _published(api)
    username, token = _register(api)
    moment = _later(seconds=SOON_SECONDS)
    _remind(api, token, article, moment)
    before = _get_ok(api, NOTIFICATIONS_PATH, token)
    _wait_until_after(moment)
    first = _get_ok(api, NOTIFICATIONS_PATH, token)
    second = _get_ok(api, NOTIFICATIONS_PATH, token)
    assert before["notificationsCount"] == 0  # AC-reminders-009/1
    assert [first["notificationsCount"], second["notificationsCount"]] == [1, 1]  # AC-reminders-009/2
    item = second["notifications"][0]
    assert (item["type"], _instant(item["createdAt"]), item["read"]) == ("reminder", moment, False)  # AC-reminders-009/3
    assert (item["actor"]["username"], item["article"]["slug"]) == (username, article["slug"])  # AC-reminders-009/4
    assert _get_ok(api, REMINDERS_PATH, token)["remindersCount"] == 0  # AC-reminders-009/5


def test_deleted_or_postponed_reminder_is_not_notified(api, record_property):
    record_property("wi", "AC-reminders-010")
    _, first = _published(api)
    _, second = _published(api)
    _, token = _register(api)
    moment = _later(seconds=SOON_SECONDS)
    _remind(api, token, first, moment)
    _remind(api, token, second, moment)
    status, body = api.delete(_path(first["slug"]), token=token)
    assert status == 204, f"ön koşul: hatırlatma silinemedi ({status}, {body})"
    _remind(api, token, second, _later(days=1))
    _wait_until_after(moment)
    assert _get_ok(api, NOTIFICATIONS_PATH, token)["notificationsCount"] == 0  # AC-reminders-010/1


# Silinen yazının hatırlatması


def test_due_while_article_is_deleted(api, record_property):
    record_property("wi", "AC-reminders-011")
    author, article = _published(api)
    _, token = _register(api)
    moment = _later(seconds=SOON_SECONDS)
    _remind(api, token, article, moment)
    _delete_article(api, author, article["slug"])
    _wait_until_after(moment)
    while_deleted = _get_ok(api, NOTIFICATIONS_PATH, token)["notificationsCount"]
    _restore_article(api, author, article["slug"])
    after_restore = _get_ok(api, NOTIFICATIONS_PATH, token)["notificationsCount"]
    assert [while_deleted, after_restore] == [0, 0]  # AC-reminders-011/1
    assert _get_ok(api, REMINDERS_PATH, token)["remindersCount"] == 0  # AC-reminders-011/2


def test_restored_before_due(api, record_property):
    record_property("wi", "AC-reminders-012")
    author, article = _published(api)
    _, token = _register(api)
    _remind(api, token, article, _later(days=1))
    _delete_article(api, author, article["slug"])
    while_deleted = _get_ok(api, REMINDERS_PATH, token)
    _restore_article(api, author, article["slug"])
    after_restore = _get_ok(api, REMINDERS_PATH, token)
    assert while_deleted["remindersCount"] == 0  # AC-reminders-012/1
    assert after_restore["remindersCount"] == 1  # AC-reminders-012/2


# Yazı sayfasında Hatırlat


@istanbul
def test_tomorrow_and_next_week(page, api, record_property):
    record_property("wi", "AC-reminders-013")
    token, article = _reader_on_article(page, api)
    _open_panel(page)
    today = _today()
    _click_and_wait(page, _button(page, TOMORROW_BUTTON), "PUT", article["slug"])
    first = _remind_at(api, token, article["slug"])
    # İlk basışın onay metni kalmasın: ikinci basış yeni açılmış panelde yapılır.
    page.reload()
    _open_panel(page)
    _click_and_wait(page, _button(page, NEXT_WEEK_BUTTON), "PUT", article["slug"])
    assert first == _nine_o_clock(today + timedelta(days=1))  # AC-reminders-013/1
    assert _remind_at(api, token, article["slug"]) == _nine_o_clock(today + timedelta(days=7))  # AC-reminders-013/2
    expect(page.get_by_text(SAVED_TEXT)).to_be_visible()  # AC-reminders-013/3


@istanbul
def test_chosen_day(page, api, record_property):
    record_property("wi", "AC-reminders-014")
    token, article = _reader_on_article(page, api)
    _open_panel(page)
    day = _today() + timedelta(days=10)
    _date_input(page).fill(day.isoformat())
    _click_and_wait(page, _button(page, SET_BUTTON), "PUT", article["slug"])
    assert _remind_at(api, token, article["slug"]) == _nine_o_clock(day)  # AC-reminders-014/1
    page.reload()
    _open_panel(page)
    expect(_date_input(page)).to_have_value(day.isoformat())  # AC-reminders-014/2
    expect(_button(page, DELETE_BUTTON)).to_be_visible()  # AC-reminders-014/3


@istanbul
@pytest.mark.parametrize("chosen", ["blank", "today"])
def test_missing_or_invalid_day(page, api, record_property, chosen):
    record_property("wi", "AC-reminders-015")
    # Her değer yeni açılmış panelde sınanır; öncekinden kalan uyarı sonucu etkilemez.
    token, article = _reader_on_article(page, api)
    _open_panel(page)
    _date_input(page).fill("" if chosen == "blank" else _today().isoformat())
    _button(page, SET_BUTTON).click()
    expect(page.get_by_text(PICK_DAY_TEXT)).to_be_visible()  # AC-reminders-015/2
    page.wait_for_timeout(1000)  # yanlışlıkla gönderilen bir istek de işlensin
    assert _remind_at(api, token, article["slug"]) is None  # AC-reminders-015/1


def test_delete_from_panel(page, api, record_property):
    record_property("wi", "AC-reminders-016")
    _, article = _published(api)
    username, token = _register(api)
    _remind(api, token, article, _later(days=1))
    _open_as(page, username, token, f"/article/{article['slug']}")
    _open_panel(page)
    delete = _button(page, DELETE_BUTTON)
    expect(delete).to_be_visible()
    _click_and_wait(page, delete, "DELETE", article["slug"])
    expect(delete).to_be_hidden()  # AC-reminders-016/1
    assert _remind_at(api, token, article["slug"]) is None  # AC-reminders-016/2


def test_failed_request(page, api, record_property):
    record_property("wi", "AC-reminders-017")
    _, article = _published(api)
    username, token = _register(api)

    def fail_put(route):
        if route.request.method == "PUT":
            route.fulfill(status=500, body="error")
        else:
            route.continue_()

    page.route(f"**{_path(article['slug'])}", fail_put)
    _open_as(page, username, token, f"/article/{article['slug']}")
    _open_panel(page)
    _button(page, TOMORROW_BUTTON).click()
    expect(page.get_by_text(ERROR_TEXT).first).to_be_visible()  # AC-reminders-017/1
    expect(page.get_by_text(SAVED_TEXT)).to_be_hidden()  # AC-reminders-017/2


def test_visitor_and_phone_screen(page, api, record_property):
    record_property("wi", "AC-reminders-018")
    _, article = _published(api)
    username, token = _register(api)
    page.set_viewport_size(PHONE)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".article-content").get_by_text(article["body"])).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(_button(page, OPEN_BUTTON)).to_have_count(0)  # AC-reminders-018/1
    # `_open_as` burada kullanılmaz: 900 px'ten dar ekranda menüde username yerine `Profil` yazar.
    # Oturumun yüklendiği profil linkinin adresinden anlaşılır; makale sayfasında alt menü gizli olduğu
    # için görünürlük değil varlık beklenir.
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.reload()
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)
    _open_panel(page)
    controls = (
        _button(page, TOMORROW_BUTTON),
        _button(page, NEXT_WEEK_BUTTON),
        _date_input(page),
        _button(page, SET_BUTTON),
    )
    for control in controls:
        expect(control).to_be_in_viewport(ratio=0.99)  # AC-reminders-018/2


# Hatırlatmalarım sayfası


def test_list_and_delete_on_reminders_page(page, api, base_url, record_property):
    record_property("wi", "AC-reminders-019")
    _, far = _published(api, title=_unique("Uzak"))
    _, near = _published(api, title=_unique("Yakin"))
    username, token = _register(api)
    _remind(api, token, far, _later(days=7))
    _remind(api, token, near, _later(days=1))
    _open_as(page, username, token, "/reading-list")
    page.get_by_role("link", name="Hatırlatmalarım").click()
    expect(page).to_have_url(_url(base_url, "/reminders"))  # AC-reminders-019/1
    items = page.locator(".reminder-item")
    expect(items).to_have_count(2)
    _click_and_wait(page, items.first.get_by_role("button", name="Sil", exact=True), "DELETE", near["slug"])
    expect(items).to_have_count(1)
    expect(items.filter(has=page.get_by_role("link", name=far["title"]))).to_be_visible()  # AC-reminders-019/2
    assert _get_ok(api, REMINDERS_PATH, token)["remindersCount"] == 1  # AC-reminders-019/3


def test_empty_page_and_visitor(page, api, base_url, record_property):
    record_property("wi", "AC-reminders-020")
    username, token = _register(api)
    page.goto("/reminders")
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-reminders-020/2
    _open_as(page, username, token, "/reminders")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-reminders-020/1


# Hatırlatma bildiriminin görünümü


def test_notification_leads_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-reminders-021")
    _, article = _published(api)
    username, token = _register(api)
    moment = _later(seconds=SOON_SECONDS)
    _remind(api, token, article, moment)
    _wait_until_after(moment)
    _open_as(page, username, token, "/notifications")
    link = page.locator(".notification-item").get_by_role("link")
    expect(link).to_have_text(f"Hatırlatma: {article['title']}")  # AC-reminders-021/1
    link.click()
    expect(page).to_have_url(_url(base_url, f"/article/{article['slug']}"))  # AC-reminders-021/2
