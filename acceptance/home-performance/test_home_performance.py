"""home-performance capability acceptance test'leri (black-box).

GIVEN koşulu (en az 1.000 yayımlanmış, etiketli makale) API üzerinden kurulur. Ortamda önceden
eklenmiş tohum makaleler varsa yeniden kullanılır, yalnızca eksik kalanlar oluşturulur.
"""
import statistics
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest

PASSWORD = "jakejake"
ARTICLE_COUNT = 1000
SEED_TAG = "home-perf-seed"
REQUEST_COUNT = 5
LIMIT_SECONDS = 0.5
ARTICLE_LIST_PATH = "/api/articles?limit=20&offset=0"
BODY = "It takes a Jacobian. " * 100


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = f"jake-{uuid.uuid4().hex[:10]}"
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, token, number):
    article = {
        "title": f"Makale-{uuid.uuid4().hex}",
        "description": "Performans ölçümü makalesi",
        "body": BODY,
        "tagList": [SEED_TAG, f"home-perf-{number % 10}"],
    }
    status, body = api.post("/api/articles", {"article": article}, token=token)
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {body})"


def _seeded_count(api):
    status, body = api.get(f"/api/articles?tag={SEED_TAG}&limit=1")
    assert status == 200, f"ön koşul: makaleler sayılamadı ({status}, {body})"
    return body["articlesCount"]


@pytest.fixture(scope="module")
def seeded_articles(api):
    missing = ARTICLE_COUNT - _seeded_count(api)
    if missing > 0:
        token = _register(api)
        # İlk makaleler sırayla oluşturulur: aynı yeni etiket eşzamanlı olarak ilk kez eklenmesin.
        first = min(missing, 10)
        for number in range(first):
            _create_article(api, token, number)
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda number: _create_article(api, token, number), range(first, missing)))
    count = _seeded_count(api)
    assert count >= ARTICLE_COUNT, f"ön koşul: {ARTICLE_COUNT} makale olmalı, {count} var"


def _measure(api, path, token=None):
    """`path`'e art arda istek gönderir -> (status listesi, saniye cinsinden süre listesi)."""
    statuses, durations = [], []
    for _ in range(REQUEST_COUNT):
        start = time.perf_counter()
        status, _body = api.get(path, token=token)
        durations.append(time.perf_counter() - start)
        statuses.append(status)
    return statuses, durations


def test_anonymous_article_list_is_fast(api, seeded_articles, record_property):
    record_property("wi", "AC-home-performance-001")
    statuses, durations = _measure(api, ARTICLE_LIST_PATH)
    assert statuses == [200] * REQUEST_COUNT  # AC-home-performance-001/1
    assert statistics.median(durations) < LIMIT_SECONDS, durations  # AC-home-performance-001/2


def test_tag_list_is_fast(api, seeded_articles, record_property):
    record_property("wi", "AC-home-performance-002")
    statuses, durations = _measure(api, "/api/tags")
    assert statuses == [200] * REQUEST_COUNT  # AC-home-performance-002/1
    assert statistics.median(durations) < LIMIT_SECONDS, durations  # AC-home-performance-002/2


def test_authenticated_article_list_is_fast(api, seeded_articles, record_property):
    record_property("wi", "AC-home-performance-003")
    token = _register(api)
    statuses, durations = _measure(api, ARTICLE_LIST_PATH, token=token)
    assert statuses == [200] * REQUEST_COUNT  # AC-home-performance-003/1
    assert statistics.median(durations) < LIMIT_SECONDS, durations  # AC-home-performance-003/2
