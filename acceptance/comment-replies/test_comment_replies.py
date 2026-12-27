"""comment-replies capability acceptance test'leri (black-box).

Senaryolardaki `ali` ve `veli` kullanıcıları her testte benzersiz bir son ekle üretilir; testler birbirinin verisine
dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
NOT_FOUND = {"errors": {"comment": ["not found"]}}
BLOCKED = {"errors": {"comments": ["blocked"]}}
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_BODIES = ".card:not(.comment-form) .card-block"
REPLY_CARDS = ".card.comment-reply"
REPLY_INPUT = 'textarea[placeholder="Cevap yazın..."]'
REPLY_CLASS = re.compile(r"(^|\s)comment-reply(\s|$)")
DARK_LIMIT = 0.2
MIN_CONTRAST = 4.5

# Eşleşen her görünür öğenin görünen zeminini (ata zeminleriyle birlikte, saydamlık dahil) canvas'ta üst üste boyar.
# `text` istenirse öğenin ve alt öğelerinin kendi metni (form alanında değeri) olanlar için metin rengini de boyar.
_PAINT_JS = """
(elements, text) => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha = 1) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const visible = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
    const hasOwnText = el => el.tagName === 'TEXTAREA'
        ? el.value.trim() !== ''
        : [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const targets = text
        ? elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText)
        : elements;
    return targets.filter(visible).map(el => {
        const chain = [];
        for (let node = el; node; node = node.parentElement) chain.unshift(node);
        paint('#ffffff');
        let opacity = 1;
        for (const node of chain) {
            const style = getComputedStyle(node);
            opacity *= Number(style.opacity);
            paint(style.backgroundColor, opacity);
        }
        const background = pixel();
        if (text) paint(getComputedStyle(el).color, opacity);
        return {
            label: `${el.tagName.toLowerCase()}.${el.className} "${el.textContent.trim().slice(0, 30)}"`,
            background,
            color: text ? pixel() : null,
        };
    });
}
"""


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


def _replies_path(slug, comment_id):
    return f"{_comment_path(slug, comment_id)}/replies"


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(_path(slug), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _send_reply(api, token, slug, comment_id, text):
    """Cevap isteği -> (status, gövde)."""
    return api.post(_replies_path(slug, comment_id), {"comment": {"body": text}}, token=token)


def _create_reply(api, token, slug, comment_id, text="Katılıyorum"):
    status, body = _send_reply(api, token, slug, comment_id, text)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    return body["comment"]


def _comments(api, slug, token=None):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _ids(comments):
    return [comment["id"] for comment in comments]


def _find(comments, comment_id):
    """Listedeki yorum; yoksa boş dict."""
    return next((comment for comment in comments if comment["id"] == comment_id), {})


def _parent_id(comment):
    """`parentId` alanı; alan yoksa "alan yok"."""
    return comment.get("parentId", "alan yok")


def _delete_comment(api, token, slug, comment_id):
    status, body = api.delete(_comment_path(slug, comment_id), token=token)
    assert status == 204, f"ön koşul: yorum silinemedi ({status}, {body})"


def _hide(api, token, slug, comment_id):
    status, body = api.post(f"{_comment_path(slug, comment_id)}/hide", token=token)
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"


def _close_comments(api, token, slug):
    status, body = api.post(f"/api/articles/{slug}/comment-lock", token=token)
    assert status == 200, f"ön koşul: yorumlar kapatılamadı ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"


def _notifications(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body


def _scene(api, text="It takes a Jacobian"):
    """Üçüncü bir yazarın makalesi, `ali` kullanıcısının yorumu ve cevap yazacak `veli`."""
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    ali, ali_token = _register(api, "ali")
    comment = _create_comment(api, ali_token, article["slug"], text)
    veli, veli_token = _register(api, "veli")
    return {
        "author_token": author_token,
        "article": article,
        "slug": article["slug"],
        "ali": ali,
        "ali_token": ali_token,
        "veli": veli,
        "veli_token": veli_token,
        "comment": comment,
    }


def _replied_scene(api, text="ilk yorum", reply_text="kalan cevap"):
    """`_scene` ve `veli` kullanıcısının `ali` kullanıcısının yorumuna cevabı."""
    scene = _scene(api, text)
    scene["reply"] = _create_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], reply_text)
    return scene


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
    """Metni tam olarak `text` olan yorum kartı."""
    body = page.locator(".card-block", has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))
    return page.locator(COMMENT_CARDS).filter(has=body)


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


# Yoruma cevap ekleme


def test_reply_to_comment(api, record_property):
    record_property("wi", "AC-comment-replies-001")
    scene = _scene(api)
    slug, parent_id = scene["slug"], scene["comment"]["id"]
    status, body = _send_reply(api, scene["veli_token"], slug, parent_id, "Katılıyorum")
    assert status == 201  # AC-comment-replies-001/1
    reply = body["comment"]
    assert reply["body"] == "Katılıyorum"  # AC-comment-replies-001/2
    assert _parent_id(reply) == parent_id  # AC-comment-replies-001/3
    assert reply["author"]["username"] == scene["veli"]  # AC-comment-replies-001/4
    assert _parent_id(_find(_comments(api, slug), reply["id"])) == parent_id  # AC-comment-replies-001/5


# Cevap ekleme kontrolleri


def test_reply_without_token(api, record_property):
    record_property("wi", "AC-comment-replies-002")
    scene = _scene(api)
    status, body = api.post(_replies_path(scene["slug"], scene["comment"]["id"]), {"comment": {"body": "x"}})
    assert status == 401  # AC-comment-replies-002/1
    assert body == {"errors": {"token": ["is missing"]}}  # AC-comment-replies-002/2


def test_reply_to_missing_or_foreign_comment(api, record_property):
    record_property("wi", "AC-comment-replies-003")
    _, token = _register(api)
    article_a = _create_article(api, token)
    article_b = _create_article(api, token)
    comment = _create_comment(api, token, article_a["slug"])
    responses = [
        _send_reply(api, token, article_b["slug"], comment["id"], "x"),
        _send_reply(api, token, article_a["slug"], "abc", "x"),
    ]
    assert [status for status, _ in responses] == [404, 404]  # AC-comment-replies-003/1
    assert [body for _, body in responses] == [NOT_FOUND, NOT_FOUND]  # AC-comment-replies-003/2


def test_reply_to_reply(api, record_property):
    record_property("wi", "AC-comment-replies-004")
    scene = _replied_scene(api)
    status, body = _send_reply(api, scene["veli_token"], scene["slug"], scene["reply"]["id"], "x")
    assert status == 422  # AC-comment-replies-004/1
    assert body == {"errors": {"comment": ["is a reply"]}}  # AC-comment-replies-004/2


def test_blank_reply(api, record_property):
    record_property("wi", "AC-comment-replies-005")
    scene = _scene(api)
    status, body = _send_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], "")
    assert status == 422  # AC-comment-replies-005/1
    assert body == {"errors": {"body": ["can't be blank"]}}  # AC-comment-replies-005/2
    assert _ids(_comments(api, scene["slug"])) == [scene["comment"]["id"]]  # AC-comment-replies-005/3


def test_reply_on_closed_article(api, record_property):
    record_property("wi", "AC-comment-replies-006")
    scene = _scene(api)
    _close_comments(api, scene["author_token"], scene["slug"])
    status, body = _send_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], "x")
    assert status == 403  # AC-comment-replies-006/1
    assert body == {"errors": {"comments": ["closed"]}}  # AC-comment-replies-006/2


def test_reply_to_invisible_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-replies-007")
    scene = _scene(api)
    _hide(api, scene["author_token"], scene["slug"], scene["comment"]["id"])
    status, body = _send_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], "x")
    assert status == 404  # AC-comment-replies-007/1
    assert body == NOT_FOUND  # AC-comment-replies-007/2


# Comment cevabında parentId alanı


def test_article_comment_has_null_parent(api, record_property):
    record_property("wi", "AC-comment-replies-008")
    _, token = _register(api)
    article = _create_article(api, token)
    comment = _create_comment(api, token, article["slug"])
    assert _parent_id(comment) is None  # AC-comment-replies-008/1


# Üst yorum kaldırılınca cevaplar


def test_delete_replied_comment(api, record_property):
    record_property("wi", "AC-comment-replies-009")
    scene = _replied_scene(api)
    slug = scene["slug"]
    status, _body = api.delete(_comment_path(slug, scene["comment"]["id"]), token=scene["ali_token"])
    assert status == 204  # AC-comment-replies-009/1
    reply = _find(_comments(api, slug), scene["reply"]["id"])
    assert reply.get("body") == scene["reply"]["body"]  # AC-comment-replies-009/2
    assert _parent_id(reply) is None  # AC-comment-replies-009/3


def test_reply_remains_after_account_deletion(api, record_property):
    record_property("wi", "AC-comment-replies-010")
    scene = _replied_scene(api)
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, scene["ali_token"])
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    comments = _comments(api, scene["slug"])
    assert scene["reply"]["id"] in _ids(comments)  # AC-comment-replies-010/1
    assert _parent_id(_find(comments, scene["reply"]["id"])) is None  # AC-comment-replies-010/2


def test_reply_of_hidden_comment_stays_visible(api, record_property):
    record_property("wi", "AC-comment-replies-011")
    scene = _replied_scene(api)
    _hide(api, scene["author_token"], scene["slug"], scene["comment"]["id"])
    ids = _ids(_comments(api, scene["slug"]))
    assert scene["reply"]["id"] in ids  # AC-comment-replies-011/1
    assert scene["comment"]["id"] not in ids  # AC-comment-replies-011/2


# Cevap bildirimi


def test_comment_owner_gets_reply_notification(api, record_property):
    record_property("wi", "AC-comment-replies-012")
    scene = _replied_scene(api)
    article = scene["article"]
    body = _notifications(api, scene["ali_token"])
    assert body["notificationsCount"] == 1  # AC-comment-replies-012/1
    notification = body["notifications"][0]
    assert notification["type"] == "reply"  # AC-comment-replies-012/2
    assert notification["actor"]["username"] == scene["veli"]  # AC-comment-replies-012/3
    assert notification["article"] == {"slug": article["slug"], "title": article["title"]}  # AC-comment-replies-012/4


def test_mentioned_comment_owner_gets_only_reply_notification(api, record_property):
    record_property("wi", "AC-comment-replies-013")
    scene = _scene(api)
    _create_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], f"@{scene['ali']} haklısın")
    body = _notifications(api, scene["ali_token"])
    assert body["notificationsCount"] == 1  # AC-comment-replies-013/1
    assert body["notifications"][0]["type"] == "reply"  # AC-comment-replies-013/2


def test_reply_to_article_author_and_to_own_comment(api, record_property):
    record_property("wi", "AC-comment-replies-014")
    _, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token)["slug"]
    authors = _create_comment(api, author_token, slug, "yazarın yorumu")
    _, veli_token = _register(api, "veli")
    own = _create_comment(api, veli_token, slug, "veli yorumu")
    _create_reply(api, veli_token, slug, authors["id"], "yazara cevap")
    _create_reply(api, veli_token, slug, own["id"], "kendime cevap")
    body = _notifications(api, author_token)
    types = [notification["type"] for notification in body["notifications"]]
    assert "reply" not in types  # AC-comment-replies-014/1
    assert (body["notificationsCount"], types) == (3, ["comment"] * 3)  # AC-comment-replies-014/2
    assert _notifications(api, veli_token)["notificationsCount"] == 0  # AC-comment-replies-014/3


def test_deleting_reply_removes_notification(api, record_property):
    record_property("wi", "AC-comment-replies-015")
    scene = _replied_scene(api)
    # Kontrol adımı: bildirim hiç oluşmadan "sayı 0" satırı boş yere geçerdi.
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 1, "ön koşul: cevap bildirimi oluşmadı"
    _delete_comment(api, scene["veli_token"], scene["slug"], scene["reply"]["id"])
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 0  # AC-comment-replies-015/1


# Makale sayfasında cevapları gösterme


def test_visitor_sees_replies_under_parent(page, api, record_property):
    record_property("wi", "AC-comment-replies-016")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    first = _create_comment(api, token, slug, "ilk")
    _create_comment(api, token, slug, "ikinci")
    _create_reply(api, token, slug, first["id"], "cevap1")
    _create_reply(api, token, slug, first["id"], "cevap2")
    page.goto(f"/article/{slug}")
    expect(page.locator(COMMENT_BODIES)).to_have_text(["ikinci", "ilk", "cevap1", "cevap2"])  # AC-comment-replies-016/1
    replies = page.locator(f"{REPLY_CARDS} .card-block").filter(has_text=re.compile(r"^\s*cevap[12]\s*$"))
    expect(replies).to_have_count(2)  # AC-comment-replies-016/2
    reply_box, parent_box = _card(page, "cevap1").bounding_box(), _card(page, "ilk").bounding_box()
    assert reply_box["x"] > parent_box["x"]  # AC-comment-replies-016/3


def test_reply_of_hidden_comment_is_top_level_on_page(page, api, record_property):
    record_property("wi", "AC-comment-replies-017")
    scene = _replied_scene(api, "gizlenecek yorum", "görünen cevap")
    _hide(api, scene["author_token"], scene["slug"], scene["comment"]["id"])
    page.goto(f"/article/{scene['slug']}")
    body = page.locator(COMMENT_BODIES).filter(has_text="görünen cevap")
    expect(body).to_be_visible()  # AC-comment-replies-017/1
    expect(_card(page, "görünen cevap")).not_to_have_class(REPLY_CLASS)  # AC-comment-replies-017/2


# Makale sayfasından cevap yazma


def _open_reply_form(page, token, slug):
    """Makale sayfasını açıp `Cevapla` düğmesine basar -> cevap formu."""
    _open_with_token(page, token, f"/article/{slug}")
    reply_button = _button(page, "Cevapla")
    expect(reply_button).to_be_visible()
    _mark_page(page)
    reply_button.click()
    form = page.locator(".reply-form")
    expect(form.locator(REPLY_INPUT)).to_be_visible()
    return form


def test_reply_from_page(page, api, record_property):
    record_property("wi", "AC-comment-replies-018")
    scene = _scene(api)
    form = _open_reply_form(page, scene["veli_token"], scene["slug"])
    page.locator(REPLY_INPUT).fill("bence de")
    _button(form, "Cevabı Gönder").click()
    expect(page.locator(".comment-reply")).to_contain_text("bence de")  # AC-comment-replies-018/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    expect(page.locator(".reply-form")).to_have_count(0)  # AC-comment-replies-018/2
    listed = [_parent_id(c) for c in _comments(api, scene["slug"]) if c["body"] == "bence de"]
    assert listed == [scene["comment"]["id"]]  # AC-comment-replies-018/3


def test_blank_reply_and_cancel_on_page(page, api, record_property):
    record_property("wi", "AC-comment-replies-019")
    scene = _scene(api)
    form = _open_reply_form(page, scene["veli_token"], scene["slug"])
    _button(form, "Cevabı Gönder").click()
    errors = page.locator(".error-messages li")
    expect(errors.filter(has_text=_exact("Metin boş bırakılamaz"))).to_be_visible()  # AC-comment-replies-019/1
    _button(form, "Vazgeç").click()
    expect(page.locator(".reply-form")).to_have_count(0)  # AC-comment-replies-019/2
    expect(page.locator(".comment-reply")).to_have_count(0)  # AC-comment-replies-019/3


def test_no_reply_button_for_visitor_and_on_reply(page, api, record_property):
    record_property("wi", "AC-comment-replies-020")
    scene = _replied_scene(api)
    path = f"/article/{scene['slug']}"
    reply_card = page.locator(REPLY_CARDS)

    page.goto(path)
    # Kontrol adımı: yorumlar yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(reply_card).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(_button(page, "Cevapla")).to_have_count(0)  # AC-comment-replies-020/1

    _, token = _register(api)
    _open_with_token(page, token, path)
    expect(reply_card).to_be_visible()
    # Kontrol adımı: oturum yüklendi; üst yorumda düğme görünür.
    expect(_button(_card(page, "ilk yorum"), "Cevapla")).to_be_visible()
    expect(_button(reply_card, "Cevapla")).to_have_count(0)  # AC-comment-replies-020/2


def test_no_reply_button_on_closed_article(page, api, record_property):
    record_property("wi", "AC-comment-replies-021")
    scene = _scene(api, "kapanmadan önceki yorum")
    _close_comments(api, scene["author_token"], scene["slug"])
    _open_with_token(page, scene["veli_token"], f"/article/{scene['slug']}")
    # Kontrol adımı: yorum ve oturum yüklenmeden "bulunmaz" satırı boş yere geçerdi.
    expect(page.locator(COMMENT_BODIES)).to_contain_text("kapanmadan önceki yorum")
    expect(page.locator(".navbar")).to_contain_text(scene["veli"])
    page.wait_for_load_state("networkidle")
    expect(_button(page, "Cevapla")).to_have_count(0)  # AC-comment-replies-021/1


def test_delete_parent_from_page(page, api, record_property):
    record_property("wi", "AC-comment-replies-022")
    scene = _replied_scene(api)
    _open_with_token(page, scene["ali_token"], f"/article/{scene['slug']}")
    # Kontrol adımı: silmeden önce cevap, cevap kartı olarak görünür.
    expect(page.locator(REPLY_CARDS)).to_be_visible()
    parent = _card(page, "ilk yorum")
    trash = parent.locator(".mod-options .ion-trash-a")
    expect(trash).to_be_visible()
    _mark_page(page)
    trash.click()
    expect(parent).to_have_count(0)  # AC-comment-replies-022/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    body = page.locator(COMMENT_BODIES).filter(has_text="kalan cevap")
    expect(body).to_be_visible()  # AC-comment-replies-022/2
    expect(_card(page, "kalan cevap")).not_to_have_class(REPLY_CLASS)  # AC-comment-replies-022/3


# Bildirimler sayfasında cevap bildirimi


def test_reply_notification_links_to_article(page, api, record_property):
    record_property("wi", "AC-comment-replies-023")
    scene = _replied_scene(api)
    article = scene["article"]
    _open_with_token(page, scene["ali_token"], "/notifications")
    link = page.locator(".notification-item").get_by_role("link")
    text = f"{scene['veli']}, {article['title']} makalesinde yorumunuza cevap verdi"
    expect(link).to_have_text(text)  # AC-comment-replies-023/1
    link.click()
    expect(page).to_have_url(re.compile(rf"/article/{re.escape(article['slug'])}$"))  # AC-comment-replies-023/2


# Engellenen kullanıcının cevapları


def _blocked_scene(api):
    """`ali` kullanıcısının makalesi ve kendi yorumu; `ali`, `veli` kullanıcısını engellemiş."""
    _, ali_token = _register(api, "ali")
    slug = _create_article(api, ali_token)["slug"]
    comment = _create_comment(api, ali_token, slug, "ali yorumu")
    veli, veli_token = _register(api, "veli")
    _block(api, ali_token, veli)
    return {"ali_token": ali_token, "veli": veli, "veli_token": veli_token, "slug": slug, "comment": comment}


def test_blocked_by_article_author_cannot_reply(api, record_property):
    record_property("wi", "AC-comment-replies-024")
    scene = _blocked_scene(api)
    slug, comment_id = scene["slug"], scene["comment"]["id"]
    responses = [_send_reply(api, scene["veli_token"], slug, comment_id, text) for text in ("x", "")]
    assert [status for status, _ in responses] == [403, 403]  # AC-comment-replies-024/1
    assert [body for _, body in responses] == [BLOCKED, BLOCKED]  # AC-comment-replies-024/2
    assert _ids(_comments(api, slug)) == [comment_id]  # AC-comment-replies-024/3
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 0  # AC-comment-replies-024/4


def test_reply_from_user_blocked_by_comment_owner_is_not_notified(api, record_property):
    record_property("wi", "AC-comment-replies-025")
    scene = _scene(api)
    _block(api, scene["ali_token"], scene["veli"])
    text = f"@{scene['ali']} haklısın"
    status, _body = _send_reply(api, scene["veli_token"], scene["slug"], scene["comment"]["id"], text)
    assert status == 201  # AC-comment-replies-025/1
    assert _notifications(api, scene["ali_token"])["notificationsCount"] == 0  # AC-comment-replies-025/2


def test_reply_rejected_on_page(page, api, record_property):
    record_property("wi", "AC-comment-replies-026")
    scene = _blocked_scene(api)
    form = _open_reply_form(page, scene["veli_token"], scene["slug"])
    textarea = page.locator(REPLY_INPUT)
    textarea.fill("merhaba")
    _button(form, "Cevabı Gönder").click()
    errors = page.locator(".error-messages li")
    message = errors.filter(has_text=_exact("Bu makaleye yorum yapamazsınız"))
    expect(message).to_be_visible()  # AC-comment-replies-026/1
    expect(textarea).to_have_value("merhaba")  # AC-comment-replies-026/2
    expect(page.locator(".comment-reply")).to_have_count(0)  # AC-comment-replies-026/3


# Koyu temada cevaplar


def _eventually(page, read, done):
    """Renk geçişleri için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _light_backgrounds(page, targets):
    """Zemini koyu olmayan ya da sayfada bulunamayan öğeler; hepsi koyuysa boş liste."""

    def read():
        problems = []
        for name, locator in targets.items():
            items = locator.evaluate_all(_PAINT_JS, False)
            if not items:
                problems.append(f"{name}: görünür öğe yok")
            for item in items:
                value = _luminance(item["background"])
                if value >= DARK_LIMIT:
                    problems.append(f"{name}: {item['label']} parlaklık {value:.3f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def _low_contrast_texts(page, targets):
    """Kontrastı yetersiz ya da sayfada bulunamayan metinler; hepsi okunursa boş liste."""

    def read():
        problems = []
        for name, locator in targets.items():
            items = locator.evaluate_all(_PAINT_JS, True)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: {item['label']} kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


def test_dark_reply_and_form_are_readable(page, api, record_property):
    record_property("wi", "AC-comment-replies-027")
    scene = _replied_scene(api)
    _, token = _register(api)
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    _open_with_token(page, token, f"/article/{scene['slug']}")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    reply_card = page.locator(REPLY_CARDS)
    expect(reply_card).to_be_visible()
    reply_button = _button(page, "Cevapla")
    expect(reply_button).to_be_visible()
    # `Cevapla` düğmesi form açılınca kaybolabilir; kontrastı basmadan önce ölçülür.
    button_problems = _low_contrast_texts(page, {"Cevapla": reply_button})
    reply_button.click()
    textarea = page.locator(REPLY_INPUT)
    textarea.fill("merhaba")
    page.mouse.move(0, 0)
    surfaces = {
        "cevap kartı": reply_card,
        "cevap kartının altlığı": page.locator(f"{REPLY_CARDS} .card-footer"),
        "cevap alanı": textarea,
    }
    assert _light_backgrounds(page, surfaces) == []  # AC-comment-replies-027/1
    texts = {"cevap metni": page.locator(f"{REPLY_CARDS} .card-block"), "cevap alanı": textarea}
    assert _low_contrast_texts(page, texts) == []  # AC-comment-replies-027/2
    form = page.locator(".reply-form")
    buttons = {name: _button(form, name) for name in ("Cevabı Gönder", "Vazgeç")}
    button_problems += _low_contrast_texts(page, buttons)
    assert button_problems == []  # AC-comment-replies-027/3
