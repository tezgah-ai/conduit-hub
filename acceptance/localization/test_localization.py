"""localization capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
RESET_LINK_ERROR = "Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş"
FIXED_CREATED_AT = "2026-01-15T12:00:00Z"


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _create_comment(api, token, slug, text="It takes a Jacobian"):
    status, body = api.post(f"/api/articles/{slug}/comments", {"comment": {"body": text}}, token=token)
    assert status == 201, f"ön koşul: yorum oluşturulamadı ({status}, {body})"
    return body["comment"]


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _exact(text):
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


def _errors(page):
    return page.locator(".error-messages li")


def _comment_cards(page):
    return page.locator(".card:not(.comment-form)")


# Türkçe sayfa dili ve sabit metinler


def test_page_language(page, record_property):
    record_property("wi", "AC-localization-001")
    page.goto("/")
    expect(page.locator("html")).to_have_attribute("lang", "tr")  # AC-localization-001/1


def test_home_page_texts(page, api, record_property):
    record_property("wi", "AC-localization-002")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto("/")
    expect(page.locator(".banner")).to_contain_text("Bilginizi paylaşabileceğiniz bir yer.")  # AC-localization-002/1
    expect(page.locator(".sidebar")).to_contain_text("Popüler Etiketler")  # AC-localization-002/2
    card = page.locator(".article-preview").filter(has_text=article["title"])
    expect(card.get_by_text("Devamını oku...")).to_be_visible()  # AC-localization-002/3


def test_empty_article_list(page, record_property):
    record_property("wi", "AC-localization-003")
    page.goto(f"/tag/{_unique('no-tag')}")
    expect(page.locator(".empty-feed-message")).to_have_text("Henüz makale yok.")  # AC-localization-003/1


def test_register_page_texts(page, record_property):
    record_property("wi", "AC-localization-004")
    page.goto("/register")
    link = page.locator('a[href="/login"]').filter(has_text=_exact("Hesabınız var mı?"))
    expect(link).to_be_visible()  # AC-localization-004/1
    expect(page.locator('input[name="username"]')).to_have_attribute("placeholder", "Kullanıcı adı")  # AC-localization-004/2
    expect(page.locator('input[name="email"]')).to_have_attribute("placeholder", "E-posta")  # AC-localization-004/3
    expect(page.locator('input[name="password"]')).to_have_attribute("placeholder", "Şifre")  # AC-localization-004/4


def test_login_page_link(page, record_property):
    record_property("wi", "AC-localization-005")
    page.goto("/login")
    link = page.locator('a[href="/register"]').filter(has_text=_exact("Hesabınız yok mu?"))
    expect(link).to_be_visible()  # AC-localization-005/1


def test_editor_fields(page, api, record_property):
    record_property("wi", "AC-localization-006")
    username, token = _register(api)
    _open_as(page, username, token, "/editor")
    title = page.locator('input[name="title"]')
    expect(title).to_have_attribute("placeholder", "Makale başlığı")  # AC-localization-006/1
    description = page.locator('input[name="description"]')
    expect(description).to_have_attribute("placeholder", "Makale ne hakkında?")  # AC-localization-006/2
    body = page.locator('textarea[name="body"]')
    expect(body).to_have_attribute("placeholder", "Makalenizi yazın (Markdown)")  # AC-localization-006/3
    expect(page.locator('input[name="publishAt"]')).to_have_attribute("aria-label", "Yayın zamanı")  # AC-localization-006/4


def test_settings_page_texts(page, api, record_property):
    record_property("wi", "AC-localization-007")
    username, token = _register(api)
    _open_as(page, username, token, "/settings")
    expect(page.locator("h1")).to_have_text("Ayarlarınız")  # AC-localization-007/1
    image = page.locator('input[name="image"]')
    expect(image).to_have_attribute("placeholder", "Profil resmi adresi (URL)")  # AC-localization-007/2
    name = page.locator('input[name="username"]')
    expect(name).to_have_attribute("placeholder", "Kullanıcı adı")  # AC-localization-007/3
    bio = page.locator('textarea[name="bio"]')
    expect(bio).to_have_attribute("placeholder", "Kısaca kendinizden bahsedin")  # AC-localization-007/4
    expect(page.locator('input[name="email"]')).to_have_attribute("placeholder", "E-posta")  # AC-localization-007/5
    expect(page.locator('input[name="password"]')).to_have_attribute("placeholder", "Yeni şifre")  # AC-localization-007/6
    current = page.locator('input[name="currentPassword"]')
    expect(current).to_have_attribute("placeholder", "Mevcut şifre")  # AC-localization-007/7
    warning = (
        "Hesabınızı silmek kalıcıdır ve geri alınamaz. "
        "Makaleleriniz (taslaklar dahil) ve yorumlarınız da silinir."
    )
    expect(page.get_by_text(warning)).to_be_visible()  # AC-localization-007/8


def test_visitor_comment_call(page, api, record_property):
    record_property("wi", "AC-localization-008")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    sentence = page.get_by_text("Yorum eklemek için giriş yapın ya da kayıt olun.")
    expect(sentence).to_be_visible()  # AC-localization-008/1
    article_page = page.locator(".article-page")
    login = article_page.get_by_role("link", name="giriş yapın", exact=True)
    expect(login).to_have_attribute("href", "/login")  # AC-localization-008/2
    register = article_page.get_by_role("link", name="kayıt olun", exact=True)
    expect(register).to_have_attribute("href", "/register")  # AC-localization-008/3


def test_comment_accessible_names(page, api, record_property):
    record_property("wi", "AC-localization-009")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _create_comment(api, token, article["slug"])
    _open_as(page, username, token, f"/article/{article['slug']}")
    card = _comment_cards(page)
    card.get_by_role("button", name="Düzenle", exact=True).click()
    expect(card.locator("textarea")).to_have_attribute("aria-label", "Yorumu düzenle")  # AC-localization-009/1
    expect(card.locator(".ion-trash-a")).to_have_attribute("aria-label", "Yorumu sil")  # AC-localization-009/2


def test_empty_notifications_text(page, api, record_property):
    record_property("wi", "AC-localization-010")
    username, token = _register(api)
    _open_as(page, username, token, "/notifications")
    expect(page.locator("h1")).to_have_text("Bildirimler")  # AC-localization-010/1
    expect(page.locator(".empty-notifications-message")).to_have_text("Henüz bildirim yok.")  # AC-localization-010/2


def test_search_input_texts(page, record_property):
    record_property("wi", "AC-localization-016")
    page.goto("/")
    search = page.locator('input[name="q"]')
    expect(search).to_have_attribute("placeholder", "Makale ara")  # AC-localization-016/1
    expect(search).to_have_attribute("aria-label", "Makale ara")  # AC-localization-016/2


def test_password_reset_page_texts(page, record_property):
    record_property("wi", "AC-localization-017")
    page.goto("/forgot-password")
    expect(page.locator("h1")).to_have_text("Şifremi unuttum")  # AC-localization-017/1
    expect(page.locator('input[name="email"]')).to_have_attribute("placeholder", "E-posta")  # AC-localization-017/2
    page.goto("/reset-password?token=abc")
    expect(page.locator("h1")).to_have_text("Şifre yenileme")  # AC-localization-017/3
    expect(page.locator('input[name="password"]')).to_have_attribute("placeholder", "Yeni şifre")  # AC-localization-017/4


def test_reset_address_without_token(page, record_property):
    record_property("wi", "AC-localization-018")
    page.goto("/reset-password")
    page.locator('input[name="password"]').fill("newpassword")
    page.get_by_role("button", name="Şifreyi yenile").click()
    expect(_errors(page).filter(has_text=_exact(RESET_LINK_ERROR))).to_be_visible()  # AC-localization-018/1


# Türkçe tarih biçimi


def test_article_and_comment_dates(page, api, record_property):
    record_property("wi", "AC-localization-011")
    _, token = _register(api)
    slug = _create_article(api, token)["slug"]
    _create_comment(api, token, slug)

    def fix_article_date(route):
        response = route.fetch()
        data = response.json()
        data["article"]["createdAt"] = FIXED_CREATED_AT
        route.fulfill(response=response, json=data)

    def fix_comment_date(route):
        response = route.fetch()
        data = response.json()
        for comment in data["comments"]:
            comment["createdAt"] = FIXED_CREATED_AT
        route.fulfill(response=response, json=data)

    page.route(re.compile(rf"/api/articles/{re.escape(slug)}(\?.*)?$"), fix_article_date)
    page.route(re.compile(rf"/api/articles/{re.escape(slug)}/comments(\?.*)?$"), fix_comment_date)
    page.goto(f"/article/{slug}")
    article_date = page.locator(".article-page .article-meta .date").first
    expect(article_date).to_have_text("15 Ocak 2026")  # AC-localization-011/1
    comment_date = _comment_cards(page).get_by_text("15 Ocak 2026", exact=True)
    expect(comment_date).to_be_visible()  # AC-localization-011/2


# Türkçe hata mesajları


def test_invalid_and_long_fields(page, record_property):
    record_property("wi", "AC-localization-012")
    page.goto("/register")
    page.locator('input[name="username"]').fill("a" * 101)
    page.locator('input[name="email"]').fill("not-an-email")
    page.locator('input[name="password"]').fill(PASSWORD)
    page.get_by_role("button", name="Kayıt Ol", exact=True).click()
    too_long = _errors(page).filter(has_text=_exact("Kullanıcı adı en fazla 100 karakter olabilir"))
    expect(too_long).to_be_visible()  # AC-localization-012/1
    expect(_errors(page).filter(has_text=_exact("E-posta geçersiz"))).to_be_visible()  # AC-localization-012/2


def test_forbidden_error(page, api, record_property):
    record_property("wi", "AC-localization-013")
    username, token = _register(api)
    slug = _create_article(api, token)["slug"]

    def forbid_delete(route):
        if route.request.method == "DELETE":
            route.fulfill(status=403, json={"errors": {"article": ["forbidden"]}})
        else:
            route.continue_()

    page.route(re.compile(rf"/api/articles/{re.escape(slug)}$"), forbid_delete)
    _open_as(page, username, token, f"/article/{slug}")
    page.get_by_role("button", name="Diğer işlemler").click()
    page.get_by_role("button", name="Makaleyi Sil").first.click()
    page.get_by_role("dialog").get_by_role("button", name="Makaleyi Sil").click()
    error =_errors(page).filter(has_text=_exact("Bu makale için yetkiniz yok"))
    expect(error).to_be_visible()  # AC-localization-013/1


def test_unknown_error(page, api, record_property):
    record_property("wi", "AC-localization-014")
    _, author_token = _register(api)
    slug = _create_article(api, author_token)["slug"]
    username, token = _register(api)

    def reject_comment(route):
        if route.request.method == "POST":
            route.fulfill(status=422, json={"errors": {"body": ["something unexpected"]}})
        else:
            route.continue_()

    page.route(re.compile(rf"/api/articles/{re.escape(slug)}/comments$"), reject_comment)
    _open_as(page, username, token, f"/article/{slug}")
    page.locator(".comment-form textarea").fill("Harika yazı")
    page.get_by_role("button", name="Yorum Gönder").click()
    expect(_errors(page).filter(has_text=_exact("İstek tamamlanamadı"))).to_be_visible()  # AC-localization-014/1
    expect(page.get_by_text("something unexpected")).to_have_count(0)  # AC-localization-014/2


# Kullanıcı içeriği çevrilmez


def test_english_content_is_kept(page, api, record_property):
    record_property("wi", "AC-localization-015")
    _, token = _register(api)
    article = _create_article(api, token, title="Sign in", tagList=["Settings"])
    page.goto(f"/article/{article['slug']}")
    article_page = page.locator(".article-page")
    expect(article_page.locator("h1")).to_have_text("Sign in")  # AC-localization-015/1
    tag = article_page.locator(".tag-list").get_by_text("Settings", exact=True)
    expect(tag).to_be_visible()  # AC-localization-015/2
