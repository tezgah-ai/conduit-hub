"""reading-goal capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar ve yazılar (`A`, `B`) her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
GOAL_PATH = "/api/user/reading-goal"
HISTORY_PATH = "/api/user/history"
PAGE_PATH = "/reading-summary"
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
IS_INVALID = {"errors": {"goal": ["is invalid"]}}
IS_BLANK = {"errors": {"goal": ["can't be blank"]}}
FIELD_LABEL = "Haftalık hedef (yazı)"
SAVE_BUTTON = "Hedefi Kaydet"
REMOVE_BUTTON = "Hedefi Kaldır"
PROGRESS_PREFIX = "Bu hafta okunan:"
REACHED = "Hedefe ulaştınız."
INVALID_MESSAGE = "Hedef 1 ile 100 arasında bir tam sayı olmalı"
DISABLED_NOTE = "Okuma geçmişi kapalı olduğu için yeni okumalar hedefe sayılmıyor."
ENABLE_LINK = "Okuma geçmişini aç"


# API yardımcıları


def _suffix():
    return uuid.uuid4().hex[:10]


def _register(api, prefix="okur"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{_suffix()}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _new_article(api):
    """Yeni bir yazarın yayımlanmış makalesi."""
    _, token = _register(api, "yazar")
    fields = {"title": f"Makale-{_suffix()}", "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _read(api, token, article):
    """Ön koşul: okuma kaydedilir."""
    status, body = api.post(f"/api/articles/{article['slug']}/reads", token=token)
    assert status == 204, f"ön koşul: okuma kaydedilemedi ({status}, {body})"


def _disable_history(api, token):
    """Ön koşul: geçmiş tutma kapatılır."""
    status, body = api.put(HISTORY_PATH, {"enabled": False}, token=token)
    assert status == 200, f"ön koşul: geçmiş ayarı kaydedilemedi ({status}, {body})"


def _set_goal(api, token, goal):
    """Ön koşul: hedef kaydedilir."""
    status, body = api.put(GOAL_PATH, {"goal": goal}, token=token)
    assert status == 200, f"ön koşul: hedef kaydedilemedi ({status}, {body})"


def _goal(api, token):
    """Başarılı olması beklenen hedef cevabının gövdesi."""
    status, body = api.get(GOAL_PATH, token=token)
    assert status == 200, f"GET {GOAL_PATH} başarısız ({status}, {body})"
    return body


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _is_request(method, path):
    return lambda response: response.request.method == method and urlsplit(response.url).path.endswith(path)


def _open_summary(page, token):
    """Oturumlu kullanıcıyla özet sayfasını açar ve hedefin okunmasını bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    with page.expect_response(_is_request("GET", GOAL_PATH)):
        page.goto(PAGE_PATH)


def _section(page):
    return page.locator(".reading-goal")


def _field(page):
    return _section(page).get_by_label(FIELD_LABEL)


def _button(page, name):
    return _section(page).get_by_role("button", name=name, exact=True)


def _progress(page, count, goal):
    return _section(page).get_by_text(f"{PROGRESS_PREFIX} {count} / {goal} yazı")


def _save(page, value):
    _field(page).fill(value)
    with page.expect_response(_is_request("PUT", GOAL_PATH)):
        _button(page, SAVE_BUTTON).click()


# Hedefi koyma ve ilerlemeyi okuma


def test_set_goal(api, record_property):
    record_property("wi", "AC-reading-goal-001")
    article = _new_article(api)
    _, token = _register(api)
    _read(api, token, article)
    put_status, put_body = api.put(GOAL_PATH, {"goal": 3}, token=token)
    get_status, get_body = api.get(GOAL_PATH, token=token)
    assert [put_status, get_status] == [200, 200]  # AC-reading-goal-001/1
    assert [put_body, get_body] == [{"goal": 3, "articlesCount": 1, "enabled": True}] * 2  # AC-reading-goal-001/2


def test_user_without_goal(api, record_property):
    record_property("wi", "AC-reading-goal-002")
    _, token = _register(api)
    status, body = api.get(GOAL_PATH, token=token)
    assert status == 200  # AC-reading-goal-002/1
    assert body == {"goal": None, "articlesCount": 0, "enabled": True}  # AC-reading-goal-002/2


def test_reads_after_disabling_history_are_not_counted(api, record_property):
    record_property("wi", "AC-reading-goal-003")
    a, b = _new_article(api), _new_article(api)
    _, token = _register(api)
    _read(api, token, a)
    _disable_history(api, token)
    _read(api, token, b)
    status, body = api.put(GOAL_PATH, {"goal": 2}, token=token)
    assert status == 200  # AC-reading-goal-003/1
    assert body == {"goal": 2, "articlesCount": 1, "enabled": False}  # AC-reading-goal-003/2


def test_count_follows_reading_history(api, record_property):
    record_property("wi", "AC-reading-goal-004")
    a, b = _new_article(api), _new_article(api)
    _, token = _register(api)
    for article in (a, a, b):
        _read(api, token, article)
    first = _goal(api, token)
    status, body = api.delete(f"{HISTORY_PATH}/{b['slug']}", token=token)
    assert status == 204, f"ön koşul: geçmişten silinemedi ({status}, {body})"
    second = _goal(api, token)
    assert first["articlesCount"] == 2  # AC-reading-goal-004/1
    assert second["articlesCount"] == 1  # AC-reading-goal-004/2


# Hedefi değiştirme ve kaldırma


def test_change_and_remove_goal(api, record_property):
    record_property("wi", "AC-reading-goal-005")
    _, token = _register(api)
    _set_goal(api, token, 3)
    _set_goal(api, token, 5)
    changed = _goal(api, token)
    delete_statuses = [api.delete(GOAL_PATH, token=token)[0] for _number in range(2)]
    removed = _goal(api, token)
    assert changed["goal"] == 5  # AC-reading-goal-005/1
    assert delete_statuses == [204, 204]  # AC-reading-goal-005/2
    assert removed.get("goal", "alan yok") is None  # AC-reading-goal-005/3


# Hedef değerinin sınırları


def test_boundary_values(api, record_property):
    record_property("wi", "AC-reading-goal-006")
    _, token = _register(api)
    responses = [api.put(GOAL_PATH, {"goal": goal}, token=token) for goal in (1, 100)]
    assert [status for status, _body in responses] == [200, 200]  # AC-reading-goal-006/1
    assert [body["goal"] for _status, body in responses] == [1, 100]  # AC-reading-goal-006/2


def test_invalid_values(api, record_property):
    record_property("wi", "AC-reading-goal-007")
    _, token = _register(api)
    _set_goal(api, token, 4)
    invalid = [api.put(GOAL_PATH, {"goal": goal}, token=token) for goal in (0, 101, 2.5, "5", True)]
    blank = [api.put(GOAL_PATH, payload, token=token) for payload in ({}, {"goal": None})]
    assert invalid == [(422, IS_INVALID)] * 5  # AC-reading-goal-007/1
    assert blank == [(422, IS_BLANK)] * 2  # AC-reading-goal-007/2
    assert _goal(api, token)["goal"] == 4  # AC-reading-goal-007/3


# Hedef yalnızca sahibinindir


def test_others_cannot_see_goal(api, record_property):
    record_property("wi", "AC-reading-goal-008")
    owner, owner_token = _register(api)
    _set_goal(api, owner_token, 7)
    _, other_token = _register(api)
    other = _goal(api, other_token)
    status, body = api.get(f"/api/profiles/{owner}", token=other_token)
    assert status == 200, f"ön koşul: profil okunamadı ({status}, {body})"
    assert other.get("goal", "alan yok") is None  # AC-reading-goal-008/1
    assert {"goal", "weeklyReadingGoal"} & (set(body) | set(body["profile"])) == set()  # AC-reading-goal-008/2


def test_goal_requires_token(api, record_property):
    record_property("wi", "AC-reading-goal-009")
    responses = [api.get(GOAL_PATH), api.put(GOAL_PATH, {"goal": 3}), api.delete(GOAL_PATH)]
    assert [status for status, _body in responses] == [401, 401, 401]  # AC-reading-goal-009/1
    assert [body for _status, body in responses] == [TOKEN_MISSING] * 3  # AC-reading-goal-009/2


# Sayfada hedef ve ilerleme


def test_set_goal_from_page(page, api, record_property):
    record_property("wi", "AC-reading-goal-010")
    article = _new_article(api)
    _, token = _register(api)
    _read(api, token, article)
    _open_summary(page, token)
    _save(page, "3")
    expect(_progress(page, 1, 3)).to_be_visible()  # AC-reading-goal-010/1
    page.reload()
    expect(_progress(page, 1, 3)).to_be_visible()  # AC-reading-goal-010/2
    expect(page.get_by_text(REACHED)).to_be_hidden()  # AC-reading-goal-010/3


def test_goal_reached(page, api, record_property):
    record_property("wi", "AC-reading-goal-011")
    article = _new_article(api)
    _, token = _register(api)
    _set_goal(api, token, 1)
    _read(api, token, article)
    _open_summary(page, token)
    expect(_progress(page, 1, 1)).to_be_visible()  # AC-reading-goal-011/1
    expect(_section(page).get_by_text(REACHED)).to_be_visible()  # AC-reading-goal-011/2


def test_change_and_remove_goal_from_page(page, api, record_property):
    record_property("wi", "AC-reading-goal-012")
    _, token = _register(api)
    _set_goal(api, token, 3)
    _open_summary(page, token)
    expect(_progress(page, 0, 3)).to_be_visible()
    _save(page, "5")
    expect(_progress(page, 0, 5)).to_be_visible()  # AC-reading-goal-012/1
    with page.expect_response(_is_request("DELETE", GOAL_PATH)):
        _button(page, REMOVE_BUTTON).click()
    expect(_button(page, REMOVE_BUTTON)).to_be_hidden()
    expect(page.get_by_text(PROGRESS_PREFIX)).to_be_hidden()  # AC-reading-goal-012/2
    with page.expect_response(_is_request("GET", GOAL_PATH)) as info:
        page.reload()
    info.value.finished()
    expect(_field(page)).to_be_visible()
    page.wait_for_timeout(1000)  # geç dolan bir alan da yakalansın
    expect(_field(page)).to_have_value("")  # AC-reading-goal-012/3


def test_invalid_value_on_page(page, api, record_property):
    record_property("wi", "AC-reading-goal-013")
    _, token = _register(api)
    _set_goal(api, token, 3)
    _open_summary(page, token)
    expect(_progress(page, 0, 3)).to_be_visible()
    _field(page).fill("0")
    _button(page, SAVE_BUTTON).click()
    error = page.locator(".error-messages li").filter(has_text=re.compile(rf"^\s*{re.escape(INVALID_MESSAGE)}\s*$"))
    expect(error).to_be_visible()  # AC-reading-goal-013/1
    page.reload()
    expect(_progress(page, 0, 3)).to_be_visible()  # AC-reading-goal-013/2


# Kapalı geçmişin hedefe etkisi


def test_disabled_history_note(page, api, base_url, record_property):
    record_property("wi", "AC-reading-goal-014")
    _, token = _register(api)
    _disable_history(api, token)
    _open_summary(page, token)
    expect(_section(page).get_by_text(DISABLED_NOTE)).to_be_visible()  # AC-reading-goal-014/1
    _section(page).get_by_role("link", name=ENABLE_LINK).click()
    expect(page).to_have_url(_url(base_url, "/history"))  # AC-reading-goal-014/2


def test_no_note_when_history_enabled(page, api, record_property):
    record_property("wi", "AC-reading-goal-015")
    _, token = _register(api)
    _set_goal(api, token, 3)
    _open_summary(page, token)
    expect(_progress(page, 0, 3)).to_be_visible()
    expect(_section(page).get_by_text("Okuma geçmişi kapalı")).to_be_hidden()  # AC-reading-goal-015/1
    expect(_section(page).get_by_role("link", name=ENABLE_LINK)).to_be_hidden()  # AC-reading-goal-015/2
