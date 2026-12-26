## Purpose

Ana sayfanın açılışında kullanılan makale listesi ve etiket isteklerinin kabul edilebilir cevap süresini tanımlar.

## ADDED Requirements

### Requirement: Ana sayfa isteklerinin cevap süresi
Sistem, 1.000 yayımlanmış makale varken ana sayfanın makale listesi ve etiket isteklerine 500 ms'nin altında cevap vermelidir (SHALL).

#### Scenario: AC-home-performance-001 Ziyaretçinin makale listesi
- **GIVEN** en az 1.000 yayımlanmış makale vardır
- **WHEN** istemci `GET /api/articles?limit=20&offset=0` isteğini `Authorization` header'ı olmadan art arda 5 kez gönderir
- **THEN** her isteğe HTTP status 200 döner
- **AND** 5 cevap süresinin ortancası 500 ms'nin altındadır

#### Scenario: AC-home-performance-002 Etiket listesi
- **GIVEN** en az 1.000 yayımlanmış, etiketli makale vardır
- **WHEN** istemci `GET /api/tags` isteğini art arda 5 kez gönderir
- **THEN** her isteğe HTTP status 200 döner
- **AND** 5 cevap süresinin ortancası 500 ms'nin altındadır

#### Scenario: AC-home-performance-003 Oturum açmış okuyucunun makale listesi
- **GIVEN** en az 1.000 yayımlanmış makale vardır ve kullanıcı oturum açmıştır
- **WHEN** istemci `GET /api/articles?limit=20&offset=0` isteğini kullanıcının token'ı ile art arda 5 kez gönderir
- **THEN** her isteğe HTTP status 200 döner
- **AND** 5 cevap süresinin ortancası 500 ms'nin altındadır
