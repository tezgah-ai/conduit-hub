"""article-recommendations capability acceptance test'leri (black-box).

Senaryolardaki `ali`, `veli`, `ayse`, `b-veli`, `a-ayse` kullanıcıları ile yazar her testte benzersiz bir son ekle
üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import expect

PASSWORD = "jakejake"
NOT_FOLLOWER = {"errors": {"recipient": ["not a follower"]}}
ALREADY_SENT = {"errors": {"recommendation": ["already sent"]}}
DAILY_LIMIT = {"errors": {"recommendation": ["daily limit reached"]}}
RECIPIENT_BLANK = {"errors": {"recipient": ["can't be blank"]}}
RECIPIENT_INVALID = {"errors": {"recipient": ["is invalid"]}}
NOTE_INVALID = {"errors": {"note": ["is invalid"]}}
NOTE_TOO_LONG = {"errors": {"note": ["is too long (maximum is 280 characters)"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
OPEN_BUTTON = "Öner"
SEND_BUTTON = "Gönder"
SENT_TEXT = "Öneri gönderildi"
NO_FOLLOWER_TEXT = "Önerebileceğiniz bir takipçiniz yok."
TOO_LONG_TEXT = "Metin en fazla 280 karakter olabilir"
RECIPIENT_FIELD = 'select[name="recipient"]'
NOTE_FIELD = 'textarea[name="note"]'
DESKTOP = {"width": 1280, "height": 720}
PHONE = {"width": 360, "height": 740}
MIN_GAP = 7.99  # 8 px; alt piksel yuvarlaması için pay


# API yardımcıları


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Makale gövdesi",
        **overrides,
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


def _scene(api):
    """`ali`, takipçisi `veli` ve `ali`'nin yayımlanmış makalesi.

    Makale takipten önce yayımlanır: böylece `veli`'nin bu makale için `article` bildirimi olmaz ve
    bildirim listesinde yalnızca senaryonun ürettiği bildirimler bulunur.
    """
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    article = _create_article(api, ali_token)
    _follow(api, veli_token, ali)
    return {
        "ali": ali,
        "ali_token": ali_token,
        "veli": veli,
        "veli_token": veli_token,
        "slug": article["slug"],
        "title": article["title"],
    }


def _path(slug):
    return f"/api/articles/{slug}/recommendations"


def _send(api, token, slug, recipient, **fields):
    """`(status, gövde)` döner; `note` yalnızca verilirse gönderilir."""
    return api.post(_path(slug), {"recommendation": {"recipient": recipient, **fields}}, token=token)


def _sent(api, token, slug, recipient, **fields):
    """Ön koşul olarak öneri gönderir."""
    status, body = _send(api, token, slug, recipient, **fields)
    assert status == 201, f"ön koşul: öneri gönderilemedi ({status}, {body})"


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _recommendation_count(api, token):
    return [item["type"] for item in _notifications(api, token)["notifications"]].count("recommendation")


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp verilen adresi açar ve oturumun yüklenmesini bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler; "bulunmaz" satırları boş yere geçmez."""
    expect(page.locator(".article-content p").first).to_be_visible()
    page.wait_for_load_state("networkidle")


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _open_button(page):
    return page.get_by_role("toolbar", name="İşlemler").get_by_role("button", name=OPEN_BUTTON, exact=True)


def _open_panel(page):
    _open_button(page).click()
    expect(page.locator(RECIPIENT_FIELD)).to_be_visible()


def _error(page, text):
    return page.locator(".error-messages li").filter(has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))


def _vertical_gap(first, second):
    """İki öğe arasındaki dikey boşluk; dikeyde örtüşüyorlarsa negatiftir."""
    a, b = first.bounding_box(), second.bounding_box()
    return max(b["y"] - (a["y"] + a["height"]), a["y"] - (b["y"] + b["height"]))


# Yazıyı takipçiye önerme


def test_recommendation_with_note_notifies_recipient(api, record_property):
    record_property("wi", "AC-article-recommendations-001")
    scene = _scene(api)
    status, body = _send(api, scene["ali_token"], scene["slug"], scene["veli"], note="  Bunu sevebilirsin  ")
    assert status == 201  # AC-article-recommendations-001/1
    result = body["recommendation"]
    assert (result["recipient"], result["note"]) == (scene["veli"], "Bunu sevebilirsin")  # AC-article-recommendations-001/2
    first = next(iter(_notifications(api, scene["veli_token"])["notifications"]), {})
    assert (first.get("type"), (first.get("actor") or {}).get("username")) == ("recommendation", scene["ali"])  # AC-article-recommendations-001/3
    assert (first["article"]["slug"], first["recommendation"]["note"]) == (scene["slug"], "Bunu sevebilirsin")  # AC-article-recommendations-001/4


def test_note_is_optional(api, record_property):
    record_property("wi", "AC-article-recommendations-002")
    scene = _scene(api)
    ayse, ayse_token = _register(api, "ayse")
    _follow(api, ayse_token, scene["ali"])
    results = [
        _send(api, scene["ali_token"], scene["slug"], scene["veli"]),
        _send(api, scene["ali_token"], scene["slug"], ayse, note="   "),
    ]
    assert [status for status, _body in results] == [201, 201]  # AC-article-recommendations-002/1
    notes = [body["recommendation"].get("note", "alan yok") for _status, body in results]
    assert notes == [None, None]  # AC-article-recommendations-002/2


# Alıcının takipçi olması


def test_recipient_must_be_follower(api, record_property):
    record_property("wi", "AC-article-recommendations-003")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    slug = _create_article(api, ali_token)["slug"]
    missing = f"yok-{uuid.uuid4().hex[:10]}"
    results = [_send(api, ali_token, slug, recipient) for recipient in (veli, ali, missing)]
    assert [status for status, _body in results] == [422, 422, 422]  # AC-article-recommendations-003/1
    assert [body for _status, body in results] == [NOT_FOLLOWER] * 3  # AC-article-recommendations-003/2
    assert _notifications(api, veli_token)["notificationsCount"] == 0  # AC-article-recommendations-003/3


def test_recommendation_with_block(api, record_property):
    record_property("wi", "AC-article-recommendations-004")
    scene = _scene(api)
    ayse, ayse_token = _register(api, "ayse")
    _follow(api, ayse_token, scene["ali"])
    _block(api, scene["ali_token"], scene["veli"])
    _block(api, ayse_token, scene["ali"])
    results = [_send(api, scene["ali_token"], scene["slug"], recipient) for recipient in (scene["veli"], ayse)]
    assert results == [(422, NOT_FOLLOWER)] * 2  # AC-article-recommendations-004/1
    counts = [_recommendation_count(api, token) for token in (scene["veli_token"], ayse_token)]
    assert counts == [0, 0]  # AC-article-recommendations-004/2


# Aynı yazı aynı kişiye bir kez


def test_second_recommendation_is_rejected(api, record_property):
    record_property("wi", "AC-article-recommendations-005")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"], scene["veli"])
    status, body = _send(api, scene["ali_token"], scene["slug"], scene["veli"])
    assert status == 422  # AC-article-recommendations-005/1
    assert body == ALREADY_SENT  # AC-article-recommendations-005/2
    assert _recommendation_count(api, scene["veli_token"]) == 1  # AC-article-recommendations-005/3


def test_concurrent_recommendations(api, record_property):
    record_property("wi", "AC-article-recommendations-006")
    scene = _scene(api)
    barrier = threading.Barrier(2)

    def send(_index):
        barrier.wait(timeout=10)
        return _send(api, scene["ali_token"], scene["slug"], scene["veli"])[0]

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(send, range(2)))
    assert sorted(statuses) == [201, 422]  # AC-article-recommendations-006/1
    assert _recommendation_count(api, scene["veli_token"]) == 1  # AC-article-recommendations-006/2


# Günlük öneri sınırı


def test_daily_limit(api, record_property):
    record_property("wi", "AC-article-recommendations-007")
    scene = _scene(api)
    token, veli = scene["ali_token"], scene["veli"]
    slugs = [scene["slug"], *(_create_article(api, token)["slug"] for _ in range(10))]
    for slug in slugs[:9]:
        _sent(api, token, slug, veli)
    repeated = _send(api, token, slugs[0], veli)
    assert repeated == (422, ALREADY_SENT), f"ön koşul: tekrar öneri `already sent` almadı ({repeated})"
    tenth_status, _body = _send(api, token, slugs[9], veli)
    eleventh = _send(api, token, slugs[10], veli)
    assert tenth_status == 201  # AC-article-recommendations-007/1
    assert eleventh == (422, DAILY_LIMIT)  # AC-article-recommendations-007/2


def test_purging_article_does_not_reopen_limit(api, record_property):
    record_property("wi", "AC-article-recommendations-022")
    scene = _scene(api)
    token, veli = scene["ali_token"], scene["veli"]
    slugs = [scene["slug"], *(_create_article(api, token)["slug"] for _ in range(9))]
    for slug in slugs:
        _sent(api, token, slug, veli)
    status, body = api.delete(f"/api/articles/{slugs[0]}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.delete(f"/api/user/deleted-articles/{slugs[0]}", token=token)
    assert status == 204, f"ön koşul: makale kalıcı silinemedi ({status}, {body})"
    other = _create_article(api, token)["slug"]
    status, body = _send(api, token, other, veli)
    assert status == 422  # AC-article-recommendations-022/1
    assert body == DAILY_LIMIT  # AC-article-recommendations-022/2


def test_recipient_deleting_account_does_not_reopen_limit(api, record_property):
    record_property("wi", "AC-article-recommendations-023")
    scene = _scene(api)
    token = scene["ali_token"]
    ayse, ayse_token = _register(api, "ayse")
    _follow(api, ayse_token, scene["ali"])
    slugs = [scene["slug"], *(_create_article(api, token)["slug"] for _ in range(9))]
    for slug in slugs:
        _sent(api, token, slug, scene["veli"])
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, scene["veli_token"])
    assert status == 204, f"ön koşul: alıcının hesabı silinemedi ({status}, {body})"
    status, body = _send(api, token, slugs[0], ayse)
    assert status == 422  # AC-article-recommendations-023/1
    assert body == DAILY_LIMIT  # AC-article-recommendations-023/2


# Öneri alanlarının doğrulanması


def test_missing_and_wrong_type_fields(api, record_property):
    record_property("wi", "AC-article-recommendations-008")
    scene = _scene(api)
    payloads = ({}, {"recommendation": {"recipient": 5}}, {"recommendation": {"recipient": scene["veli"], "note": 5}})
    results = [api.post(_path(scene["slug"]), payload, token=scene["ali_token"]) for payload in payloads]
    assert [status for status, _body in results] == [422, 422, 422]  # AC-article-recommendations-008/1
    assert [body for _status, body in results] == [RECIPIENT_BLANK, RECIPIENT_INVALID, NOTE_INVALID]  # AC-article-recommendations-008/2


def test_note_length_limit(api, record_property):
    record_property("wi", "AC-article-recommendations-009")
    scene = _scene(api)
    first = _send(api, scene["ali_token"], scene["slug"], scene["veli"], note="ş" * 281)
    second_status, _body = _send(api, scene["ali_token"], scene["slug"], scene["veli"], note="ş" * 280)
    assert first == (422, NOTE_TOO_LONG)  # AC-article-recommendations-009/1
    assert second_status == 201  # AC-article-recommendations-009/2


# Önerilebilen makaleler ve oturum


def test_draft_and_missing_article(api, record_property):
    record_property("wi", "AC-article-recommendations-010")
    scene = _scene(api)
    draft = _create_article(api, scene["ali_token"], draft=True)["slug"]
    missing = f"yok-{uuid.uuid4().hex[:10]}"
    results = [_send(api, scene["ali_token"], slug, scene["veli"]) for slug in (draft, missing)]
    assert [status for status, _body in results] == [404, 404]  # AC-article-recommendations-010/1
    assert [body for _status, body in results] == [ARTICLE_NOT_FOUND] * 2  # AC-article-recommendations-010/2


def test_requests_without_session(api, record_property):
    record_property("wi", "AC-article-recommendations-011")
    scene = _scene(api)
    results = [api.get(_path(scene["slug"])), _send(api, None, scene["slug"], scene["veli"])]
    assert [status for status, _body in results] == [401, 401]  # AC-article-recommendations-011/1
    assert [body for _status, body in results] == [TOKEN_MISSING] * 2  # AC-article-recommendations-011/2


# Öneri alıcılarının listesi


def test_follower_list(api, record_property):
    record_property("wi", "AC-article-recommendations-012")
    ali, ali_token = _register(api, "ali")
    b_veli, b_veli_token = _register(api, "b-veli")
    a_ayse, a_ayse_token = _register(api, "a-ayse")
    _register(api, "diger")
    _follow(api, b_veli_token, ali)
    _follow(api, a_ayse_token, ali)
    slug = _create_article(api, ali_token)["slug"]
    _sent(api, ali_token, slug, b_veli)
    status, body = api.get(_path(slug), token=ali_token)
    assert status == 200  # AC-article-recommendations-012/1
    followers = body["followers"]
    assert [item["username"] for item in followers] == [a_ayse, b_veli]  # AC-article-recommendations-012/2
    assert [item["recommended"] for item in followers] == [False, True]  # AC-article-recommendations-012/3


# Öneri bildirimini kapatma


def test_recipient_with_recommendations_disabled(api, record_property):
    record_property("wi", "AC-article-recommendations-013")
    scene = _scene(api)
    preferences = {"notificationPreferences": {"recommendation": False}}
    status, body = api.put("/api/user", {"user": preferences}, token=scene["veli_token"])
    assert status == 200, f"ön koşul: bildirim tercihi kaydedilemedi ({status}, {body})"
    first_status, _body = _send(api, scene["ali_token"], scene["slug"], scene["veli"])
    second = _send(api, scene["ali_token"], scene["slug"], scene["veli"])
    assert first_status == 201  # AC-article-recommendations-013/1
    assert second == (422, ALREADY_SENT)  # AC-article-recommendations-013/2
    assert _notifications(api, scene["veli_token"])["notificationsCount"] == 0  # AC-article-recommendations-013/3


# Hesap silinince öneriler


def test_sender_deletes_account(api, record_property):
    record_property("wi", "AC-article-recommendations-014")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _, author_token = _register(api, "yazar")
    _follow(api, veli_token, ali)
    slug = _create_article(api, author_token)["slug"]
    _sent(api, ali_token, slug, veli)
    status, _body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, ali_token)
    assert status == 204  # AC-article-recommendations-014/1
    assert _notifications(api, veli_token)["notificationsCount"] == 0  # AC-article-recommendations-014/2


# Makale sayfasından önerme


def test_send_from_panel(page, api, record_property):
    record_property("wi", "AC-article-recommendations-015")
    scene = _scene(api)
    veli = scene["veli"]
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    page.evaluate("() => { window.__noReload = 1 }")
    _open_panel(page)
    page.locator(RECIPIENT_FIELD).select_option(label=veli)
    page.locator(NOTE_FIELD).fill("Oku bunu")
    _button(page, SEND_BUTTON).click()
    expect(page.get_by_text(SENT_TEXT, exact=True)).to_be_visible()  # AC-article-recommendations-015/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"
    expect(page.locator(NOTE_FIELD)).to_have_value("")  # AC-article-recommendations-015/2
    option = page.locator(f"{RECIPIENT_FIELD} option").filter(
        has_text=re.compile(rf"^\s*{re.escape(veli)} \(önerildi\)\s*$")
    )
    expect(option).to_be_disabled()  # AC-article-recommendations-015/3
    first = next(iter(_notifications(api, scene["veli_token"])["notifications"]), {})
    assert (first.get("recommendation") or {}).get("note") == "Oku bunu"  # AC-article-recommendations-015/4


def test_no_button_for_visitor_and_draft(page, api, record_property):
    record_property("wi", "AC-article-recommendations-016")
    scene = _scene(api)
    draft = _create_article(api, scene["ali_token"], draft=True)["slug"]
    counts = []
    page.goto(f"/article/{scene['slug']}")
    _wait_for_article(page)
    counts.append(_button(page, OPEN_BUTTON).count())
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{draft}")
    _wait_for_article(page)
    counts.append(_button(page, OPEN_BUTTON).count())
    assert counts == [0, 0]  # AC-article-recommendations-016/1


def test_user_without_followers(page, api, record_property):
    record_property("wi", "AC-article-recommendations-017")
    _, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token)["slug"]
    ali, ali_token = _register(api, "ali")
    _open_as(page, ali, ali_token, f"/article/{slug}")
    _open_button(page).click()
    expect(page.get_by_text(NO_FOLLOWER_TEXT)).to_be_visible()  # AC-article-recommendations-017/1
    expect(_button(page, SEND_BUTTON)).to_have_count(0)  # AC-article-recommendations-017/2


def test_panel_on_phone(page, api, record_property):
    record_property("wi", "AC-article-recommendations-018")
    scene = _scene(api)
    # Oturum geniş ekranda açılır (dar ekranda menüde username yazmaz), sayfa 360 px genişlikte yeniden yüklenir.
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    page.set_viewport_size(PHONE)
    page.reload()
    _open_panel(page)
    for element in (page.locator(RECIPIENT_FIELD), page.locator(NOTE_FIELD), _button(page, SEND_BUTTON)):
        expect(element).to_be_in_viewport(ratio=0.99)  # AC-article-recommendations-018/1
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-article-recommendations-018/2


# Öneri panelinde öğeler yapışık durmaz


def test_panel_spacing(page, api, record_property):
    record_property("wi", "AC-article-recommendations-021")
    scene = _scene(api)
    # Her görünüm için ayrı makale: ikinci gönderim başarılı olduğundan aynı makale yeniden önerilemez.
    slugs = [scene["slug"], _create_article(api, scene["ali_token"])["slug"]]
    _open_as(page, scene["ali"], scene["ali_token"], "/")
    select_to_note, note_to_send, send_to_error, send_to_success = {}, {}, {}, {}
    for viewport, slug in zip((DESKTOP, PHONE), slugs):
        width = viewport["width"]
        page.set_viewport_size(viewport)
        page.goto(f"/article/{slug}")
        _open_panel(page)
        recipient, note = page.locator(RECIPIENT_FIELD), page.locator(NOTE_FIELD)
        send = _button(page, SEND_BUTTON)
        recipient.select_option(label=scene["veli"])
        note.fill("ş" * 281)
        send.click()
        errors = page.locator(".error-messages").filter(has_text=TOO_LONG_TEXT)
        expect(errors).to_be_visible()
        select_to_note[width] = _vertical_gap(recipient, note)
        note_to_send[width] = _vertical_gap(note, send)
        send_to_error[width] = _vertical_gap(send, errors)
        note.fill("Kısa not")
        send.click()
        success = page.get_by_text(SENT_TEXT, exact=True)
        expect(success).to_be_visible()
        send_to_success[width] = _vertical_gap(send, success)
    assert min(select_to_note.values()) >= MIN_GAP, select_to_note  # AC-article-recommendations-021/1
    assert min(note_to_send.values()) >= MIN_GAP, note_to_send  # AC-article-recommendations-021/2
    assert min(send_to_error.values()) >= MIN_GAP, send_to_error  # AC-article-recommendations-021/3
    assert min(send_to_success.values()) >= MIN_GAP, send_to_success  # AC-article-recommendations-021/4


# Öneri hataları


def test_long_note_message(page, api, record_property):
    record_property("wi", "AC-article-recommendations-019")
    scene = _scene(api)
    long_note = "ş" * 281
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    _open_panel(page)
    page.locator(RECIPIENT_FIELD).select_option(label=scene["veli"])
    page.locator(NOTE_FIELD).fill(long_note)
    _button(page, SEND_BUTTON).click()
    expect(_error(page, TOO_LONG_TEXT)).to_be_visible()  # AC-article-recommendations-019/1
    expect(page.locator(NOTE_FIELD)).to_have_value(long_note)  # AC-article-recommendations-019/2


# Bildirimler sayfasında öneri


def test_notification_leads_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-article-recommendations-020")
    scene = _scene(api)
    _sent(api, scene["ali_token"], scene["slug"], scene["veli"], note="<b>bak</b>")
    _open_as(page, scene["veli"], scene["veli_token"], "/notifications")
    link = page.locator(".notification-item a")
    expect(link).to_be_visible()
    sentence = f"{scene['ali']}, {scene['title']} makalesini size önerdi"
    expect(link).to_contain_text(sentence, use_inner_text=True)  # AC-article-recommendations-020/1
    expect(link).to_contain_text("<b>bak</b>", use_inner_text=True)  # AC-article-recommendations-020/2
    link.click()
    expect(page).to_have_url(f"{base_url.rstrip('/')}/article/{scene['slug']}")  # AC-article-recommendations-020/3
