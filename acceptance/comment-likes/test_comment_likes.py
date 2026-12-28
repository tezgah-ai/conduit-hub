"""comment-likes capability acceptance test'leri (black-box).

Senaryolardaki `ali` ve `veli` kullanıcıları her testte benzersiz bir son ekle üretilir; testler birbirinin verisine
dayanmaz.
"""
import base64
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
FORBIDDEN = {"errors": {"comment": ["forbidden"]}}
NOT_FOUND = {"errors": {"comment": ["not found"]}}
ARTICLE_NOT_FOUND = {"errors": {"article": ["not found"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
COMMENT_CARDS = ".card:not(.comment-form)"
LIKE_URL = "**/api/articles/*/comments/*/like"
FAVORITE_NAME = re.compile(r"^Favorilere Ekle")
UNFAVORITE_NAME = re.compile(r"^Favorilerden Çıkar")
MIN_CONTRAST = 4.5

# Eşleşen öğenin ve alt öğelerinin kendi metni olanlar için görünen zemini (ata zeminleriyle birlikte, saydamlık
# dahil) ve metin rengini canvas'ta üst üste boyar.
_PAINT_JS = """
elements => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha = 1) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const pixel = () => Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
    const visible = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
    const hasOwnText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const targets = elements.flatMap(el => [el, ...el.querySelectorAll('*')]).filter(hasOwnText);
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
        paint(getComputedStyle(el).color, opacity);
        return {
            label: `${el.tagName.toLowerCase()}.${el.className} "${el.textContent.trim().slice(0, 30)}"`,
            background,
            color: pixel(),
        };
    });
}
"""

# Simgenin çizim verisi.
_SHAPE_JS = """
svg => [...svg.querySelectorAll('path, polygon, polyline, use')]
    .map(el => el.getAttribute('d') ?? el.getAttribute('points') ?? el.getAttribute('href'))
"""

# Simgenin ekran görüntüsünde orta piksel ile köşe (zemin) pikseli arasındaki renk farkı.
_CENTER_DIFFERENCE_JS = """
async data => {
    const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
    const image = await createImageBitmap(new Blob([bytes], { type: 'image/png' }));
    const context = new OffscreenCanvas(image.width, image.height).getContext('2d');
    context.drawImage(image, 0, 0);
    const pixel = (x, y) => Array.from(context.getImageData(x, y, 1, 1).data).slice(0, 3);
    const corner = pixel(0, 0);
    const center = pixel(Math.floor(image.width / 2), Math.floor(image.height / 2));
    return corner.reduce((sum, value, index) => sum + Math.abs(value - center[index]), 0);
}
"""


# API yardımcıları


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


def _like_path(slug, comment_id):
    return f"{_comment_path(slug, comment_id)}/like"


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(_path(slug), {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _create_reply(api, token, slug, comment_id, text="Katılıyorum"):
    status, body = api.post(f"{_comment_path(slug, comment_id)}/replies", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: cevap oluşturulamadı ({status}, {body})"
    return body["comment"]


def _liked(api, token, slug, comment_id):
    """Ön koşul ya da WHEN adımı olarak yorumu beğenir."""
    status, body = api.post(_like_path(slug, comment_id), token=token)
    assert status == 200, f"yorum beğenilemedi ({status}, {body})"


def _comments(api, slug, token=None):
    status, body = api.get(_path(slug), token=token)
    assert status == 200, f"GET {_path(slug)} başarısız ({status}, {body})"
    return body["comments"]


def _find(comments, comment_id):
    """Listedeki yorum; yoksa boş dict."""
    return next((comment for comment in comments if comment["id"] == comment_id), {})


def _listed_count(api, slug, comment_id, token=None):
    return _find(_comments(api, slug, token), comment_id).get("likesCount")


def _field(body, name):
    """Cevaptaki `comment.<name>` alanı; alan yoksa "alan yok"."""
    return ((body or {}).get("comment") or {}).get(name, "alan yok")


def _notification_count(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body["notificationsCount"]


def _scene(api, text="It takes a Jacobian"):
    """Üçüncü bir yazarın makalesi, `ali` kullanıcısının yorumu ve beğenecek `veli`."""
    _, author_token = _register(api, "yazar")
    slug = _create_article(api, author_token)["slug"]
    ali, ali_token = _register(api, "ali")
    comment = _create_comment(api, ali_token, slug, text)
    veli, veli_token = _register(api, "veli")
    return {
        "author_token": author_token,
        "slug": slug,
        "ali": ali,
        "ali_token": ali_token,
        "veli": veli,
        "veli_token": veli_token,
        "comment": comment,
        "id": comment["id"],
    }


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp verilen adresi açar ve oturumun yüklenmesini bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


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


def _click_and_wait(page, button, method):
    """Düğmeye basar ve beğeni isteğinin cevabını bekler."""
    with page.expect_response(lambda r: r.request.method == method and r.url.endswith("/like")):
        button.click()


def _favorite_heart(page, api, token, favorited):
    """Favori düğmesindeki kalbin çizim verisi (`favorited` durumunda); ayrı bir makalede, ayrı sekmede okunur."""
    _, author_token = _register(api, "ornek")
    slug = _create_article(api, author_token)["slug"]
    if favorited:
        status, body = api.post(f"/api/articles/{slug}/favorite", token=token)
        assert status == 200, f"ön koşul: favorilenemedi ({status}, {body})"
    other = page.context.new_page()
    try:
        other.goto(f"/article/{slug}")
        name = UNFAVORITE_NAME if favorited else FAVORITE_NAME
        icon = other.get_by_role("button", name=name).first.locator("svg").first
        expect(icon).to_be_visible()
        shape = icon.evaluate(_SHAPE_JS)
    finally:
        other.close()
    assert shape, "ön koşul: favori düğmesindeki kalp simgesi okunamadı"
    return shape


def _like_heart(page, button):
    """Beğeni düğmesinde görünen -> (simgenin çizim verisi, "boş" ya da "dolu", yazı)."""
    text = button.inner_text().strip()
    icon = button.locator("svg:visible")
    if icon.count() != 1:
        return None, None, text
    data = base64.b64encode(icon.screenshot()).decode("ascii")
    filled = page.evaluate(_CENTER_DIFFERENCE_JS, data) > 60
    return icon.evaluate(_SHAPE_JS), "dolu" if filled else "boş", text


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


def _low_contrast_texts(page, targets):
    """Kontrastı yetersiz ya da sayfada bulunamayan metinler; hepsi okunursa boş liste."""

    def read():
        problems = []
        for name, locator in targets.items():
            items = locator.evaluate_all(_PAINT_JS)
            if not items:
                problems.append(f"{name}: görünür metin yok")
            for item in items:
                value = _contrast(item["color"], item["background"])
                if value < MIN_CONTRAST:
                    problems.append(f"{name}: {item['label']} kontrast {value:.2f}")
        return problems

    return _eventually(page, read, lambda problems: not problems)


# Yorumu beğenme ve beğeniyi geri alma


def test_like_others_comment(api, record_property):
    record_property("wi", "AC-comment-likes-001")
    scene = _scene(api)
    comment = scene["comment"]
    status, body = api.post(_like_path(scene["slug"], scene["id"]), token=scene["veli_token"])
    assert status == 200  # AC-comment-likes-001/1
    assert _field(body, "id") == comment["id"]  # AC-comment-likes-001/2
    assert _field(body, "likesCount") == 1  # AC-comment-likes-001/3
    assert _field(body, "liked") is True  # AC-comment-likes-001/4
    assert _field(body, "updatedAt") == comment["updatedAt"]  # AC-comment-likes-001/5
    assert _field(body, "editedAt") is None  # AC-comment-likes-001/6


def test_like_twice(api, record_property):
    record_property("wi", "AC-comment-likes-002")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    status, body = api.post(_like_path(scene["slug"], scene["id"]), token=scene["veli_token"])
    assert status == 200  # AC-comment-likes-002/1
    assert _field(body, "likesCount") == 1  # AC-comment-likes-002/2


def test_unlike_twice(api, record_property):
    record_property("wi", "AC-comment-likes-003")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    path = _like_path(scene["slug"], scene["id"])
    responses = [api.delete(path, token=scene["veli_token"]) for _ in range(2)]
    assert [status for status, _ in responses] == [200, 200]  # AC-comment-likes-003/1
    assert [_field(body, "likesCount") for _, body in responses] == [0, 0]  # AC-comment-likes-003/2
    assert [_field(body, "liked") for _, body in responses] == [False, False]  # AC-comment-likes-003/3


def test_like_reply(api, record_property):
    record_property("wi", "AC-comment-likes-004")
    scene = _scene(api)
    reply = _create_reply(api, scene["veli_token"], scene["slug"], scene["id"])
    _, token = _register(api, "okur")
    status, body = api.post(_like_path(scene["slug"], reply["id"]), token=token)
    assert status == 200  # AC-comment-likes-004/1
    assert _field(body, "likesCount") == 1  # AC-comment-likes-004/2
    assert _listed_count(api, scene["slug"], scene["id"]) == 0  # AC-comment-likes-004/3


# Comment cevabında beğeni alanları


def test_count_for_everyone_and_liked_per_viewer(api, record_property):
    record_property("wi", "AC-comment-likes-005")
    scene = _scene(api)
    _, second_token = _register(api, "ayse")
    _, stranger_token = _register(api, "okur")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    _liked(api, second_token, scene["slug"], scene["id"])
    viewers = (scene["veli_token"], stranger_token, None)
    liker, stranger, visitor = [_find(_comments(api, scene["slug"], t), scene["id"]) for t in viewers]
    assert [c.get("likesCount") for c in (liker, stranger, visitor)] == [2, 2, 2]  # AC-comment-likes-005/1
    assert liker.get("liked") is True  # AC-comment-likes-005/2
    assert [stranger.get("liked"), visitor.get("liked")] == [False, False]  # AC-comment-likes-005/3


# Kimlik ve sahiplik kontrolü


def test_cannot_like_own_comment(api, record_property):
    record_property("wi", "AC-comment-likes-006")
    scene = _scene(api)
    path = _like_path(scene["slug"], scene["id"])
    responses = [api.post(path, token=scene["ali_token"]), api.delete(path, token=scene["ali_token"])]
    assert [status for status, _ in responses] == [403, 403]  # AC-comment-likes-006/1
    assert [body for _, body in responses] == [FORBIDDEN, FORBIDDEN]  # AC-comment-likes-006/2
    assert _listed_count(api, scene["slug"], scene["id"]) == 0  # AC-comment-likes-006/3


def test_like_without_token(api, record_property):
    record_property("wi", "AC-comment-likes-007")
    scene = _scene(api)
    path = _like_path(scene["slug"], scene["id"])
    responses = [api.post(path), api.delete(path)]
    assert [status for status, _ in responses] == [401, 401]  # AC-comment-likes-007/1
    assert [body for _, body in responses] == [TOKEN_MISSING, TOKEN_MISSING]  # AC-comment-likes-007/2
    assert _listed_count(api, scene["slug"], scene["id"]) == 0  # AC-comment-likes-007/3


# Beğenilemeyen hedef


def test_like_missing_comment_or_article(api, record_property):
    record_property("wi", "AC-comment-likes-008")
    scene = _scene(api)
    article_b = _create_article(api, scene["author_token"])
    token = scene["veli_token"]
    first_two = [
        api.post(_like_path(article_b["slug"], scene["id"]), token=token),
        api.post(_like_path(scene["slug"], "abc"), token=token),
    ]
    third = api.post(_like_path("no-such-article", scene["id"]), token=token)
    assert first_two == [(404, NOT_FOUND), (404, NOT_FOUND)]  # AC-comment-likes-008/1
    assert third == (404, ARTICLE_NOT_FOUND)  # AC-comment-likes-008/2


def test_like_hidden_comment(api, record_property):
    record_property("wi", "AC-comment-likes-009")
    scene = _scene(api)
    status, body = api.post(f"{_comment_path(scene['slug'], scene['id'])}/hide", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {body})"
    path = _like_path(scene["slug"], scene["id"])
    stranger = api.post(path, token=scene["veli_token"])
    status, body = api.post(path, token=scene["author_token"])
    assert stranger == (404, NOT_FOUND)  # AC-comment-likes-009/1
    assert status == 200  # AC-comment-likes-009/2
    assert _field(body, "likesCount") == 1  # AC-comment-likes-009/3


# Kapalı makale ve engelde beğenme


def test_like_on_closed_article(api, record_property):
    record_property("wi", "AC-comment-likes-010")
    scene = _scene(api)
    status, body = api.post(f"/api/articles/{scene['slug']}/comment-lock", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorumlar kapatılamadı ({status}, {body})"
    status, body = api.post(_like_path(scene["slug"], scene["id"]), token=scene["veli_token"])
    assert status == 200  # AC-comment-likes-010/1
    assert _field(body, "likesCount") == 1  # AC-comment-likes-010/2


def test_like_from_blocked_user(api, record_property):
    record_property("wi", "AC-comment-likes-011")
    _, ali_token = _register(api, "ali")
    slug = _create_article(api, ali_token)["slug"]
    comment = _create_comment(api, ali_token, slug)
    veli, veli_token = _register(api, "veli")
    status, body = api.post(f"/api/profiles/{veli}/block", token=ali_token)
    assert status == 200, f"ön koşul: kullanıcı engellenemedi ({status}, {body})"
    status, body = api.post(_like_path(slug, comment["id"]), token=veli_token)
    assert status == 200  # AC-comment-likes-011/1
    assert _notification_count(api, ali_token) == 0  # AC-comment-likes-011/2


def test_like_creates_no_notification(api, record_property):
    record_property("wi", "AC-comment-likes-012")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    assert _notification_count(api, scene["ali_token"]) == 0  # AC-comment-likes-012/1


# Beğenilerin ömrü


def test_edit_and_hide_keep_likes(api, record_property):
    record_property("wi", "AC-comment-likes-013")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    path = _comment_path(scene["slug"], scene["id"])
    status, edited = api.put(path, {"comment": {"body": "yeni metin"}}, token=scene["ali_token"])
    assert status == 200, f"ön koşul: yorum düzenlenemedi ({status}, {edited})"
    status, hidden = api.post(f"{path}/hide", token=scene["author_token"])
    assert status == 200, f"ön koşul: yorum gizlenemedi ({status}, {hidden})"
    assert _field(edited, "likesCount") == 1  # AC-comment-likes-013/1
    assert _field(hidden, "likesCount") == 1  # AC-comment-likes-013/2


def test_delete_liked_comment(api, record_property):
    record_property("wi", "AC-comment-likes-014")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    status, _body = api.delete(_comment_path(scene["slug"], scene["id"]), token=scene["ali_token"])
    assert status == 204  # AC-comment-likes-014/1
    assert scene["id"] not in [comment["id"] for comment in _comments(api, scene["slug"])]  # AC-comment-likes-014/2


def test_deleted_account_likes_are_removed(api, record_property):
    record_property("wi", "AC-comment-likes-015")
    scene = _scene(api)
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    # Kontrol adımı: beğeni sayılmadan "sayı 0" satırı boş yere geçerdi.
    assert _listed_count(api, scene["slug"], scene["id"]) == 1, "ön koşul: beğeni sayılmadı"
    status, body = api.call("DELETE", "/api/user", {"user": {"password": PASSWORD}}, scene["veli_token"])
    assert status == 204, f"ön koşul: hesap silinemedi ({status}, {body})"
    assert _listed_count(api, scene["slug"], scene["id"]) == 0  # AC-comment-likes-015/1


# Yorum kartında beğeni düğmesi


def test_like_from_page(page, api, record_property):
    record_property("wi", "AC-comment-likes-016")
    scene = _scene(api, "beğenilecek yorum")
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "beğenilecek yorum")
    button = card.locator(".comment-like")
    expect(_button(card, "Yorumu beğen (0)")).to_be_visible()
    _mark_page(page)
    _click_and_wait(page, button, "POST")
    expect(button).to_have_accessible_name("Yorum beğenisini geri al (1)")  # AC-comment-likes-016/1
    assert _page_mark(page) == 1, "sayfa yenilendi"
    full = _favorite_heart(page, api, scene["veli_token"], favorited=True)
    expected = (full, "dolu", "1")
    seen = _eventually(page, lambda: _like_heart(page, button), lambda value: value == expected)
    assert seen == expected  # AC-comment-likes-016/2
    page.reload()
    expect(_button(card, "Yorum beğenisini geri al (1)")).to_be_visible()  # AC-comment-likes-016/3


def test_unlike_from_page(page, api, record_property):
    record_property("wi", "AC-comment-likes-017")
    scene = _scene(api, "beğenilmiş yorum")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "beğenilmiş yorum")
    button = card.locator(".comment-like")
    expect(_button(card, "Yorum beğenisini geri al (1)")).to_be_visible()
    _click_and_wait(page, button, "DELETE")
    expect(button).to_have_accessible_name("Yorumu beğen (0)")  # AC-comment-likes-017/1
    empty = _favorite_heart(page, api, scene["veli_token"], favorited=False)
    expected = (empty, "boş", "0")
    seen = _eventually(page, lambda: _like_heart(page, button), lambda value: value == expected)
    assert seen == expected  # AC-comment-likes-017/2


def test_visitor_like_goes_to_login(page, api, base_url, record_property):
    record_property("wi", "AC-comment-likes-018")
    scene = _scene(api, "bir kez beğenilen yorum")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    page.goto(f"/article/{scene['slug']}")
    _button(_card(page, "bir kez beğenilen yorum"), "Yorumu beğen (1)").click()
    expect(page).to_have_url(_url(base_url, "/login"))  # AC-comment-likes-018/1


def test_like_request_fails(page, api, record_property):
    record_property("wi", "AC-comment-likes-019")
    scene = _scene(api, "hata alacak yorum")
    page.route(LIKE_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    button = _button(_card(page, "hata alacak yorum"), "Yorumu beğen (0)")
    button.click()
    error = page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*İstek tamamlanamadı\s*$"))
    expect(error).to_be_visible()  # AC-comment-likes-019/1
    expect(button).to_be_visible()  # AC-comment-likes-019/2


# Kendi yorumunda beğeni sayısı


def test_own_comments_show_only_count(page, api, record_property):
    record_property("wi", "AC-comment-likes-020")
    scene = _scene(api, "beğenilen yorumum")
    _create_comment(api, scene["ali_token"], scene["slug"], "beğenilmeyen yorumum")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    _open_as(page, scene["ali"], scene["ali_token"], f"/article/{scene['slug']}")
    liked = _card(page, "beğenilen yorumum")
    other = _card(page, "beğenilmeyen yorumum")
    expect(liked).to_be_visible()
    expect(other).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(liked.locator(".comment-like-count")).to_have_text("1")  # AC-comment-likes-020/2
    expect(page.locator(f"{COMMENT_CARDS} .comment-like")).to_have_count(0)  # AC-comment-likes-020/1
    expect(other.locator(".comment-like-count")).to_have_count(0)  # AC-comment-likes-020/3


# Koyu temada yorum beğenisi


def test_dark_like_count_is_readable(page, api, record_property):
    record_property("wi", "AC-comment-likes-021")
    scene = _scene(api, "beğendiğim yorum")
    _create_comment(api, scene["ali_token"], scene["slug"], "beğenmediğim yorum")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    liked = _card(page, "beğendiğim yorum").locator(".comment-like")
    other = _card(page, "beğenmediğim yorum").locator(".comment-like")
    expect(liked).to_have_accessible_name("Yorum beğenisini geri al (1)")
    expect(other).to_have_accessible_name("Yorumu beğen (0)")
    page.mouse.move(0, 0)
    assert _low_contrast_texts(page, {"beğenilmiş": liked, "beğenilmemiş": other}) == []  # AC-comment-likes-021/1


# Beğenilmemiş düğmenin zemini

# Öğenin görünen zemini: ata zeminleri ve saydamlık dahil canvas'ta üst üste boyanır.
_BACKGROUND_JS = """
el => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha) => {
        context.globalAlpha = alpha;
        context.fillStyle = color;
        context.fillRect(0, 0, 1, 1);
    };
    const chain = [];
    for (let node = el; node; node = node.parentElement) chain.unshift(node);
    paint('#ffffff', 1);
    let opacity = 1;
    for (const node of chain) {
        const style = getComputedStyle(node);
        opacity *= Number(style.opacity);
        paint(style.backgroundColor, opacity);
    }
    return Array.from(context.getImageData(0, 0, 1, 1).data).slice(0, 3);
}
"""

# Odaktaki öğenin `outline` çerçevesi çiziliyor mu (stil, kalınlık ve saydam olmayan renk).
_HAS_OUTLINE_JS = """
el => {
    const style = getComputedStyle(el);
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    context.fillStyle = style.outlineColor;
    context.fillRect(0, 0, 1, 1);
    const alpha = context.getImageData(0, 0, 1, 1).data[3];
    return style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0 && alpha > 0;
}
"""

MAX_FILL_CONTRAST = 1.5
# Renk geçişlerinin bitmesi için bekleme (ms); erken okuma dolguyu henüz başlamadan ölçebilir.
SETTLE_MS = 1000


def _fill_contrast(page, card, button):
    """Geçişler bittikten sonra düğme zemininin kart alt bandına kontrast oranı."""
    page.wait_for_timeout(SETTLE_MS)
    footer = card.locator(".card-footer")
    return _contrast(button.evaluate(_BACKGROUND_JS), footer.evaluate(_BACKGROUND_JS))


def _unliked_button(page, scene, text):
    """`veli` olarak makaleyi açar -> (yorum kartı, beğenilmemiş düğme)."""
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, text)
    button = card.locator(".comment-like")
    expect(button).to_have_accessible_name("Yorumu beğen (0)")
    page.wait_for_load_state("networkidle")
    return card, button


def test_removed_like_is_not_filled_on_hover(page, api, record_property):
    record_property("wi", "AC-comment-likes-022")
    scene = _scene(api, "geri alınacak beğeni")
    _liked(api, scene["veli_token"], scene["slug"], scene["id"])
    _open_as(page, scene["veli"], scene["veli_token"], f"/article/{scene['slug']}")
    card = _card(page, "geri alınacak beğeni")
    button = card.locator(".comment-like")
    expect(button).to_have_accessible_name("Yorum beğenisini geri al (1)")
    page.wait_for_load_state("networkidle")
    _click_and_wait(page, button, "DELETE")
    expect(button).to_have_accessible_name("Yorumu beğen (0)")
    assert button.evaluate("el => el.matches(':hover')"), "ön koşul: imleç düğmenin üstünde değil"
    assert _fill_contrast(page, card, button) <= MAX_FILL_CONTRAST  # AC-comment-likes-022/1
    page.mouse.move(0, 0)
    assert _fill_contrast(page, card, button) <= MAX_FILL_CONTRAST  # AC-comment-likes-022/2


def test_dark_unliked_button_on_hover(page, api, record_property):
    record_property("wi", "AC-comment-likes-023")
    scene = _scene(api, "koyu temada yorum")
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")
    card, button = _unliked_button(page, scene, "koyu temada yorum")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    button.hover()
    assert _fill_contrast(page, card, button) <= MAX_FILL_CONTRAST  # AC-comment-likes-023/1
    assert _low_contrast_texts(page, {"sayı": button}) == []  # AC-comment-likes-023/2


def test_keyboard_focus_is_visible(page, api, record_property):
    record_property("wi", "AC-comment-likes-024")
    scene = _scene(api, "klavyeyle gelinecek yorum")
    card, button = _unliked_button(page, scene, "klavyeyle gelinecek yorum")
    for _ in range(100):
        page.keyboard.press("Tab")
        if button.evaluate("el => el === document.activeElement"):
            break
    assert button.evaluate("el => el === document.activeElement"), "ön koşul: `Tab` ile düğmeye gelinemedi"
    page.wait_for_timeout(SETTLE_MS)
    assert button.evaluate(_HAS_OUTLINE_JS)  # AC-comment-likes-024/1
    assert _fill_contrast(page, card, button) <= MAX_FILL_CONTRAST  # AC-comment-likes-024/2
