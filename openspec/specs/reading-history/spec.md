# reading-history Specification

## Purpose

Giriş yapmış okuyucunun okuduğu yazıları son okunan üstte görmesini, bu kaydı silmesini ve tutulmasını kapatmasını tanımlar.

## Requirements

### Requirement: Okunan yazının geçmişe yazılması
Sistem, geçerli token'lı başarılı `POST /api/articles/:slug/reads` isteğinde yazıyı token sahibinin okuma geçmişine yazmalıdır (SHALL). Bir yazı geçmişte bir kez bulunmalı, yeniden okununca zamanı güncellenip başa geçmelidir (MUST). Kullanıcının kendi yazısı geçmişe yazılmamalıdır (MUST NOT).

#### Scenario: AC-reading-history-001 Okunan yazılar son okunan başta gelir
- **GIVEN** yeni bir kullanıcı başka bir yazarın `A` ve sonra `B` yazısı için `POST /api/articles/:slug/reads` çağırmıştır
- **WHEN** kullanıcı `GET /api/user/history` çağırır
- **THEN** HTTP status 200 döner
- **AND** `history` alanında sırasıyla `B` ve `A` yazıları bulunur
- **AND** her kayıtta `article.slug`, `article.title`, `article.author.username` değerleri ve ISO 8601 biçiminde `readAt` alanı vardır
- **AND** `historyCount` alanı `2` olur
- **AND** `enabled` alanı `true` olur

#### Scenario: AC-reading-history-002 Yeniden okunan yazı başa geçer
- **GIVEN** yeni bir kullanıcı sırayla `A` ve `B` yazılarını okumuştur
- **WHEN** `A` yazısını yeniden okur ve `GET /api/user/history` çağırır
- **THEN** `history` alanında sırasıyla `A` ve `B` yazıları bulunur
- **AND** `historyCount` alanı `2` olur

#### Scenario: AC-reading-history-003 Kendi yazısı geçmişe girmez
- **GIVEN** yeni bir kullanıcının yayımlanmış bir yazısı vardır
- **WHEN** kullanıcı bu yazı için `POST /api/articles/:slug/reads` çağırır
- **THEN** HTTP status 204 döner
- **AND** kullanıcının `GET /api/user/history` cevabında `historyCount` `0` olur

### Requirement: Geçmiş listesinin sayfalanması ve silinen yazılar
`GET /api/user/history` isteğinde `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (SHALL). Silinmiş yazı listede ve `historyCount` sayısında bulunmamalı (MUST NOT), geri getirilince eski okunma zamanıyla yeniden görünmelidir (MUST).

#### Scenario: AC-reading-history-004 Liste sayfalanır
- **GIVEN** yeni bir kullanıcı sırayla üç yazı okumuştur
- **WHEN** kullanıcı `GET /api/user/history?limit=1&offset=1` çağırır
- **THEN** `history` alanındaki tek kayıt ikinci okunan yazıdır
- **AND** `historyCount` alanı `3` olur

#### Scenario: AC-reading-history-005 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `GET /api/user/history?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

#### Scenario: AC-reading-history-006 Yazı silinir ve geri getirilir
- **GIVEN** yeni bir kullanıcı başka bir yazarın yazısını okumuştur
- **WHEN** yazar yazıyı siler, sonra geri getirir ve kullanıcı her iki adımdan sonra `GET /api/user/history` çağırır
- **THEN** silmeden sonraki cevapta `historyCount` `0` olur
- **AND** geri getirmeden sonraki cevapta yazı önceki `readAt` değeriyle döner

### Requirement: Geçmişten silme
Sistem, `DELETE /api/user/history/:slug` ile yalnızca o yazıyı, `DELETE /api/user/history` ile bütün kayıtları token sahibinin geçmişinden silip 204 döndürmelidir (SHALL). Geçmişte olmayan yazıyı silmek de 204 döndürmelidir (MUST). Silme, yazarın okuyucu sayısını değiştirmemelidir (MUST NOT).

#### Scenario: AC-reading-history-007 Tek yazıyı silme
- **GIVEN** iki yeni kullanıcı `A` ve `B` yazılarını okumuştur
- **WHEN** birinci kullanıcı `DELETE /api/user/history/<A'nın slug'ı>` isteğini iki kez gönderir
- **THEN** iki istekte de HTTP status 204 döner
- **AND** birinci kullanıcının geçmişinde yalnızca `B` bulunur
- **AND** ikinci kullanıcının `historyCount` değeri `2` olur

#### Scenario: AC-reading-history-008 Hepsini silme
- **GIVEN** iki yeni kullanıcı aynı iki yazıyı okumuştur
- **WHEN** birinci kullanıcı `DELETE /api/user/history` çağırır
- **THEN** HTTP status 204 döner
- **AND** birinci kullanıcının `historyCount` değeri `0` olur
- **AND** ikinci kullanıcının `historyCount` değeri `2` olur

#### Scenario: AC-reading-history-009 Silmek okuyucu sayısını düşürmez
- **GIVEN** yeni bir yazarın yazısını yalnızca bir kullanıcı okumuştur
- **WHEN** kullanıcı `DELETE /api/user/history` çağırır
- **THEN** yazarın `GET /api/articles/:slug/reads` cevabı `{"readCount": 1}` olur

### Requirement: Geçmiş tutmayı kapatma
Sistem, `PUT /api/user/history` isteğindeki `enabled` boolean değerini saklayıp 200 ile `{"enabled": <değer>}` döndürmelidir (SHALL). Varsayılan `true` olmalıdır (MUST). `false` iken okumalar geçmişe yazılmamalı, var olan kayıtlar silinmemelidir (MUST NOT).

#### Scenario: AC-reading-history-010 Kapalıyken okuma yazılmaz
- **GIVEN** yeni bir kullanıcı `A` yazısını okumuş ve `{"enabled": false}` göndermiştir
- **WHEN** kullanıcı `B` yazısını okur ve `A` yazısını yeniden okur
- **THEN** `GET /api/user/history` cevabında yalnızca `A` bulunur
- **AND** `A` kaydının `readAt` değeri kapatmadan önceki değerdir
- **AND** `enabled` alanı `false` olur
- **AND** `B` yazarının gördüğü `readCount` `1` olur

#### Scenario: AC-reading-history-011 Yeniden açınca kayıt sürer
- **GIVEN** yeni bir kullanıcı geçmişi kapatmış ve `A` yazısını okumuştur
- **WHEN** kullanıcı `{"enabled": true}` gönderir ve `B` yazısını okur
- **THEN** `PUT` cevabı 200 ile `{"enabled": true}` olur
- **AND** geçmişte yalnızca `B` bulunur

#### Scenario: AC-reading-history-012 Geçersiz ayar değeri
- **GIVEN** yeni bir kullanıcının geçmişi açıktır
- **WHEN** kullanıcı sırayla `{}` ve `{"enabled": "false"}` gövdeleriyle `PUT /api/user/history` çağırır
- **THEN** ilk cevapta HTTP status 422 ve `{"errors": {"enabled": ["can't be blank"]}}` döner
- **AND** ikinci cevapta HTTP status 422 ve `{"errors": {"enabled": ["is invalid"]}}` döner
- **AND** `GET /api/user/history` cevabında `enabled` `true` olur

### Requirement: Geçmiş yalnızca sahibinindir
`/api/user/history` adresleri token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Cevaplar yalnızca token sahibinin geçmişini içermeli; yazının yazarı dahil başka hiç kimse bu kaydı görememeli ya da silememelidir (MUST NOT).

#### Scenario: AC-reading-history-013 Yazar ve başkası geçmişi göremez
- **GIVEN** yeni bir okuyucu yeni bir yazarın yazısını okumuştur
- **WHEN** yazar ve yeni üçüncü bir kullanıcı `GET /api/user/history` çağırır
- **THEN** iki cevapta da `history` alanı `[]` olur

#### Scenario: AC-reading-history-014 Token'sız istekler
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `GET`, `PUT` ve `DELETE /api/user/history` ile `DELETE /api/user/history/x` isteklerini gönderir
- **THEN** dört cevapta da HTTP status 401 döner
- **AND** her gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Geçmişi olan hesap ve yazı silinebilir
Sistem, okuma geçmişi kaydı bulunan bir hesabın ya da yazının silinmesini sunucu hatası olmadan tamamlamalıdır (SHALL). Hesap silinince geçmişi, yazı kalıcı silinince o yazının kayıtları silinmelidir (MUST).

#### Scenario: AC-reading-history-015 Geçmişi olan hesap silinir
- **GIVEN** yeni bir kullanıcı başka bir yazarın yazısını okumuştur
- **WHEN** kullanıcı hesabını siler
- **THEN** HTTP status 204 döner

#### Scenario: AC-reading-history-016 Okunmuş yazı kalıcı silinir
- **GIVEN** yeni bir kullanıcının okuduğu yazıyı yazarı silmiştir
- **WHEN** yazar yazıyı kalıcı olarak siler
- **THEN** HTTP status 204 döner
- **AND** okuyucunun `GET /api/user/history` cevabında `historyCount` `0` olur

### Requirement: Okuma Geçmişi sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/history` adresine giden `Okuma Geçmişi` linkini göstermelidir (SHALL). `/history` sayfası yazıları son okunan üstte; başlık, yazar adı ve okunma tarihiyle göstermeli, başlık yazıya gitmelidir (MUST). Sayfa başına 20 yazı gösterilmeli, sayfa adreste `page` parametresinde tutulmalıdır (MUST).

#### Scenario: AC-reading-history-017 Okuma listesinden geçmişe
- **GIVEN** oturumlu kullanıcı web'de sırayla `A` ve `B` yazılarının sayfasını açmıştır
- **WHEN** `/reading-list` sayfasında `Okuma Geçmişi` linkine tıklar
- **THEN** adres `/history` olur
- **AND** yazılar sırasıyla `B`, `A` olarak görünür
- **AND** her yazının yanında yazarın adı ve okunma tarihi görünür
- **AND** `A` başlığına tıklanınca adres `/article/<A'nın slug'ı>` olur

#### Scenario: AC-reading-history-018 İkinci sayfa
- **GIVEN** yeni bir kullanıcı 21 yazı okumuştur
- **WHEN** `/history` sayfasında `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/history?page=2` olur
- **AND** yalnızca ilk okunan yazı görünür

### Requirement: Sayfadan geçmişi silme
`/history` sayfasında her yazının `Sil` butonu o kaydı sayfa yenilenmeden kaldırmalıdır (SHALL). `Tümünü Sil` butonu `Evet, Sil` ve `Vazgeç` ile onay istemeli, yalnızca `Evet, Sil` bütün geçmişi silmelidir (MUST).

#### Scenario: AC-reading-history-019 Tek yazıyı sayfadan silme
- **GIVEN** kullanıcının geçmişinde `A` ve `B` yazıları vardır ve `/history` sayfasındadır
- **WHEN** `A` yazısının `Sil` butonuna basar
- **THEN** yalnızca `B` görünür
- **AND** sayfa yenilendikten sonra da yalnızca `B` görünür

#### Scenario: AC-reading-history-020 Hepsini onayla silme
- **GIVEN** kullanıcının geçmişinde iki yazı vardır ve `/history` sayfasındadır
- **WHEN** `Tümünü Sil` ve `Vazgeç` butonlarına basar, sonra `Tümünü Sil` ve `Evet, Sil` butonlarına basar
- **THEN** `Vazgeç` sonrasında iki yazı da görünür
- **AND** `Evet, Sil` sonrasında `.empty-feed-message` metni `Okuma geçmişiniz boş.` olur

### Requirement: Sayfadan geçmiş tutmayı kapatma
`/history` sayfasında `Okuma geçmişimi tut` onay kutusu ayarı göstermeli ve değişince kaydetmelidir (SHALL).

#### Scenario: AC-reading-history-021 Kutuyu kapatma
- **GIVEN** yeni bir kullanıcı `/history` sayfasındadır ve `Okuma geçmişimi tut` kutusu işaretlidir
- **WHEN** kutunun işaretini kaldırır, bir yazının sayfasını açar ve `/history` adresine döner
- **THEN** kutu işaretsizdir
- **AND** `.empty-feed-message` metni `Okuma geçmişiniz boş.` olur

### Requirement: Okuma Geçmişi sayfasının oturumsuz ve dar ekran hali
`/history` adresini açan oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (SHALL). Uzun yazı başlığı dar ekranda sayfayı yatay kaydırmamalıdır (MUST NOT).

#### Scenario: AC-reading-history-022 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/history` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-reading-history-023 Uzun başlık telefonda taşmaz
- **GIVEN** kullanıcı başlığı 100 karakterlik boşluksuz bir yazıyı okumuştur; ekran 360x740 px'tir
- **WHEN** `/history` adresini açar
- **THEN** başlığın tamamı görünür
- **AND** sayfa yatay kaydırılamaz
