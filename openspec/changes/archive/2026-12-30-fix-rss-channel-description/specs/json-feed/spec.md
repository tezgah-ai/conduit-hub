## MODIFIED Requirements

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
