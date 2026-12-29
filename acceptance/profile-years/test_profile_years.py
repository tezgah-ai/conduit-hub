"""profile-years capability acceptance test'leri (black-box).

Kullanıcılar, başlıklar ve etiketler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.
Yıl, `createdAt` değerinin Türkiye saatindeki (UTC+3) yılıdır.
"""
import json
import re
import uuid
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

PASSWORD = "jakejake"
TURKEY = timezone(timedelta(hours=3))
FAR_UTC = "2099-01-15T12:30:00Z"
ACTIVE = re.compile(r"(^|\s)active(\s|$)")
YEARS_URL = re.compile(r"/api/profiles/[^/?]+/article-years(\?.*)?$")
NOT_FOUND = {"errors": {"profile": ["not found"]}}
PHONE_WIDTH = 360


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
        "description": _unique("Açıklama"),
        "body": "It takes a Jacobian",
    }
    fields.update(overrides)
    status, body = api.post("/api/articles", {"article": fields}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"
    return body["article"]


def _year(article):
    created = datetime.fromisoformat(article["createdAt"].replace("Z", "+00:00"))
    return created.astimezone(TURKEY).year


def _author_with_articles(api, count):
    """Aynı yılda `count` yayımlanmış yazısı olan yeni yazar -> (username, token, yazılar, yıl).

    Yazılar oluşturulurken yıl dönerse yeni bir yazarla bir kez daha denenir.
    """
    for _ in range(2):
        username, token = _register(api)
        articles = [_create_article(api, token) for _ in range(count)]
        years = {_year(article) for article in articles}
        if len(years) == 1:
            return username, token, articles, years.pop()
    raise AssertionError("ön koşul: yazılar aynı yılda oluşturulamadı")


def _years_path(username):
    return f"/api/profiles/{username}/article-years"


def _articles(api, query):
    status, body = api.get(f"/api/articles?{query}")
    assert status == 200, f"liste okunamadı ({status}, {body})"
    return body


def _url(base_url, path):
    return base_url.rstrip("/") + path


def _cards(page):
    return page.locator(".article-preview")


def _card(page, article):
    return _cards(page).filter(has_text=article["title"])


def _card_texts(articles):
    """`to_have_text` için: her kart sırasıyla ilgili makalenin başlığını içerir, fazla kart yoktur."""
    return [re.compile(re.escape(article["title"])) for article in articles]


def _year_filter(page):
    return page.locator(".year-filter")


def _year_link(page, year, count):
    return _year_filter(page).get_by_role("link", name=f"{year} ({count})", exact=True)


def _all_link(page):
    return _year_filter(page).get_by_role("link", name="Tümü", exact=True)


# Yazarın yazı yılları


def test_years_with_article_counts(api, record_property):
    record_property("wi", "AC-profile-years-001")
    username, _, _, year = _author_with_articles(api, 2)
    status, body = api.get(_years_path(username))
    assert status == 200  # AC-profile-years-001/1
    assert body["years"] == [{"year": year, "count": 2}]  # AC-profile-years-001/2


def test_years_skip_draft_scheduled_and_deleted(api, record_property):
    record_property("wi", "AC-profile-years-002")
    username, token = _register(api)
    _create_article(api, token)
    draft = _create_article(api, token, draft=True)
    assert draft.get("draft") is True, f"ön koşul: makale taslak olarak oluşmadı ({draft})"
    scheduled = _create_article(api, token, publishAt=FAR_UTC)
    assert scheduled.get("draft") is True, f"ön koşul: makale zamanlanmadı ({scheduled})"
    deleted = _create_article(api, token)
    status, body = api.delete(f"/api/articles/{deleted['slug']}", token=token)
    assert status == 204, f"ön koşul: makale silinemedi ({status}, {body})"
    status, body = api.get(_years_path(username), token=token)
    assert status == 200, f"yıllar okunamadı ({status}, {body})"
    assert len(body["years"]) == 1  # AC-profile-years-002/1
    assert body["years"][0]["count"] == 1  # AC-profile-years-002/2


def test_years_of_author_without_published_articles(api, record_property):
    record_property("wi", "AC-profile-years-003")
    username, _ = _register(api)
    status, body = api.get(_years_path(username))
    assert status == 200  # AC-profile-years-003/1
    assert body["years"] == []  # AC-profile-years-003/2


def test_years_of_missing_user(api, record_property):
    record_property("wi", "AC-profile-years-004")
    status, body = api.get(_years_path(_unique("nobody")))
    assert status == 404  # AC-profile-years-004/1
    assert body == NOT_FOUND  # AC-profile-years-004/2


# Makale listesinde yıl süzgeci


def test_list_filtered_by_year(api, record_property):
    record_property("wi", "AC-profile-years-005")
    username, _, _, year = _author_with_articles(api, 2)
    current = _articles(api, f"author={username}&year={year}")
    previous = _articles(api, f"author={username}&year={year - 1}")
    assert current["articlesCount"] == 2  # AC-profile-years-005/1
    assert previous["articles"] == []  # AC-profile-years-005/2
    assert previous["articlesCount"] == 0  # AC-profile-years-005/3


def test_invalid_year_is_ignored(api, record_property):
    record_property("wi", "AC-profile-years-006")
    username, token = _register(api)
    _create_article(api, token)
    values = ["abc", "", "26", "9999"]
    responses = [api.get(f"/api/articles?author={username}&year={value}") for value in values]
    assert [status for status, _ in responses] == [200] * len(values)  # AC-profile-years-006/1
    assert [body["articlesCount"] for _, body in responses] == [1] * len(values)  # AC-profile-years-006/2


def test_year_without_author_is_ignored(api, record_property):
    record_property("wi", "AC-profile-years-007")
    tag = _unique("t")
    _, token = _register(api)
    _create_article(api, token, tagList=[tag])
    body = _articles(api, f"tag={tag}&year=1999")
    assert body["articlesCount"] == 1  # AC-profile-years-007/1


# Profil sayfasında yıl seçimi


def test_profile_shows_years_and_counts(page, api, record_property):
    record_property("wi", "AC-profile-years-008")
    username, _, _, year = _author_with_articles(api, 2)
    page.goto(f"/profile/{username}")
    expect(_year_link(page, year, 2)).to_be_visible()  # AC-profile-years-008/1
    expect(_all_link(page)).to_have_class(ACTIVE)  # AC-profile-years-008/2


def test_profile_without_articles_has_no_year_filter(page, api, record_property):
    record_property("wi", "AC-profile-years-009")
    username, _ = _register(api)
    page.goto(f"/profile/{username}")
    expect(page.locator(".empty-feed-message")).to_be_visible()  # AC-profile-years-009/1
    page.wait_for_load_state("networkidle")
    expect(_year_filter(page)).to_have_count(0)  # AC-profile-years-009/2


def test_years_request_fails(page, api, record_property):
    record_property("wi", "AC-profile-years-010")
    username, token = _register(api)
    article = _create_article(api, token)
    page.route(YEARS_URL, lambda route: route.fulfill(status=500, body="error"))
    # Ön koşul: sayfa yılları ister ve 500 alır.
    with page.expect_response(YEARS_URL):
        page.goto(f"/profile/{username}")
    expect(_card(page, article)).to_be_visible()  # AC-profile-years-010/1
    page.wait_for_load_state("networkidle")
    expect(_year_filter(page)).to_have_count(0)  # AC-profile-years-010/2


def test_favorites_tab_has_no_year_filter(page, api, record_property):
    record_property("wi", "AC-profile-years-011")
    username, token = _register(api)
    _create_article(api, token)
    page.goto(f"/profile/{username}")
    expect(_year_filter(page)).to_be_visible()
    tab = page.locator(".profile-page").get_by_role("link", name="Favori Makaleler", exact=True)
    tab.click()
    expect(tab).to_have_class(ACTIVE)
    expect(_year_filter(page)).to_have_count(0)  # AC-profile-years-011/1


def test_many_years_on_phone(page, api, record_property):
    record_property("wi", "AC-profile-years-012")
    username, token = _register(api)
    article = _create_article(api, token)
    years = [{"year": year, "count": 1} for year in range(2019, 2009, -1)]
    page.route(
        YEARS_URL,
        lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"years": years})),
    )
    page.set_viewport_size({"width": PHONE_WIDTH, "height": 800})
    page.goto(f"/profile/{username}")
    links = _year_filter(page).get_by_role("link", name=re.compile(r"^\s*201\d \(1\)\s*$"))
    expect(links).to_have_count(10)  # AC-profile-years-012/1
    expect(_card(page, article)).to_be_visible()
    page.wait_for_load_state("networkidle")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0  # AC-profile-years-012/2


# Seçilen yılın adreste kalması


def test_click_year(page, api, base_url, record_property):
    record_property("wi", "AC-profile-years-013")
    username, _, articles, year = _author_with_articles(api, 1)
    page.goto(f"/profile/{username}")
    _year_link(page, year, 1).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}?year={year}"))  # AC-profile-years-013/1
    expect(_year_link(page, year, 1)).to_have_class(ACTIVE)  # AC-profile-years-013/2
    expect(_card(page, articles[0])).to_be_visible()  # AC-profile-years-013/3


def test_year_in_address_survives_reload(page, api, base_url, record_property):
    record_property("wi", "AC-profile-years-014")
    username, _, _, year = _author_with_articles(api, 1)
    page.goto(f"/profile/{username}?year={year - 1}")
    page.reload()
    page.wait_for_load_state("networkidle")
    expect(page).to_have_url(_url(base_url, f"/profile/{username}?year={year - 1}"))  # AC-profile-years-014/1
    expect(page.get_by_text("Henüz makale yok.")).to_be_visible()  # AC-profile-years-014/2
    expect(_year_link(page, year, 1)).to_be_visible()  # AC-profile-years-014/3


def test_return_to_all_years(page, api, base_url, record_property):
    record_property("wi", "AC-profile-years-015")
    username, _, articles, year = _author_with_articles(api, 1)
    page.goto(f"/profile/{username}?year={year - 1}")
    _all_link(page).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}"))  # AC-profile-years-015/1
    expect(_card(page, articles[0])).to_be_visible()  # AC-profile-years-015/2


def test_change_page_within_year(page, api, base_url, record_property):
    record_property("wi", "AC-profile-years-016")
    username, _, articles, year = _author_with_articles(api, 21)
    page.goto(f"/profile/{username}?year={year}")
    # Ön koşul: yıl seçimi yüklenmiş ve seçili yıl işaretlidir.
    expect(_year_link(page, year, 21)).to_have_class(ACTIVE)
    page.locator(".pagination .page-item").get_by_text("2", exact=True).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}?year={year}&page=2"))  # AC-profile-years-016/1
    expect(_cards(page)).to_have_text(_card_texts([articles[0]]))  # AC-profile-years-016/2


def test_choosing_year_returns_to_first_page(page, api, base_url, record_property):
    record_property("wi", "AC-profile-years-017")
    username, _, _, year = _author_with_articles(api, 21)
    page.goto(f"/profile/{username}?page=2")
    _year_link(page, year, 21).click()
    expect(page).to_have_url(_url(base_url, f"/profile/{username}?year={year}"))  # AC-profile-years-017/1
    expect(_cards(page)).to_have_count(20)  # AC-profile-years-017/2


def test_invalid_year_in_address(page, api, record_property):
    record_property("wi", "AC-profile-years-018")
    username, token = _register(api)
    article = _create_article(api, token)
    page.goto(f"/profile/{username}?year=abc")
    expect(_card(page, article)).to_be_visible()  # AC-profile-years-018/1
    expect(_all_link(page)).to_have_class(ACTIVE)  # AC-profile-years-018/2
