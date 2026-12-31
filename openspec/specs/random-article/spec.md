# random-article Specification

## Purpose

Okuyucunun ne okuyacağını seçmeden, ana sayfadaki bir düğmeyle rastgele bir yazı açmasını tanımlar.

## Requirements

### Requirement: Rastgele yazı alma
Sistem, `GET /api/random-article` isteğine 200 ile, yayımlanmış ve silinmemiş yazılar arasından rastgele birini `article` alanında liste öğesi biçiminde (`body` olmadan) döndürmelidir (SHALL). Aday yoksa `article` `null` olmalıdır (MUST). Oturum istenmemeli; geçersiz token'lı istek ziyaretçi sayılmalıdır (MUST).

#### Scenario: AC-random-article-001 Ziyaretçi bir yazı alır
- **GIVEN** en az bir yayımlanmış yazı vardır
- **WHEN** istemci `GET /api/random-article` isteğini bir kez `Authorization` header'ı olmadan, bir kez `Authorization: Token gecersiz` ile gönderir
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevapta da `article.slug` için `GET /api/articles/:slug` 200 döner
- **AND** iki cevapta da `article` içinde `body` alanı bulunmaz

#### Scenario: AC-random-article-002 Seçim değişir
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş, sonra başka bir yazar `X` ve `Y` yazılarını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` isteğini 40 kez gönderir
- **THEN** her cevaptaki `article.slug` `X` ya da `Y` olur
- **AND** cevaplarda hem `X` hem `Y` görülür

### Requirement: Okunan ve kendi yazısı çıkmaz
Geçerli token'lı `GET /api/random-article` isteğinde sistem, token sahibinin kendi yazısını ve daha önce okuduğu yazıyı döndürmemelidir (MUST NOT). Okuma, okuma geçmişi kapalı olsa ya da geçmişten silinse de sayılmalıdır (SHALL).

#### Scenario: AC-random-article-003 Yalnızca okunmamış yazı gelir
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş, sonra başka bir yazar `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` çağırır
- **THEN** `article.slug` `X` olur

#### Scenario: AC-random-article-004 Kendi yazısı gelmez
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş, sonra kendisi `K`, başka bir yazar `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` isteğini 10 kez gönderir
- **THEN** her cevaptaki `article.slug` `X` olur

#### Scenario: AC-random-article-005 Geçmişi silmek yazıyı geri getirmez
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş, sonra `DELETE /api/user/history` çağırmış ve okuma geçmişini kapatmıştır
- **AND** başka bir yazar sonradan `X` yazısını yayımlamış ve kullanıcı `X` yazısını da okumuştur
- **WHEN** kullanıcı `GET /api/random-article` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"article": null}` olur

### Requirement: Engellenen ve susturulan yazılar çıkmaz
Geçerli token'lı `GET /api/random-article` isteğinde sistem, token sahibinin engellediği ya da sessize aldığı kullanıcıların yazılarını ve susturduğu etiketlerden birini taşıyan yazıları döndürmemelidir (MUST NOT).

#### Scenario: AC-random-article-006 Engellenen yazarın yazısı gelmez
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş ve `B` yazarını engellemiştir
- **AND** sonra `B` bir yazı, başka bir yazar `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` isteğini 10 kez gönderir
- **THEN** her cevaptaki `article.slug` `X` olur

#### Scenario: AC-random-article-007 Susturulan etiketli yazı gelmez
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş ve `t` etiketini susturmuştur
- **AND** sonra başka bir yazar `t` etiketli bir yazı ve etiketsiz `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` isteğini 10 kez gönderir
- **THEN** her cevaptaki `article.slug` `X` olur

#### Scenario: AC-random-article-013 Sessize alınan yazarın yazısı gelmez
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş ve `S` yazarını sessize almıştır
- **AND** sonra `S` bir yazı, başka bir yazar `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `GET /api/random-article` isteğini 10 kez gönderir
- **THEN** her cevaptaki `article.slug` `X` olur

#### Scenario: AC-random-article-008 Açılacak yazı kalmaz
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş ve `B` yazarını engellemiştir
- **AND** sonra yalnızca şunlar eklenmiştir: kullanıcının kendi yazısı, `B` yazarının yazısı, başka bir yazarın taslağı ve başka bir yazarın yayımlayıp sildiği yazı
- **WHEN** kullanıcı `GET /api/random-article` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"article": null}` olur

### Requirement: Ana sayfada Şansıma düğmesi
Web uygulaması, ana sayfanın `/` adresinde (bütün sekmelerde) ziyaretçiye ve oturumlu kullanıcıya `Şansıma` düğmesi göstermeli (SHALL); düğme rastgele yazının `/article/<slug>` sayfasını açmalıdır (MUST). Etiket sayfasında düğme bulunmamalıdır (MUST NOT).

#### Scenario: AC-random-article-009 Ziyaretçi düğmeyle yazı açar
- **GIVEN** en az bir yayımlanmış yazı vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `Şansıma` düğmesine basar
- **THEN** adres `GET /api/random-article` cevabındaki yazının `/article/<slug>` adresi olur
- **AND** sayfada o yazının başlığı görünür

#### Scenario: AC-random-article-010 Düğmenin göründüğü yerler
- **GIVEN** oturumlu kullanıcı vardır ve ekran 360x740 px'tir
- **WHEN** kullanıcı sırayla `/`, `/?feed=following`, `/?feed=popular` ve `/tag/<etiket>` adreslerini açar
- **THEN** ilk üç adreste `Şansıma` düğmesi görünür ve yatayda tamamen ekranın içindedir
- **AND** etiket sayfasında `Şansıma` düğmesi bulunmaz

### Requirement: Şansıma düğmesinin sonuç mesajları
Açacak yazı yoksa web uygulaması ana sayfada kalıp `Açacak yazı kalmadı.` göstermelidir (SHALL). İstek başarısız olursa ana sayfada kalıp `İstek tamamlanamadı` göstermeli ve düğme yeniden basılabilir olmalıdır (MUST).

#### Scenario: AC-random-article-011 Okuyunca açacak yazı kalmaz
- **GIVEN** yeni bir kullanıcı yayımlanmış bütün yazıları okumuş, sonra başka bir yazar `X` yazısını yayımlamıştır
- **WHEN** kullanıcı `/` sayfasında `Şansıma` düğmesine basar, `X` okunmuş olarak kaydedildikten sonra `/` sayfasına dönüp düğmeye yeniden basar
- **THEN** ilk basışta adres `/article/<X'in slug'ı>` olur
- **AND** ikinci basışta `Açacak yazı kalmadı.` metni görünür
- **AND** ikinci basışta adres `/` olarak kalır

#### Scenario: AC-random-article-012 İstek başarısız olur
- **GIVEN** ziyaretçi `/` sayfasındadır ve `GET /api/random-article` 500 döner
- **WHEN** `Şansıma` düğmesine basar
- **THEN** `İstek tamamlanamadı` metni görünür
- **AND** adres `/` olarak kalır
- **AND** `Şansıma` düğmesi basılabilir durumdadır
