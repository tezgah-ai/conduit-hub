## MODIFIED Requirements

### Requirement: Bildirimler sayfasında okunmuş yapma
Web uygulaması, `/notifications` sayfası açılınca bütün bildirimleri okunmuş yapmalı ve navbar'daki okunmamış sayısını kaldırmalıdır (SHALL). Bu, sayfayı açan bütün adres yazımlarında geçerli olmalıdır (MUST). Cevap gelmeden sayfadan ayrılınsa da sayı güncellenmelidir (MUST). Okunmuş yapma başarısız olursa görünen sayı kalmalıdır (MUST).

#### Scenario: AC-notifications-029 Açılınca okunmuş olur
- **GIVEN** yeni bir kullanıcının 21 okunmamış bildirimi vardır
- **WHEN** kullanıcı `/notifications` adresini açar
- **THEN** sayfada `.notification-count` öğesi bulunmaz
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-048 Cevap gelmeden sayfadan ayrılma
- **GIVEN** iki okunmamış bildirimi olan kullanıcı `/` sayfasındadır ve `POST /api/notifications/read` isteği birkaç saniye geciktirilmektedir
- **WHEN** `Bildirimler` linkine tıklar, cevap gelmeden `Ana Sayfa` linkine tıklar ve ardından cevap gelir
- **THEN** `.notification-count` öğesi sayfa yeniden yüklenmeden ve başka bir sayfaya geçilmeden kaybolur
- **AND** adres `/` olarak kalır

#### Scenario: AC-notifications-049 Sonu eğik çizgili adres
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı `/notifications/` adresini açar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-050 Büyük harfli adres
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı `/Notifications` adresini açar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** kullanıcının token'ı ile `GET /api/notifications` cevabında `unreadCount` alanı `0` olur
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-051 Okunmuş yapma başarısız
- **GIVEN** iki okunmamış bildirimi olan kullanıcı `/` sayfasındadır ve `POST /api/notifications/read` isteği 500 döner
- **WHEN** `Bildirimler` linkine tıklar
- **THEN** sayfada iki `.notification-item` öğesi görünür
- **AND** `.notification-count` öğesinin metni `2` olarak kalır
