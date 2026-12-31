"""featured-comment capability acceptance test'leri (black-box).

Senaryolardaki kullanıcılar her testte benzersiz bir son ekle üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_BODIES = ".card:not(.comment-form) .card-block"
PICK = "Öne çıkar"
UNPICK = "Seçimi kaldır"
PICKED_LABEL = "Yazarın seçimi"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = f"{prefix}-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token):
    fields = {
        "title": f"Makale {uuid.uuid4().hex[:10]}",
        "description": "Ever wonder how?",
        "body": "Makale gövdesi",
    }
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _path(slug):
    return f"/api/articles/{slug}/comments"


def _comment_path(slug, comment_id):
    return f"{_path(slug)}/{comment_id}"


def _pick_path(slug, comment_id):
    return f"{_comment_path(slug, comment_id)}/pick"


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(_path(slug), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _create_reply(api, token, slug, comment_id, text):
    status, body = api.post(f"{_comment_path(slug, comment_id)}/replies", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    return body["comment"]


def _pick(api, token, slug, comment_id):
    """Ön koşul olarak yorumu seçer."""
    status, body = api.post(_pick_path(slug, comment_id), token=token)
    assert status == 200, f"ön koşul: yorum seçilemedi ({status}, {body})"


def _hide(api, token, slug, comment_id):
    """Ön koşul olarak yorumu gizler."""
    status, body = api.post(f"{_comment_path(slug, comment_id)}/hide", token=token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"


def _comments(api, slug, token=None):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _picked_value(comments, comment_id):
    """Listedeki yorumun `picked` alanı; yorum ya da alan yoksa "alan yok"."""
    found = next((c for c in comments if c["id"] == comment_id), {})
    return found.get("picked", "alan yok")


def _picked_ids(comments):
    return [c["id"] for c in comments if c.get("picked") is True]


def _response_picked(body):
    """Cevaptaki `comment.picked`; yoksa "alan yok"."""
    return ((body or {}).get("comment") or {}).get("picked", "alan yok")


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"bildirimler okunamadı ({status}, {body})"
    return body


def _scene(api, *texts):
    """Yazarın makalesine `veli` kullanıcısının sırayla yazdığı yorumlar."""
    author, author_token = _register(api)
    article = _create_article(api, author_token)
    owner, owner_token = _register(api, "veli")
    slug = article["slug"]
    comments = [_create_comment(api, owner_token, slug, text) for text in texts]
    return {
        "author": author,
        "author_token": author_token,
        "owner": owner,
        "owner_token": owner_token,
        "slug": slug,
        "title": article["title"],
        "comments": comments,
    }


# Yorumu öne çıkarma ve kaldırma


def test_author_picks_comment(api, record_property):
    record_property("wi", "AC-featured-comment-001")
    scene = _scene(api, "ilk")
    slug, comment = scene["slug"], scene["comments"][0]
    assert comment.get("picked", "alan yok") is False, f"ön koşul: yeni yorumda `picked` false değil ({comment})"
    status, body = api.post(_pick_path(slug, comment["id"]), token=scene["author_token"])
    assert status == 200  # AC-featured-comment-001/1
    assert body["comment"]["picked"] is True  # AC-featured-comment-001/2
    assert _picked_value(_comments(api, slug), comment["id"]) is True  # AC-featured-comment-001/3


def test_picking_another_comment_moves_pick(api, record_property):
    record_property("wi", "AC-featured-comment-002")
    scene = _scene(api, "ilk", "ikinci")
    slug = scene["slug"]
    first, second = scene["comments"]
    _pick(api, scene["author_token"], slug, first["id"])
    status, _body = api.post(_pick_path(slug, second["id"]), token=scene["author_token"])
    assert status == 200  # AC-featured-comment-002/1
    assert _picked_ids(_comments(api, slug)) == [second["id"]]  # AC-featured-comment-002/2


def test_author_removes_pick(api, record_property):
    record_property("wi", "AC-featured-comment-003")
    scene = _scene(api, "ilk")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _pick(api, scene["author_token"], slug, comment_id)
    status, body = api.delete(_pick_path(slug, comment_id), token=scene["author_token"])
    assert status == 200  # AC-featured-comment-003/1
    assert body["comment"]["picked"] is False  # AC-featured-comment-003/2
    assert _picked_ids(_comments(api, slug)) == []  # AC-featured-comment-003/3


def test_repeated_pick_and_unpick_of_unpicked_comment(api, record_property):
    record_property("wi", "AC-featured-comment-004")
    scene = _scene(api, "ilk", "ikinci")
    slug, token = scene["slug"], scene["author_token"]
    first, second = scene["comments"]
    _pick(api, token, slug, first["id"])
    repeated_status, _body = api.post(_pick_path(slug, first["id"]), token=token)
    unpick_status, _body = api.delete(_pick_path(slug, second["id"]), token=token)
    assert [repeated_status, unpick_status] == [200, 200]  # AC-featured-comment-004/1
    assert _picked_ids(_comments(api, slug)) == [first["id"]]  # AC-featured-comment-004/2


# Öne çıkarma isteğinin kontrolleri


def test_pick_and_unpick_without_token(api, record_property):
    record_property("wi", "AC-featured-comment-005")
    scene = _scene(api, "ilk")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _pick(api, scene["author_token"], slug, comment_id)
    path = _pick_path(slug, comment_id)
    responses = [api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401, 401]  # AC-featured-comment-005/1
    missing = {"errors": {"token": ["is missing"]}}
    assert [body for _, body in responses] == [missing, missing]  # AC-featured-comment-005/2
    assert _picked_value(_comments(api, slug), comment_id) is True  # AC-featured-comment-005/3


def test_only_article_author_can_pick(api, record_property):
    record_property("wi", "AC-featured-comment-006")
    scene = _scene(api, "ilk")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _, third_token = _register(api)
    path = _pick_path(slug, comment_id)
    responses = [api.post(path, token=token) for token in (scene["owner_token"], third_token)]
    assert [status for status, _ in responses] == [403, 403]  # AC-featured-comment-006/1
    forbidden = {"errors": {"comment": ["forbidden"]}}
    assert [body for _, body in responses] == [forbidden, forbidden]  # AC-featured-comment-006/2
    assert _picked_value(_comments(api, slug), comment_id) is False  # AC-featured-comment-006/3


def test_pick_on_missing_article_and_comment(api, record_property):
    record_property("wi", "AC-featured-comment-007")
    scene = _scene(api, "A makalesindeki yorum")
    slug_a, comment_id, token = scene["slug"], scene["comments"][0]["id"], scene["author_token"]
    slug_b = _create_article(api, token)["slug"]
    paths = [
        _pick_path("no-such-article", comment_id),
        _pick_path(slug_b, comment_id),
        _pick_path(slug_a, "abc"),
    ]
    responses = [api.post(path, token=token) for path in paths]
    assert [status for status, _ in responses] == [404, 404, 404]  # AC-featured-comment-007/1
    assert responses[0][1] == {"errors": {"article": ["not found"]}}  # AC-featured-comment-007/2
    not_found = {"errors": {"comment": ["not found"]}}
    assert [body for _, body in responses[1:]] == [not_found, not_found]  # AC-featured-comment-007/3


# Öne çıkarılamayan yorumlar


def test_reply_and_hidden_comment_cannot_be_picked(api, record_property):
    record_property("wi", "AC-featured-comment-008")
    scene = _scene(api, "seçilecek", "gizlenecek")
    slug, token = scene["slug"], scene["author_token"]
    picked, hidden = scene["comments"]
    reply = _create_reply(api, scene["owner_token"], slug, picked["id"], "cevap")
    _hide(api, token, slug, hidden["id"])
    _pick(api, token, slug, picked["id"])
    responses = [api.post(_pick_path(slug, c["id"]), token=token) for c in (reply, hidden)]
    assert [status for status, _ in responses] == [422, 422]  # AC-featured-comment-008/1
    assert responses[0][1] == {"errors": {"comment": ["is a reply"]}}  # AC-featured-comment-008/2
    assert responses[1][1] == {"errors": {"comment": ["is hidden"]}}  # AC-featured-comment-008/3
    assert _picked_ids(_comments(api, slug, token=token)) == [picked["id"]]  # AC-featured-comment-008/4


# Seçimin yorumla birlikte değişmesi


def test_deleting_picked_comment_removes_pick(api, record_property):
    record_property("wi", "AC-featured-comment-009")
    scene = _scene(api, "ilk", "ikinci")
    slug, first = scene["slug"], scene["comments"][0]
    _pick(api, scene["author_token"], slug, first["id"])
    status, _body = api.delete(_comment_path(slug, first["id"]), token=scene["owner_token"])
    assert status == 204  # AC-featured-comment-009/1
    assert _picked_ids(_comments(api, slug)) == []  # AC-featured-comment-009/2


def test_hiding_removes_pick_and_unhiding_does_not_restore(api, record_property):
    record_property("wi", "AC-featured-comment-010")
    scene = _scene(api, "ilk")
    slug, comment_id, token = scene["slug"], scene["comments"][0]["id"], scene["author_token"]
    _pick(api, token, slug, comment_id)
    hide_path = f"{_comment_path(slug, comment_id)}/hide"
    hide_status, hide_body = api.post(hide_path, token=token)
    assert hide_status == 200, f"ön koşul: yorum gizlenemedi ({hide_status}, {hide_body})"
    show_status, show_body = api.delete(hide_path, token=token)
    assert show_status == 200, f"ön koşul: yorum açılamadı ({show_status}, {show_body})"
    assert _response_picked(hide_body) is False  # AC-featured-comment-010/1
    assert _response_picked(show_body) is False  # AC-featured-comment-010/2


def test_editing_picked_comment_keeps_pick(api, record_property):
    record_property("wi", "AC-featured-comment-011")
    scene = _scene(api, "ilk metin")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _pick(api, scene["author_token"], slug, comment_id)
    status, body = api.put(
        _comment_path(slug, comment_id), {"comment": {"body": "yeni metin"}}, token=scene["owner_token"]
    )
    assert status == 200  # AC-featured-comment-011/1
    assert body["comment"]["picked"] is True  # AC-featured-comment-011/2


# Öne çıkarma bildirimi


def test_comment_owner_is_notified_once(api, record_property):
    record_property("wi", "AC-featured-comment-012")
    scene = _scene(api, "ilk")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _pick(api, scene["author_token"], slug, comment_id)
    _pick(api, scene["author_token"], slug, comment_id)
    body = _notifications(api, scene["owner_token"])
    assert body["notificationsCount"] == 1  # AC-featured-comment-012/1
    notification = body["notifications"][0]
    assert notification["type"] == "pick"  # AC-featured-comment-012/2
    assert notification["actor"]["username"] == scene["author"]  # AC-featured-comment-012/3
    assert notification["article"]["slug"] == slug  # AC-featured-comment-012/4


def test_notification_follows_pick(api, record_property):
    record_property("wi", "AC-featured-comment-013")
    scene = _scene(api, "veli yorumu")
    slug, veli_comment = scene["slug"], scene["comments"][0]
    veli_token, author_token = scene["owner_token"], scene["author_token"]
    _, ayse_token = _register(api, "ayse")
    ayse_comment = _create_comment(api, ayse_token, slug, "ayse yorumu")
    _pick(api, author_token, slug, veli_comment["id"])
    before = _notifications(api, veli_token)["notificationsCount"]
    assert before == 1, f"ön koşul: ilk seçimin bildirimi yok ({before})"

    _pick(api, author_token, slug, ayse_comment["id"])
    counts = [_notifications(api, token)["notificationsCount"] for token in (veli_token, ayse_token)]
    assert counts == [0, 1]  # AC-featured-comment-013/1

    status, body = api.delete(_pick_path(slug, ayse_comment["id"]), token=author_token)
    assert status == 200, f"seçim kaldırılamadı ({status}, {body})"
    assert _notifications(api, ayse_token)["notificationsCount"] == 0  # AC-featured-comment-013/2


def test_picks_without_notification(api, record_property):
    record_property("wi", "AC-featured-comment-014")
    scene = _scene(api, "veli yorumu")
    slug, veli_comment = scene["slug"], scene["comments"][0]
    author_token, veli_token = scene["author_token"], scene["owner_token"]
    own_comment = _create_comment(api, author_token, slug, "yazarın yorumu")
    status, body = api.post(f"/api/profiles/{scene['author']}/block", token=veli_token)
    assert status == 200, f"ön koşul: yazar engellenemedi ({status}, {body})"
    own_status, _body = api.post(_pick_path(slug, own_comment["id"]), token=author_token)
    # Seçim değişince eski bildirim silinir: yazarın bildirimleri `veli` yorumu seçilmeden önce okunur.
    author_types = [n["type"] for n in _notifications(api, author_token)["notifications"]]
    assert "pick" not in author_types  # AC-featured-comment-014/2
    veli_status, _body = api.post(_pick_path(slug, veli_comment["id"]), token=author_token)
    assert [own_status, veli_status] == [200, 200]  # AC-featured-comment-014/1
    veli_types = [n["type"] for n in _notifications(api, veli_token)["notifications"]]
    assert "pick" not in veli_types  # AC-featured-comment-014/3


# Makale sayfasında yazarın seçimi


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _mark_page(page):
    """Sayfa yenilenirse kaybolan bir işaret bırakır."""
    page.evaluate("() => { window.__noReload = 1 }")


def _page_mark(page):
    return page.evaluate("() => window.__noReload")


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


def _card(page, text):
    """Metninde `text` geçen yorum kartı."""
    return page.locator(COMMENT_CARDS).filter(has=page.locator(".card-block", has_text=text))


def test_visitor_sees_picked_comment_first(page, api, record_property):
    record_property("wi", "AC-featured-comment-015")
    scene = _scene(api, "ilk", "ikinci", "üçüncü")
    slug = scene["slug"]
    first, second, _third = scene["comments"]
    _create_reply(api, scene["owner_token"], slug, first["id"], "cevap")
    _, liker_token = _register(api)
    status, body = api.post(f"{_comment_path(slug, second['id'])}/like", token=liker_token)
    assert status == 200, f"ön koşul: yorum beğenilemedi ({status}, {body})"
    _pick(api, scene["author_token"], slug, first["id"])
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["ilk", "cevap", "ikinci", "üçüncü"])  # AC-featured-comment-015/1
    expect(page.get_by_text(PICKED_LABEL)).to_have_count(1)
    expect(_card(page, "ilk").get_by_text(PICKED_LABEL)).to_be_visible()  # AC-featured-comment-015/2


# Makale sayfasından öne çıkarma


def test_author_picks_and_changes_pick_from_page(page, api, record_property):
    record_property("wi", "AC-featured-comment-016")
    scene = _scene(api, "eski", "yeni")
    _open_with_token(page, scene["author_token"], f"/article/{scene['slug']}")
    bodies = page.locator(COMMENT_BODIES)
    old_card, new_card = _card(page, "eski"), _card(page, "yeni")
    label = page.get_by_text(PICKED_LABEL)
    expect(bodies).to_have_text(["yeni", "eski"])
    _mark_page(page)

    _button(old_card, PICK).click()
    expect(bodies).to_have_text(["eski", "yeni"])
    expect(old_card.get_by_text(PICKED_LABEL)).to_be_visible()  # AC-featured-comment-016/1
    assert _page_mark(page) == 1, "sayfa yenilendi"

    _button(new_card, PICK).click()
    expect(bodies).to_have_text(["yeni", "eski"])
    expect(label).to_have_count(1)
    expect(new_card.get_by_text(PICKED_LABEL)).to_be_visible()  # AC-featured-comment-016/2
    assert _page_mark(page) == 1, "sayfa yenilendi"


def test_author_removes_pick_from_page(page, api, record_property):
    record_property("wi", "AC-featured-comment-017")
    scene = _scene(api, "eski", "yeni")
    slug = scene["slug"]
    _pick(api, scene["author_token"], slug, scene["comments"][0]["id"])
    _open_with_token(page, scene["author_token"], f"/article/{slug}")
    bodies = page.locator(COMMENT_BODIES)
    expect(bodies).to_have_text(["eski", "yeni"])
    unpick = _button(page.locator(COMMENT_CARDS), UNPICK)
    expect(unpick).to_be_visible()
    _mark_page(page)
    unpick.click()
    expect(bodies).to_have_text(["yeni", "eski"])  # AC-featured-comment-017/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(page.get_by_text(PICKED_LABEL)).to_have_count(0)  # AC-featured-comment-017/2


def test_pick_buttons_are_not_shown(page, api, record_property):
    record_property("wi", "AC-featured-comment-018")
    scene = _scene(api, "açık yorum", "saklanan metin")
    slug, author_token = scene["slug"], scene["author_token"]
    visible, hidden = scene["comments"]
    _create_reply(api, scene["owner_token"], slug, visible["id"], "karşılık metni")
    _hide(api, author_token, slug, hidden["id"])
    path = f"/article/{slug}"
    bodies = page.locator(COMMENT_BODIES)
    buttons = [_button(page, PICK), _button(page, UNPICK)]

    _open_with_token(page, author_token, path)
    expect(bodies).to_have_count(3)
    # Kontrol adımı: düğme üst düzey açık yorumda görünür; "bulunmaz" satırları boş yere geçmez.
    expect(_button(_card(page, "açık yorum"), PICK)).to_be_visible()
    reply_and_hidden = [_button(_card(page, text), PICK).count() for text in ("karşılık metni", "saklanan metin")]
    assert reply_and_hidden == [0, 0]  # AC-featured-comment-018/1

    def _counts_for_others():
        counts = []
        # Yorum sahibi gizli yorumunu da görür; sayfa yüklenmeden sayılırsa satır boş yere geçerdi.
        _open_with_token(page, scene["owner_token"], path)
        expect(page.locator(".navbar")).to_contain_text(scene["owner"])
        expect(bodies).to_have_count(3)
        page.wait_for_load_state("networkidle")
        counts.extend(button.count() for button in buttons)
        page.evaluate("() => localStorage.clear()")
        page.goto(path)
        expect(page.locator('.navbar a[href="/login"]')).to_be_visible()
        expect(bodies).to_have_count(2)
        page.wait_for_load_state("networkidle")
        counts.extend(button.count() for button in buttons)
        return counts

    other_counts = _counts_for_others()
    # `Seçimi kaldır` yalnızca seçim varken anlamlıdır: aynı kontrol seçili yorumla da yapılır.
    _pick(api, author_token, slug, visible["id"])
    _open_with_token(page, author_token, path)
    expect(_button(_card(page, "açık yorum"), UNPICK)).to_be_visible()
    other_counts += _counts_for_others()
    assert other_counts == [0] * 8  # AC-featured-comment-018/2


def test_picking_deleted_comment_shows_error(page, api, record_property):
    record_property("wi", "AC-featured-comment-019")
    scene = _scene(api, "silinecek")
    slug, comment_id = scene["slug"], scene["comments"][0]["id"]
    _open_with_token(page, scene["author_token"], f"/article/{slug}")
    pick = _button(page.locator(COMMENT_CARDS), PICK)
    expect(pick).to_be_visible()
    status, body = api.delete(_comment_path(slug, comment_id), token=scene["owner_token"])
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"
    pick.click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=re.compile(r"^\s*Yorum bulunamadı\s*$"))).to_be_visible()  # AC-featured-comment-019/1


# Bildirimler sayfasında öne çıkarma bildirimi


def test_pick_notification_links_to_article(page, api, base_url, record_property):
    record_property("wi", "AC-featured-comment-020")
    scene = _scene(api, "ilk")
    slug = scene["slug"]
    _pick(api, scene["author_token"], slug, scene["comments"][0]["id"])
    _open_with_token(page, scene["owner_token"], "/notifications")
    text = f"{scene['author']}, {scene['title']} makalesinde yorumunuzu öne çıkardı"
    item = page.locator(".notification-item").filter(has_text=text)
    expect(item).to_be_visible()  # AC-featured-comment-020/1
    item.locator("a").click()
    expect(page).to_have_url(base_url.rstrip("/") + f"/article/{slug}")  # AC-featured-comment-020/2
