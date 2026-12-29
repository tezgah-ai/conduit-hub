"""common-followers capability acceptance test'leri (black-box).

Her testte kullanıcılar benzersiz üretilir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
INVALID_TOKEN = "abc.def.ghi"
PHONE = {"width": 360, "height": 740}
ROW = ".common-followers"
ROW_PREFIX = "Takip ettiklerinizden"

# Öğenin bütün satır parçaları ekranın yatay sınırları içinde mi?
_INSIDE_WIDTH_JS = """
el => [...el.getClientRects()].every(
    r => r.left >= -0.5 && r.right <= document.documentElement.clientWidth + 0.5)
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register_as(api, username):
    """Verilen adla kullanıcı kaydeder -> (username, token)."""
    user = {"username": username, "email": f"{username.lower()}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return username, body["user"]["token"]


def _register(api, prefix):
    return _register_as(api, _unique(prefix))


def _follow(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip edilemedi ({status}, {body})"


def _unfollow(api, token, username):
    status, body = api.delete(f"/api/profiles/{username}/follow", token=token)
    assert status == 200, f"ön koşul: takip bırakılamadı ({status}, {body})"


def _block(api, token, username):
    status, body = api.post(f"/api/profiles/{username}/block", token=token)
    assert status == 200, f"ön koşul: engellenemedi ({status}, {body})"


def _common_follower(api, ali_token, target, prefix="veli", username=None):
    """`ali`nin takip ettiği ve `target`i takip eden yeni kullanıcı -> (username, token)."""
    name, token = _register_as(api, username or _unique(prefix))
    _follow(api, ali_token, name)
    _follow(api, token, target)
    return name, token


def _get_profile(api, username, token=None):
    return api.get(f"/api/profiles/{username}", token=token)


def _common(body):
    """Profil cevabından -> (count, usernames); alan yoksa (None, None)."""
    common = ((body or {}).get("profile") or {}).get("commonFollowers") or {}
    return common.get("count"), common.get("usernames")


def _read_common(api, username, token):
    status, body = _get_profile(api, username, token)
    assert status == 200, f"GET /api/profiles/{username} başarısız ({status}, {body})"
    return _common(body)


# Tarayıcı yardımcıları


def _open_as(page, username, token, path):
    """Token'ı localStorage'a yazıp adresi açar ve oturum yüklenene kadar bekler."""
    page.goto("/")
    page.evaluate("token => localStorage.setItem('jwtToken', token)", token)
    page.goto(path)
    expect(page.locator(".navbar")).to_contain_text(username)


def _heading(page, username):
    return page.locator(".user-info").get_by_role("heading", name=username, exact=True)


def _row_count_after_load(page, username):
    """Açık profil sayfası yüklendikten sonra `.common-followers` öğesi sayısı."""
    expect(_heading(page, username)).to_be_visible()
    page.wait_for_load_state("networkidle")
    return page.locator(ROW).count()


def _row_text(count, names):
    return f"{ROW_PREFIX} {count} kişi takip ediyor: {', '.join(names)}"


def _named_button(page, label, username):
    # Düğmedeki ikon karakteri ada karışabilir.
    return page.get_by_role("button", name=re.compile(rf"{label}: {re.escape(username)}\s*$"))


# Profil cevabında ortak takipçiler


def test_common_followers_are_returned(api, record_property):
    record_property("wi", "AC-common-followers-001")
    _, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    veli, _ = _common_follower(api, ali_token, target, "veli")
    can, _ = _common_follower(api, ali_token, target, "can")
    _, oya_token = _register(api, "oya")
    _follow(api, oya_token, target)
    ece, _ = _register(api, "ece")
    _follow(api, ali_token, ece)

    status, body = _get_profile(api, target, ali_token)
    count, usernames = _common(body)
    assert status == 200  # AC-common-followers-001/1
    assert count == 2  # AC-common-followers-001/2
    assert usernames == [can, veli]  # AC-common-followers-001/3


def test_more_than_three_common_followers(api, record_property):
    record_property("wi", "AC-common-followers-002")
    _, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    # Kayıt ve takip sırası alfabetik sıranın tersidir.
    names = {
        prefix: _common_follower(api, ali_token, target, prefix)[0]
        for prefix in ("d", "c", "B", "a")
    }

    count, usernames = _read_common(api, target, ali_token)
    assert count == 4  # AC-common-followers-002/1
    assert usernames == [names["a"], names["B"], names["c"]]  # AC-common-followers-002/2


def test_no_common_follower(api, record_property):
    record_property("wi", "AC-common-followers-003")
    _, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    veli, _ = _register(api, "veli")
    _follow(api, ali_token, veli)
    _, other_token = _register(api, "oya")
    _follow(api, other_token, target)

    count, usernames = _read_common(api, target, ali_token)
    assert count == 0  # AC-common-followers-003/1
    assert usernames == []  # AC-common-followers-003/2


def test_without_or_with_invalid_token(api, record_property):
    record_property("wi", "AC-common-followers-004")
    target, _ = _register(api, "hedef")
    for prefix in ("veli", "can"):
        _, token = _register(api, prefix)
        _follow(api, token, target)

    responses = [_get_profile(api, target), _get_profile(api, target, INVALID_TOKEN)]
    assert [status for status, _ in responses] == [200, 200]  # AC-common-followers-004/1
    assert [_common(body) for _, body in responses] == [(0, [])] * 2  # AC-common-followers-004/2


def test_own_profile(api, record_property):
    record_property("wi", "AC-common-followers-005")
    ali, ali_token = _register(api, "ali")
    veli, veli_token = _register(api, "veli")
    _follow(api, ali_token, veli)
    _follow(api, veli_token, ali)

    count, usernames = _read_common(api, ali, ali_token)
    assert count == 0  # AC-common-followers-005/1
    assert usernames == []  # AC-common-followers-005/2


def test_unfollowed_is_not_counted(api, record_property):
    record_property("wi", "AC-common-followers-006")
    _, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    _, veli_token = _common_follower(api, ali_token, target)
    before, _names = _read_common(api, target, ali_token)
    assert before == 1, f"ön koşul: bırakmadan önce ortak takipçi sayılmalı ({before})"

    _unfollow(api, veli_token, target)
    count, _usernames = _read_common(api, target, ali_token)
    assert count == 0  # AC-common-followers-006/1


# Ortak takipçilerde engelleme


def test_block_between_viewer_and_follower(api, record_property):
    record_property("wi", "AC-common-followers-007")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    can, _ = _common_follower(api, ali_token, target, "can")
    _, ece_token = _common_follower(api, ali_token, target, "ece")
    veli, _ = _common_follower(api, ali_token, target, "veli")
    _block(api, ali_token, can)
    _block(api, ece_token, ali)

    count, usernames = _read_common(api, target, ali_token)
    assert count == 1  # AC-common-followers-007/1
    assert usernames == [veli]  # AC-common-followers-007/2


def test_block_between_profile_owner_and_follower(api, record_property):
    record_property("wi", "AC-common-followers-008")
    _, ali_token = _register(api, "ali")
    target, target_token = _register(api, "hedef")
    can, _ = _common_follower(api, ali_token, target, "can")
    _, ece_token = _common_follower(api, ali_token, target, "ece")
    veli, _ = _common_follower(api, ali_token, target, "veli")
    _block(api, target_token, can)
    _block(api, ece_token, target)

    count, usernames = _read_common(api, target, ali_token)
    assert count == 1  # AC-common-followers-008/1
    assert usernames == [veli]  # AC-common-followers-008/2


def test_block_between_viewer_and_profile_owner(api, record_property):
    record_property("wi", "AC-common-followers-009")
    ali, ali_token = _register(api, "ali")
    first, _ = _register(api, "birinci")
    second, second_token = _register(api, "ikinci")
    veli, veli_token = _register(api, "veli")
    _follow(api, ali_token, veli)
    _follow(api, veli_token, first)
    _follow(api, veli_token, second)
    _block(api, ali_token, first)
    _block(api, second_token, ali)

    results = [_read_common(api, name, ali_token) for name in (first, second)]
    assert [count for count, _ in results] == [0, 0]  # AC-common-followers-009/1
    assert [usernames for _, usernames in results] == [[], []]  # AC-common-followers-009/2


# Profil sayfasında ortak takipçiler


def test_count_and_names_are_shown(page, api, record_property):
    record_property("wi", "AC-common-followers-010")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    names = {
        prefix: _common_follower(api, ali_token, target, prefix)[0]
        for prefix in ("d", "c", "B", "a")
    }

    _open_as(page, ali, ali_token, f"/profile/{target}")
    row = page.locator(f".user-info {ROW}")
    expect(row).to_be_visible()
    shown = [names["a"], names["B"], names["c"]]
    expect(row).to_have_text(_row_text(4, shown), use_inner_text=True)  # AC-common-followers-010/1
    expect(row).not_to_contain_text(names["d"], use_inner_text=True)  # AC-common-followers-010/2


def test_clicking_name_opens_profile(page, api, record_property):
    record_property("wi", "AC-common-followers-011")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    veli, _ = _common_follower(api, ali_token, target)
    _open_as(page, ali, ali_token, f"/profile/{target}")
    link = page.locator(ROW).get_by_role("link", name=veli, exact=True)
    expect(link).to_be_visible()

    link.click()
    expect(page).to_have_url(re.compile(rf"/profile/{re.escape(veli)}$"))  # AC-common-followers-011/1
    expect(_heading(page, veli)).to_be_visible()  # AC-common-followers-011/2


def test_row_is_absent(page, api, record_property):
    record_property("wi", "AC-common-followers-012")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    veli, veli_token = _common_follower(api, ali_token, target)
    _follow(api, veli_token, ali)
    other, _ = _register(api, "diger")
    _, stranger_token = _register(api, "oya")
    _follow(api, stranger_token, other)

    page.goto(f"/profile/{target}")
    expect(page.locator(".navbar")).to_contain_text("Giriş Yap")
    visitor_count = _row_count_after_load(page, target)

    _open_as(page, ali, ali_token, f"/profile/{ali}")
    own_count = _row_count_after_load(page, ali)

    page.goto(f"/profile/{other}")
    expect(page.locator(".navbar")).to_contain_text(ali)
    other_count = _row_count_after_load(page, other)

    assert [visitor_count, own_count, other_count] == [0, 0, 0]  # AC-common-followers-012/1


def test_blocking_profile_owner_removes_row(page, api, record_property):
    record_property("wi", "AC-common-followers-013")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    _common_follower(api, ali_token, target)
    _open_as(page, ali, ali_token, f"/profile/{target}")
    row = page.locator(ROW)
    expect(row).to_be_visible()
    page.evaluate("() => { window.__noReload = 1 }")

    _named_button(page, "Engelle", target).click()
    unblock = _named_button(page, "Engeli kaldır", target)
    expect(unblock).to_be_visible()
    expect(row).to_have_count(0)  # AC-common-followers-013/1
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"

    unblock.click()
    expect(row).to_be_visible()  # AC-common-followers-013/2
    assert page.evaluate("() => window.__noReload") == 1, "sayfa yenilendi"


def test_long_names_on_narrow_screen(page, api, record_property):
    record_property("wi", "AC-common-followers-014")
    ali, ali_token = _register(api, "ali")
    target, _ = _register(api, "hedef")
    # Boşluk ve tire içermeyen, 40 karakterlik adlar.
    names = [
        _common_follower(api, ali_token, target, username=f"{uuid.uuid4().hex}uzunisim")[0]
        for _ in range(3)
    ]
    # Dar ekranda menüde username yazmaz; oturum geniş ekranda beklenir, profil 360 px'te yeniden açılır.
    _open_as(page, ali, ali_token, f"/profile/{target}")
    page.set_viewport_size(PHONE)
    page.goto(f"/profile/{target}")
    links = [page.locator(ROW).get_by_role("link", name=name, exact=True) for name in names]
    for link in links:
        expect(link).to_be_visible()
    page.wait_for_load_state("networkidle")
    assert [link.evaluate(_INSIDE_WIDTH_JS) for link in links] == [True] * 3  # AC-common-followers-014/1
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-common-followers-014/2
