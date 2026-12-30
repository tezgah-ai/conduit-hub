# reading-goal Specification

## Purpose

Giriş yapmış okuyucunun haftalık okuma hedefi koymasını, bu haftaki ilerlemesini yalnızca kendisinin görmesini tanımlar.

## Requirements

### Requirement: Hedefi koyma ve ilerlemeyi okuma
`PUT /api/user/reading-goal` isteğindeki `goal` değeri saklanmalı; `PUT` ve `GET` 200 ile `goal` (hedef yoksa `null`), `articlesCount` ve `enabled` döndürmelidir (SHALL). `articlesCount`, okuma özetindeki içinde bulunulan haftanın yazı sayısı, `enabled` geçmiş tutma ayarı olmalıdır (MUST).

#### Scenario: AC-reading-goal-001 Hedef konur
- **GIVEN** yeni bir kullanıcı bu hafta başka bir yazarın bir yazısını okumuştur
- **WHEN** `{"goal": 3}` gövdesiyle `PUT /api/user/reading-goal`, sonra `GET /api/user/reading-goal` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki gövde de `{"goal": 3, "articlesCount": 1, "enabled": true}` olur

#### Scenario: AC-reading-goal-002 Hedefi olmayan kullanıcı
- **GIVEN** hiç yazı okumamış ve hedef koymamış yeni bir kullanıcı vardır
- **WHEN** kullanıcı `GET /api/user/reading-goal` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"goal": null, "articlesCount": 0, "enabled": true}` olur

#### Scenario: AC-reading-goal-003 Geçmiş kapalıyken yeni okuma sayılmaz
- **GIVEN** yeni bir kullanıcı `A` yazısını okumuş, geçmiş tutmayı kapatmış ve `B` yazısını okumuştur
- **WHEN** kullanıcı `{"goal": 2}` gövdesiyle `PUT /api/user/reading-goal` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"goal": 2, "articlesCount": 1, "enabled": false}` olur

#### Scenario: AC-reading-goal-004 Sayı okuma geçmişini izler
- **GIVEN** yeni bir kullanıcı `A` yazısını iki kez, `B` yazısını bir kez okumuştur
- **WHEN** `GET /api/user/reading-goal` çağırır, `B` yazısını `DELETE /api/user/history/:slug` ile siler ve yeniden çağırır
- **THEN** ilk cevapta `articlesCount` `2` olur
- **AND** ikinci cevapta `articlesCount` `1` olur

### Requirement: Hedefi değiştirme ve kaldırma
Yeni bir `PUT` eski hedefin yerine geçmelidir (SHALL). `DELETE /api/user/reading-goal` hedefi kaldırıp 204 döndürmeli, hedef yokken de 204 döndürmelidir (MUST).

#### Scenario: AC-reading-goal-005 Değiştirme ve kaldırma
- **GIVEN** yeni bir kullanıcının hedefi `3` değeridir
- **WHEN** `{"goal": 5}` gönderir, `GET` çağırır, iki kez `DELETE /api/user/reading-goal` çağırır ve yeniden `GET` çağırır
- **THEN** ilk `GET` cevabında `goal` `5` olur
- **AND** iki `DELETE` cevabında da HTTP status 204 döner
- **AND** son `GET` cevabında `goal` `null` olur

### Requirement: Hedef değerinin sınırları
`goal` 1 ile 100 arasında bir tam sayı olmalıdır (MUST). Eksik ya da `null` değer 422 ve `can't be blank`, başka her değer 422 ve `is invalid` almalı, saklı hedef değişmemelidir (SHALL).

#### Scenario: AC-reading-goal-006 Sınır değerleri
- **GIVEN** yeni bir kullanıcı vardır
- **WHEN** sırayla `{"goal": 1}` ve `{"goal": 100}` gövdeleriyle `PUT /api/user/reading-goal` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** cevaplardaki `goal` değerleri sırasıyla `1` ve `100` olur

#### Scenario: AC-reading-goal-007 Geçersiz değerler
- **GIVEN** yeni bir kullanıcının hedefi `4` değeridir
- **WHEN** sırayla `goal` değeri `0`, `101`, `2.5`, `"5"` ve `true` olan gövdelerle, sonra `{}` ve `{"goal": null}` gövdeleriyle `PUT /api/user/reading-goal` çağırır
- **THEN** ilk beş cevapta HTTP status 422 ve `{"errors": {"goal": ["is invalid"]}}` döner
- **AND** son iki cevapta HTTP status 422 ve `{"errors": {"goal": ["can't be blank"]}}` döner
- **AND** `GET` cevabında `goal` `4` olur

### Requirement: Hedef yalnızca sahibinindir
`/api/user/reading-goal` istekleri token yoksa ya da geçersizse 401 döndürmeli, yalnızca token sahibinin hedefini okuyup değiştirmelidir (SHALL). Hedef profil cevabında bulunmamalıdır (MUST NOT).

#### Scenario: AC-reading-goal-008 Başkası hedefi göremez
- **GIVEN** yeni bir kullanıcının hedefi `7` değeridir
- **WHEN** yeni ikinci bir kullanıcı `GET /api/user/reading-goal` ve ilk kullanıcı için `GET /api/profiles/:username` çağırır
- **THEN** ilk cevapta `goal` `null` olur
- **AND** profil cevabında `goal` ve `weeklyReadingGoal` adlı alan yoktur

#### Scenario: AC-reading-goal-009 Token'sız istekler
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `GET`, `PUT` ve `DELETE /api/user/reading-goal` isteklerini gönderir
- **THEN** üç cevapta da HTTP status 401 döner
- **AND** her gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Sayfada hedef ve ilerleme
`/reading-summary` sayfasının üstündeki `.reading-goal` bölümünde `Haftalık hedef (yazı)` alanı ve `Hedefi Kaydet` butonu olmalıdır (SHALL). Hedef varken `Bu hafta okunan: <sayı> / <hedef> yazı` ve `Hedefi Kaldır` butonu, sayı hedefe ulaşınca da `Hedefe ulaştınız.` görünmelidir (MUST).

#### Scenario: AC-reading-goal-010 Sayfadan hedef koyma
- **GIVEN** hedefi olmayan oturumlu kullanıcı bu hafta bir yazı okumuştur ve `/reading-summary` sayfasındadır
- **WHEN** `Haftalık hedef (yazı)` alanına `3` yazıp `Hedefi Kaydet` butonuna basar
- **THEN** `Bu hafta okunan: 1 / 3 yazı` görünür
- **AND** sayfa yenilendikten sonra da aynı metin görünür
- **AND** `Hedefe ulaştınız.` metni görünmez

#### Scenario: AC-reading-goal-011 Hedefe ulaşma
- **GIVEN** oturumlu kullanıcının hedefi `1` değeridir ve bu hafta bir yazı okumuştur
- **WHEN** `/reading-summary` adresini açar
- **THEN** `Bu hafta okunan: 1 / 1 yazı` görünür
- **AND** `Hedefe ulaştınız.` metni görünür

#### Scenario: AC-reading-goal-012 Sayfadan değiştirme ve kaldırma
- **GIVEN** hedefi `3` olan, yazı okumamış oturumlu kullanıcı `/reading-summary` sayfasındadır
- **WHEN** alana `5` yazıp `Hedefi Kaydet` butonuna, sonra `Hedefi Kaldır` butonuna basar
- **THEN** kaydetmeden sonra `Bu hafta okunan: 0 / 5 yazı` görünür
- **AND** kaldırmadan sonra `Bu hafta okunan:` metni ve `Hedefi Kaldır` butonu görünmez
- **AND** sayfa yenilendikten sonra `Haftalık hedef (yazı)` alanı boştur

#### Scenario: AC-reading-goal-013 Sayfada geçersiz değer
- **GIVEN** hedefi `3` olan oturumlu kullanıcı `/reading-summary` sayfasındadır
- **WHEN** alana `0` yazıp `Hedefi Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Hedef 1 ile 100 arasında bir tam sayı olmalı` görünür
- **AND** sayfa yenilendikten sonra hedef `3` olarak görünür

### Requirement: Kapalı geçmişin hedefe etkisi
Geçmiş tutma kapalıyken `.reading-goal` bölümü, hedef olsun olmasın, `Okuma geçmişi kapalı olduğu için yeni okumalar hedefe sayılmıyor.` metnini ve `/history` adresine giden `Okuma geçmişini aç` linkini göstermelidir (SHALL). Geçmiş açıkken ikisi de görünmemelidir (MUST NOT).

#### Scenario: AC-reading-goal-014 Kapalı geçmişte açıklama
- **GIVEN** oturumlu kullanıcı geçmiş tutmayı kapatmıştır
- **WHEN** `/reading-summary` adresini açar ve `Okuma geçmişini aç` linkine tıklar
- **THEN** tıklamadan önce `Okuma geçmişi kapalı olduğu için yeni okumalar hedefe sayılmıyor.` metni görünür
- **AND** tıklamadan sonra adres `/history` olur

#### Scenario: AC-reading-goal-015 Açık geçmişte açıklama yok
- **GIVEN** geçmiş tutması açık olan oturumlu kullanıcının hedefi `3` değeridir
- **WHEN** `/reading-summary` adresini açar
- **THEN** `.reading-goal` bölümünde `Okuma geçmişi kapalı` metni görünmez
- **AND** `Okuma geçmişini aç` linki görünmez
