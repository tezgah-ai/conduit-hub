"""blocking capability acceptance test'leri (black-box).

Her testte kullanıcılar ve makaleler benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
BLOCK_URL = re.compile(r"/api/profiles/[^/?]+/block$")
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}
PROFILE_NOT_FOUND = {"errors": {"profile": ["not found"]}}
PROFILE_BLOCKED = {"errors": {"profile": ["blocked"]}}
COMMENTS_BLOCKED = {"errors": {"comments": ["blocked"]}}
COMMENT_BLOCKED = {"errors": {"comment": ["blocked"]}}
COMMENT_CARDS = ".card:not(.comment-form)"
COMMENT_INPUT = 'textarea[placeholder="Yorum yazın..."]'
BLOCKED_MESSAGE = re.compile(r"^\s*Bu makaleye yorum yapamazsınız\s*$")
ANY_BLOCK_BUTTON = re.compile(r"^\W*Engelle:")
MIN_CONTRAST = 4.5

# Öğenin ve alt öğelerinin kendi metni olan her görünür parçası için görünen zemini (ata zeminleriyle
# birlikte, saydamlık dahil) ve metin rengini canvas'ta üst üste boyar.
_TEXT_COLORS_JS = """
elements => {
    const context = Object.assign(document.createElement('canvas'), { width: 1, height: 1 })
        .getContext('2d', { willReadFrequently: true });
    const paint = (color, alpha) => {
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
        paint('#ffffff', 1);
        let opacity = 1;
        for (const node of chain) {
            const style = getComputedStyle(node);
            opacity *= Number(style.opacity);
            paint(style.backgroundColor, opacity);
        }
        const background = pixel();
        paint(getComputedStyle(el).color, opacity);
        return { background, color: pixel() };
    });
}
"""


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


def _create_article(api, token):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "Makale gövdesi"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _block_path(username):
    return f"/api/profiles/{username}/block"


def _follow_path(username):
    return f"/api/profiles/{username}/follow"


def _comments_path(slug):
    return f"/api/articles/{slug}/comments"


def _block(api, token, username):
    """Ön koşul olarak engeller."""
    status, body = api.post(_block_path(username), token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _unblock(api, token, username):
    status, body = api.delete(_block_path(username), token=token)
    assert status == 200, f"ön koşul: engel kaldırılamadı ({status}, {body})"


def _follow(api, token, username):
    status, body = api.post(_follow_path(username), token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _post_comment(api, token, slug, text):
    return api.post(_comments_path(slug), {"comment": {"body": text}}, token=token)


def _comment(api, token, slug, text="It takes a Jacobian"):
    """Ön koşul olarak yorum yazar."""
    status, body = _post_comment(api, token, slug, text)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _profile(api, username, token=None):
    status, body = api.get(f"/api/profiles/{username}", token=token)
    assert status == 200, f"GET /api/profiles/{username} başarısız ({status}, {body})"
    return body["profile"]


def _notifications_count(api, token):
    status, body = api.get("/api/notifications", token=token)
    assert status == 200, f"GET /api/notifications başarısız ({status}, {body})"
    return body["notificationsCount"]


def _pair(api):
    """-> ((ali, ali token'ı), (veli, veli token'ı))."""
    return _register(api, "ali"), _register(api, "veli")


def _blocked_pair(api):
    """`ali`nin `veli`yi engellediği iki yeni kullanıcı."""
    (ali, ali_token), (veli, veli_token) = _pair(api)
    _block(api, ali_token, veli)
    return (ali, ali_token), (veli, veli_token)


# Tarayıcı yardımcıları


def _open_with_token(page, token, path):
    """Token'ı localStorage'a bir kez yazıp verilen adresi açar."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)


def _open_as(page, username, token, path):
    """Oturumlu kullanıcı olarak adresi açar ve oturum yüklenene kadar bekler."""
    _open_with_token(page, token, path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _named_button(page, label, username):
    # Düğmedeki ikon karakteri ada karışabilir.
    return page.get_by_role("button", name=re.compile(rf"{label}: {re.escape(username)}\s*$"))


def _block_button(page, username):
    return _named_button(page, "Engelle", username)


def _unblock_button(page, username):
    return _named_button(page, "Engeli kaldır", username)


def _follow_button(page, username):
    return _named_button(page, "Takip et", username)


def _unfollow_button(page, username):
    return _named_button(page, "Takibi bırak", username)


def _button(locator, name):
    return locator.get_by_role("button", name=name, exact=True)


def _blocked_error(page):
    return page.locator(".error-messages li").filter(has_text=BLOCKED_MESSAGE)


def _luminance(rgb):
    """WCAG göreli parlaklığı."""
    channels = [c / 255 for c in rgb]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(first, second):
    low, high = sorted((_luminance(first), _luminance(second)))
    return (high + 0.05) / (low + 0.05)


def _text_contrast(page, locator):
    """Öğedeki metnin en düşük kontrast oranı; renk geçişleri için eşiğe ulaşmasını en çok 5 sn bekler."""

    def read():
        items = locator.evaluate_all(_TEXT_COLORS_JS)
        return min((_contrast(item["color"], item["background"]) for item in items), default=0)

    value = read()
    for _ in range(50):
        if value >= MIN_CONTRAST:
            break
        page.wait_for_timeout(100)
        value = read()
    return value


# Kullanıcıyı engelleme ve engeli kaldırma


def test_block_user(api, record_property):
    record_property("wi", "AC-blocking-001")
    (_, ali_token), (veli, _) = _pair(api)
    status, body = api.post(_block_path(veli), token=ali_token)
    assert status == 200  # AC-blocking-001/1
    assert body["profile"]["username"] == veli  # AC-blocking-001/2
    assert body["profile"].get("blocking") is True  # AC-blocking-001/3
    assert _profile(api, veli, ali_token).get("blocking") is True  # AC-blocking-001/4


def test_unblock_user(api, record_property):
    record_property("wi", "AC-blocking-002")
    (_, ali_token), (veli, veli_token) = _blocked_pair(api)
    article = _create_article(api, ali_token)
    status, body = api.delete(_block_path(veli), token=ali_token)
    assert status == 200  # AC-blocking-002/1
    assert body["profile"].get("blocking") is False  # AC-blocking-002/2
    comment_status, _body = _post_comment(api, veli_token, article["slug"], "merhaba")
    assert comment_status == 201  # AC-blocking-002/3


def test_repeated_block_and_unblock(api, record_property):
    record_property("wi", "AC-blocking-003")
    (_, ali_token), (veli, _) = _pair(api)
    path = _block_path(veli)
    responses = [
        api.post(path, token=ali_token),
        api.post(path, token=ali_token),
        api.delete(path, token=ali_token),
        api.delete(path, token=ali_token),
    ]
    assert [status for status, _ in responses] == [200] * 4  # AC-blocking-003/1
    assert [body["profile"].get("blocking") for _, body in responses] == [True, True, False, False]  # AC-blocking-003/2


def test_block_self(api, record_property):
    record_property("wi", "AC-blocking-004")
    ali, ali_token = _register(api, "ali")
    status, body = api.post(_block_path(ali), token=ali_token)
    assert status == 200  # AC-blocking-004/1
    assert body["profile"].get("blocking") is False  # AC-blocking-004/2


def test_block_is_not_visible_to_others(api, record_property):
    record_property("wi", "AC-blocking-005")
    (ali, _), (veli, veli_token) = _blocked_pair(api)
    responses = [
        api.get(f"/api/profiles/{ali}", token=veli_token),
        api.get(f"/api/profiles/{veli}"),
    ]
    assert [status for status, _ in responses] == [200, 200]  # AC-blocking-005/1
    assert [body["profile"].get("blocking") for _, body in responses] == [False, False]  # AC-blocking-005/2


# Engelleme isteği kontrolleri


def test_block_without_token(api, record_property):
    record_property("wi", "AC-blocking-006")
    veli, _ = _register(api, "veli")
    responses = [api.post(_block_path(veli)), api.delete(_block_path(veli))]
    assert [status for status, _ in responses] == [401, 401]  # AC-blocking-006/1
    assert [body for _, body in responses] == [TOKEN_MISSING] * 2  # AC-blocking-006/2


def test_block_missing_user(api, record_property):
    record_property("wi", "AC-blocking-007")
    _, ali_token = _register(api, "ali")
    path = _block_path(_unique("nobody"))
    responses = [api.post(path, token=ali_token), api.delete(path, token=ali_token)]
    assert [status for status, _ in responses] == [404, 404]  # AC-blocking-007/1
    assert [body for _, body in responses] == [PROFILE_NOT_FOUND] * 2  # AC-blocking-007/2


# Engelin takiplere etkisi


def test_block_removes_follows(api, record_property):
    record_property("wi", "AC-blocking-008")
    (ali, ali_token), (veli, veli_token) = _pair(api)
    _follow(api, ali_token, veli)
    _follow(api, veli_token, ali)
    status, body = api.post(_block_path(veli), token=ali_token)
    assert status == 200, f"engellenemedi ({status}, {body})"
    assert body["profile"]["following"] is False  # AC-blocking-008/1
    seen_by_veli = _profile(api, ali, veli_token)
    assert seen_by_veli["following"] is False  # AC-blocking-008/2
    assert seen_by_veli["followersCount"] == 0  # AC-blocking-008/3
    assert _notifications_count(api, ali_token) == 0  # AC-blocking-008/4


def test_follow_while_blocked(api, record_property):
    record_property("wi", "AC-blocking-009")
    (ali, ali_token), (veli, veli_token) = _blocked_pair(api)
    responses = [
        api.post(_follow_path(ali), token=veli_token),
        api.post(_follow_path(veli), token=ali_token),
    ]
    assert [status for status, _ in responses] == [403, 403]  # AC-blocking-009/1
    assert [body for _, body in responses] == [PROFILE_BLOCKED] * 2  # AC-blocking-009/2
    assert _profile(api, ali)["followersCount"] == 0  # AC-blocking-009/3


def test_follow_after_unblock(api, record_property):
    record_property("wi", "AC-blocking-010")
    (ali, ali_token), (veli, veli_token) = _pair(api)
    _follow(api, veli_token, ali)
    _block(api, ali_token, veli)
    _unblock(api, ali_token, veli)
    assert _profile(api, ali, veli_token)["following"] is False  # AC-blocking-010/1
    status, _body = api.post(_follow_path(ali), token=veli_token)
    assert status == 200  # AC-blocking-010/2


# Engellenen kullanıcının yorumları


def test_blocked_user_cannot_comment(api, record_property):
    record_property("wi", "AC-blocking-011")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    _block(api, ali_token, veli)
    responses = [_post_comment(api, veli_token, article["slug"], text) for text in ("x", "")]
    assert [status for status, _ in responses] == [403, 403]  # AC-blocking-011/1
    assert [body for _, body in responses] == [COMMENTS_BLOCKED] * 2  # AC-blocking-011/2
    status, listed = api.get(_comments_path(article["slug"]))
    assert status == 200, f"yorumlar okunamadı ({status}, {listed})"
    assert listed["comments"] == []  # AC-blocking-011/3
    assert _notifications_count(api, ali_token) == 0  # AC-blocking-011/4


def test_blocked_user_cannot_edit_but_can_delete(api, record_property):
    record_property("wi", "AC-blocking-012")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    comment = _comment(api, veli_token, article["slug"], "eski metin")
    _block(api, ali_token, veli)
    path = f"{_comments_path(article['slug'])}/{comment['id']}"
    edited = api.put(path, {"comment": {"body": "yeni metin"}}, token=veli_token)
    assert edited == (403, COMMENT_BLOCKED)  # AC-blocking-012/1
    status, _body = api.delete(path, token=veli_token)
    assert status == 204  # AC-blocking-012/2


def test_old_comment_stays(api, record_property):
    record_property("wi", "AC-blocking-013")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    comment = _comment(api, veli_token, article["slug"], "eski yorum")
    _block(api, ali_token, veli)
    status, listed = api.get(_comments_path(article["slug"]))
    assert status == 200, f"yorumlar okunamadı ({status}, {listed})"
    bodies = {item["id"]: item["body"] for item in listed["comments"]}
    assert bodies.get(comment["id"]) == "eski yorum"  # AC-blocking-013/1


def test_block_does_not_cover_other_comments(api, record_property):
    record_property("wi", "AC-blocking-014")
    (_, ali_token), (_, veli_token) = _blocked_pair(api)
    _, third_token = _register(api)
    veli_article = _create_article(api, veli_token)
    third_article = _create_article(api, third_token)
    responses = [
        _post_comment(api, veli_token, third_article["slug"], "merhaba"),
        _post_comment(api, ali_token, veli_article["slug"], "merhaba"),
    ]
    assert [status for status, _ in responses] == [201, 201]  # AC-blocking-014/1


# Engellenen kullanıcının bildirim üretmemesi


def test_blocked_user_favorite_creates_no_notification(api, record_property):
    record_property("wi", "AC-blocking-015")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    _block(api, ali_token, veli)
    status, body = api.post(f"/api/articles/{article['slug']}/favorite", token=veli_token)
    assert status == 200, f"favorilenemedi ({status}, {body})"
    assert body["article"]["favorited"] is True  # AC-blocking-015/1
    assert _notifications_count(api, ali_token) == 0  # AC-blocking-015/2


def test_blocked_user_mention_creates_no_notification(api, record_property):
    record_property("wi", "AC-blocking-016")
    (ali, ali_token), (_, veli_token) = _blocked_pair(api)
    _, third_token = _register(api)
    article = _create_article(api, third_token)
    status, _body = _post_comment(api, veli_token, article["slug"], f"@{ali}")
    assert status == 201  # AC-blocking-016/1
    assert _notifications_count(api, ali_token) == 0  # AC-blocking-016/2


def test_old_notification_stays(api, record_property):
    record_property("wi", "AC-blocking-017")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    _comment(api, veli_token, article["slug"])
    _block(api, ali_token, veli)
    assert _notifications_count(api, ali_token) == 1  # AC-blocking-017/1


# Profil sayfasında engelleme düğmesi


def test_block_from_profile(page, api, record_property):
    record_property("wi", "AC-blocking-018")
    (ali, ali_token), (veli, _) = _pair(api)
    _follow(api, ali_token, veli)
    _open_as(page, ali, ali_token, f"/profile/{veli}")
    followers = page.locator(".followers-count")
    # Ön koşul: düğmeye basmadan önce sayfa tek takipçiyi gösterir.
    expect(followers).to_contain_text("Takipçi: 1")
    button = _block_button(page, veli)
    expect(button).to_be_visible()
    page.evaluate("() => { window.__noReload = 1 }")
    button.click()
    expect(_unblock_button(page, veli)).to_be_visible()  # AC-blocking-018/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"
    either_follow_button = _follow_button(page, veli).or_(_unfollow_button(page, veli))
    expect(either_follow_button).to_have_count(0)  # AC-blocking-018/2
    expect(followers).to_contain_text("Takipçi: 0")  # AC-blocking-018/3
    page.reload()
    expect(_unblock_button(page, veli)).to_be_visible()  # AC-blocking-018/4


def test_unblock_from_profile(page, api, record_property):
    record_property("wi", "AC-blocking-019")
    (ali, ali_token), (veli, _) = _blocked_pair(api)
    _open_as(page, ali, ali_token, f"/profile/{veli}")
    button = _unblock_button(page, veli)
    expect(button).to_be_visible()
    button.click()
    expect(_block_button(page, veli)).to_be_visible()  # AC-blocking-019/1
    expect(_follow_button(page, veli)).to_be_visible()  # AC-blocking-019/2


def test_block_button_is_hidden_on_own_profile_and_for_visitor(page, api, record_property):
    record_property("wi", "AC-blocking-020")
    (ali, ali_token), (veli, _) = _pair(api)
    any_block_button = page.get_by_role("button", name=ANY_BLOCK_BUTTON)
    # Kontrol adımı: düğme hiç yokken de "bulunmaz"; önce başkasının profilinde göründüğü doğrulanır.
    _open_as(page, ali, ali_token, f"/profile/{veli}")
    expect(_block_button(page, veli)).to_be_visible()

    page.goto(f"/profile/{ali}")
    expect(page.get_by_role("link", name="Profil Ayarlarını Düzenle")).to_be_visible()
    page.wait_for_load_state("networkidle")
    own_count = any_block_button.count()

    page.evaluate("() => localStorage.removeItem('jwtToken')")
    page.goto(f"/profile/{veli}")
    expect(page.locator(".navbar")).to_contain_text("Giriş Yap")
    expect(_follow_button(page, veli)).to_be_visible()
    page.wait_for_load_state("networkidle")
    visitor_count = any_block_button.count()

    assert [own_count, visitor_count] == [0, 0]  # AC-blocking-020/1


def test_block_request_fails(page, api, record_property):
    record_property("wi", "AC-blocking-021")
    (ali, ali_token), (veli, _) = _pair(api)
    page.route(BLOCK_URL, lambda route: route.fulfill(status=500, body="error"))
    _open_as(page, ali, ali_token, f"/profile/{veli}")
    button = _block_button(page, veli)
    expect(button).to_be_visible()
    button.click()
    expect(page.get_by_text("İstek tamamlanamadı").first).to_be_visible()  # AC-blocking-021/1
    expect(_block_button(page, veli)).to_be_visible()  # AC-blocking-021/2


# Koyu temada engelleme düğmesi


def test_block_buttons_are_readable_in_dark_theme(page, api, record_property):
    record_property("wi", "AC-blocking-024")
    (ali, ali_token), (veli, _) = _blocked_pair(api)
    ayse, _ = _register(api, "ayse")
    page.goto("/")
    page.evaluate("() => localStorage.setItem('theme', 'dark')")

    _open_as(page, ali, ali_token, f"/profile/{veli}")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    unblock = _unblock_button(page, veli)
    expect(unblock).to_be_visible()
    assert _text_contrast(page, unblock) >= MIN_CONTRAST  # AC-blocking-024/1

    page.goto(f"/profile/{ayse}")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    block = _block_button(page, ayse)
    expect(block).to_be_visible()
    assert _text_contrast(page, block) >= MIN_CONTRAST  # AC-blocking-024/2


# Engellenen kullanıcıya yorum hatası


def test_blocked_comment_shows_error_on_page(page, api, record_property):
    record_property("wi", "AC-blocking-022")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    _block(api, ali_token, veli)
    _open_as(page, veli, veli_token, f"/article/{article['slug']}")
    comment_input = page.locator(COMMENT_INPUT)
    comment_input.fill("merhaba")
    page.get_by_role("button", name="Yorum Gönder").click()
    expect(_blocked_error(page)).to_be_visible()  # AC-blocking-022/1
    expect(comment_input).to_have_value("merhaba")  # AC-blocking-022/2


def test_blocked_edit_shows_error_on_page(page, api, record_property):
    record_property("wi", "AC-blocking-023")
    (_, ali_token), (veli, veli_token) = _pair(api)
    article = _create_article(api, ali_token)
    _comment(api, veli_token, article["slug"], "eski")
    _block(api, ali_token, veli)
    _open_as(page, veli, veli_token, f"/article/{article['slug']}")
    card = page.locator(COMMENT_CARDS)
    _button(card, "Düzenle").click()
    textarea = card.locator("textarea")
    textarea.fill("yeni")
    _button(card, "Kaydet").click()
    expect(_blocked_error(page)).to_be_visible()  # AC-blocking-023/1
    expect(textarea).to_have_value("yeni")  # AC-blocking-023/2
