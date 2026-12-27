"""avatars capability acceptance test'leri (black-box).

Kullanıcılar ve başlıklar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import base64
import re
import uuid
from urllib.parse import quote, unquote_to_bytes
from xml.etree import ElementTree

from playwright.sync_api import expect

PASSWORD = "jakejake"
SVG_DATA_URL = re.compile(r"^data:image/svg\+xml")


def _register(api, prefix="jake"):
    """`prefix` ile başlayan username'li, resmi olmayan yeni bir kullanıcı -> (username, token)."""
    suffix = uuid.uuid4().hex[:10]
    username = f"{prefix}-{suffix}"
    # E-posta username'den üretilmez: username özel karakter ya da emoji içerebilir.
    user = {"username": username, "email": f"avatar-{suffix}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    assert body["user"]["image"] is None, "ön koşul: kullanıcının resmi olmamalı"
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


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _open_profile(page, username):
    page.goto(f"/profile/{quote(username, safe='')}")


def _svg_text(img):
    """`img` öğesinin SVG data URL'indeki `<text>` metni; `src` bir SVG data URL olana kadar bekler."""
    expect(img).to_have_attribute("src", SVG_DATA_URL)
    header, data = img.get_attribute("src").split(",", 1)
    raw = base64.b64decode(data) if header.endswith(";base64") else unquote_to_bytes(data)
    texts = [el for el in ElementTree.fromstring(raw).iter() if el.tag.rsplit("}", 1)[-1] == "text"]
    assert len(texts) == 1, f"SVG'de tek bir <text> öğesi bekleniyordu: {raw!r}"
    return "".join(texts[0].itertext()).strip()


def _natural_width(img):
    """Resmin yüklenmesi bitince (başarılı ya da başarısız) `naturalWidth` değeri."""
    expect(img).to_have_js_property("complete", True)
    return img.evaluate("el => el.naturalWidth")


def test_article_page_shows_author_initial(page, api, record_property):
    record_property("wi", "AC-avatars-001")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    avatar = page.locator(".article-meta img").first
    expect(avatar).to_have_attribute("src", SVG_DATA_URL)  # AC-avatars-001/1
    assert _svg_text(avatar) == "J"  # AC-avatars-001/2
    assert _natural_width(avatar) > 0  # AC-avatars-001/3


def test_navbar_and_comment_form_show_initial(page, api, record_property):
    record_property("wi", "AC-avatars-002")
    _, author_token = _register(api)
    article = _create_article(api, author_token)
    username, token = _register(api)
    _open_as(page, username, token, f"/article/{article['slug']}")
    assert _svg_text(page.locator(".navbar .user-pic")) == "J"  # AC-avatars-002/1
    assert _svg_text(page.locator(".comment-form .comment-author-img")) == "J"  # AC-avatars-002/2


def test_initial_uses_turkish_uppercase(page, api, record_property):
    record_property("wi", "AC-avatars-003")
    username, _ = _register(api, "ilker")
    _open_profile(page, username)
    assert _svg_text(page.locator(".user-img")) == "İ"  # AC-avatars-003/1


def test_special_character_initial(page, api, record_property):
    record_property("wi", "AC-avatars-004")
    username, _ = _register(api, "&")
    _open_profile(page, username)
    avatar = page.locator(".user-img")
    assert _svg_text(avatar) == "&"  # AC-avatars-004/1
    assert _natural_width(avatar) > 0  # AC-avatars-004/2


def test_emoji_initial(page, api, record_property):
    record_property("wi", "AC-avatars-005")
    username, _ = _register(api, "🚀")
    _open_profile(page, username)
    avatar = page.locator(".user-img")
    assert _svg_text(avatar) == "🚀"  # AC-avatars-005/1
    assert _natural_width(avatar) > 0  # AC-avatars-005/2


def test_user_with_image_keeps_it(page, api, record_property):
    record_property("wi", "AC-avatars-006")
    username, token = _register(api)
    image = f"https://example.com/{username}.png"
    status, body = api.put("/api/user", {"user": {"image": image}}, token=token)
    assert status == 200, f"ön koşul: image yazılamadı ({status}, {body})"
    _open_profile(page, username)
    expect(page.locator(".user-img")).to_have_attribute("src", image)  # AC-avatars-006/1


def test_sharp_s_initial_is_single_character(page, api, record_property):
    record_property("wi", "AC-avatars-007")
    username, _ = _register(api, "ß")
    _open_profile(page, username)
    assert _svg_text(page.locator(".user-img")) == "S"  # AC-avatars-007/1


def test_ligature_initial_is_single_character(page, api, record_property):
    record_property("wi", "AC-avatars-008")
    username, _ = _register(api, "\ufb01")  # U+FB01 "ﬁ" bitişik harfi
    _open_profile(page, username)
    assert _svg_text(page.locator(".user-img")) == "F"  # AC-avatars-008/1
