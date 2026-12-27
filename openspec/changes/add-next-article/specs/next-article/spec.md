## Purpose
Bir makaleyi bitiren okuyucunun ana sayfaya dönmeden okuyacağı sıradaki makaleye geçmesini tanımlar.

## ADDED Requirements

### Requirement: Sıradaki makalenin seçimi
`GET /api/articles/:slug/next`, 200 ile `article` alanında istenen makaleden hemen önce yayımlanmış makaleyi döndürmelidir (SHALL). Daha eskisi yoksa en yeni makale dönmelidir (MUST). Başka yayımlanmış makale yoksa `article` `null` olmalıdır (MUST). Taslaklar seçilmemelidir (MUST NOT). Oturum istenmemelidir (MUST NOT).

#### Scenario: AC-next-article-001 Bir önce yayımlanan makale
- **GIVEN** `A` makalesi ve ondan sonra `B` makalesi yayımlanmıştır
- **WHEN** istemci `Authorization` header'ı olmadan `GET /api/articles/<B>/next` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.slug` alanı `A` makalesinin `slug` değeridir
- **AND** `article.title`, `article.description` ve `article.author.username` alanları `A` makalesinin değerleridir

#### Scenario: AC-next-article-002 En eski makaleden en yeniye dönülür
- **GIVEN** birden çok yayımlanmış makale vardır
- **WHEN** istemci `GET /api/articles` sırasındaki son makale için `next` adresini çağırır
- **THEN** `article.slug` alanı `GET /api/articles` sırasındaki ilk makalenin `slug` değeridir

#### Scenario: AC-next-article-003 Taslak atlanır
- **GIVEN** sırayla yayımlanmış `A` makalesi, bir taslak ve yayımlanmış `B` makalesi oluşturulmuştur
- **WHEN** taslağın yazarı kendi token'ı ile `GET /api/articles/<B>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-004 Eski adresle istek
- **GIVEN** `A` makalesinden sonra yayımlanan `B` makalesinin başlığı değiştirilmiştir
- **WHEN** istemci `B` makalesinin eski `slug` değeriyle `next` adresini çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

### Requirement: Sıradaki makale isteğinin hataları
Sistem, `slug` hiçbir yayımlanmış makaleye ait değilse `GET /api/articles/:slug/next` isteğine 404 ve `{"errors": {"article": ["not found"]}}` döndürmelidir (SHALL). Taslak, yazarı için de bulunamaz sayılmalıdır (MUST).

#### Scenario: AC-next-article-005 Olmayan makale ve taslak
- **GIVEN** yazarın bir taslağı vardır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** yazar kendi token'ı ile iki slug için `next` adresini çağırır
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale sayfasında sıradaki yazı
Web uygulaması, yayımlanmış makalenin sayfasında etiketlerden sonra, yorumlardan önce, `.next-article` öğesinde `Sıradaki yazı` başlığını ve sıradaki makalenin başlığını, açıklamasını ve yazar adını göstermelidir (SHALL). Makale başlığı o makaleye bağlantı olmalıdır (MUST). Taslak sayfasında bu öğe bulunmamalıdır (MUST NOT).

#### Scenario: AC-next-article-006 Yazının altında öneri
- **GIVEN** `A` makalesinden sonra `B` makalesi yayımlanmıştır
- **WHEN** ziyaretçi `/article/<B>` adresini açar
- **THEN** `.next-article` öğesi `Sıradaki yazı` metnini ve `A` makalesinin başlığını, açıklamasını ve yazar adını gösterir
- **AND** `.next-article` öğesi `.article-content` öğesinin altında, yorum alanının üstündedir

#### Scenario: AC-next-article-007 Taslakta öneri yoktur
- **GIVEN** sitede yayımlanmış makaleler ve yazarın bir taslağı vardır
- **WHEN** yazar taslağın sayfasını açar
- **THEN** sayfada `Sıradaki yazı` metni bulunmaz

#### Scenario: AC-next-article-008 Uzun başlık telefona sığar
- **GIVEN** `A` makalesinin başlığı 100 karakterlik boşluksuz bir sözcüktür, `B` makalesi ondan sonra yayımlanmıştır ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi `/article/<B>` adresini açar
- **THEN** `.next-article` içindeki başlık bağlantısının sağ kenarı 390 px'i aşmaz

### Requirement: Sıradaki yazıya geçiş
Web uygulaması, `.next-article` içindeki başlık bağlantısına basılınca sayfayı yeniden yüklemeden sıradaki makaleyi açmalı ve en üstten göstermelidir (SHALL). Açılan sayfa kendi sıradaki yazısını göstermelidir (MUST).

#### Scenario: AC-next-article-009 Sıradaki yazı en üstten açılır
- **GIVEN** sırayla `A`, `B` ve `C` makaleleri yayımlanmıştır ve gövdeleri ekrandan uzundur
- **WHEN** ziyaretçi `C` sayfasında `.next-article` içindeki `B` başlığına basar
- **THEN** sayfanın adresi `/article/<B>` olur
- **AND** sayfanın dikey kaydırma konumu `0` olur
- **AND** `.next-article` öğesi `A` makalesinin başlığını gösterir
