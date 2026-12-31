"""opml capability acceptance test'leri (black-box).

Kullanıcılar her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
`api` fixture'ı yalnızca JSON gövde döndürdüğü için XML cevabı ve header'lar aynı adresten ham olarak okunur.
"""
import re
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import expect

OPML_PATH = "/api/user/following/opml"
FILE_NAME = "conduit-takip-ettiklerim.opml"
BUTTON_NAME = "Takip Listesini İndir (OPML)"
EMPTY_MESSAGE = "Henüz kimseyi takip etmiyorsunuz."
INVALID_TOKEN = "abc.def.ghi"
TOKEN_INVALID = {"errors": {"token": ["is invalid"]}}
TOKEN_MISSING = {"errors": {"token": ["is missing"]}}


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, username=None):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = username or _unique("jake")
    user = {"username": username, "email": f"{_unique('jake')}@jake.jake", "password": _unique("sifre")}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    assert body["user"]["username"] == username, f"ön koşul: kullanıcı adı değişti ({body})"
    return username, body["user"]["token"]


def _create_article(api, token):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": "It takes a Jacobian"}
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{quote(username, safe='')}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"
    assert body["profile"]["following"] is True, f"ön koşul: takip kaydedilmedi ({body})"


def _unfollow(api, token, username):
    status, body = api.delete(f"/api/profiles/{quote(username, safe='')}/follow", token=token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"
    assert body["profile"]["following"] is False, f"ön koşul: takip sürüyor ({body})"


def _mute(api, token, username):
    status, body = api.post(f"/api/profiles/{quote(username, safe='')}/mute", token=token)
    assert status == 200, f"ön koşul: yazar sessize alınamadı ({status}, {body})"
    assert body["profile"]["muted"] is True, f"ön koşul: sessize alma kaydedilmedi ({body})"


# OPML yardımcıları


def _fetch(url, token=None):
    """Tam adresi ister -> (status, header'lar, ham gövde)"""
    headers = {} if token is None else {"Authorization": f"Token {token}"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def _parse(raw):
    """Gövdenin kök öğesi; gövde geçerli XML değilse `None`."""
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        return None


def _is_opml(root):
    return root is not None and (root.tag, root.get("version")) == ("opml", "2.0")


def _outlines(api, token):
    """Ön koşul: OPML 200 ve geçerli XML döner -> bütün `outline` öğeleri."""
    status, _headers, raw = _fetch(api.base_url + OPML_PATH, token=token)
    assert status == 200, f"GET {OPML_PATH} başarısız ({status}, {raw[:200]!r})"
    root = _parse(raw)
    assert _is_opml(root), f"gövde geçerli OPML değil ({raw[:200]!r})"
    return list(root.iter("outline"))


def _feed_url(api, username):
    return f"{api.base_url}/api/rss/authors/{username}"


# Tarayıcı yardımcıları


def _open_settings(page, token, username):
    """Token'ı localStorage'a yazıp `/settings` sayfasını açar ve form dolana kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/settings")
    expect(page.locator('input[name="username"]')).to_have_value(username)


def _download_button(page):
    button = page.get_by_role("button", name=BUTTON_NAME, exact=True)
    expect(button).to_be_visible()
    return button


# Takip listesinin OPML çıktısı


def test_followed_authors_are_listed(api, record_property):
    record_property("wi", "AC-opml-001")
    writer, writer_token = _register(api, _unique("opml-a"))
    silent, _silent_token = _register(api, _unique("opml-b"))
    _create_article(api, writer_token)
    _reader, token = _register(api)
    # Takip sırası username sırasının tersidir.
    _follow(api, token, silent)
    _follow(api, token, writer)

    status, headers, raw = _fetch(api.base_url + OPML_PATH, token=token)

    assert status == 200  # AC-opml-001/1
    assert headers.get("Content-Type", "").startswith("text/x-opml")  # AC-opml-001/2
    root = _parse(raw)
    assert _is_opml(root)  # AC-opml-001/3
    outlines = root.findall("body/outline")
    assert [o.get("text") for o in outlines] == [writer, silent] and len(list(root.iter("outline"))) == 2  # AC-opml-001/4
    assert [(o.get("type"), o.get("text")) for o in outlines] == [("rss", writer), ("rss", silent)]  # AC-opml-001/5
    assert [o.get("xmlUrl") for o in outlines] == [_feed_url(api, writer), _feed_url(api, silent)]  # AC-opml-001/6
    assert [o.get("htmlUrl") for o in outlines] == [f"{api.base_url}/profile/{name}" for name in (writer, silent)]  # AC-opml-001/7


def test_username_with_special_characters(api, record_property):
    record_property("wi", "AC-opml-002")
    author, _author_token = _register(api, f'{_unique("ada")} ş/a&b"c<d')
    _reader, token = _register(api)
    _follow(api, token, author)

    outlines = _outlines(api, token)
    assert len(outlines) == 1, f"ön koşul: tek `outline` bekleniyordu ({len(outlines)})"
    status, _headers, raw = _fetch(outlines[0].get("xmlUrl"))

    assert outlines[0].get("text") == author  # AC-opml-002/1
    assert status == 200  # AC-opml-002/2
    feed = _parse(raw)
    assert feed is not None and feed.findtext("channel/title") == f"Conduit: {author}"  # AC-opml-002/3


def test_only_current_and_own_follows_are_listed(api, record_property):
    record_property("wi", "AC-opml-003")
    kept, _kept_token = _register(api)
    dropped, _dropped_token = _register(api)
    foreign, _foreign_token = _register(api)
    _reader, token = _register(api)
    _other, other_token = _register(api)
    _follow(api, token, kept)
    _follow(api, token, dropped)
    _unfollow(api, token, dropped)
    _follow(api, other_token, foreign)

    outlines = _outlines(api, token)

    assert [o.get("text") for o in outlines] == [kept]  # AC-opml-003/1


def test_no_followed_authors(api, record_property):
    record_property("wi", "AC-opml-004")
    _reader, token = _register(api)

    status, _headers, raw = _fetch(api.base_url + OPML_PATH, token=token)

    assert status == 200  # AC-opml-004/1
    root = _parse(raw)
    assert _is_opml(root) and root.find("body") is not None and list(root.iter("outline")) == []  # AC-opml-004/2


def test_missing_and_invalid_token(api, record_property):
    record_property("wi", "AC-opml-005")

    missing_status, missing_body = api.get(OPML_PATH)
    invalid_status, invalid_body = api.get(OPML_PATH, token=INVALID_TOKEN)

    assert [missing_status, invalid_status] == [401, 401]  # AC-opml-005/1
    assert missing_body == TOKEN_MISSING  # AC-opml-005/2
    assert invalid_body == TOKEN_INVALID  # AC-opml-005/3


def test_muted_followed_author_stays_listed(api, record_property):
    record_property("wi", "AC-opml-009")
    author, _author_token = _register(api)
    _reader, token = _register(api)
    _follow(api, token, author)
    _mute(api, token, author)

    status, _headers, raw = _fetch(api.base_url + OPML_PATH, token=token)

    assert status == 200  # AC-opml-009/1
    root = _parse(raw)
    assert _is_opml(root) and _feed_url(api, author) in [o.get("xmlUrl") for o in root.findall("body/outline")]  # AC-opml-009/2


# Ayarlar sayfasından OPML indirme


def test_download_from_settings(page, api, base_url, record_property):
    record_property("wi", "AC-opml-006")
    author, _author_token = _register(api)
    reader, token = _register(api)
    _follow(api, token, author)
    _open_settings(page, token, reader)
    button = _download_button(page)

    with page.expect_download() as info:
        button.click()
    download = info.value

    assert download.suggested_filename == FILE_NAME  # AC-opml-006/1
    root = _parse(Path(download.path()).read_bytes())
    assert root is not None and _feed_url(api, author) in [o.get("xmlUrl") for o in root.iter("outline")]  # AC-opml-006/2
    expect(page).to_have_url(base_url.rstrip("/") + "/settings")  # AC-opml-006/3


def test_no_download_without_followed_authors(page, api, record_property):
    record_property("wi", "AC-opml-007")
    reader, token = _register(api)
    _open_settings(page, token, reader)
    button = _download_button(page)
    downloads = []
    page.on("download", downloads.append)

    button.click()

    # Mesajdan önceki en yakın `h2` başlığı `Verileriniz` ise mesaj o bölümdedir.
    in_section = page.locator("xpath=//*[preceding::h2[1][normalize-space()='Verileriniz']]")
    expect(page.get_by_text(EMPTY_MESSAGE, exact=True).and_(in_section)).to_be_visible()  # AC-opml-007/1
    page.wait_for_timeout(1000)  # geç başlayan bir indirme de yakalansın
    assert downloads == []  # AC-opml-007/2


def test_download_failure(page, api, record_property):
    record_property("wi", "AC-opml-008")
    reader, token = _register(api)
    page.route(f"**{OPML_PATH}", lambda route: route.fulfill(status=500, body="error"))
    _open_settings(page, token, reader)
    button = _download_button(page)
    downloads = []
    page.on("download", downloads.append)

    button.click()

    error = page.locator(".error-messages li").filter(has_text=re.compile(r"^\s*İstek tamamlanamadı\s*$"))
    expect(error).to_be_visible()  # AC-opml-008/1
    page.wait_for_timeout(1000)  # geç başlayan bir indirme de yakalansın
    assert downloads == []  # AC-opml-008/2
    expect(button).to_be_enabled()  # AC-opml-008/3
