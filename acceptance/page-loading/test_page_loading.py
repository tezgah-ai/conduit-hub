"""page-loading capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
JavaScript dosyalarının gecikmesi ve alınamaması tarayıcıda istekler yakalanarak taklit edilir.
"""
import re
import uuid
from urllib.parse import urlsplit

from playwright.sync_api import expect

PASSWORD = "jakejake"
BODY = "It takes a Jacobian"
JS_URL = re.compile(r"\.js(\?[^#]*)?$")
LOADING = "Yükleniyor…"
LOAD_ERROR = "Sayfa yüklenemedi"


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> (username, token)."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _published_article(api, **overrides):
    _, token = _register(api)
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": BODY}
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _card(page, article):
    return page.locator(".article-preview").filter(has_text=article["title"])


def _title(page, article):
    return page.locator(".article-page").get_by_text(article["title"], exact=True).first


def _nav_link(page, text):
    return page.locator(".navbar").get_by_role("link", name=text, exact=True)


def _login_button(page):
    """Giriş formunun butonu."""
    return page.get_by_role("button", name="Giriş Yap", exact=True)


def _settle(page):
    """Sayfanın yüklenmesi ve arkadan indirme bitene kadar bekler."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1000)


def _open_home(page):
    page.goto("/")
    expect(_nav_link(page, "Giriş Yap")).to_be_visible()
    _settle(page)


def _open_home_signed_in(page, api):
    username, token = _register(api)
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto("/")
    expect(page.locator(".navbar")).to_contain_text(username)
    _settle(page)


def _downloaded_scripts(page):
    """İndirilmesi biten JavaScript dosyalarının adreslerini biriktiren liste."""
    urls = []
    page.on("requestfinished", lambda request: urls.append(request.url) if JS_URL.search(request.url) else None)
    return urls


def _requested_scripts(page):
    """Çağrıldığı andan sonra istenen JavaScript dosyalarının adreslerini biriktiren liste."""
    urls = []
    page.on("request", lambda request: urls.append(request.url) if JS_URL.search(request.url) else None)
    return urls


class _ScriptGate:
    """JavaScript isteklerini geçirir (`pass`), bekletir (`hold`) ya da düşürür (`block`)."""

    def __init__(self, page):
        self.page = page
        self.mode = "pass"
        self.held = []
        self.blocked = []
        page.route(JS_URL, self._handle)

    def _handle(self, route):
        if self.mode == "hold":
            self.held.append(route)
        elif self.mode == "block":
            self.blocked.append(route.request.url)
            route.abort()
        else:
            route.continue_()

    def after_article_list(self, mode):
        """İlk makale listesi cevabından sonra istenen dosyalara `mode` uygulanır."""
        armed = []

        def on_response(response):
            if not armed and urlsplit(response.url).path == "/api/articles":
                armed.append(True)
                self.mode = mode

        self.page.on("response", on_response)

    def release(self):
        """Bekletilen dosyaları gönderir; sonraki istekler normal geçer."""
        self.mode = "pass"
        held, self.held = self.held, []
        for route in held:
            route.continue_()

    def fail_held(self):
        """Bekletilen dosyaları düşürür; sonraki istekler de düşürülür (JavaScript alınamaz kalır)."""
        self.mode = "block"
        held, self.held = self.held, []
        for route in held:
            route.abort()


def _click_card_while_disconnected(page, article):
    """Arkadan indirmesi başarısız olan ana sayfada bağlantıyı tümden koparır ve karta tıklar -> gate."""
    gate = _ScriptGate(page)
    gate.after_article_list("block")
    page.goto("/", wait_until="commit")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    assert gate.blocked, "ön koşul: makale listesinden sonra arkadan indirme denenmedi"
    page.context.set_offline(True)
    _card(page, article).locator(".preview-link").click()
    return gate


def _reconnect(page, gate):
    page.context.set_offline(False)
    gate.release()


def _leave_waiting_article_for_login(page, article):
    """Giriş sayfasını açar, ana sayfada kod bekletilirken karta tıklar ve giriş sayfasına döner -> gate.

    Giriş sayfası önce açıldığı için dönüşte yeni kod gerekmez.
    """
    page.goto("/login")
    expect(_login_button(page)).to_be_visible()
    _settle(page)
    gate = _ScriptGate(page)
    gate.mode = "hold"
    _nav_link(page, "Ana Sayfa").click()
    expect(_card(page, article)).to_be_visible()
    # Karta tıklamadan önce arkadan indirme istenmiş ve bekletiliyor olmalı (en çok 5 saniye beklenir).
    for _ in range(50):
        if gate.held:
            break
        page.wait_for_timeout(100)
    assert gate.held, "ön koşul: karta tıklamadan önce arkadan indirme istenmedi"
    _card(page, article).locator(".preview-link").click()
    expect(page.get_by_text(LOADING, exact=True).first).to_be_visible()
    _nav_link(page, "Giriş Yap").click()
    expect(_login_button(page)).to_be_visible()
    return gate


def _fail_login_page(page):
    """Ana sayfayı açar, JavaScript'i alınamaz yapar ve giriş linkine tıklar -> gate."""
    _open_home(page)
    gate = _ScriptGate(page)
    gate.mode = "block"
    _nav_link(page, "Giriş Yap").click()
    return gate


def test_article_opens_without_new_script(page, api, record_property):
    record_property("wi", "AC-page-loading-001")
    article = _published_article(api)
    page.goto("/")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    requested = _requested_scripts(page)
    _card(page, article).locator(".preview-link").click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-001/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-001/2
    _settle(page)
    assert requested == []  # AC-page-loading-001/3


def test_login_script_is_downloaded_on_open(page, record_property):
    record_property("wi", "AC-page-loading-002")
    downloaded = _downloaded_scripts(page)
    _open_home(page)
    before = set(downloaded)
    _nav_link(page, "Giriş Yap").click()
    expect(_login_button(page)).to_be_visible()  # AC-page-loading-002/1
    _settle(page)
    assert set(downloaded) - before  # AC-page-loading-002/2


def test_editor_script_is_downloaded_on_open(page, api, record_property):
    record_property("wi", "AC-page-loading-003")
    downloaded = _downloaded_scripts(page)
    _open_home_signed_in(page, api)
    before = set(downloaded)
    _nav_link(page, "Yeni Makale").click()
    expect(page.locator('input[name="title"]')).to_be_visible()  # AC-page-loading-003/1
    _settle(page)
    assert set(downloaded) - before  # AC-page-loading-003/2


def test_settings_script_is_downloaded_on_open(page, api, record_property):
    record_property("wi", "AC-page-loading-004")
    downloaded = _downloaded_scripts(page)
    _open_home_signed_in(page, api)
    before = set(downloaded)
    _nav_link(page, "Ayarlar").click()
    expect(page.get_by_role("button", name="Ayarları Kaydet")).to_be_visible()  # AC-page-loading-004/1
    _settle(page)
    assert set(downloaded) - before  # AC-page-loading-004/2


def test_article_address_opens_directly(page, api, record_property):
    record_property("wi", "AC-page-loading-005")
    article = _published_article(api)
    page.goto(f"/article/{article['slug']}")
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-005/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-005/2


def test_loading_text_while_waiting_for_script(page, record_property):
    record_property("wi", "AC-page-loading-006")
    _open_home(page)
    gate = _ScriptGate(page)
    gate.mode = "hold"
    _nav_link(page, "Giriş Yap").click()
    expect(page.get_by_text(LOADING, exact=True).first).to_be_visible()  # AC-page-loading-006/1
    expect(_nav_link(page, "Ana Sayfa")).to_be_visible()  # AC-page-loading-006/2
    gate.release()
    expect(_login_button(page)).to_be_visible()  # AC-page-loading-006/3


def test_error_when_script_cannot_be_loaded(page, record_property):
    record_property("wi", "AC-page-loading-007")
    _fail_login_page(page)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()  # AC-page-loading-007/1
    expect(page.get_by_role("button", name="Yeniden dene", exact=True)).to_be_visible()  # AC-page-loading-007/2
    expect(_nav_link(page, "Ana Sayfa")).to_be_visible()  # AC-page-loading-007/3


def test_retry_opens_page(page, record_property):
    record_property("wi", "AC-page-loading-008")
    gate = _fail_login_page(page)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()
    gate.release()
    page.get_by_role("button", name="Yeniden dene", exact=True).click()
    expect(_login_button(page)).to_be_visible()  # AC-page-loading-008/1


def test_home_is_reachable_after_error(page, api, record_property):
    record_property("wi", "AC-page-loading-009")
    article = _published_article(api)
    _fail_login_page(page)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()
    _nav_link(page, "Ana Sayfa").click()
    expect(_card(page, article)).to_be_visible()  # AC-page-loading-009/1
    expect(page.get_by_text(LOAD_ERROR)).to_have_count(0)  # AC-page-loading-009/2


def test_article_opens_from_tag_page_without_new_script(page, api, record_property):
    record_property("wi", "AC-page-loading-010")
    tag = _unique("etiket")
    article = _published_article(api, tagList=[tag])
    page.goto(f"/tag/{tag}")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    requested = _requested_scripts(page)
    _card(page, article).locator(".preview-link").click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-010/1
    _settle(page)
    assert requested == []  # AC-page-loading-010/2


def test_loading_text_when_clicked_before_download_ends(page, api, record_property):
    record_property("wi", "AC-page-loading-011")
    article = _published_article(api)
    gate = _ScriptGate(page)
    gate.after_article_list("hold")
    # Bekletilen dosyalar `load` olayını geciktirebileceği için yalnızca gezinmenin başlaması beklenir.
    page.goto("/", wait_until="commit")
    expect(_card(page, article)).to_be_visible()
    _card(page, article).locator(".preview-link").click()
    expect(page.get_by_text(LOADING, exact=True).first).to_be_visible()  # AC-page-loading-011/1
    gate.release()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-011/2


def test_failed_background_download_keeps_home(page, api, record_property):
    record_property("wi", "AC-page-loading-012")
    article = _published_article(api)
    gate = _ScriptGate(page)
    gate.after_article_list("block")
    page.goto("/", wait_until="commit")
    page.wait_for_timeout(3000)
    expect(_card(page, article)).to_be_visible()  # AC-page-loading-012/1
    expect(page.get_by_text(LOAD_ERROR)).to_have_count(0)  # AC-page-loading-012/2


def test_article_opens_after_connection_recovers(page, api, record_property):
    record_property("wi", "AC-page-loading-013")
    article = _published_article(api)
    gate = _ScriptGate(page)
    gate.after_article_list("block")
    page.goto("/", wait_until="commit")
    expect(_card(page, article)).to_be_visible()
    _settle(page)
    assert gate.blocked, "ön koşul: makale listesinden sonra arkadan indirme denenmedi"
    gate.release()
    _card(page, article).locator(".preview-link").click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-013/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-013/2


def test_error_when_card_clicked_while_disconnected(page, api, record_property):
    record_property("wi", "AC-page-loading-014")
    article = _published_article(api)
    _click_card_while_disconnected(page, article)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()  # AC-page-loading-014/1
    expect(page.get_by_role("button", name="Yeniden dene", exact=True)).to_be_visible()  # AC-page-loading-014/2
    expect(_nav_link(page, "Ana Sayfa")).to_be_visible()  # AC-page-loading-014/3


def test_retry_opens_article_after_reconnect(page, api, record_property):
    record_property("wi", "AC-page-loading-015")
    article = _published_article(api)
    gate = _click_card_while_disconnected(page, article)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()
    _reconnect(page, gate)
    page.get_by_role("button", name="Yeniden dene", exact=True).click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-015/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-015/2


def test_card_opens_article_after_reconnect(page, api, record_property):
    record_property("wi", "AC-page-loading-016")
    article = _published_article(api)
    gate = _click_card_while_disconnected(page, article)
    expect(page.get_by_text(LOAD_ERROR, exact=True)).to_be_visible()
    _reconnect(page, gate)
    _nav_link(page, "Ana Sayfa").click()
    _card(page, article).locator(".preview-link").click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-016/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-016/2


def test_left_article_download_failure_keeps_typed_text(page, api, record_property):
    record_property("wi", "AC-page-loading-017")
    article = _published_article(api)
    gate = _leave_waiting_article_for_login(page, article)
    typed = f"{_unique('jake')}@jake.jake"
    email = page.locator('input[name="email"]')
    email.fill(typed)
    gate.fail_held()
    page.wait_for_timeout(3000)
    _settle(page)
    expect(email).to_have_value(typed)  # AC-page-loading-017/1
    expect(page.get_by_text(LOAD_ERROR)).to_have_count(0)  # AC-page-loading-017/2


def test_article_opens_after_left_download_failure(page, api, record_property):
    record_property("wi", "AC-page-loading-018")
    article = _published_article(api)
    gate = _leave_waiting_article_for_login(page, article)
    gate.fail_held()
    page.wait_for_timeout(3000)
    _settle(page)
    gate.mode = "pass"  # GIVEN: JavaScript dosyaları artık alınabilir
    _nav_link(page, "Ana Sayfa").click()
    _card(page, article).locator(".preview-link").click()
    expect(_title(page, article)).to_be_visible()  # AC-page-loading-018/1
    expect(page.locator(".article-content")).to_contain_text(BODY)  # AC-page-loading-018/2
