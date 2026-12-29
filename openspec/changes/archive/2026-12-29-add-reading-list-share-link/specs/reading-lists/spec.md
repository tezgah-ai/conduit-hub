## MODIFIED Requirements

### Requirement: Listeler yalnızca sahibinindir
Liste istekleri token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Başkasının listesine yapılan her istek, olmayan liste gibi 404 `{"errors": {"list": ["not found"]}}` almalı ve listeyi değiştirmemelidir (MUST). Paylaşım linkiyle salt okunur okuma (`list-links`) dışında hiçbir cevap başka bir kullanıcının listelerini göstermemelidir (MUST NOT).

#### Scenario: AC-reading-lists-015 Başkasının listesi
- **GIVEN** birinci kullanıcının içinde bir yazı olan `Tatil` listesi vardır
- **WHEN** ikinci kullanıcı bu listenin yazılarını ister, adını değiştirmek, yazı eklemek, yazı çıkarmak ve listeyi silmek ister
- **THEN** her cevapta HTTP status 404 döner
- **AND** her gövde `{"errors": {"list": ["not found"]}}` olur
- **AND** ikinci kullanıcının `GET /api/user/lists` cevabında `lists` alanı `[]` olur
- **AND** birinci kullanıcının listesi aynı adla ve `1` yazıyla durur

#### Scenario: AC-reading-lists-016 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/lists` ve `POST /api/user/lists` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** iki cevapta da gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-reading-lists-017 Sayı olmayan ya da çok büyük liste kimliği
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `abc` ve `99999999999999999999` kimlikli listelerin yazılarını ister
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"list": ["not found"]}}` olur
