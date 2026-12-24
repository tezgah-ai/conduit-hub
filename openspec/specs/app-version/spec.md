# app-version Specification

## Purpose

API'nin çalışan sürümünü sunan endpoint'i ve web uygulamasının bu sürümü her sayfanın footer'ında göstermesini tanımlar.

## Requirements

### Requirement: API sürüm endpoint'i
Sistem, `GET /api/version` isteğine API paketinin kurulu metadata'sındaki sürümü döndürmeli (SHALL); mevcut `GET /api/health` davranışı değişmemelidir (MUST).

#### Scenario: AC-app-version-001 Sürüm sorgulanır
- **GIVEN** API paketi `0.1.0` sürümüyle kuruludur
- **WHEN** istemci `GET /api/version` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"version": "0.1.0"}` olur

#### Scenario: AC-app-version-002 Health davranışı değişmez
- **GIVEN** API çalışıyor ve veritabanı erişilebilirdir
- **WHEN** istemci `GET /api/health` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövdedeki `status` alanı `ok` olur

### Requirement: Footer'da API sürümü
Web uygulaması, her adreste footer'da `/api/version` cevabındaki sürümü `API <sürüm>` biçiminde göstermelidir (SHALL).

#### Scenario: AC-app-version-003 Ana sayfada sürüm görünür
- **GIVEN** `GET /api/version` `{"version": "0.1.0"}` döner
- **WHEN** kullanıcı ana sayfayı (`/`) açar
- **THEN** footer'da `API 0.1.0` metni görünür

#### Scenario: AC-app-version-004 Başka adreste sürüm görünür
- **GIVEN** `GET /api/version` `{"version": "0.1.0"}` döner
- **WHEN** kullanıcı `/login` adresini açar
- **THEN** footer'da `API 0.1.0` metni görünür

#### Scenario: AC-app-version-005 Sürüm isteği başarısız olur
- **GIVEN** `GET /api/version` isteği hata döner (HTTP 500) ya da ağ hatasıyla başarısız olur
- **WHEN** kullanıcı herhangi bir sayfayı açar
- **THEN** footer'da `API sürümü alınamadı` metni görünür
- **AND** sayfanın navbar'ı render edilmeye devam eder
