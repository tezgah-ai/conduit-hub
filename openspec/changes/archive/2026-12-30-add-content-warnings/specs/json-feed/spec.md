## MODIFIED Requirements

### Requirement: JSON Feed öğesinin içeriği
Her JSON Feed öğesi RSS öğesindeki bilgileri taşımalıdır (SHALL): değişmeyen kimlik `id`, sayfanın tam adresi `url`, başlık `title`, yayın zamanı `date_published`, açıklama `content_text` ve yazarın kullanıcı adı `authors`. Metinler düz metin olarak, yazıldığı gibi verilir. İçerik uyarısı olan yazıda `content_text` `İçerik uyarısı: <uyarı> — <açıklama>` olmalıdır (MUST).

#### Scenario: AC-json-feed-011 Öğenin alanları
- **GIVEN** yayımlanmış bir yazı
- **WHEN** yazarın JSON Feed adresi istenir
- **THEN** öğenin `id` değeri yazının RSS `guid` değerine eşittir
- **AND** `url` web adresinin `/article/<slug>` sayfasının tam adresidir
- **AND** `title` yazının başlığıdır
- **AND** `date_published` yazının `createdAt` zamanının saniyeye kadar `YYYY-MM-DDTHH:MM:SSZ` biçimidir
- **AND** `content_text` yazının açıklamasıdır
- **AND** `authors` yalnızca `name` değeri yazarın kullanıcı adı olan tek bir kayıttır

#### Scenario: AC-json-feed-012 Başlık değişince kimlik aynı kalır
- **GIVEN** JSON Feed listesinde bir kez görülmüş yayımlanmış bir yazı
- **WHEN** yazarı başlığını değiştirdikten sonra JSON Feed adresi yeniden istenir
- **THEN** yazının `id` değeri öncekiyle aynıdır
- **AND** `url` yazının yeni `slug`'ını taşır

#### Scenario: AC-json-feed-013 HTML ve özel karakter içeren metin
- **GIVEN** başlığı `A & B <c>`, açıklaması `<img src=x onerror=alert(1)> & "son"` olan yayımlanmış bir yazı
- **WHEN** yazarın JSON Feed adresi istenir
- **THEN** `title` metni `A & B <c>` olur
- **AND** `content_text` metni açıklamanın aynısıdır
- **AND** öğede `content_html` alanı yoktur

#### Scenario: AC-json-feed-015 Uyarılı yazının metni
- **GIVEN** uyarısı `<b>yas</b>`, açıklaması `Bir veda` olan yayımlanmış bir yazı
- **WHEN** yazarın JSON Feed adresi istenir
- **THEN** öğenin `content_text` değeri `İçerik uyarısı: <b>yas</b> — Bir veda` olur
