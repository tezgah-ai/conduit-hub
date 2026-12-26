"""comment-profanity capability acceptance test'leri (black-box).

Her test kendi kullanıcısını ve makalesini benzersiz bir son ekle üretir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
PROFANITY_ERROR = {"errors": {"body": ["contains profanity"]}}
PROFANE_WORDS = [
    "amk",
    "aq",
    "amına",
    "orospu",
    "piç",
    "siktir",
    "sikeyim",
    "yavşak",
    "göt",
    "pezevenk",
    "ibne",
    "fuck",
    "fucking",
    "motherfucker",
    "shit",
    "bitch",
    "asshole",
    "bastard",
    "cunt",
]
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_INPUT = 'textarea[placeholder="Write a comment..."]'


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _user_with_article(api):
    """-> (token, yorumu olmayan yeni makalenin slug'ı)"""
    token = _register(api)
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Makale gövdesi",
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return token, body["article"]["slug"]


def _path(slug):
    return f"/api/articles/{slug}/comments"


def _post_comment(api, token, slug, text):
    return api.post(_path(slug), {"comment": {"body": text}}, token=token)


def _comments(api, slug):
    status, body = api.get(_path(slug))
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


# Küfürlü yorumun reddedilmesi


def test_profane_comment_is_not_added(api, record_property):
    record_property("wi", "AC-comment-profanity-001")
    token, slug = _user_with_article(api)
    status, body = _post_comment(api, token, slug, "This is shit")
    assert status == 422  # AC-comment-profanity-001/1
    assert body == PROFANITY_ERROR  # AC-comment-profanity-001/2
    assert _comments(api, slug) == []  # AC-comment-profanity-001/3


def test_profanity_cannot_be_added_by_edit(api, record_property):
    record_property("wi", "AC-comment-profanity-002")
    token, slug = _user_with_article(api)
    status, body = _post_comment(api, token, slug, "temiz metin")
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    comment_id = body["comment"]["id"]
    status, body = api.put(f"{_path(slug)}/{comment_id}", {"comment": {"body": "siktir git"}}, token=token)
    assert status == 422  # AC-comment-profanity-002/1
    assert body == PROFANITY_ERROR  # AC-comment-profanity-002/2
    listed = [(c["id"], c["body"], c.get("editedAt", "alan yok")) for c in _comments(api, slug)]
    assert listed == [(comment_id, "temiz metin", None)]  # AC-comment-profanity-002/3


# Küfürün tanınması


def test_every_listed_word_is_rejected(api, record_property):
    record_property("wi", "AC-comment-profanity-003")
    token, slug = _user_with_article(api)
    statuses = {word: _post_comment(api, token, slug, word)[0] for word in PROFANE_WORDS}
    assert statuses == dict.fromkeys(PROFANE_WORDS, 422)  # AC-comment-profanity-003/1
    assert _comments(api, slug) == []  # AC-comment-profanity-003/2


def test_case_and_punctuation_do_not_hide_profanity(api, record_property):
    record_property("wi", "AC-comment-profanity-004")
    token, slug = _user_with_article(api)
    texts = ["SİKTİR!", "SHIT, no", "Piç'in teki", "ne_amk"]
    responses = {text: _post_comment(api, token, slug, text) for text in texts}
    assert {text: status for text, (status, _) in responses.items()} == dict.fromkeys(texts, 422)  # AC-comment-profanity-004/1
    assert {text: body for text, (_, body) in responses.items()} == dict.fromkeys(texts, PROFANITY_ERROR)  # AC-comment-profanity-004/2


def test_similar_clean_words_are_not_blocked(api, record_property):
    record_property("wi", "AC-comment-profanity-005")
    token, slug = _user_with_article(api)
    text = "Scunthorpe'ta sıkıntı yok, got it, nice pic"
    status, body = _post_comment(api, token, slug, text)
    assert status == 201  # AC-comment-profanity-005/1
    assert body["comment"]["body"] == text  # AC-comment-profanity-005/2


# Makale sayfasında küfür hatası


def test_page_shows_profanity_error(page, api, record_property):
    record_property("wi", "AC-comment-profanity-006")
    _, slug = _user_with_article(api)
    token = _register(api)
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(f"/article/{slug}")
    comment_input = page.locator(COMMENT_INPUT)
    comment_input.fill("This is shit")
    page.get_by_role("button", name="Post Comment").click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*body contains profanity\s*$"))).to_be_visible()  # AC-comment-profanity-006/1
    expect(comment_input).to_have_value("This is shit")  # AC-comment-profanity-006/2
    expect(page.locator(COMMENT_CARDS)).to_have_count(0)  # AC-comment-profanity-006/3
