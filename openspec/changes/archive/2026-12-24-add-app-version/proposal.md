# API sürümü footer'da

## Neden

Kullanıcı ve ekip hangi API sürümünün çalıştığını sayfadan görebilmeli (multi-repo referans senaryosu).

## Ne değişiyor

API, çalışan sürümünü `GET /api/version` ile döndürür. Web uygulaması bu sürümü her sayfanın footer'ında `API <sürüm>` olarak gösterir. Sürüm alınamazsa footer `API sürümü alınamadı` yazar ve sayfanın geri kalanı çalışmaya devam eder.

## Kullanıcı

Conduit'i kullanan herkes ve çalışan sürümü doğrulayan ekip.

## Kapsam dışı

- Sürüm numarasının değiştirilmesi (`0.1.0` kalır).
- Yeni dependency eklenmesi.
- `GET /api/health` davranışının değiştirilmesi.
- Footer'a sürüm dışında içerik eklenmesi, web sürümünün gösterilmesi.

## Kısıtlar

Yok

## Başarı kriterleri

- `CR-001`: `GET /api/version` 200 döner ve gövdesi API paketinin sürümünü (`0.1.0`) içerir.
- `CR-002`: Her sayfanın footer'ı `API 0.1.0` gösterir; sürüm isteği başarısız olursa `API sürümü alınamadı` gösterir.

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `/api/version` endpoint'i eklenir.
2. `conduit-web`: footer bu endpoint'i tüketir (api'ye bağımlı; `depends_on: [api]`).

`conduit-hub` kodu değişmez; yalnızca spec bu repodadır.

### Mevcut durum

- `conduit-api:src/conduit/main.py:6` yalnızca `health` router'ını `/api` önekiyle ekler; `/api/version` yoktur.
- `conduit-api:src/conduit/api/health.py:13` `GET /api/health` mevcuttur ve bu işte değişmez.
- `conduit-api:pyproject.toml:8` paket sürümü `0.1.0`'dır; kurulu paket metadata'sından okunabilir.
- `conduit-web:src/App.tsx:3` `App` yalnızca navbar render eder; footer yoktur.
- `conduit-web:src/main.tsx:8` `App` bir `BrowserRouter` içinde tüm adresler için render edilir.
- `openspec/specs/` altında `app-version` capability'si yoktur; mevcut acceptance example yoktur.

### Değişecekler ve eklenecekler

- API: `GET /api/version` endpoint'i eklenir (yeni router, `main.py`'da `/api` önekiyle).
- Web: `App` her adreste footer render eder; footer `/api/version`'ı (aynı origin) çağırır ve sonucu gösterir.
- Mevcut hiçbir girdinin cevabı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
