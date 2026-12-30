# json-feed Specification

## Purpose

Okuyucuların bir yazarın ya da bir etiketin yayımlanmış yazılarını JSON Feed okuyan bir programla takip edebilmesini sağlar.

## Requirements

### Requirement: Yazar ve etiket JSON Feed adresleri
Sistem, `/api/json-feed/authors/<username>` adresinde yazarın, `/api/json-feed/tags/<etiket>` adresinde etiketin yazılarını oturum istemeden JSON Feed 1.1 olarak sunmalıdır (SHALL). Kullanıcı adı ve etiket, RSS adreslerindeki gibi birebir eşleşir.

#### Scenario: AC-json-feed-001 Yazarın JSON Feed adresi
- **GIVEN** iki yayımlanmış yazısı olan bir yazar ve başka bir yazarın yayımlanmış bir yazısı
- **WHEN** oturum açmadan `GET /api/json-feed/authors/<username>` istenir
- **THEN** cevap 200 döner
- **AND** `Content-Type` `application/feed+json` ile başlar
- **AND** gövdedeki `version` değeri `https://jsonfeed.org/version/1.1` olur
- **AND** `items` başlıkları yalnızca o yazarın iki yazısıdır, yeni yayımlanan önce
- **AND** `title` aynı yazarın RSS `channel` `title` değerine eşittir
- **AND** `description` aynı yazarın RSS `channel` `description` değerinin HTML entity'leri çözülmüş haline eşittir
- **AND** `home_page_url` web adresinin `/profile/<username>` sayfasıdır
- **AND** `feed_url` web adresinin `/api/json-feed/authors/<username>` adresidir

#### Scenario: AC-json-feed-002 Etiketin JSON Feed adresi
- **GIVEN** aynı etiketi taşıyan, iki ayrı yazarın birer yayımlanmış yazısı ve bu etiketi taşımayan bir yazı
- **WHEN** `GET /api/json-feed/tags/<etiket>` istenir
- **THEN** cevap 200 döner
- **AND** `items` başlıkları yalnızca etiketi taşıyan iki yazıdır, yeni yayımlanan önce
- **AND** `title` aynı etiketin RSS `channel` `title` değerine eşittir
- **AND** `description` aynı etiketin RSS `channel` `description` değerinin HTML entity'leri çözülmüş haline eşittir
- **AND** `home_page_url` web adresinin `/tag/<etiket>` sayfasıdır
- **AND** `feed_url` web adresinin `/api/json-feed/tags/<etiket>` adresidir

#### Scenario: AC-json-feed-003 Boşluklu ve Türkçe karakterli etiket
- **GIVEN** `gezi notları` etiketli yayımlanmış bir yazı
- **WHEN** etiket URL kodlamasıyla yazılarak JSON Feed adresi istenir
- **THEN** cevap 200 döner
- **AND** yazı `items` listesindedir
- **AND** `feed_url` adresi istendiğinde aynı yazıyı içeren 200 cevabı alınır

#### Scenario: AC-json-feed-004 Olmayan yazar
- **GIVEN** hiç kimsenin kullanmadığı bir kullanıcı adı
- **WHEN** o adın JSON Feed adresi istenir
- **THEN** cevap 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

#### Scenario: AC-json-feed-005 Hiç kullanılmamış etiket
- **GIVEN** hiçbir yazıda bulunmayan bir etiket
- **WHEN** o etiketin JSON Feed adresi istenir
- **THEN** cevap 200 döner
- **AND** `items` boş bir listedir

#### Scenario: AC-json-feed-006 Yayımlanmış yazısı olmayan yazar
- **GIVEN** yalnızca taslağı olan bir yazar
- **WHEN** yazarın JSON Feed adresi istenir
- **THEN** cevap 200 döner
- **AND** `items` boş bir listedir

#### Scenario: AC-json-feed-007 Geçersiz token
- **GIVEN** bir yayımlanmış yazısı olan bir yazar
- **WHEN** yazarın JSON Feed adresi geçersiz bir `Authorization` header'ı ile istenir
- **THEN** cevap 200 döner
- **AND** yazı `items` listesindedir

#### Scenario: AC-json-feed-014 HTML içeren kullanıcı adı ve etiket
- **GIVEN** kullanıcı adında `<b>ada</b> &` bulunan bir yazar ve `<b>gezi</b> &amp; not` etiketli yayımlanmış yazısı
- **WHEN** yazarın ve etiketin JSON Feed adresleri istenir
- **THEN** yazar adresindeki `description` tam olarak `<username> adlı yazarın son yazıları` olur
- **AND** etiket adresindeki `description` tam olarak `<b>gezi</b> &amp; not etiketli son yazılar` olur

### Requirement: JSON Feed listesindeki yazılar
JSON Feed adresleri, aynı yazarın ya da etiketin RSS adresiyle aynı yazıları aynı sırayla listelemelidir (SHALL): yalnızca yayımlanmış ve silinmemiş yazılar, yeniden eskiye, en çok 20 tane. Yazarın oturumuyla istense de liste değişmez.

#### Scenario: AC-json-feed-008 Taslak, zamanlanmış ve silinmiş yazı çıkmaz
- **GIVEN** aynı etiketi taşıyan bir yayımlanmış yazı, bir taslak, yayın zamanı ileride olan bir yazı ve silinmiş bir yazı
- **WHEN** yazarın token'ıyla yazar ve etiket JSON Feed adresleri istenir
- **THEN** yazar adresindeki tek öğe yayımlanmış yazıdır
- **AND** etiket adresindeki tek öğe yayımlanmış yazıdır

#### Scenario: AC-json-feed-009 Zamanı gelen yazı çıkar
- **GIVEN** yayın zamanı birkaç saniye sonrası olan bir yazı
- **WHEN** yayın zamanı geçtikten sonra yazarın JSON Feed adresi istenir
- **THEN** yazı `items` listesindedir

#### Scenario: AC-json-feed-010 Son yirmi yazı
- **GIVEN** 21 yayımlanmış yazısı olan bir yazar
- **WHEN** yazarın JSON Feed ve RSS adresleri istenir
- **THEN** `items` listesinde 20 öğe vardır
- **AND** ilk yayımlanan yazı listede yoktur
- **AND** öğelerin `id` sırası RSS `guid` sırasıyla aynıdır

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
