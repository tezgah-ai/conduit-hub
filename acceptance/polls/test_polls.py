"""polls capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import json
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
QUESTION = "Hangisi?"
PHONE = {"width": 360, "height": 740}
ADD_POLL = "Anket ekle"
EDIT_POLL = "Anketi düzenle"
REMOVE_POLL = "Anketi kaldır"
SAVE_POLL = "Anketi kaydet"
ADD_OPTION = "Seçenek ekle"
VOTE = "Oy ver"
MY_VOTE = "Senin oyun"
LOCKED = "Oy verildiği için anket değiştirilemez"
ALREADY_VOTED = "Bu ankette zaten oy kullandınız"
LOGIN_LINK = "Oy vermek için giriş yap"
ONE_VOTE = re.compile(r"(?<!\d)1 oy\b")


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


def _token(api, prefix="okur"):
    return _register(api, prefix)[1]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": "Açıklama", "body": "Makale gövdesi."}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _poll_path(slug):
    return f"/api/articles/{slug}/poll"


def _poll_body(question=QUESTION, options=("Go", "Rust")):
    return {"poll": {"question": question, "options": list(options)}}


def _put_poll(api, token, slug, question=QUESTION, options=("Go", "Rust")):
    """Ön koşul: anket kaydedilir -> poll."""
    status, body = api.put(_poll_path(slug), _poll_body(question, options), token=token)
    assert status == 200, f"ön koşul: anket kaydedilemedi ({status}, {body})"
    return body["poll"]


def _read_poll(api, slug, token=None):
    """Ön koşul: anket okunur -> poll."""
    status, body = api.get(_poll_path(slug), token=token)
    assert status == 200, f"anket okunamadı ({status}, {body})"
    return body["poll"]


def _poll_article(api, options=("Go", "Rust"), question=QUESTION, **overrides):
    """-> (yazarın username'i, yazarın token'ı, makale, poll)"""
    username, token = _register(api, "yazar")
    article = _create_article(api, token, **overrides)
    poll = _put_poll(api, token, article["slug"], question, options)
    return username, token, article, poll


def _vote_call(api, token, slug, body):
    return api.post(f"{_poll_path(slug)}/vote", body, token=token)


def _choice(option_id):
    return {"vote": {"optionId": option_id}}


def _vote(api, token, slug, option_id):
    """Ön koşul: oy kaydedilir."""
    status, body = _vote_call(api, token, slug, _choice(option_id))
    assert status == 200, f"ön koşul: oy verilemedi ({status}, {body})"


def _ids(poll):
    return [option["id"] for option in poll["options"]]


def _texts(poll):
    return [option["text"] for option in poll["options"]]


def _percents(poll):
    return [option["percent"] for option in poll["options"]]


def _content(poll):
    return poll["question"], _texts(poll), poll["totalVotes"]


# Tarayıcı yardımcıları


def _open_as(page, username, token, slug):
    """Token'ı localStorage'a yazıp makale sayfasını açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    expect(page.locator(".navbar")).to_contain_text(username)


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _field(page, name):
    return page.get_by_label(name, exact=True)


def _poll_section(page):
    return page.locator(".poll")


def _expect_texts(page, *texts):
    """Her metin anket bölümünde görünür."""
    for text in texts:
        expect(_poll_section(page).get_by_text(text, exact=True).first).to_be_visible()


def _expect_in_row(page, option, other, text):
    """`option` seçeneğinin satırında (öteki seçeneği içermeyen öğede) `text` görünür."""
    row = page.locator(".poll *").filter(has_text=option).filter(has_not_text=other)
    expect(row.filter(has_text=text).locator("visible=true").first).to_be_visible()


def _expect_results(page):
    """`Go` %100, `Rust` %0 olarak görünür."""
    _expect_in_row(page, "Go", "Rust", "%100")
    _expect_in_row(page, "Rust", "Go", "%0")


def _expect_one_vote(page):
    expect(_poll_section(page).get_by_text(ONE_VOTE).first).to_be_visible()


def _choose_and_vote(page, option):
    page.get_by_role("radio", name=option, exact=True).check()
    _button(page, VOTE).click()


def _expect_removed(page, question):
    expect(_button(page, ADD_POLL)).to_be_visible()
    expect(page.get_by_text(question, exact=True)).to_be_hidden()


def _expect_fifth_field_and_no_add(page):
    expect(_field(page, "Seçenek 5")).to_be_visible()
    expect(_button(page, ADD_OPTION)).to_have_count(0)


def _expect_blank_errors(page):
    for text in ("Soru boş bırakılamaz", "Seçenekler boş bırakılamaz"):
        expect(page.get_by_text(text, exact=True)).to_be_visible()


def _expect_author_results(page):
    _expect_results(page)
    _expect_one_vote(page)


def _expect_no_manage_buttons(page):
    for name in (EDIT_POLL, REMOVE_POLL):
        expect(_button(page, name)).to_have_count(0)


# Anket ekleme ve okuma


def test_author_adds_poll(api, record_property):
    record_property("wi", "AC-polls-001")
    _, token = _register(api, "yazar")
    article = _create_article(api, token)
    status, body = api.put(_poll_path(article["slug"]), _poll_body(" Hangisi? ", ["Go", " Rust "]), token=token)
    assert status == 200  # AC-polls-001/1
    assert body["poll"]["question"] == QUESTION  # AC-polls-001/2
    assert _texts(body["poll"]) == ["Go", "Rust"]  # AC-polls-001/3
    assert [type(option.get("id")) for option in body["poll"]["options"]] == [int, int]  # AC-polls-001/4
    assert body["poll"]["totalVotes"] == 0  # AC-polls-001/5


def test_results_hidden_from_non_voters(api, record_property):
    record_property("wi", "AC-polls-002")
    _, _, article, poll = _poll_article(api)
    _vote(api, _token(api), article["slug"], _ids(poll)[0])
    responses = [api.get(_poll_path(article["slug"]), token=token) for token in (None, _token(api, "diger"))]
    assert [status for status, _body in responses] == [200, 200]  # AC-polls-002/1
    polls = [body["poll"] for _status, body in responses]
    assert [(p["question"], _texts(p)) for p in polls] == [(QUESTION, ["Go", "Rust"])] * 2  # AC-polls-002/2
    assert [[option.get("percent", "alan yok") for option in p["options"]] for p in polls] == [[None, None]] * 2  # AC-polls-002/3
    assert [(p.get("totalVotes", "alan yok"), p.get("votedOptionId", "alan yok")) for p in polls] == [(None, None)] * 2  # AC-polls-002/4


def test_article_without_poll(api, record_property):
    record_property("wi", "AC-polls-003")
    article = _create_article(api, _token(api, "yazar"))
    status, body = api.get(_poll_path(article["slug"]))
    assert status == 200  # AC-polls-003/1
    assert body == {"poll": None}  # AC-polls-003/2


# Anket alan doğrulaması


def test_missing_and_blank_fields(api, record_property):
    record_property("wi", "AC-polls-004")
    token = _token(api, "yazar")
    path = _poll_path(_create_article(api, token)["slug"])
    responses = [api.put(path, sent, token=token) for sent in ({}, _poll_body("   ", ["a", " "]))]
    assert [status for status, _body in responses] == [422, 422]  # AC-polls-004/1
    expected = {"errors": {"question": ["can't be blank"], "options": ["can't be blank"]}}
    assert [body for _status, body in responses] == [expected, expected]  # AC-polls-004/2


def test_option_count_limits(api, record_property):
    record_property("wi", "AC-polls-005")
    token = _token(api, "yazar")
    path = _poll_path(_create_article(api, token)["slug"])
    one, six, five = [
        api.put(path, _poll_body(options=[f"S{number}" for number in range(count)]), token=token)
        for count in (1, 6, 5)
    ]
    expected = (422, {"errors": {"options": ["must have 2 to 5 items"]}})
    assert [one, six] == [expected, expected]  # AC-polls-005/1
    assert five[0] == 200  # AC-polls-005/2


def test_length_type_and_duplicate_errors(api, record_property):
    record_property("wi", "AC-polls-006")
    token = _token(api, "yazar")
    path = _poll_path(_create_article(api, token)["slug"])
    sent = (
        {"question": "s" * 201, "options": ["a", "b"]},
        {"question": QUESTION, "options": ["s" * 101, "b"]},
        {"question": 5, "options": ["a", "b"]},
        {"question": QUESTION, "options": "a"},
        {"question": QUESTION, "options": ["Evet", "evet "]},
    )
    responses = [api.put(path, {"poll": poll}, token=token) for poll in sent]
    assert [status for status, _body in responses] == [422] * 5  # AC-polls-006/1
    expected = [
        {"question": ["is too long (maximum is 200 characters)"]},
        {"options": ["is too long (maximum is 100 characters)"]},
        {"question": ["is invalid"]},
        {"options": ["is invalid"]},
        {"options": ["has duplicates"]},
    ]
    assert [body["errors"] for _status, body in responses] == expected  # AC-polls-006/2
    status, body = api.get(path)
    assert (status, body) == (200, {"poll": None})  # AC-polls-006/3


# Anketi yalnızca yazarı yönetir


def test_unauthorized_management(api, record_property):
    record_property("wi", "AC-polls-007")
    _, token, article, _ = _poll_article(api)
    draft = _create_article(api, token, draft=True)
    _put_poll(api, token, draft["slug"])
    before = _read_poll(api, article["slug"], token)
    other = _token(api, "diger")
    path = _poll_path(article["slug"])
    changed = _poll_body("Başka soru?", ["C", "Java"])
    anonymous = [api.put(path, changed)[0], api.delete(path)[0]]
    forbidden = [api.put(path, changed, token=other), api.delete(path, token=other)]
    draft_status, _body = api.put(_poll_path(draft["slug"]), changed, token=other)
    assert anonymous == [401, 401]  # AC-polls-007/1
    assert forbidden == [(403, {"errors": {"article": ["forbidden"]}})] * 2  # AC-polls-007/2
    assert draft_status == 404  # AC-polls-007/3
    assert _read_poll(api, article["slug"], token) == before  # AC-polls-007/4


def test_change_and_remove_before_votes(api, record_property):
    record_property("wi", "AC-polls-008")
    _, token, article, _ = _poll_article(api)
    path = _poll_path(article["slug"])
    status, body = api.put(path, _poll_body("Yeni soru?", ["C", "Java"]), token=token)
    assert status == 200 and body["poll"]["question"] == "Yeni soru?"  # AC-polls-008/1
    deletes = [api.delete(path, token=token)[0] for _number in range(2)]
    assert deletes == [204, 204]  # AC-polls-008/2
    assert api.get(path) == (200, {"poll": None})  # AC-polls-008/3


def test_poll_locked_after_vote(api, record_property):
    record_property("wi", "AC-polls-009")
    _, token, article, poll = _poll_article(api)
    _vote(api, _token(api), article["slug"], _ids(poll)[0])
    before = _read_poll(api, article["slug"], token)
    path = _poll_path(article["slug"])
    responses = [api.put(path, _poll_body("Yeni soru?", ["C", "Java"]), token=token), api.delete(path, token=token)]
    assert [status for status, _body in responses] == [403, 403]  # AC-polls-009/1
    assert [body for _status, body in responses] == [{"errors": {"poll": ["has votes"]}}] * 2  # AC-polls-009/2
    assert _content(_read_poll(api, article["slug"], token)) == _content(before)  # AC-polls-009/3


# Bir kez oy verme


def test_vote_and_percentages(api, record_property):
    record_property("wi", "AC-polls-010")
    _, _, article, poll = _poll_article(api, options=["A", "B", "C"])
    a, b, _c = _ids(poll)
    for _number in range(2):
        _vote(api, _token(api), article["slug"], a)
    status, body = _vote_call(api, _token(api), article["slug"], _choice(b))
    assert status == 200  # AC-polls-010/1
    assert _percents(body["poll"]) == [67, 33, 0]  # AC-polls-010/2
    assert body["poll"]["totalVotes"] == 3  # AC-polls-010/3
    assert body["poll"]["votedOptionId"] == b  # AC-polls-010/4


def test_vote_cannot_be_changed(api, record_property):
    record_property("wi", "AC-polls-011")
    _, _, article, poll = _poll_article(api, options=["A", "B"])
    a, b = _ids(poll)
    token = _token(api)
    _vote(api, token, article["slug"], a)
    responses = [_vote_call(api, token, article["slug"], _choice(option_id)) for option_id in (b, a)]
    assert [status for status, _body in responses] == [403, 403]  # AC-polls-011/1
    assert [body for _status, body in responses] == [{"errors": {"poll": ["already voted"]}}] * 2  # AC-polls-011/2
    current = _read_poll(api, article["slug"], token)
    assert (current["votedOptionId"], current["totalVotes"]) == (a, 1)  # AC-polls-011/3


def test_author_sees_results_without_voting(api, record_property):
    record_property("wi", "AC-polls-012")
    _, token, article, poll = _poll_article(api, options=["A", "B"])
    voter, voter_token = _register(api, "okur")
    _vote(api, voter_token, article["slug"], _ids(poll)[0])
    status, body = api.get(_poll_path(article["slug"]), token=token)
    assert status == 200, f"anket okunamadı ({status}, {body})"
    assert _percents(body["poll"]) == [100, 0]  # AC-polls-012/1
    assert body["poll"]["totalVotes"] == 1  # AC-polls-012/2
    assert body["poll"].get("votedOptionId", "alan yok") is None  # AC-polls-012/3
    assert voter not in json.dumps(body, ensure_ascii=False)  # AC-polls-012/4


# Oy isteği kontrolleri


def test_vote_anonymous_draft_and_without_poll(api, record_property):
    record_property("wi", "AC-polls-013")
    _, token, article, poll = _poll_article(api)
    draft = _create_article(api, token, draft=True)
    draft_poll = _put_poll(api, token, draft["slug"])
    plain = _create_article(api, token)
    anonymous = _vote_call(api, None, article["slug"], _choice(_ids(poll)[0]))
    on_draft = _vote_call(api, token, draft["slug"], _choice(_ids(draft_poll)[0]))
    without_poll = _vote_call(api, _token(api), plain["slug"], _choice(_ids(poll)[0]))
    assert [anonymous[0], on_draft[0], without_poll[0]] == [401, 404, 404]  # AC-polls-013/1
    assert without_poll[1] == {"errors": {"poll": ["not found"]}}  # AC-polls-013/2


def test_invalid_option(api, record_property):
    record_property("wi", "AC-polls-014")
    _, _, article, _ = _poll_article(api)
    token = _token(api)
    responses = [_vote_call(api, token, article["slug"], sent) for sent in ({}, _choice("x"))]
    assert [status for status, _body in responses] == [422, 422]  # AC-polls-014/1
    expected = [{"errors": {"optionId": ["can't be blank"]}}, {"errors": {"optionId": ["is invalid"]}}]
    assert [body for _status, body in responses] == expected  # AC-polls-014/2


def test_old_option_of_changed_poll(api, record_property):
    record_property("wi", "AC-polls-015")
    _, author_token, article, _ = _poll_article(api)
    token = _token(api)
    old_id = _ids(_read_poll(api, article["slug"], token))[0]
    _put_poll(api, author_token, article["slug"], options=["C", "Java"])
    status, _body = _vote_call(api, token, article["slug"], _choice(old_id))
    assert status == 422  # AC-polls-015/1
    assert _read_poll(api, article["slug"], author_token)["totalVotes"] == 0  # AC-polls-015/2


# Anketin ve oyların ömrü


def test_deleted_and_restored_article(api, record_property):
    record_property("wi", "AC-polls-016")
    _, token, article, poll = _poll_article(api)
    _vote(api, _token(api), article["slug"], _ids(poll)[0])
    before = _read_poll(api, article["slug"], token)
    status, body = api.delete(f"/api/articles/{article['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    assert api.get(_poll_path(article["slug"]), token=token)[0] == 404  # AC-polls-016/1
    status, body = api.post(f"/api/user/deleted-articles/{article['slug']}/restore", token=token)
    assert status == 200, f"ön koşul: makale geri getirilemedi ({status}, {body})"
    assert _content(_read_poll(api, article["slug"], token)) == _content(before)  # AC-polls-016/2


def test_voter_account_deleted(api, record_property):
    record_property("wi", "AC-polls-017")
    _, author_token, article, poll = _poll_article(api, options=["A", "B"])
    a, b = _ids(poll)
    first, second = _token(api), _token(api)
    _vote(api, first, article["slug"], a)
    _vote(api, second, article["slug"], b)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, first)
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    current = _read_poll(api, article["slug"], author_token)
    assert current["totalVotes"] == 1  # AC-polls-017/1
    assert _percents(current) == [0, 100]  # AC-polls-017/2


# Makale sayfasında oy verme


def test_vote_from_page(page, api, record_property):
    record_property("wi", "AC-polls-018")
    _, _, article, _ = _poll_article(api)
    reader, token = _register(api, "okur")
    _open_as(page, reader, token, article["slug"])
    expect(_button(page, VOTE)).to_be_visible()
    expect(_poll_section(page)).not_to_contain_text("%")
    _choose_and_vote(page, "Go")
    _expect_results(page)  # AC-polls-018/1
    _expect_one_vote(page)  # AC-polls-018/2
    _expect_in_row(page, "Go", "Rust", MY_VOTE)  # AC-polls-018/3
    page.reload()
    _expect_results(page)
    expect(_button(page, VOTE)).to_have_count(0)  # AC-polls-018/4


def test_visitor_sees_poll_without_results(page, api, record_property):
    record_property("wi", "AC-polls-019")
    _, _, article, poll = _poll_article(api)
    _vote(api, _token(api), article["slug"], _ids(poll)[0])
    page.goto(f"/article/{article['slug']}")
    _expect_texts(page, QUESTION, "Go", "Rust")  # AC-polls-019/1
    link = page.get_by_role("link", name=LOGIN_LINK, exact=True)
    expect(link).to_be_visible()
    page.wait_for_load_state("networkidle")
    assert ("%" in _poll_section(page).inner_text(), _button(page, VOTE).count()) == (False, 0)  # AC-polls-019/2
    link.click()
    expect(page).to_have_url(re.compile(r"/login$"))  # AC-polls-019/3


def test_vote_given_elsewhere(page, api, record_property):
    record_property("wi", "AC-polls-020")
    _, _, article, poll = _poll_article(api)
    reader, token = _register(api, "okur")
    _open_as(page, reader, token, article["slug"])
    expect(_button(page, VOTE)).to_be_visible()
    _vote(api, token, article["slug"], _ids(poll)[0])
    _choose_and_vote(page, "Rust")
    expect(page.get_by_text(ALREADY_VOTED, exact=True)).to_be_visible()  # AC-polls-020/1
    _expect_in_row(page, "Go", "Rust", MY_VOTE)  # AC-polls-020/2


# Makale sayfasında anketi yönetme


def test_author_adds_and_removes_poll_from_page(page, api, record_property):
    record_property("wi", "AC-polls-021")
    author, token = _register(api, "yazar")
    article = _create_article(api, token, draft=True)
    _open_as(page, author, token, article["slug"])
    _button(page, ADD_POLL).click()
    _field(page, "Soru").fill(QUESTION)
    _field(page, "Seçenek 1").fill("Go")
    _field(page, "Seçenek 2").fill("Rust")
    _button(page, SAVE_POLL).click()
    _expect_texts(page, QUESTION, "Go", "Rust")  # AC-polls-021/1
    _button(page, REMOVE_POLL).click()
    _expect_removed(page, QUESTION)  # AC-polls-021/2


def test_form_errors_and_option_limit(page, api, record_property):
    record_property("wi", "AC-polls-022")
    author, token = _register(api, "yazar")
    article = _create_article(api, token)
    _open_as(page, author, token, article["slug"])
    _button(page, ADD_POLL).click()
    for _number in range(3):
        _button(page, ADD_OPTION).click()
    _button(page, SAVE_POLL).click()
    _expect_fifth_field_and_no_add(page)  # AC-polls-022/1
    _expect_blank_errors(page)  # AC-polls-022/2


def test_author_page_of_voted_poll(page, api, record_property):
    record_property("wi", "AC-polls-023")
    author, token, article, poll = _poll_article(api)
    _vote(api, _token(api), article["slug"], _ids(poll)[0])
    _open_as(page, author, token, article["slug"])
    _expect_author_results(page)  # AC-polls-023/1
    expect(page.get_by_text(LOCKED, exact=True)).to_be_visible()  # AC-polls-023/2
    _expect_no_manage_buttons(page)  # AC-polls-023/3


# Anketin yazdırma ve dar ekran görünümü


def test_poll_not_printed(page, api, record_property):
    record_property("wi", "AC-polls-024")
    _, _, article, _ = _poll_article(api)
    page.goto(f"/article/{article['slug']}")
    expect(_poll_section(page)).to_be_visible()
    page.emulate_media(media="print")
    expect(_poll_section(page)).to_be_hidden()  # AC-polls-024/1


def test_long_poll_text_on_phone(page, api, record_property):
    record_property("wi", "AC-polls-025")
    question, option = "s" * 200, "o" * 100
    _, _, article, _ = _poll_article(api, options=[option, "Rust"], question=question)
    reader, token = _register(api, "okur")
    # Oturum geniş ekranda açılır: 900 px'ten dar ekranda menüde username yerine `Profil` yazar.
    _open_as(page, reader, token, article["slug"])
    page.set_viewport_size(PHONE)
    page.reload()
    expect(_button(page, VOTE)).to_be_visible()
    _expect_texts(page, question, option)
    page.wait_for_load_state("networkidle")
    assert page.evaluate("() => document.documentElement.scrollWidth") <= PHONE["width"]  # AC-polls-025/1
