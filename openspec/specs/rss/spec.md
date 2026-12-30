# rss Specification

## Purpose

Okuyucuların bir yazarın ya da bir etiketin yayımlanmış yazılarını RSS okuyucusundan takip edebilmesini sağlar.

## Requirements

### Requirement: Yazar ve etiket RSS adresleri
Sistem, `/api/rss/authors/<username>` adresinde yazarın, `/api/rss/tags/<etiket>` adresinde etiketin yazılarını oturum istemeden RSS 2.0 olarak sunmalıdır (SHALL). Kullanıcı adı ve etiket birebir eşleşir.

#### Scenario: AC-rss-001 Yazarın RSS adresi
- **GIVEN** iki yayımlanmış yazısı olan bir yazar ve başka bir yazarın yayımlanmış bir yazısı
- **WHEN** oturum açmadan `GET /api/rss/authors/<username>` istenir
- **THEN** cevap 200 döner
- **AND** `Content-Type` `application/rss+xml` ile başlar
- **AND** gövde kök öğesi `rss` ve `version` değeri `2.0` olan geçerli bir XML'dir
- **AND** `item` başlıkları yalnızca o yazarın iki yazısıdır, yeni yayımlanan önce
- **AND** `channel` içindeki `title` yazarın kullanıcı adını içerir
- **AND** `channel` içindeki `link` web adresinin `/profile/<username>` sayfasıdır
- **AND** `channel` içinde boş olmayan bir `description` vardır

#### Scenario: AC-rss-002 Etiketin RSS adresi
- **GIVEN** aynı etiketi taşıyan, iki ayrı yazarın birer yayımlanmış yazısı ve bu etiketi taşımayan bir yazı
- **WHEN** `GET /api/rss/tags/<etiket>` istenir
- **THEN** cevap 200 döner
- **AND** `item` başlıkları yalnızca etiketi taşıyan iki yazıdır, yeni yayımlanan önce
- **AND** `channel` içindeki `title` etiketin adını içerir
- **AND** `channel` içindeki `link` web adresinin `/tag/<etiket>` sayfasıdır

#### Scenario: AC-rss-003 Boşluklu ve Türkçe karakterli etiket
- **GIVEN** `gezi notları` etiketli yayımlanmış bir yazı
- **WHEN** etiket URL kodlamasıyla yazılarak RSS adresi istenir
- **THEN** cevap 200 döner
- **AND** yazı `item` olarak listededir

#### Scenario: AC-rss-004 Olmayan yazar
- **GIVEN** hiç kimsenin kullanmadığı bir kullanıcı adı
- **WHEN** o adın RSS adresi istenir
- **THEN** cevap 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

#### Scenario: AC-rss-005 Hiç kullanılmamış etiket
- **GIVEN** hiçbir yazıda bulunmayan bir etiket
- **WHEN** o etiketin RSS adresi istenir
- **THEN** cevap 200 döner
- **AND** `channel` içinde hiç `item` yoktur

#### Scenario: AC-rss-006 Yayımlanmış yazısı olmayan yazar
- **GIVEN** yalnızca taslağı olan bir yazar
- **WHEN** yazarın RSS adresi istenir
- **THEN** cevap 200 döner
- **AND** `channel` içinde hiç `item` yoktur

### Requirement: RSS listesindeki yazılar
RSS adresleri yalnızca yayımlanmış, silinmemiş yazıları yayın zamanına göre yeniden eskiye, en çok 20 tane listelemelidir (SHALL). Taslak, zamanı gelmemiş ve silinmiş yazı, yazarın oturumuyla istense de listelenmez.

#### Scenario: AC-rss-007 Taslak, zamanlanmış ve silinmiş yazı çıkmaz
- **GIVEN** aynı etiketi taşıyan bir yayımlanmış yazı, bir taslak, yayın zamanı ileride olan bir yazı ve silinmiş bir yazı
- **WHEN** yazarın token'ıyla yazar ve etiket RSS adresleri istenir
- **THEN** yazar adresindeki tek `item` yayımlanmış yazıdır
- **AND** etiket adresindeki tek `item` yayımlanmış yazıdır

#### Scenario: AC-rss-008 Zamanı gelen yazı çıkar
- **GIVEN** yayın zamanı birkaç saniye sonrası olan bir yazı
- **WHEN** yayın zamanı geçtikten sonra yazarın RSS adresi istenir
- **THEN** yazı `item` olarak listededir

#### Scenario: AC-rss-009 Son yirmi yazı
- **GIVEN** 21 yayımlanmış yazısı olan bir yazar
- **WHEN** yazarın RSS adresi istenir
- **THEN** listede 20 `item` vardır
- **AND** ilk yayımlanan yazı listede yoktur

### Requirement: RSS öğesinin içeriği
Her RSS öğesi yazının başlığını, sayfasının tam web adresini, yayın zamanını, açıklamasını, yazarının kullanıcı adını ve değişmeyen bir kimliği taşımalıdır (SHALL). Yazarın metni, ne olursa olsun geçerli XML içinde düz metin olarak verilir. İçerik uyarısı olan yazıda açıklamanın önüne `İçerik uyarısı: <uyarı> — ` eklenmelidir (MUST).

#### Scenario: AC-rss-010 Öğenin alanları
- **GIVEN** yayımlanmış bir yazı
- **WHEN** yazarın RSS adresi istenir
- **THEN** `item` içindeki `title` yazının başlığıdır
- **AND** `link` web adresinin `/article/<slug>` sayfasının tam adresidir
- **AND** `pubDate` yazının `createdAt` zamanının saniyeye kadar RFC 822 biçimidir
- **AND** `description` yazının açıklamasıdır
- **AND** `dc:creator` yazarın kullanıcı adıdır
- **AND** `guid` boş değildir ve `isPermaLink` değeri `false`'tur

#### Scenario: AC-rss-011 Başlık değişince kimlik aynı kalır
- **GIVEN** RSS listesinde bir kez görülmüş yayımlanmış bir yazı
- **WHEN** yazarı başlığını değiştirdikten sonra RSS adresi yeniden istenir
- **THEN** yazının `guid` değeri öncekiyle aynıdır
- **AND** `link` yazının yeni `slug`'ını taşır

#### Scenario: AC-rss-012 HTML ve özel karakter içeren metin
- **GIVEN** başlığı `A & B <c>`, açıklaması `<img src=x onerror=alert(1)> & "son"` olan yayımlanmış bir yazı
- **WHEN** yazarın RSS adresi istenir ve XML ayrıştırılır
- **THEN** `title` metni `A & B <c>` olur
- **AND** `description` metni `<` karakteri içermez
- **AND** `description` metnindeki HTML entity'leri çözülünce yazının açıklaması aynen elde edilir

#### Scenario: AC-rss-013 XML'de yasak denetim karakteri
- **GIVEN** başlığında `U+0001` denetim karakteri olan yayımlanmış bir yazı
- **WHEN** yazarın RSS adresi istenir
- **THEN** cevap 200 döner
- **AND** gövde ayrıştırılabilen geçerli bir XML'dir
- **AND** `title` başlığın o karakter çıkarılmış halidir

#### Scenario: AC-rss-017 Uyarılı yazının açıklaması
- **GIVEN** uyarısı `<b>yas</b>`, açıklaması `Bir veda` olan yayımlanmış bir yazı
- **WHEN** yazarın RSS adresi istenir ve XML ayrıştırılır
- **THEN** `description` metni `<` karakteri içermez
- **AND** `description` metnindeki HTML entity'leri çözülünce `İçerik uyarısı: <b>yas</b> — Bir veda` elde edilir

### Requirement: RSS kanal metinleri düz metin görünür
RSS `channel` `description` değeri, HTML sayıldığında kullanıcı adını ya da etiketi yazıldığı gibi göstermelidir (SHALL): `<`, `>` ve `&` HTML escape edilir, tırnak işaretleri olduğu gibi kalır. `channel` `title` değeri HTML escape edilmez.

#### Scenario: AC-rss-014 HTML içeren kullanıcı adı
- **GIVEN** kullanıcı adında `<img src=x onerror=alert(1)>` bulunan bir yazar
- **WHEN** yazarın RSS adresi istenir ve XML ayrıştırılır
- **THEN** cevap 200 döner
- **AND** `channel` `description` metni `<` karakteri içermez
- **AND** `channel` `description` metnindeki HTML entity'leri çözülünce `<username> adlı yazarın son yazıları` elde edilir
- **AND** `channel` `title` metni `Conduit: <username>` olur

#### Scenario: AC-rss-015 HTML ve entity içeren etiket
- **GIVEN** `<b>gezi</b> &amp; not` etiketli yayımlanmış bir yazı
- **WHEN** etiketin RSS adresi istenir ve XML ayrıştırılır
- **THEN** cevap 200 döner
- **AND** `channel` `description` metni `<` karakteri içermez
- **AND** `channel` `description` metnindeki HTML entity'leri çözülünce `<b>gezi</b> &amp; not etiketli son yazılar` elde edilir
- **AND** `channel` `title` metni `Conduit: <b>gezi</b> &amp; not` olur

#### Scenario: AC-rss-016 Tırnak işaretli etiket
- **GIVEN** `Ankara'da "kış"` etiketli yayımlanmış bir yazı
- **WHEN** etiketin RSS adresi istenir ve XML ayrıştırılır
- **THEN** `channel` `description` metni `Ankara'da "kış" etiketli son yazılar` olur
