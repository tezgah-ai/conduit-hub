# next-article Specification

## Purpose

Bir makaleyi bitiren okuyucunun ana sayfaya dönmeden okuyacağı sıradaki makaleye geçmesini tanımlar.

## Requirements

### Requirement: Aynı etiketten sıradaki yazı
`GET /api/articles/:slug/next`, 200 ile `article` alanında, istenen makaleyle ortak etiketi olan ve ondan önce yayımlanmış makalelerden en yenisini döndürmelidir (SHALL). Ortak etiket sayısı seçimi etkilememeli, etiketler `tag` süzgecindeki gibi birebir karşılaştırılmalıdır (MUST). Taslaklar seçilmemelidir (MUST NOT). Oturum istenmemelidir (MUST NOT).

#### Scenario: AC-next-article-001 Aynı etiketten bir eski yazı
- **GIVEN** sırayla `A`, `B`, `R` ve `C` makaleleri `x` etiketiyle, ardından `N` makalesi yalnızca başka bir etiketle yayımlanmıştır
- **WHEN** istemci `Authorization` header'ı olmadan `GET /api/articles/<R>/next` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.slug` alanı `B` makalesinin `slug` değeridir
- **AND** `article.title`, `article.description` ve `article.author.username` alanları `B` makalesinin değerleridir

#### Scenario: AC-next-article-002 Etiketlerden biri yeter
- **GIVEN** sırayla `A` (`y` etiketli), `C` (başka etiketli) ve `R` (`x` ve `y` etiketli) makaleleri yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-003 Taslak seçilmez
- **GIVEN** sırayla `x` etiketli `A` makalesi yayımlanmış, `x` etiketli bir taslak oluşturulmuş ve `x` etiketli `R` makalesi yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-004 Eski adresle istek
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmış, ardından `R` makalesinin başlığı değiştirilmiştir
- **WHEN** istemci `R` makalesinin eski `slug` değeriyle `next` adresini çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-015 Etikette sırayla eskiye gider
- **GIVEN** sırayla `A`, `B` ve `C` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<C>/next` ve ardından `GET /api/articles/<B>/next?previous=<C>` çağırır
- **THEN** ilk cevapta `article.slug` alanı `B` makalesinin `slug` değeridir
- **AND** ikinci cevapta `article.slug` alanı `A` makalesinin `slug` değeridir

### Requirement: Etikette eski yazı kalmayınca en yeni yazı
Ortak etiketli daha eski aday yoksa (makale etiketsizse de) `next`, istenen makale dışındaki en yeni yayımlanmış makaleyi döndürmelidir (SHALL). Geçerli token sahibinin kendi makaleleri hiçbir durumda seçilmemelidir (MUST NOT). Aday kalmazsa cevap 200, `article` `null` olmalıdır (MUST).

#### Scenario: AC-next-article-016 Etikette yazı kalmayınca en yenisi
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle, ardından başka etiketlerle `M` ve `N` makaleleri yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<A>/next` çağırır
- **THEN** `article.slug` alanı `N` makalesinin `slug` değeridir

#### Scenario: AC-next-article-005 Aynı etiketten yazı yoksa en yenisi
- **GIVEN** başka hiçbir makalede olmayan bir etiketle `R` yayımlanmış, ardından başka etiketlerle sırayla `A` ve `B` yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `B` makalesinin `slug` değeridir

#### Scenario: AC-next-article-006 Etiketsiz ve en yeni yazı
- **GIVEN** `A` makalesi, ardından etiketsiz `R` makalesi yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-007 Aynı etiketteki kendi yazısı önerilmez
- **GIVEN** sırayla `x` etiketiyle `A` makalesi başka bir yazarca, `O` makalesi `V` kullanıcısı tarafından ve `R` makalesi başka bir yazarca yayımlanmıştır
- **WHEN** `GET /api/articles/<R>/next` önce `V` token'ı ile, sonra `Authorization` header'ı olmadan çağrılır
- **THEN** token'lı cevapta `article.slug` alanı `A` makalesinin `slug` değeridir
- **AND** token'sız cevapta `article.slug` alanı `O` makalesinin `slug` değeridir

#### Scenario: AC-next-article-008 En yeni yazı kendisininse atlanır
- **GIVEN** başka bir yazar sırayla, başka hiçbir makalede olmayan etiketli `R` ve etiketsiz `A` makalelerini, ardından `V` kullanıcısı `O` makalesini yayımlamıştır
- **WHEN** `V` kendi token'ı ile `GET /api/articles/<R>/next` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

### Requirement: Gelinen yazı önerilmez
`next` isteğindeki `previous` parametresi, okuyucunun geldiği makalenin güncel ya da eski `slug` değeridir. Bu makale, ortak etiketli de en yeni de olsa seçilmemelidir (MUST NOT). Boş ya da hiçbir makaleye ait olmayan `previous` yok sayılmalıdır (SHALL).

#### Scenario: AC-next-article-017 En yeni yazı gelinen yazıysa atlanır
- **GIVEN** sırayla `N` makalesi başka bir etiketle, `A` ve `B` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<A>/next?previous=<B>` çağırır
- **THEN** `article.slug` alanı `N` makalesinin `slug` değeridir

#### Scenario: AC-next-article-018 Aynı etiketteki gelinen yazı atlanır
- **GIVEN** sırayla `A`, `B` ve `R` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** istemci `GET /api/articles/<R>/next?previous=<B>` çağırır
- **THEN** `article.slug` alanı `A` makalesinin `slug` değeridir

#### Scenario: AC-next-article-019 Tanınmayan previous yok sayılır
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `R` için `next` adresini `previous=no-such-article` ve boş `previous=` ile çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevapta da `article.slug` alanı `A` makalesinin `slug` değeridir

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
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** ziyaretçi `/article/<R>` adresini açar
- **THEN** `.next-article` öğesi `Sıradaki yazı` metnini ve `A` makalesinin başlığını, açıklamasını ve yazar adını gösterir
- **AND** `.next-article` öğesi `.article-content` öğesinin altında, yorum alanının üstündedir

#### Scenario: AC-next-article-011 Sayfada kendi yazısı önerilmez
- **GIVEN** sırayla `x` etiketiyle `A` makalesi başka bir yazarca, `O` makalesi `V` kullanıcısı tarafından ve `R` makalesi başka bir yazarca yayımlanmıştır
- **WHEN** giriş yapmış `V` `/article/<R>` adresini açar
- **THEN** `.next-article` öğesi `A` makalesinin başlığını gösterir

#### Scenario: AC-next-article-012 Taslakta öneri yoktur
- **GIVEN** sitede yayımlanmış makaleler ve yazarın bir taslağı vardır
- **WHEN** yazar taslağın sayfasını açar
- **THEN** sayfada `Sıradaki yazı` metni bulunmaz

#### Scenario: AC-next-article-013 Uzun başlık telefona sığar
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır, `A` makalesinin başlığı 100 karakterlik boşluksuz bir sözcüktür ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi `/article/<R>` adresini açar
- **THEN** `.next-article` içindeki başlık bağlantısının sağ kenarı 390 px'i aşmaz

### Requirement: Sıradaki yazı kâğıt zemine uyar
Makale sayfasında kâğıt zemin seçiliyken `.next-article` bölümünün zemini beyaz olmamalıdır (MUST NOT). Bölümdeki makale başlığı, açıklaması ve yazar adı görünen zemine en az 4.5 kontrastla okunmalıdır (SHALL).

#### Scenario: AC-next-article-021 Kâğıt zeminde öneri
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır ve ziyaretçi açık temada `/article/<R>` sayfasında `Okuma ayarları` panelini açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `.next-article` öğesi ile içindeki başlık, açıklama ve yazar adı için görünen zemin `rgb(255, 255, 255)` olmaz
- **AND** başlığın, açıklamanın ve yazar adının görünen zemine WCAG kontrast oranı en az `4.5` olur

### Requirement: Sıradaki yazıya geçiş
Web uygulaması, `.next-article` içindeki başlık bağlantısına basılınca sayfayı yeniden yüklemeden sıradaki makaleyi açmalı ve en üstten göstermelidir (SHALL). Açılan sayfa, ayrılınan makaleyi `previous` olarak göndererek kendi sıradaki yazısını göstermelidir (MUST).

#### Scenario: AC-next-article-014 Sıradaki yazı en üstten açılır
- **GIVEN** sırayla `A`, `B` ve `C` makaleleri `x` etiketiyle yayımlanmıştır ve gövdeleri ekrandan uzundur
- **WHEN** ziyaretçi `C` sayfasında `.next-article` içindeki `B` başlığına basar
- **THEN** sayfanın adresi `/article/<B>` olur
- **AND** sayfanın dikey kaydırma konumu `0` olur
- **AND** `.next-article` öğesi `A` makalesinin başlığını gösterir

#### Scenario: AC-next-article-020 İki yazı arasında gidip gelinmez
- **GIVEN** sırayla `N` makalesi başka bir etiketle, `A` ve `B` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** ziyaretçi `B` sayfasında `.next-article` içindeki `A` başlığına basar
- **THEN** `A` sayfasındaki `.next-article` öğesi `N` makalesinin başlığını gösterir

### Requirement: Sıradaki yazı okuma sütunundadır
Web uygulaması, geniş ekranda `.next-article` bölümünü makale metniyle aynı sütunda göstermelidir (SHALL).

#### Scenario: AC-next-article-022 Geniş ekranda öneri metinle hizalıdır
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** ziyaretçi `/article/<R>` adresini 1000 px ve 1280 px genişlikte ayrı ayrı açar
- **THEN** iki genişlikte de `.next-article` öğesinin sol kenarı ile `.article-content` öğesinin sol kenarı arasındaki fark en çok 1 px olur
- **AND** iki genişlikte de `.next-article` öğesinin sağ kenarı ile `.article-content` öğesinin sağ kenarı arasındaki fark en çok 1 px olur
