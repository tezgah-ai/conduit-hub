## Purpose
Bir makaleyi bitiren okuyucunun ana sayfaya dönmeden okuyacağı sıradaki makaleye geçmesini tanımlar.

## ADDED Requirements

### Requirement: Aynı etiketten sıradaki yazı
`GET /api/articles/:slug/next`, 200 ile `article` alanında, istenen makaleyle en az bir ortak etiketi olan öteki yayımlanmış makalelerden en son yayımlananı döndürmelidir (SHALL). Ortak etiket sayısı seçimi etkilememeli, etiketler `tag` süzgecindeki gibi birebir karşılaştırılmalıdır (MUST). Taslaklar seçilmemelidir (MUST NOT). Oturum istenmemelidir (MUST NOT).

#### Scenario: AC-next-article-001 Aynı etiketten en yeni yazı
- **GIVEN** sırayla `R`, `A`, `B` ve `C` makaleleri yayımlanmıştır; `R`, `A` ve `B` yalnızca `x` etiketini, `C` yalnızca başka bir etiketi taşır
- **WHEN** istemci `Authorization` header'ı olmadan `GET /api/articles/<R>/next` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.slug` alanı `B` makalesinin `slug` değeridir
- **AND** `article.title`, `article.description` ve `article.author.username` alanları `B` makalesinin değerleridir

#### Scenario: AC-next-article-002 Etiketlerden biri yeter
- **GIVEN** sırayla `R` (`x` ve `y` etiketli), `A` (`y` etiketli) ve `C` (başka etiketli) makaleleri yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-003 Taslak seçilmez
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle yayımlanmış, ardından `x` etiketli bir taslak oluşturulmuştur
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-004 Eski adresle istek
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle yayımlanmış ve `R` makalesinin başlığı değiştirilmiştir
- **WHEN** istemci `R` makalesinin eski `slug` değeriyle `next` adresini çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

### Requirement: Ortak etiket yoksa ve okuyucunun kendi yazıları
Ortak etiketli aday yoksa (makale etiketsizse de) `next`, istenen makale dışındaki en yeni yayımlanmış makaleyi döndürmelidir (SHALL). Geçerli token sahibinin kendi makaleleri iki durumda da seçilmemelidir (MUST NOT). Aday kalmazsa cevap 200 olmalı ve `article` `null` olmalıdır (MUST).

#### Scenario: AC-next-article-005 Aynı etiketten yazı yoksa en yenisi
- **GIVEN** başka hiçbir makalede olmayan bir etiketle `R` yayımlanmış, ardından başka etiketlerle sırayla `A` ve `B` yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `B` makalesinin `slug` değeridir

#### Scenario: AC-next-article-006 Etiketsiz ve en yeni yazı
- **GIVEN** `A` makalesi, ardından etiketsiz `R` makalesi yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-007 Aynı etiketteki kendi yazısı önerilmez
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle başka yazarlarca, ardından `O` makalesi `x` etiketiyle `V` kullanıcısı tarafından yayımlanmıştır
- **WHEN** `GET /api/articles/<R>/next` önce `V` token'ı ile, sonra `Authorization` header'ı olmadan çağrılır
- **THEN** token'lı cevapta `article.slug` alanı `A` makalesinin `slug` değeridir
- **AND** token'sız cevapta `article.slug` alanı `O` makalesinin `slug` değeridir

#### Scenario: AC-next-article-008 En yeni yazı kendisininse atlanır
- **GIVEN** başka bir yazar sırayla, başka hiçbir makalede olmayan etiketli `R` ve etiketsiz `A` makalelerini, ardından `V` kullanıcısı `O` makalesini yayımlamıştır
- **WHEN** `V` kendi token'ı ile `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

### Requirement: Sıradaki makale isteğinin hataları
Sistem, `slug` hiçbir yayımlanmış makaleye ait değilse `GET /api/articles/:slug/next` isteğine 404 ve `{"errors": {"article": ["not found"]}}` döndürmelidir (SHALL). Taslak, yazarı için de bulunamaz sayılmalıdır (MUST).

#### Scenario: AC-next-article-009 Olmayan makale ve taslak
- **GIVEN** yazarın bir taslağı vardır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** yazar kendi token'ı ile iki slug için `next` adresini çağırır
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale sayfasında sıradaki yazı
Web uygulaması, yayımlanmış makalenin sayfasında etiketlerden sonra, yorumlardan önce, `.next-article` öğesinde `Sıradaki yazı` başlığını ve oturumlu okuyucu için `next` cevabındaki makalenin başlığını, açıklamasını ve yazar adını göstermelidir (SHALL). Makale başlığı o makaleye bağlantı olmalıdır (MUST). Taslak sayfasında bu öğe bulunmamalıdır (MUST NOT).

#### Scenario: AC-next-article-010 Yazının altında öneri
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** ziyaretçi `/article/<R>` adresini açar
- **THEN** `.next-article` öğesi `Sıradaki yazı` metnini ve `A` makalesinin başlığını, açıklamasını ve yazar adını gösterir
- **AND** `.next-article` öğesi `.article-content` öğesinin altında, yorum alanının üstündedir

#### Scenario: AC-next-article-011 Sayfada kendi yazısı önerilmez
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle başka yazarlarca, ardından `O` makalesi `x` etiketiyle `V` kullanıcısı tarafından yayımlanmıştır
- **WHEN** giriş yapmış `V` `/article/<R>` adresini açar
- **THEN** `.next-article` öğesi `A` makalesinin başlığını gösterir

#### Scenario: AC-next-article-012 Taslakta öneri yoktur
- **GIVEN** sitede yayımlanmış makaleler ve yazarın bir taslağı vardır
- **WHEN** yazar taslağın sayfasını açar
- **THEN** sayfada `Sıradaki yazı` metni bulunmaz

#### Scenario: AC-next-article-013 Uzun başlık telefona sığar
- **GIVEN** `R` ve `A` makaleleri `x` etiketiyle yayımlanmıştır, `A` makalesinin başlığı 100 karakterlik boşluksuz bir sözcüktür ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi `/article/<R>` adresini açar
- **THEN** `.next-article` içindeki başlık bağlantısının sağ kenarı 390 px'i aşmaz

### Requirement: Sıradaki yazıya geçiş
Web uygulaması, `.next-article` içindeki başlık bağlantısına basılınca sayfayı yeniden yüklemeden sıradaki makaleyi açmalı ve en üstten göstermelidir (SHALL). Açılan sayfa kendi sıradaki yazısını göstermelidir (MUST).

#### Scenario: AC-next-article-014 Sıradaki yazı en üstten açılır
- **GIVEN** sırayla `B` ve `C` makaleleri `x` etiketiyle yayımlanmıştır ve gövdeleri ekrandan uzundur
- **WHEN** ziyaretçi `C` sayfasında `.next-article` içindeki `B` başlığına basar
- **THEN** sayfanın adresi `/article/<B>` olur
- **AND** sayfanın dikey kaydırma konumu `0` olur
- **AND** `.next-article` öğesi `C` makalesinin başlığını gösterir
