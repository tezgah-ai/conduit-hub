"""tag-directory capability acceptance test'leri (black-box).

Senaryolardaki etiketler her testte benzersiz üretilir. `p-` ile başlayan adlarda `p`, teste özgü ortak
önektir; testler birbirinin verisine dayanmaz.
"""
import re
import uuid
from urllib.parse import quote

from playwright.sync_api import expect

PASSWORD = "jakejake"
PHONE = {"width": 360, "height": 740}
HEADING = "Etiketler"
SEARCH_BOX = "Etiketlerde ara"
NO_MATCH = "Eşleşen etiket yok"
ALL_TAGS = "Tüm etiketler"


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _prefix():
    """Bir testin etiketlerinin paylaştığı benzersiz `p-` öneki."""
    return f"p{uuid.uuid4().hex[:10]}-"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{uuid.uuid4().hex}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, tags, **overrides):
    fields = {
        "title": _unique("Makale"),
        "description": "Ever wonder how?",
        "body": "It takes a Jacobian",
        "tagList": list(tags),
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _publish(api, *tags):
    """Verilen etiketleri taşıyan, yayımlanmış bir makale -> makale."""
    return _create_article(api, _register(api), tags)


# Tarayıcı yardımcıları


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _directory(page):
    return page.locator(".tag-directory")


def _link_text(tag, count=r"\d+"):
    """Metni tam olarak `<etiket> (<sayı>)` olan link için desen."""
    return re.compile(rf"^\s*{re.escape(tag)} \({count}\)\s*$")


def _tag_link(page, tag, count=r"\d+"):
    return _directory(page).locator("a").filter(has_text=_link_text(tag, count))


def _links_with_prefix(page, prefix):
    return _directory(page).locator("a").filter(has_text=prefix)


def _search(page):
    return page.get_by_role("textbox", name=SEARCH_BOX).or_(
        page.get_by_role("searchbox", name=SEARCH_BOX)
    )


def _open_directory_with(page, *tags):
    """`/tags` sayfasını açar ve verilen etiketlerin linkleri görünene kadar bekler."""
    page.goto("/tags")
    for tag in tags:
        expect(_tag_link(page, tag)).to_be_visible()


# Bütün etiketler sayfası


def test_tags_are_listed_with_article_counts(page, api, record_property):
    record_property("wi", "AC-tag-directory-001")
    t, u = _unique("t"), _unique("u")
    _publish(api, t)
    _publish(api, t)
    _publish(api, u)
    page.goto("/tags")
    expect(page.get_by_role("heading", name=HEADING, exact=True)).to_be_visible()  # AC-tag-directory-001/1
    expect(_tag_link(page, t, 2)).to_be_visible()  # AC-tag-directory-001/2
    expect(_tag_link(page, u, 1)).to_be_visible()  # AC-tag-directory-001/3


def test_tags_without_published_articles_are_not_listed(page, api, record_property):
    record_property("wi", "AC-tag-directory-002")
    d, s, published = _unique("d"), _unique("s"), _unique("t")
    token = _register(api)
    draft = _create_article(api, token, [d], draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olmadı ({draft})"
    deleted = _create_article(api, token, [s])
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    _create_article(api, token, [published])
    _open_directory_with(page, published)
    expect(_directory(page).locator("a").filter(has_text=d)).to_have_count(0)  # AC-tag-directory-002/1
    expect(_directory(page).locator("a").filter(has_text=s)).to_have_count(0)  # AC-tag-directory-002/2


# Türkçe harf sırası


def test_turkish_letters_are_sorted_in_place(page, api, record_property):
    record_property("wi", "AC-tag-directory-003")
    p = _prefix()
    ordered = [p + letter for letter in "cçdgğhıioösştuü"]
    # Etiketler sıranın tersiyle yazılır: ekleme sırası doğru sonucu rastlantıyla vermesin.
    _publish(api, *reversed(ordered))
    page.goto("/tags")
    expected = [_link_text(tag) for tag in ordered]
    expect(_links_with_prefix(page, p)).to_have_text(expected)  # AC-tag-directory-003/1


def test_order_ignores_case_and_count(page, api, record_property):
    record_property("wi", "AC-tag-directory-004")
    p = _prefix()
    zeytin, armut, cilek = f"{p}Zeytin", f"{p}armut", f"{p}Çilek"
    _publish(api, zeytin)
    _publish(api, zeytin)
    _publish(api, armut)
    _publish(api, cilek)
    page.goto("/tags")
    expected = [_link_text(tag) for tag in (armut, cilek, zeytin)]
    expect(_links_with_prefix(page, p)).to_have_text(expected)  # AC-tag-directory-004/1


# Yazarak süzme


def test_typing_filters_the_list(page, api, record_property):
    record_property("wi", "AC-tag-directory-005")
    p = _prefix()
    elma, elmas, armut = f"{p}elma", f"{p}elmas", f"{p}armut"
    _publish(api, elma, elmas, armut)
    _open_directory_with(page, elma, elmas, armut)
    _search(page).fill(f"  {elma}  ")
    expect(_tag_link(page, armut)).to_be_hidden()  # AC-tag-directory-005/2
    expect(_tag_link(page, elma)).to_be_visible()  # AC-tag-directory-005/1
    expect(_tag_link(page, elmas)).to_be_visible()


def test_filter_matches_turkish_capitals(page, api, record_property):
    record_property("wi", "AC-tag-directory-006")
    p = _prefix()
    izmir, isik, api_tag = f"{p}İzmir", f"{p}IŞIK", f"{p}API"
    _publish(api, izmir, isik, api_tag)
    _open_directory_with(page, izmir, isik, api_tag)
    search = _search(page)
    search.fill(f"{p}izmir")
    # Süzmenin uygulandığı beklenir: aranan link yazmadan önce de görünürdü.
    expect(_tag_link(page, isik)).to_be_hidden()
    expect(_tag_link(page, izmir)).to_be_visible()  # AC-tag-directory-006/1
    search.fill(f"{p}ışık")
    expect(_tag_link(page, isik)).to_be_visible()  # AC-tag-directory-006/2
    search.fill(f"{p}api")
    expect(_tag_link(page, api_tag)).to_be_visible()  # AC-tag-directory-006/3


def test_no_match_message_and_clearing_the_box(page, api, record_property):
    record_property("wi", "AC-tag-directory-007")
    t = _unique("t")
    _publish(api, t)
    _open_directory_with(page, t)
    search = _search(page)
    search.fill(_unique("hicbir-etikette-yok"))
    expect(page.get_by_text(NO_MATCH, exact=True)).to_be_visible()  # AC-tag-directory-007/1
    expect(_directory(page).locator("a:visible")).to_have_count(0)
    search.fill("   ")
    expect(_tag_link(page, t)).to_be_visible()  # AC-tag-directory-007/2


# Etiketin yazılarına gitme


def test_special_character_tag_opens_its_page(page, api, base_url, record_property):
    record_property("wi", "AC-tag-directory-008")
    tag = f"c#/.net {uuid.uuid4().hex[:10]}"
    article = _publish(api, tag)
    _open_directory_with(page, tag)
    _tag_link(page, tag).click()
    expect(page).to_have_url(_url(base_url, f"/tag/{quote(tag, safe='')}"))  # AC-tag-directory-008/1
    card = page.locator(".article-preview").filter(has_text=article["title"])
    expect(card).to_be_visible()  # AC-tag-directory-008/2


# Ana sayfadan geçiş


def test_sidebar_link_opens_the_directory(page, base_url, record_property):
    record_property("wi", "AC-tag-directory-009")
    page.goto("/")
    page.locator(".sidebar").get_by_role("link", name=ALL_TAGS, exact=True).click()
    expect(page).to_have_url(_url(base_url, "/tags"))  # AC-tag-directory-009/1
    expect(page.get_by_role("heading", name=HEADING, exact=True)).to_be_visible()  # AC-tag-directory-009/2


# Dar ekran


def test_long_tag_fits_phone_width(page, api, record_property):
    record_property("wi", "AC-tag-directory-010")
    tag = uuid.uuid4().hex.ljust(80, "x")
    _publish(api, tag)
    page.set_viewport_size(PHONE)
    page.goto("/tags")
    # Uzun ad kısaltılabileceği için link metniyle değil adresiyle bulunur.
    link = _directory(page).locator(f'a[href="/tag/{tag}"]')
    expect(link).to_be_visible()
    assert page.evaluate("() => document.documentElement.scrollWidth") <= PHONE["width"]  # AC-tag-directory-010/1
    box = link.bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= PHONE["width"], box  # AC-tag-directory-010/2
