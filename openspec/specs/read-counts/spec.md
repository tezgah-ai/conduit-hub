# read-counts Specification

## Purpose

Yazarın, yayımlanmış makalesini kaç farklı kişinin okuduğunu API ve web uygulaması üzerinden görmesini tanımlar.

## Requirements

### Requirement: Okumanın kaydedilmesi
Sistem, yayımlanmış makaleye gelen `POST /api/articles/:slug/reads` isteğine gövdesiz 204 döndürmeli ve okuyucuyu o makalede bir kez saymalıdır (SHALL). Okuyucu, geçerli token varsa token sahibi, yoksa gövdedeki `readerId` değeridir. Yazarın token'ıyla gelen okuma ve `GET /api/articles/:slug` isteği sayılmamalıdır (MUST NOT).

#### Scenario: AC-read-counts-001 Oturumlu okuyucu sayılır
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** başka bir kullanıcı token'ı ile `POST /api/articles/:slug/reads` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın `GET /api/articles/:slug/reads` cevabı `{"readCount": 1}` olur

#### Scenario: AC-read-counts-002 Oturumsuz okuyucular ayrı sayılır
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** istemci `Authorization` header'ı olmadan iki farklı `readerId` ile birer `POST /api/articles/:slug/reads` isteği gönderir
- **THEN** yazarın `GET /api/articles/:slug/reads` cevabı `{"readCount": 2}` olur

#### Scenario: AC-read-counts-003 Aynı okuyucu bir kez sayılır
- **GIVEN** bir kullanıcı ve `readerId` taşıyan oturumsuz bir istemci makaleyi birer kez okumuştur
- **WHEN** ikisi de aynı kimlikle `POST /api/articles/:slug/reads` isteğini yeniden gönderir
- **THEN** iki istek de 204 döner
- **AND** yazarın gördüğü `readCount` `2` olarak kalır

#### Scenario: AC-read-counts-004 Yazarın okuması sayılmaz
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** yazar token'ı ve bir `readerId` ile `POST /api/articles/:slug/reads` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın gördüğü `readCount` `0` olur

#### Scenario: AC-read-counts-005 Makaleyi API'den getirmek sayılmaz
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** başka bir kullanıcı `GET /api/articles/:slug` çağırır
- **THEN** yazarın gördüğü `readCount` `0` olur

### Requirement: Okuyucu kimliğinin doğrulanması
Sistem, geçerli token taşımayan okuma isteğinde eksik, `null`, boş ya da yalnızca boşluktan oluşan `readerId` için `can't be blank`, string olmayan ya da 64 karakterden uzun değer için `is invalid` mesajıyla 422 döndürmeli ve okumayı saymamalıdır (SHALL).

#### Scenario: AC-read-counts-006 Okuyucu kimliği yok
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `POST /api/articles/:slug/reads` isteğini `Authorization` header'ı ve gövde olmadan gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"readerId": ["can't be blank"]}}` olur
- **AND** yazarın gördüğü `readCount` `0` olur

#### Scenario: AC-read-counts-007 Çok uzun okuyucu kimliği
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan 65 karakterlik `readerId` ile `POST /api/articles/:slug/reads` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"readerId": ["is invalid"]}}` olur

### Requirement: Okunamayan makaleye okuma
Sistem, olmayan ya da taslak bir makalenin `/api/articles/:slug/reads` adresine gelen `POST` ve geçerli token'lı `GET` isteklerine 404 döndürmelidir (SHALL).

#### Scenario: AC-read-counts-008 Olmayan makale
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `readerId` ile `POST /api/articles/no-such-article/reads` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-read-counts-009 Taslak makale
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** istemci `readerId` ile taslağın `POST /api/articles/:slug/reads` adresini çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Okuyucu sayısı yalnızca yazara açıktır
Sistem, yazarın `GET /api/articles/:slug/reads` isteğine 200 ile `{"readCount": <N>}` döndürmeli, token yoksa ya da geçersizse 401, istek yapan yazar değilse 403 döndürmelidir (SHALL).

#### Scenario: AC-read-counts-010 Başka kullanıcı sayıyı göremez
- **GIVEN** yayımlanmış bir makale vardır ve yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı `GET /api/articles/:slug/reads` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur

#### Scenario: AC-read-counts-011 Token'sız sayı isteği
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/reads` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Silinen hesabın okumaları
Sistem, hesabı silinen kullanıcının okuma kayıtlarını silmeli ve okuyucu sayısından düşmelidir (SHALL).

#### Scenario: AC-read-counts-012 Okuyucu hesabını siler
- **GIVEN** yazarın makalesini yalnızca bir kullanıcı okumuştur
- **WHEN** bu kullanıcı hesabını siler
- **THEN** yazarın gördüğü `readCount` `0` olur

### Requirement: Makale sayfasında okumanın bildirilmesi
Web uygulaması, yayımlanmış bir makalenin sayfası açılınca okumayı bildirmeli, oturumsuz ziyaretçi için aynı tarayıcıda aynı `readerId` değerini kullanmalıdır (SHALL).

#### Scenario: AC-read-counts-013 Oturumsuz ziyaretçi bir kez sayılır
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve sayfayı yeniler
- **THEN** yazarın gördüğü `readCount` `1` olur

#### Scenario: AC-read-counts-014 Oturumlu okuyucu hesabıyla sayılır
- **GIVEN** yazar olmayan bir kullanıcı web'de `/article/<slug>` sayfasını açmıştır
- **WHEN** aynı kullanıcı token'ı ile `POST /api/articles/:slug/reads` çağırır
- **THEN** yazarın gördüğü `readCount` `1` olur

### Requirement: Makale sayfasında okuyucu sayısı
Web uygulaması, yayımlanmış makalenin sayfasında yazara `.article-meta` içindeki `.read-count` öğesinde okuyucu sayısını `<N> okuyucu` biçiminde göstermelidir (SHALL). Yazar olmayanlara bu öğe gösterilmemelidir (MUST NOT).

#### Scenario: AC-read-counts-015 Yazar okuyucu sayısını görür
- **GIVEN** yazarın makalesini iki farklı kişi okumuştur
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `2 okuyucu` olur

#### Scenario: AC-read-counts-016 Tek okuyucu
- **GIVEN** yazarın makalesini bir kişi okumuştur
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `1 okuyucu` olur

#### Scenario: AC-read-counts-017 Başkası sayıyı görmez
- **GIVEN** yayımlanmış bir makale vardır ve yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** bu kullanıcı `/article/<slug>` adresini açar
- **THEN** sayfada `.read-count` öğesi bulunmaz

#### Scenario: AC-read-counts-018 Hiç okunmamış makale
- **GIVEN** yazarın yayımlanmış, hiç okunmamış bir makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-meta .read-count` metni `0 okuyucu` olur
