# opml Specification

## Purpose

Kullanıcının Conduit'te takip ettiği yazarları kendi RSS okuyucusuna tek dosyayla aktarabilmesini sağlar.

## Requirements

### Requirement: Takip listesinin OPML çıktısı
`GET /api/user/following/opml`, oturumdaki kullanıcının takip ettiği her yazar için bir `outline` taşıyan OPML 2.0 belgesi döndürmelidir (SHALL). `outline` öğeleri username sırasındadır ve `type="rss"`, `text`, `xmlUrl` (yazarın tam RSS adresi), `htmlUrl` (yazarın tam profil adresi) taşır. Yazısı olmayan yazar ve sessize alınmış ama takibi süren yazar da listelenir.

#### Scenario: AC-opml-001 Takip edilen yazarlar dosyada
- **GIVEN** kullanıcı, biri yayımlanmış yazısı olan `opml-a-<ek>`, öteki hiç yazısı olmayan `opml-b-<ek>` adlı iki yazarı takip etmektedir
- **WHEN** token'ıyla `GET /api/user/following/opml` istenir
- **THEN** cevap 200 döner
- **AND** `Content-Type` `text/x-opml` ile başlar
- **AND** gövde kök öğesi `opml` ve `version` değeri `2.0` olan geçerli bir XML'dir
- **AND** `body` içinde sırasıyla yalnızca bu iki yazarın `outline` öğesi vardır
- **AND** her `outline` öğesinin `type` değeri `rss`, `text` değeri yazarın username'idir
- **AND** her `xmlUrl` web adresinin `/api/rss/authors/<username>` tam adresidir
- **AND** her `htmlUrl` web adresinin `/profile/<username>` tam adresidir

#### Scenario: AC-opml-002 Özel karakterli username
- **GIVEN** kullanıcı, username'inde boşluk, `ş`, `/`, `&`, `"` ve `<` bulunan bir yazarı takip etmektedir
- **WHEN** OPML istenir, XML ayrıştırılır ve `outline` öğesinin `xmlUrl` adresi oturumsuz istenir
- **THEN** `text` değeri yazarın username'iyle birebir aynıdır
- **AND** `xmlUrl` isteği 200 döner
- **AND** dönen RSS'in `channel` `title` değeri `Conduit: <username>` olur

#### Scenario: AC-opml-003 Yalnızca güncel ve kendi takipleri
- **GIVEN** kullanıcı iki yazarı takip edip birini takipten çıkarmış, başka bir kullanıcı da üçüncü bir yazarı takip etmektedir
- **WHEN** kullanıcı OPML'i ister
- **THEN** `body` içinde yalnızca takibi süren yazarın `outline` öğesi vardır

#### Scenario: AC-opml-004 Kimse takip edilmiyor
- **GIVEN** kimseyi takip etmeyen bir kullanıcı
- **WHEN** token'ıyla OPML istenir
- **THEN** cevap 200 döner
- **AND** belge geçerli bir OPML'dir ve hiç `outline` öğesi taşımaz

#### Scenario: AC-opml-005 Token'sız ve geçersiz token'lı istek
- **GIVEN** API çalışıyor
- **WHEN** `GET /api/user/following/opml` önce `Authorization` header'ı olmadan, sonra `Authorization: Token abc.def.ghi` ile istenir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** ilk gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** ikinci gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-opml-009 Sessize alınan yazar dosyada kalır
- **GIVEN** kullanıcı bir yazarı takip etmekte ve o yazarı sessize almıştır
- **WHEN** token'ıyla `GET /api/user/following/opml` istenir
- **THEN** cevap 200 döner
- **AND** `body` içinde o yazarın RSS adresini taşıyan `outline` öğesi vardır

### Requirement: Ayarlar sayfasından OPML indirme
`/settings` sayfasının `Verileriniz` bölümündeki `Takip Listesini İndir (OPML)` butonu, OPML çıktısını `conduit-takip-ettiklerim.opml` adlı dosya olarak indirmelidir (SHALL). Takip edilen yazar yoksa ya da istek başarısızsa dosya inmemeli, bölümde durumu anlatan bir mesaj görünmelidir (MUST).

#### Scenario: AC-opml-006 Dosyayı indirme
- **GIVEN** bir yazarı takip eden kullanıcı `/settings` sayfasındadır
- **WHEN** `Takip Listesini İndir (OPML)` butonuna basar
- **THEN** `conduit-takip-ettiklerim.opml` adlı bir dosya iner
- **AND** dosyada o yazarın RSS adresini taşıyan bir `outline` öğesi vardır
- **AND** adres `/settings` olarak kalır

#### Scenario: AC-opml-007 Kimseyi takip etmeyen kullanıcı
- **GIVEN** kimseyi takip etmeyen kullanıcı `/settings` sayfasındadır
- **WHEN** `Takip Listesini İndir (OPML)` butonuna basar
- **THEN** `Verileriniz` bölümünde `Henüz kimseyi takip etmiyorsunuz.` metni görünür
- **AND** dosya inmez

#### Scenario: AC-opml-008 İndirme başarısız olur
- **GIVEN** kullanıcı `/settings` sayfasındadır ve `GET /api/user/following/opml` isteği 500 döner
- **WHEN** `Takip Listesini İndir (OPML)` butonuna basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** dosya inmez
- **AND** buton yeniden basılabilir durumdadır
