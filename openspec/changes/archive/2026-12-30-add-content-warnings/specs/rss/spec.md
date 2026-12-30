## MODIFIED Requirements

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
