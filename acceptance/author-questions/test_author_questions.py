"""author-questions capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli` ve `ayse` kullanıcıları her testte benzersiz bir son ekle üretilir; testler
birbirinin verisine dayanmaz.
"""
import re
import uuid
from datetime import datetime

from playwright.sync_api import expect

PASSWORD = "jakejake"
QUESTIONS_PATH = "/api/questions"
PENDING_PATH = "/api/questions/pending"
TEXT = "Hangi editörü kullanıyorsunuz?"
BLANK_BODY = {"errors": {"body": ["can't be blank"]}}
INVALID_BODY = {"errors": {"body": ["is invalid"]}}
TOO_LONG_BODY = {"errors": {"body": ["is too long (maximum is 280 characters)"]}}
PROFILE_NOT_FOUND = {"errors": {"profile": ["not found"]}}
SELF_QUESTION = {"errors": {"question": ["cannot ask yourself"]}}
ALREADY_PENDING = {"errors": {"question": ["already pending"]}}
ALREADY_ANSWERED = {"errors": {"question": ["already answered"]}}
NOT_FOUND = {"errors": {"question": ["not found"]}}
NOT_ACCEPTED = {"errors": {"question": ["not accepted"]}}
BLOCKED = {"errors": {"question": ["blocked"]}}
INVALID_PREFERENCE = {"errors": {"acceptsQuestions": ["is invalid"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PHONE = {"width": 360, "height": 800}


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


def _send(api, token, author, text):
    return api.post(QUESTIONS_PATH, {"question": {"author": author, "body": text}}, token=token)


def _ask(api, token, author, text=TEXT):
    """Ön koşul: soru gönderilir -> `question` nesnesi."""
    status, body = _send(api, token, author, text)
    assert status == 201, f"ön koşul: soru gönderilemedi ({status}, {body})"
    return body["question"]


def _put_answer(api, token, question_id, answer):
    return api.put(f"{QUESTIONS_PATH}/{question_id}", {"question": {"answer": answer}}, token=token)


def _answer(api, token, question_id, answer="Vim."):
    """Ön koşul: soru cevaplanır."""
    status, body = _put_answer(api, token, question_id, answer)
    assert status == 200, f"ön koşul: soru cevaplanamadı ({status}, {body})"


def _delete(api, token, question_id):
    return api.delete(f"{QUESTIONS_PATH}/{question_id}", token=token)


def _pair_with_question(api, text=TEXT):
    """`veli`nin `ali`ye soru gönderdiği iki yeni kullanıcı -> (ali, ali token, veli, veli token, soru)."""
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    question = _ask(api, veli_token, ali, text)
    return ali, ali_token, veli, veli_token, question


def _get(api, path, token=None):
    status, body = api.get(path, token=token)
    assert status == 200, f"GET {path} başarısız ({status}, {body})"
    return body


def _pending(api, token):
    return _get(api, PENDING_PATH, token)


def _public(api, author, query=""):
    return _get(api, f"{QUESTIONS_PATH}?author={author}{query}")


def _notifications(api, token):
    return _get(api, "/api/notifications", token)


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _close_questions(api, token):
    status, body = api.put("/api/user", {"user": {"acceptsQuestions": False}}, token=token)
    assert status == 200, f"ön koşul: soru alma kapatılamadı ({status}, {body})"


def _is_iso_datetime(value):
    if not isinstance(value, str) or "T" not in value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(f'.navbar a[href="/profile/{username}"]')).to_have_count(1)


def _settle(page):
    """Bir öğenin YOKLUĞU doğrulanmadan önce sayfanın isteklerinin bitmesini bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)


def _overflow(page):
    return page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")


def _profile_name(page, username):
    return page.locator(".user-info").get_by_text(username, exact=True).first


def _ask_button(page):
    return page.get_by_role("button", name="Soru sor", exact=True)


def _send_button(page):
    return page.get_by_role("button", name="Soruyu Gönder", exact=True)


def _answer_button(page):
    return page.get_by_role("button", name="Cevapla", exact=True)


def _delete_button(page):
    return page.get_by_role("button", name="Soruyu Sil", exact=True)


def _more_button(page):
    return page.get_by_role("button", name="Daha fazla soru göster", exact=True)


def _question_box(page):
    return page.locator('textarea[name="question"]')


def _answer_box(page):
    return page.locator('textarea[name="answer"]')


def _pending_item(page):
    return page.locator(".pending-question")


def _answered_item(page):
    return page.locator(".answered-question")


def _pending_heading(page):
    return page.get_by_role("heading", name="Bekleyen sorular")


def _answered_heading(page):
    return page.get_by_role("heading", name="Sorular ve cevaplar")


def _accepts_box(page):
    return page.get_by_role("checkbox", name="Okurlardan soru al")


def _is_send_response(response):
    return response.request.method == "POST" and response.url.endswith(QUESTIONS_PATH)


def _is_delete_response(response):
    return response.request.method == "DELETE" and f"{QUESTIONS_PATH}/" in response.url


def _is_pending_response(response):
    return response.request.method == "GET" and PENDING_PATH in response.url


def _is_public_list_response(response):
    url = response.url
    return response.request.method == "GET" and f"{QUESTIONS_PATH}?" in url and "author=" in url


def _is_user_save_response(response):
    return response.request.method == "PUT" and response.url.endswith("/api/user")


# Yazara soru gönderme


def test_send_question(api, record_property):
    record_property("wi", "AC-author-questions-001")
    ali, _ = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    status, body = _send(api, veli_token, ali, f"  {TEXT}  ")
    assert status == 201  # AC-author-questions-001/1
    question = body["question"]
    assert question["body"] == TEXT  # AC-author-questions-001/2
    assert type(question["id"]) is int  # AC-author-questions-001/3
    assert _is_iso_datetime(question["createdAt"])  # AC-author-questions-001/4


def test_pending_question_is_visible_only_to_author(api, record_property):
    record_property("wi", "AC-author-questions-002")
    ali, ali_token, veli, _, _ = _pair_with_question(api)
    _, ayse_token = _register(api, "ayse")
    own = _pending(api, ali_token)
    other = _pending(api, ayse_token)
    public = _public(api, ali)
    first = own["questions"][0]
    assert (first["body"], first["asker"]["username"]) == (TEXT, veli)  # AC-author-questions-002/1
    assert other["questionsCount"] == 0  # AC-author-questions-002/2
    assert public["questions"] == []  # AC-author-questions-002/3


# Soru metninin ve alıcının doğrulanması


def test_invalid_question_body(api, record_property):
    record_property("wi", "AC-author-questions-003")
    ali, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    missing = api.post(QUESTIONS_PATH, {"question": {"author": ali}}, token=veli_token)
    blank, wrong_type, too_long = [_send(api, veli_token, ali, value) for value in ("   ", 5, "a" * 281)]
    status, _body = _send(api, veli_token, ali, "a" * 280)
    assert [missing, blank] == [(422, BLANK_BODY)] * 2  # AC-author-questions-003/1
    assert wrong_type == (422, INVALID_BODY)  # AC-author-questions-003/2
    assert too_long == (422, TOO_LONG_BODY)  # AC-author-questions-003/3
    assert status == 201  # AC-author-questions-003/4
    assert _pending(api, ali_token)["questionsCount"] == 1  # AC-author-questions-003/5


def test_unknown_author_and_self_question(api, record_property):
    record_property("wi", "AC-author-questions-004")
    veli, veli_token = _register(api, "veli")
    unknown = _send(api, veli_token, _unique("nobody"), TEXT)
    own = _send(api, veli_token, veli, TEXT)
    assert unknown == (404, PROFILE_NOT_FOUND)  # AC-author-questions-004/1
    assert own == (422, SELF_QUESTION)  # AC-author-questions-004/2


# Bekleyen soru sınırı


def test_second_question_waits_for_answer(api, record_property):
    record_property("wi", "AC-author-questions-005")
    ali, ali_token, _, veli_token, question = _pair_with_question(api)
    second = _send(api, veli_token, ali, TEXT)
    _answer(api, ali_token, question["id"])
    status, _body = _send(api, veli_token, ali, "Peki hangi tema?")
    assert second == (422, ALREADY_PENDING)  # AC-author-questions-005/1
    assert status == 201  # AC-author-questions-005/2


# Soruyu cevaplama


def test_answer_is_public(api, record_property):
    record_property("wi", "AC-author-questions-006")
    ali, ali_token, veli, _, question = _pair_with_question(api)
    status, _body = _put_answer(api, ali_token, question["id"], "  Vim.  ")
    public = _public(api, ali)
    assert status == 200  # AC-author-questions-006/1
    first = public["questions"][0]
    assert (first["body"], first["answer"]) == (TEXT, "Vim.")  # AC-author-questions-006/2
    assert first["asker"]["username"] == veli  # AC-author-questions-006/3
    assert _pending(api, ali_token)["questionsCount"] == 0  # AC-author-questions-006/4


def test_list_order_and_pagination(api, record_property):
    record_property("wi", "AC-author-questions-007")
    ali, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    older = _ask(api, veli_token, ali, "önce sorulan")
    newer = _ask(api, ayse_token, ali, "sonra sorulan")
    # Cevap sırası soru sırasının tersidir: liste cevaplanma zamanına göre sıralanmalıdır.
    _answer(api, ali_token, newer["id"])
    _answer(api, ali_token, older["id"])
    body = _public(api, ali, "&limit=1")
    assert [question["body"] for question in body["questions"]] == ["önce sorulan"]  # AC-author-questions-007/1
    assert body["questionsCount"] == 2  # AC-author-questions-007/2


def test_questions_of_unknown_user(api, record_property):
    record_property("wi", "AC-author-questions-008")
    status, body = api.get(f"{QUESTIONS_PATH}?author={_unique('nobody')}")
    assert status == 404  # AC-author-questions-008/1
    assert body == PROFILE_NOT_FOUND  # AC-author-questions-008/2


# Cevabın doğrulanması


def test_invalid_answer(api, record_property):
    record_property("wi", "AC-author-questions-009")
    _, ali_token, _, _, question = _pair_with_question(api)
    answers = ("   ", 5, "a" * 1001, "a" * 1000)
    results = [_put_answer(api, ali_token, question["id"], answer) for answer in answers]
    assert [status for status, _body in results[:3]] == [422, 422, 422]  # AC-author-questions-009/1
    errors = [body["errors"]["answer"] for _status, body in results[:3]]
    assert errors == [["can't be blank"], ["is invalid"], ["is too long (maximum is 1000 characters)"]]  # AC-author-questions-009/2
    assert results[3][0] == 200  # AC-author-questions-009/3


def test_second_answer_is_rejected(api, record_property):
    record_property("wi", "AC-author-questions-010")
    ali, ali_token, _, _, question = _pair_with_question(api)
    _answer(api, ali_token, question["id"], "ilk")
    status, body = _put_answer(api, ali_token, question["id"], "ikinci")
    assert status == 422  # AC-author-questions-010/1
    assert body == ALREADY_ANSWERED  # AC-author-questions-010/2
    assert _public(api, ali)["questions"][0]["answer"] == "ilk"  # AC-author-questions-010/3


# Soruyu silme


def test_delete_pending_question(api, record_property):
    record_property("wi", "AC-author-questions-011")
    _, ali_token, _, veli_token, question = _pair_with_question(api)
    assert _notifications(api, ali_token)["notificationsCount"] == 1, "ön koşul: soru bildirimi oluşmadı"
    first_status, _body = _delete(api, ali_token, question["id"])
    second = _delete(api, ali_token, question["id"])
    assert first_status == 204  # AC-author-questions-011/1
    assert second == (404, NOT_FOUND)  # AC-author-questions-011/2
    assert _notifications(api, ali_token)["notificationsCount"] == 0  # AC-author-questions-011/3
    assert _notifications(api, veli_token)["notificationsCount"] == 0  # AC-author-questions-011/4


def test_delete_answered_question(api, record_property):
    record_property("wi", "AC-author-questions-012")
    ali, ali_token, _, veli_token, question = _pair_with_question(api)
    _answer(api, ali_token, question["id"])
    assert _notifications(api, veli_token)["notificationsCount"] == 1, "ön koşul: cevap bildirimi oluşmadı"
    status, _body = _delete(api, ali_token, question["id"])
    assert status == 204  # AC-author-questions-012/1
    assert _public(api, ali)["questions"] == []  # AC-author-questions-012/2
    assert _notifications(api, veli_token)["notificationsCount"] == 0  # AC-author-questions-012/3


# Soru isteklerinde yetki


def test_requests_without_token(api, record_property):
    record_property("wi", "AC-author-questions-013")
    ali, _, _, _, question = _pair_with_question(api)
    results = [
        _send(api, None, ali, TEXT),
        api.get(PENDING_PATH),
        _put_answer(api, None, question["id"], "Vim."),
        _delete(api, None, question["id"]),
    ]
    assert [status for status, _body in results] == [401] * 4  # AC-author-questions-013/1
    assert [body for _status, body in results] == [TOKEN_MISSING] * 4  # AC-author-questions-013/2


def test_others_cannot_answer_or_delete(api, record_property):
    record_property("wi", "AC-author-questions-014")
    _, ali_token, _, veli_token, question = _pair_with_question(api)
    _, ayse_token = _register(api, "ayse")
    results = []
    for token in (veli_token, ayse_token):
        results.append(_put_answer(api, token, question["id"], "Vim."))
        results.append(_delete(api, token, question["id"]))
    assert results == [(404, NOT_FOUND)] * 4  # AC-author-questions-014/1
    assert _pending(api, ali_token)["questionsCount"] == 1  # AC-author-questions-014/2


# Soru almayı kapatma


def test_closed_questions_are_rejected(api, record_property):
    record_property("wi", "AC-author-questions-015")
    ali, ali_token = _register(api, "ali")
    accepts = _get(api, "/api/user", ali_token)["user"].get("acceptsQuestions")
    assert accepts is True, "ön koşul: yeni kullanıcı soru almıyor"
    _, veli_token = _register(api, "veli")
    _, ayse_token = _register(api, "ayse")
    question = _ask(api, veli_token, ali)
    _close_questions(api, ali_token)
    rejected = _send(api, ayse_token, ali, TEXT)
    answer_status, _body = _put_answer(api, ali_token, question["id"], "Vim.")
    assert _get(api, f"/api/profiles/{ali}")["profile"]["acceptsQuestions"] is False  # AC-author-questions-015/1
    assert rejected == (403, NOT_ACCEPTED)  # AC-author-questions-015/2
    assert answer_status == 200  # AC-author-questions-015/3


def test_invalid_preference_value(api, record_property):
    record_property("wi", "AC-author-questions-016")
    _, token = _register(api)
    status, body = api.put("/api/user", {"user": {"acceptsQuestions": "false"}}, token=token)
    assert status == 422  # AC-author-questions-016/1
    assert body == INVALID_PREFERENCE  # AC-author-questions-016/2
    assert _get(api, "/api/user", token)["user"].get("acceptsQuestions") is True  # AC-author-questions-016/3


# Engel varken soru sorulamaması


def test_blocked_user_cannot_ask(api, record_property):
    record_property("wi", "AC-author-questions-017")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _block(api, ali_token, veli)
    results = [_send(api, veli_token, ali, text) for text in ("x", "")]
    assert results == [(403, BLOCKED)] * 2  # AC-author-questions-017/1
    assert _pending(api, ali_token)["questionsCount"] == 0  # AC-author-questions-017/2


def test_blocker_cannot_ask(api, record_property):
    record_property("wi", "AC-author-questions-018")
    ali, _ = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    _block(api, veli_token, ali)
    status, body = _send(api, veli_token, ali, TEXT)
    assert status == 403  # AC-author-questions-018/1
    assert body == BLOCKED  # AC-author-questions-018/2


# Soru ve cevap bildirimleri


def test_author_is_notified_of_question(api, record_property):
    record_property("wi", "AC-author-questions-019")
    _, ali_token, veli, _, _ = _pair_with_question(api)
    notifications = _notifications(api, ali_token)["notifications"]
    assert [item["type"] for item in notifications[:1]] == ["question"]  # AC-author-questions-019/1
    assert notifications[0]["actor"]["username"] == veli  # AC-author-questions-019/2
    assert notifications[0].get("article", "alan yok") is None  # AC-author-questions-019/3


def test_asker_is_notified_of_answer(api, record_property):
    record_property("wi", "AC-author-questions-020")
    ali, ali_token, _, veli_token, question = _pair_with_question(api)
    _answer(api, ali_token, question["id"])
    body = _notifications(api, veli_token)
    assert [item["type"] for item in body["notifications"][:1]] == ["answer"]  # AC-author-questions-020/1
    assert body["notifications"][0]["actor"]["username"] == ali  # AC-author-questions-020/2
    assert body["unreadCount"] == 1  # AC-author-questions-020/3


# Soruların hesapla silinmesi ve dışa aktarılması


def test_asker_account_deletion_removes_questions(api, record_property):
    record_property("wi", "AC-author-questions-021")
    ali, ali_token, _, veli_token, question = _pair_with_question(api)
    _answer(api, ali_token, question["id"])
    ayse, ayse_token = _register(api, "ayse")
    _ask(api, veli_token, ayse)
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, veli_token)
    assert status == 204  # AC-author-questions-021/1
    assert _public(api, ali)["questions"] == []  # AC-author-questions-021/2
    assert _pending(api, ayse_token)["questionsCount"] == 0  # AC-author-questions-021/3


def test_questions_are_exported(api, record_property):
    record_property("wi", "AC-author-questions-022")
    ali, ali_token, veli, veli_token, _ = _pair_with_question(api)
    asker_export = _get(api, "/api/user/export", veli_token)
    author_export = _get(api, "/api/user/export", ali_token)
    asked = asker_export["askedQuestions"][0]
    assert (asked["author"], asked.get("answer", "alan yok")) == (ali, None)  # AC-author-questions-022/1
    assert author_export["receivedQuestions"][0]["asker"] == veli  # AC-author-questions-022/2


# Profilden soru sorma


def test_ask_from_profile(page, api, record_property):
    record_property("wi", "AC-author-questions-023")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _open_as(page, veli, veli_token, f"/profile/{ali}")
    _ask_button(page).click()
    _question_box(page).fill("Hangi editör?")
    _send_button(page).click()
    expect(page.get_by_text("Sorunuz gönderildi")).to_be_visible()  # AC-author-questions-023/1
    expect(_question_box(page)).to_have_count(0)  # AC-author-questions-023/2
    assert "Hangi editör?" in [item["body"] for item in _pending(api, ali_token)["questions"]]  # AC-author-questions-023/3


def test_ask_button_is_hidden(page, api, record_property):
    record_property("wi", "AC-author-questions-024")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    ayse, _ = _register(api, "ayse")
    open_author, _ = _register(api, "yazar")
    _close_questions(api, ali_token)
    _block(api, veli_token, ayse)
    # Kontrol adımı: buton hiç yokken de "bulunmaz"; önce soru alan bir profilde göründüğü doğrulanır.
    _open_as(page, veli, veli_token, f"/profile/{open_author}")
    expect(_ask_button(page)).to_be_visible()

    counts = []
    for username in (ali, ayse, veli):
        page.goto(f"/profile/{username}")
        expect(_profile_name(page, username)).to_be_visible()
        _settle(page)
        counts.append(_ask_button(page).count())

    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/profile/{open_author}")
    expect(page.locator(".navbar")).to_contain_text("Giriş Yap")
    expect(_profile_name(page, open_author)).to_be_visible()
    _settle(page)
    counts.append(_ask_button(page).count())

    assert counts == [0, 0, 0, 0]  # AC-author-questions-024/1


# Reddedilen sorunun gösterilmesi


def test_already_pending_message(page, api, record_property):
    record_property("wi", "AC-author-questions-025")
    ali, _, veli, veli_token, _ = _pair_with_question(api)
    _open_as(page, veli, veli_token, f"/profile/{ali}")
    _ask_button(page).click()
    _question_box(page).fill("ikinci")
    with page.expect_response(_is_send_response):
        _send_button(page).click()
    message = "Bu yazarda cevap bekleyen bir sorunuz var"
    error = page.locator(".error-messages li").filter(has_text=message)
    expect(error).to_be_visible()  # AC-author-questions-025/1
    expect(_question_box(page)).to_have_value("ikinci")  # AC-author-questions-025/2


# Kendi profilinde bekleyen sorular


def test_answer_from_profile(page, api, record_property):
    record_property("wi", "AC-author-questions-026")
    ali, ali_token, _, _, _ = _pair_with_question(api)
    _open_as(page, ali, ali_token, f"/profile/{ali}")
    expect(_pending_item(page)).to_be_visible()
    _answer_box(page).fill("Vim.")
    _answer_button(page).click()
    expect(_pending_item(page)).to_have_count(0)  # AC-author-questions-026/1
    answered = _answered_item(page).filter(has_text=TEXT)
    expect(answered).to_be_visible()
    expect(answered).to_contain_text(TEXT, use_inner_text=True)
    expect(answered).to_contain_text("Vim.", use_inner_text=True)  # AC-author-questions-026/2


def test_delete_pending_from_profile(page, api, record_property):
    record_property("wi", "AC-author-questions-027")
    ali, ali_token, _, _, _ = _pair_with_question(api)
    _open_as(page, ali, ali_token, f"/profile/{ali}")
    expect(_pending_heading(page)).to_be_visible()
    expect(_pending_item(page)).to_be_visible()
    with page.expect_response(_is_delete_response):
        _delete_button(page).click()
    expect(_pending_item(page)).to_have_count(0)  # AC-author-questions-027/1
    with page.expect_response(_is_pending_response):
        page.reload()
    expect(_profile_name(page, ali)).to_be_visible()
    _settle(page)
    expect(_pending_heading(page)).to_have_count(0)  # AC-author-questions-027/2


# Profilde soru ve cevaplar


def test_visitor_sees_answer(page, api, record_property):
    record_property("wi", "AC-author-questions-028")
    ali, ali_token, _, _, question = _pair_with_question(api, "<b>ara</b>")
    _answer(api, ali_token, question["id"])
    ayse, _ = _register(api, "ayse")
    page.goto(f"/profile/{ali}")
    expect(_answered_item(page)).to_be_visible()
    expect(_answered_item(page)).to_contain_text("<b>ara</b>", use_inner_text=True)  # AC-author-questions-028/1
    _settle(page)
    expect(_delete_button(page)).to_have_count(0)  # AC-author-questions-028/2
    with page.expect_response(_is_public_list_response):
        page.goto(f"/profile/{ayse}")
    expect(_profile_name(page, ayse)).to_be_visible()
    _settle(page)
    expect(_answered_heading(page)).to_have_count(0)  # AC-author-questions-028/3


def test_show_more_answers(page, api, record_property):
    record_property("wi", "AC-author-questions-029")
    ali, ali_token = _register(api, "ali")
    _, veli_token = _register(api, "veli")
    for number in range(1, 5):
        question = _ask(api, veli_token, ali, f"soru {number}")
        _answer(api, ali_token, question["id"])
    page.goto(f"/profile/{ali}")
    expect(_more_button(page)).to_be_visible()
    _settle(page)
    visible = page.locator(".answered-question:visible")
    expect(visible).to_have_count(3)  # AC-author-questions-029/1
    _more_button(page).click()
    expect(visible).to_have_count(4)  # AC-author-questions-029/2
    expect(_more_button(page)).to_have_count(0)  # AC-author-questions-029/3


def test_long_texts_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-author-questions-030")
    text, answer = "S" * 280, "C" * 1000
    ali, ali_token, _, _, question = _pair_with_question(api, text)
    _answer(api, ali_token, question["id"], answer)
    page.set_viewport_size(PHONE)
    page.goto(f"/profile/{ali}")
    expect(_answered_item(page)).to_be_visible()
    expect(_answered_item(page)).to_contain_text(text, use_inner_text=True)
    expect(_answered_item(page)).to_contain_text(answer, use_inner_text=True)
    _settle(page)
    assert _overflow(page) <= 0  # AC-author-questions-030/1


# Ayarlarda soru alma kutusu


def test_close_questions_from_settings(page, api, record_property):
    record_property("wi", "AC-author-questions-031")
    username, token = _register(api)
    _open_as(page, username, token, "/settings")
    expect(page.locator('input[name="username"]')).to_have_value(username)
    expect(_accepts_box(page)).to_be_checked()
    _accepts_box(page).uncheck()
    with page.expect_response(_is_user_save_response):
        page.get_by_role("button", name="Ayarları Kaydet").click()
    assert _get(api, "/api/user", token)["user"].get("acceptsQuestions") is False  # AC-author-questions-031/1
    # Kaydetme sonrası yönlendirme olabilir; sayfa adresinden yeniden açılır.
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(username)
    expect(_accepts_box(page)).to_be_visible()
    expect(_accepts_box(page)).not_to_be_checked()  # AC-author-questions-031/2


# Bildirimler sayfasında soru ve cevap


def test_question_notification_links_to_own_profile(page, api, base_url, record_property):
    record_property("wi", "AC-author-questions-032")
    ali, ali_token, veli, _, _ = _pair_with_question(api)
    _open_as(page, ali, ali_token, "/notifications")
    page.locator(".notification-item a").filter(has_text=f"{veli} size bir soru sordu").click()
    expect(page).to_have_url(_url(base_url, f"/profile/{ali}"))  # AC-author-questions-032/1


def test_answer_notification_links_to_author_profile(page, api, base_url, record_property):
    record_property("wi", "AC-author-questions-033")
    ali, ali_token, veli, veli_token, question = _pair_with_question(api)
    _answer(api, ali_token, question["id"])
    _open_as(page, veli, veli_token, "/notifications")
    link = page.locator(".notification-item a").filter(
        has_text=re.compile(rf"{re.escape(ali)} sorunuzu cevapladı")
    )
    link.click()
    expect(page).to_have_url(_url(base_url, f"/profile/{ali}"))  # AC-author-questions-033/1
