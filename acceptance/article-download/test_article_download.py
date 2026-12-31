"""article-download capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
İndirilen dosya tarayıcının `download` olayından okunur.
"""
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
DOWNLOAD_BUTTON = "İndir"
READ_BUTTON = "Yine de oku"


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api, prefix="jake"):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique(prefix)
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _create_article(api, token, **overrides):
    fields = {"title": _unique("Makale"), "description": _unique("aciklama"), "body": _unique("govde")}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _button(page):
    return page.get_by_role("button", name=DOWNLOAD_BUTTON, exact=True)


def _download(page):
    """Görünen `İndir` butonuna basar -> inen dosya."""
    button = _button(page)
    expect(button).to_be_visible()
    with page.expect_download() as download:
        button.click()
    return download.value


def _content(download):
    """İnen dosyanın UTF-8 metni; satır sonları olduğu gibi kalır."""
    return download.path().read_bytes().decode("utf-8")


# Yazıyı indirme


def test_visitor_downloads_article(page, api, base_url, record_property):
    record_property("wi", "AC-article-download-001")
    _, token = _register(api)
    article = _create_article(api, token, title="Şehirde Yürümek")
    path = f"/article/{article['slug']}"
    page.goto(path)
    download = _download(page)
    assert download.suggested_filename == f"{article['slug']}.md"  # AC-article-download-001/1
    expect(page).to_have_url(_url(base_url, path))  # AC-article-download-001/2


def test_author_downloads_own_draft(page, api, record_property):
    record_property("wi", "AC-article-download-002")
    username, token = _register(api, "yazar")
    text = _unique("taslak-govdesi")
    draft = _create_article(api, token, body=text, draft=True)
    _open_as(page, username, token, f"/article/{draft['slug']}")
    download = _download(page)
    assert download.suggested_filename == f"{draft['slug']}.md"  # AC-article-download-002/1
    assert text in _content(download)  # AC-article-download-002/2


def test_others_cannot_download_draft(page, api, record_property):
    record_property("wi", "AC-article-download-003")
    _, author_token = _register(api, "yazar")
    draft = _create_article(api, author_token, draft=True)
    other, other_token = _register(api, "okur")
    path = f"/article/{draft['slug']}"
    # None: oturumsuz ziyaretçi.
    for session in (None, (other, other_token)):
        if session is None:
            page.goto(path)
        else:
            _open_as(page, *session, path)
        not_found = page.locator(".not-found-page").get_by_text("Sayfa bulunamadı", exact=True)
        expect(not_found).to_be_visible()  # AC-article-download-003/1
        expect(_button(page)).to_have_count(0)  # AC-article-download-003/2


def test_button_is_not_printed(page, api, record_property):
    record_property("wi", "AC-article-download-004")
    _, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/article/{article['slug']}")
    # Ön koşul: buton ekranda görünür; yoksa "görünmez" satırı boş yere geçerdi.
    expect(_button(page)).to_be_visible()
    page.emulate_media(media="print")
    expect(_button(page)).to_be_hidden()  # AC-article-download-004/1


# Dosyanın içeriği


def test_file_has_title_author_date_and_body(page, api, record_property):
    record_property("wi", "AC-article-download-005")
    username, token = _register(api, "yazar")
    title = _unique("Çığ öncesi İstanbul")
    source = "\n".join(
        [
            "## Ara başlık: ağaç gölgesi",
            "",
            "Bu paragrafta **kalın metin** ve [bir link](https://example.com/yol?a=1&b=2) var.",
            "",
            "```python",
            "def topla(a, b):",
            "    return a + b",
            "```",
            "",
            "Türkçe harfler: ç ğ ı İ ö ş ü Ç Ğ Ö Ş Ü",
        ]
    )
    article = _create_article(api, token, title=title, body=source)
    assert article["body"] == source, f"ön koşul: gövde olduğu gibi saklanmadı ({article['body']!r})"
    page.goto(f"/article/{article['slug']}")
    date_line = page.locator(".article-page .article-meta .date").first
    expect(date_line).to_be_visible()
    date = date_line.text_content().strip()
    expected = f"# {title}\n\n- Yazar: {username}\n- Tarih: {date}\n\n{source}\n"
    assert _content(_download(page)) == expected  # AC-article-download-005/1


# İçerik uyarılı yazının indirilmesi


def test_no_button_before_warning_is_accepted(page, api, record_property):
    record_property("wi", "AC-article-download-006")
    _, token = _register(api, "yazar")
    article = _create_article(api, token, contentWarning=_unique("uyari"))
    page.goto(f"/article/{article['slug']}")
    expect(page.get_by_role("button", name=READ_BUTTON, exact=True)).to_be_visible()
    expect(_button(page)).to_have_count(0)  # AC-article-download-006/1


def test_warning_is_written_to_file(page, api, record_property):
    record_property("wi", "AC-article-download-007")
    _, token = _register(api, "yazar")
    warning = _unique("uyari")
    article = _create_article(api, token, contentWarning=warning)
    page.goto(f"/article/{article['slug']}")
    page.get_by_role("button", name=READ_BUTTON, exact=True).click()
    expect(page.locator(".article-content").get_by_text(article["body"])).to_be_visible()
    lines = _content(_download(page)).split("\n")
    dates = [number for number, line in enumerate(lines) if line.startswith("- Tarih:")]
    assert dates, f"dosyada `- Tarih:` satırı yok ({lines})"
    assert lines[dates[0] + 1] == f"- İçerik uyarısı: {warning}"  # AC-article-download-007/1
