"""Birleşik preview'ın ayakta olduğunu gösterir: tarayıcı → web → API → veritabanı. Ürün davranışını sınamaz."""


def test_api_and_database_are_reachable_through_web(api):
    status, body = api.get("/api/health")
    assert status == 200
    assert body["status"] == "ok"


def test_web_renders_in_the_browser(page):
    page.goto("/")
    page.locator("a.navbar-brand").wait_for()
