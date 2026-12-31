# discussed-articles Specification

## Purpose

Okuyucunun son yedi günde hangi yazılarda sohbet döndüğünü ana sayfada yorum sayısıyla görmesini tanımlar.

## Requirements

### Requirement: Son yedi günde en çok yorum alan yazılar
Sistem, `GET /api/discussed-articles` isteğine oturum istemeden 200 ve `articles` dizisi döndürmelidir (SHALL): son yedi günde en az bir yorum almış, yayımlanmış ve silinmemiş en fazla beş yazı. Öğeler liste öğesi biçiminde (`body` olmadan) ve `commentsCount` alanlı olmalı, `commentsCount` çoktan aza, eşitlikte yeni yazıdan eskiye sıralanmalıdır (MUST).

#### Scenario: AC-discussed-articles-001 En çok yorum alan beş yazı sırayla döner
- **GIVEN** `GET /api/discussed-articles` cevabındaki en büyük `commentsCount` değeri `M` olarak okunmuştur (liste boşsa `0`)
- **AND** yeni bir yazar `A`, `B`, `C`, `D`, `E`, `F` yazılarını yayımlamış; bunlara sırasıyla `M+6`, `M+5`, `M+4`, `M+3`, `M+2`, `M+1` yorum yazılmıştır
- **WHEN** istemci `GET /api/discussed-articles` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `articles` içindeki `slug` değerleri sırasıyla `A`, `B`, `C`, `D`, `E` yazılarınındır
- **AND** `commentsCount` değerleri sırasıyla `M+6`, `M+5`, `M+4`, `M+3`, `M+2` olur
- **AND** öğelerde `body` alanı bulunmaz

#### Scenario: AC-discussed-articles-002 Eşit yorumda yeni yazı önce gelir
- **GIVEN** yeni bir yazar önce `A`, sonra `B` yazısını yayımlamış ve her ikisine listedeki en büyük sayıdan bir fazla, eşit sayıda yorum yazılmıştır
- **WHEN** istemci `GET /api/discussed-articles` isteğini gönderir
- **THEN** `articles` içindeki ilk iki `slug` sırasıyla `B` ve `A` yazılarınındır

### Requirement: Sayılan yorumlar
Sistem, `commentsCount` değerine son yedi günde yazılmış, silinmemiş ve gizlenmemiş yorumları, cevaplar dahil, saymalıdır (SHALL). Silinen ve gizlenen yorum sayılmamalıdır (MUST NOT).

#### Scenario: AC-discussed-articles-003 Silinen ve gizlenen yorum sayılmaz
- **GIVEN** bir yazıya listedeki en büyük sayıdan üç fazla yorum yazılmıştır ve bunlardan biri başka bir yoruma cevaptır
- **AND** yorumlardan biri sahibi tarafından silinmiş, bir başkası yazı sahibi tarafından gizlenmiştir
- **WHEN** istemci `GET /api/discussed-articles` isteğini gönderir
- **THEN** yazının `commentsCount` değeri yazılan yorum sayısının iki eksiğidir

#### Scenario: AC-discussed-articles-004 Sayılacak yorumu kalmayan yazı listelenmez
- **GIVEN** bir yazının tek yorumu silinmiş, ikinci bir yazının tek yorumu gizlenmiştir
- **WHEN** istemci `GET /api/discussed-articles` isteğini gönderir
- **THEN** `articles` içinde bu iki yazı bulunmaz
- **AND** her öğenin `commentsCount` değeri en az `1` olur

#### Scenario: AC-discussed-articles-005 Silinen yazı listelenmez
- **GIVEN** listede ilk sırada duran bir yazı yazarı tarafından silinmiştir
- **WHEN** istemci `GET /api/discussed-articles` isteğini gönderir
- **THEN** `articles` içinde bu yazı bulunmaz

### Requirement: Engellenen ve susturulan yazılar listede çıkmaz
Geçerli token'lı `GET /api/discussed-articles` isteğinde sistem, token sahibinin engellediği ya da sessize aldığı kullanıcıların yazılarını ve susturduğu etiketlerden birini taşıyan başkasına ait yazıları döndürmemelidir (MUST NOT). Geçersiz token'lı istek ziyaretçi sayılmalıdır (MUST).

#### Scenario: AC-discussed-articles-006 Engellenen yazarın yazısı çıkmaz
- **GIVEN** `B` yazarının yazısı listede ilk sıradadır ve `ali` `B` yazarını engellemiştir
- **WHEN** `GET /api/discussed-articles` bir kez `ali` token'ıyla, bir kez `Authorization: Token gecersiz` ile çağrılır
- **THEN** `ali` cevabında `B` yazarının yazısı bulunmaz
- **AND** geçersiz token'lı istek 200 döner ve ilk öğe `B` yazarının yazısıdır

#### Scenario: AC-discussed-articles-007 Sessize alınan yazar ve susturulan etiket çıkmaz
- **GIVEN** listenin ilk iki sırasında `S` yazarının bir yazısı ve başka bir yazarın `t` etiketli yazısı vardır
- **AND** `ali` `S` yazarını sessize almış ve `t` etiketini susturmuştur
- **WHEN** `ali` `GET /api/discussed-articles` çağırır
- **THEN** `articles` içinde bu iki yazı bulunmaz

### Requirement: Ana sayfada Bu Hafta Konuşulanlar bölümü
Web uygulaması, `/` adresinde (bütün sekmelerde) `.sidebar` içinde etiketlerin altındaki `.discussed-articles` alanında `Bu Hafta Konuşulanlar` başlığıyla API'nin döndürdüğü yazıları aynı sırayla göstermelidir (SHALL). Her öğe yazıya giden başlık linki ve `N yorum` metni taşımalıdır (MUST). Etiket sayfasında alan bulunmamalıdır (MUST NOT).

#### Scenario: AC-discussed-articles-008 Başlık ve yorum sayısı görünür
- **GIVEN** son yedi günde yorum almış en az bir yazı vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.sidebar` içindeki `.discussed-articles` alanında `Bu Hafta Konuşulanlar` başlığı görünür
- **AND** alandaki başlık linkleri `GET /api/discussed-articles` cevabındaki başlıklarla aynı sıradadır
- **AND** her öğede o yazının `commentsCount` değeriyle `N yorum` metni görünür

#### Scenario: AC-discussed-articles-009 Başlık yazıyı açar
- **GIVEN** ziyaretçi `/` sayfasında `.discussed-articles` alanını görmektedir
- **WHEN** alandaki ilk başlık linkine tıklar
- **THEN** adres o yazının `/article/<slug>` adresi olur

#### Scenario: AC-discussed-articles-010 Bölümün göründüğü yerler
- **GIVEN** oturumlu kullanıcı vardır ve son yedi günde yorum almış, `t` etiketli bir yazı vardır
- **WHEN** kullanıcı sırayla `/`, `/?feed=following`, `/?feed=popular` ve `/tag/<t>` adreslerini açar
- **THEN** ilk üç adreste `.discussed-articles` alanı görünür
- **AND** etiket sayfasında `.discussed-articles` alanı bulunmaz

#### Scenario: AC-discussed-articles-011 Engellenen yazar bölümde görünmez
- **GIVEN** `B` yazarının yazısı listede ilk sıradadır ve `ali` `B` yazarını engellemiştir
- **WHEN** `ali` oturumuyla `/` adresini açar
- **THEN** `.discussed-articles` içinde bu yazının başlığı bulunmaz

### Requirement: Gösterilecek yazı yoksa bölüm görünmez
Liste boşsa ya da istek başarısız olursa web uygulaması `.discussed-articles` alanını ve başlığını göstermemelidir (MUST NOT); ana sayfanın geri kalanı görünmeye devam etmelidir (MUST).

#### Scenario: AC-discussed-articles-012 Hiç yorum yokken
- **GIVEN** `GET /api/discussed-articles` 200 ile `{"articles": []}` döner
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada `Bu Hafta Konuşulanlar` metni bulunmaz
- **AND** `.sidebar` içinde `Popüler Etiketler` metni görünür

#### Scenario: AC-discussed-articles-013 Liste alınamaz
- **GIVEN** yayımlanmış yazılar vardır ve `GET /api/discussed-articles` 500 döner
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada `.discussed-articles` alanı bulunmaz
- **AND** `.article-preview` kartları görünür

### Requirement: Bölümde içerik uyarısı ve dar ekran
Web uygulaması, `.discussed-articles` alanındaki içerik uyarılı yazıda `İçerik uyarısı: <uyarı>` yazan `.content-warning-label` öğesini göstermelidir (SHALL). Alan 360 px genişlikte uzun başlıkta bile sayfayı yatay kaydırmamalıdır (MUST NOT).

#### Scenario: AC-discussed-articles-014 Uyarılı ve uzun başlıklı yazı telefonda
- **GIVEN** listede ilk sırada, başlığı boşluksuz 100 karakter olan içerik uyarılı bir yazı vardır
- **WHEN** ziyaretçi 360 px genişlikteki ekranda `/` adresini açar
- **THEN** `.discussed-articles` içinde o yazının öğesinde `İçerik uyarısı: <uyarı>` görünür
- **AND** sayfa yatay olarak kaymaz
