# reading-summary Specification

## Purpose

Giriş yapmış okuyucunun son sekiz haftada kaç yazı okuduğunu, en çok hangi etiketleri ve yazarları okuduğunu yalnızca kendisinin görmesini tanımlar.

## Requirements

### Requirement: Son sekiz haftanın özeti
`GET /api/user/reading-summary`, 200 ile `weeks` alanında içinde bulunulan hafta başta olmak üzere sekiz haftayı `start`, `end`, `articlesCount`, `tags` ve `authors` alanlarıyla döndürmelidir (SHALL). Hafta Türkiye saatiyle (UTC+3) Pazartesi başlar, Pazar biter; yazı, geçmişteki `readAt` zamanının haftasında bir kez sayılır (MUST).

#### Scenario: AC-reading-summary-001 Bu haftanın okumaları ve sekiz hafta
- **GIVEN** yeni bir kullanıcı bu hafta başka yazarların üç yazısı için `POST /api/articles/:slug/reads` çağırmıştır
- **WHEN** kullanıcı `GET /api/user/reading-summary` çağırır
- **THEN** HTTP status 200 döner ve `weeks` dizisinde sekiz öğe bulunur
- **AND** `weeks[0].start` içinde bulunulan haftanın Pazartesi, `weeks[0].end` Pazar tarihidir (`YYYY-MM-DD`)
- **AND** her sonraki öğenin `start` değeri bir öncekinden yedi gün eskidir
- **AND** `weeks[0].articlesCount` `3`, öteki yedi öğenin `articlesCount` değeri `0` olur
- **AND** öteki yedi öğenin `tags` ve `authors` alanları `[]` olur

#### Scenario: AC-reading-summary-002 Yeniden okunan yazı bir kez sayılır
- **GIVEN** yeni bir kullanıcı `x` etiketli bir yazıyı okumuştur
- **WHEN** aynı yazıyı yeniden okur ve özeti ister
- **THEN** `weeks[0].articlesCount` `1` olur
- **AND** `weeks[0].tags` `[{"name": "x", "count": 1}]` olur

### Requirement: En çok okunan etiketler ve yazarlar
Her haftanın `tags` alanı o haftanın yazılarında en çok geçen en fazla üç etiketi `{name, count}`, `authors` alanı en çok okunan en fazla üç yazarı `{username, count}` olarak içermelidir (SHALL). Sıra `count` büyükten küçüğe, eşitlikte ad artan olmalıdır (MUST).

#### Scenario: AC-reading-summary-003 İlk üç etiket ve eşitlik
- **GIVEN** yeni bir kullanıcı bu hafta etiketleri sırasıyla `[d, c]`, `[d, b]` ve `[d, c, a]` olan üç yazı okumuştur
- **WHEN** kullanıcı özeti ister
- **THEN** `weeks[0].tags` sırasıyla `d` (3), `c` (2), `a` (1) öğelerinden oluşur

#### Scenario: AC-reading-summary-004 İlk üç yazar
- **GIVEN** yeni bir kullanıcı adları alfabe sırasıyla `p`, `q`, `r`, `s` olan dört yeni yazardan `s`'nin iki, ötekilerin birer yazısını okumuştur
- **WHEN** kullanıcı özeti ister
- **THEN** `weeks[0].authors` sırasıyla `s` (2), `p` (1), `q` (1) öğelerinden oluşur

#### Scenario: AC-reading-summary-005 Okuması olmayan kullanıcı
- **GIVEN** hiç yazı okumamış yeni bir kullanıcı vardır
- **WHEN** kullanıcı özeti ister
- **THEN** HTTP status 200 döner
- **AND** sekiz öğenin her birinde `articlesCount` `0`, `tags` `[]` ve `authors` `[]` olur

### Requirement: Özet okuma geçmişini izler
Özet yalnızca istek anındaki okuma geçmişinden hesaplanmalıdır (SHALL). Geçmişten silinen ve silinmiş yazılar sayılmamalıdır (MUST NOT). Geçmiş tutma kapalıyken var olan kayıtlar sayılmaya devam etmeli ve cevaptaki `enabled` alanı geçmiş ayarını bildirmelidir (MUST).

#### Scenario: AC-reading-summary-006 Geçmişten silinen yazı sayılmaz
- **GIVEN** yeni bir kullanıcı bu hafta iki yazı okumuştur
- **WHEN** birini `DELETE /api/user/history/:slug` ile siler ve özeti ister
- **THEN** `weeks[0].articlesCount` `1` olur

#### Scenario: AC-reading-summary-007 Silinen yazı sayılmaz
- **GIVEN** yeni bir kullanıcı bu hafta bir yazarın yazısını okumuştur
- **WHEN** yazar yazıyı siler ve kullanıcı özeti ister
- **THEN** `weeks[0].articlesCount` `0` olur
- **AND** `weeks[0].authors` `[]` olur

#### Scenario: AC-reading-summary-008 Geçmiş tutma kapalı
- **GIVEN** yeni bir kullanıcı `A` yazısını okumuş, geçmiş tutmayı kapatmış ve `B` yazısını okumuştur
- **WHEN** kullanıcı özeti ister
- **THEN** `weeks[0].articlesCount` `1` olur
- **AND** `enabled` alanı `false` olur

### Requirement: Özet yalnızca sahibinindir
`GET /api/user/reading-summary` token yoksa ya da geçersizse 401 döndürmeli, cevap yalnızca token sahibinin okumalarından hesaplanmalıdır (SHALL). Başka hiç kimse, okunan yazının yazarı dahil, bu özeti görememelidir (MUST NOT).

#### Scenario: AC-reading-summary-009 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `GET /api/user/reading-summary` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-reading-summary-010 Yazar okuyucunun özetini göremez
- **GIVEN** yeni bir okuyucu yeni bir yazarın yazısını okumuştur
- **WHEN** yazar kendi özetini ister
- **THEN** `weeks[0].articlesCount` `0` olur

### Requirement: Okuma Özeti sayfası
Web uygulaması, `/history` sayfasında `/reading-summary` adresine giden `Okuma Özeti` linkini göstermelidir (SHALL). O sayfa sekiz haftayı en yeni üstte, her biri `.reading-week` içinde tarih aralığı, yazı sayısı, etiketler ve yazar adlarıyla göstermelidir (MUST). Yazar adı profiline gitmelidir (MUST).

#### Scenario: AC-reading-summary-011 Geçmişten özete
- **GIVEN** oturumlu kullanıcı web'de `x` etiketli bir yazının sayfasını açmış ve `/history` sayfasındadır
- **WHEN** `Okuma Özeti` linkine tıklar
- **THEN** adres `/reading-summary` olur ve sekiz `.reading-week` öğesi görünür
- **AND** ilk öğede `Bu hafta`, `1 yazı`, `x (1)` ve `<yazar> (1)` görünür
- **AND** öteki yedi öğede `Okuduğunuz yazı yok.` görünür
- **AND** `<yazar>` adına tıklanınca adres yazarın profil sayfası olur

### Requirement: Kapalı geçmiş ve oturumsuz ziyaretçi
Geçmiş tutma kapalıyken özet sayfası `Okuma geçmişi kapalı; yeni okumalar özete girmez.` metnini göstermeli, açıkken göstermemelidir (SHALL). `/reading-summary` adresini açan oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-reading-summary-012 Kapalı geçmiş notu
- **GIVEN** oturumlu kullanıcı geçmiş tutmayı kapatmıştır
- **WHEN** `/reading-summary` adresini açar
- **THEN** `Okuma geçmişi kapalı; yeni okumalar özete girmez.` metni görünür

#### Scenario: AC-reading-summary-013 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/reading-summary` adresini açar
- **THEN** adres `/login` olur

### Requirement: Dar ekranda özet
Uzun etiket ve yazar adları dar ekranda özet sayfasını yatay kaydırmamalıdır (MUST NOT).

#### Scenario: AC-reading-summary-014 Uzun etiket telefonda taşmaz
- **GIVEN** kullanıcı 80 karakterlik boşluksuz etiketi olan bir yazıyı okumuştur; ekran 360x740 px'tir
- **WHEN** `/reading-summary` adresini açar
- **THEN** etiketin tamamı görünür
- **AND** sayfa yatay kaydırılamaz
