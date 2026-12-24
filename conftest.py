"""Smoke ve acceptance test'lerin ortak altyapısı. Bu dosya insan yoludur; agent'lar değiştiremez.

Testler black-box'tır: uygulamaya yalnızca preview URL'i üzerinden erişir. Tarayıcı testleri pytest-playwright'ın
`page` fixture'ını kullanır; `page.goto("/")` preview'ın ana sayfasını açar.
"""
import json
import os
import urllib.error
import urllib.request

import pytest


class Api:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def call(self, method: str, path: str, body=None, token: str | None = None):
        """-> (status, json gövde ya da None)"""
        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if token is not None:
            headers["Authorization"] = f"Token {token}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.base_url + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw, status = resp.read(), resp.status
        except urllib.error.HTTPError as e:
            raw, status = e.read(), e.code
        try:
            return status, json.loads(raw) if raw else None
        except json.JSONDecodeError:
            return status, None

    def get(self, path, token=None):
        return self.call("GET", path, token=token)

    def post(self, path, body=None, token=None):
        return self.call("POST", path, body, token)

    def put(self, path, body, token=None):
        return self.call("PUT", path, body, token)

    def delete(self, path, token=None):
        return self.call("DELETE", path, token=token)


@pytest.fixture(scope="session")
def base_url() -> str:
    url = os.environ.get("PREVIEW_URL")
    if not url:
        pytest.fail("PREVIEW_URL tanımlı değil: testler bir preview environment'a karşı çalışır")
    return url


@pytest.fixture(scope="session")
def api(base_url) -> Api:
    return Api(base_url)
