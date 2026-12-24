"""app-version capability acceptance test'leri (black-box)."""
import json

from playwright.sync_api import expect


def _mock_version(page, version="0.1.0"):
    page.route(
        "**/api/version",
        lambda route: route.fulfill(
            status=200, content_type="application/json", body=json.dumps({"version": version})
        ),
    )


def test_version_is_returned(api, record_property):
    record_property("wi", "AC-app-version-001")
    status, body = api.get("/api/version")
    assert status == 200  # AC-app-version-001/1
    assert body == {"version": "0.1.0"}  # AC-app-version-001/2


def test_health_unchanged(api, record_property):
    record_property("wi", "AC-app-version-002")
    status, body = api.get("/api/health")
    assert status == 200  # AC-app-version-002/1
    assert body["status"] == "ok"  # AC-app-version-002/2


def test_footer_shows_version_on_home(page, record_property):
    record_property("wi", "AC-app-version-003")
    _mock_version(page)
    page.goto("/")
    expect(page.locator("footer")).to_contain_text("API 0.1.0")  # AC-app-version-003/1


def test_footer_shows_version_on_login(page, record_property):
    record_property("wi", "AC-app-version-004")
    _mock_version(page)
    page.goto("/login")
    expect(page.locator("footer")).to_contain_text("API 0.1.0")  # AC-app-version-004/1


def test_footer_shows_error_when_version_fails(page, record_property):
    record_property("wi", "AC-app-version-005")
    page.route("**/api/version", lambda route: route.fulfill(status=500, body="error"))
    page.goto("/")
    expect(page.locator("footer")).to_contain_text("API sürümü alınamadı")  # AC-app-version-005/1
    expect(page.locator("a.navbar-brand")).to_be_visible()  # AC-app-version-005/2
