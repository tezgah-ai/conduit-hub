# article-layout Specification

## Purpose

Makale sayfasının okuma yerleşimini, işlem çubuğunu, yazar menüsünü, silme onayını ve içindekiler listesini tanımlar.

## Requirements

### Requirement: Okuma kolonu ve metin ölçüsü
Web uygulaması, makale sayfasında gövdeyi en çok 660 px genişliğinde, ortalanmış bir kolonda göstermelidir (SHALL). Gövde paragrafı, yazı boyutu `Normal` iken 900 px ve üstü genişlikte 20 px, altında 18 px olmalıdır (MUST). Satır yüksekliği her kademede yazı boyutunun 1,62 katı olmalıdır (MUST). Başlığın altında makalenin açıklaması görünmelidir (MUST).

#### Scenario: AC-article-layout-001 Geniş ekranda okuma kolonu
- **GIVEN** uzun paragraflı bir makale vardır ve görünüm genişliği 1280 px'tir
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-content` öğesinin genişliği 660 px'i aşmaz
- **AND** gövde paragrafının yazı boyutu `20px` olur
- **AND** gövde paragrafının satır yüksekliği `32.4px` olur
- **AND** `.banner` içinde makalenin açıklaması görünür

#### Scenario: AC-article-layout-002 Telefonda metin sayfaya sığar
- **GIVEN** başlığında 100 karakterlik boşluksuz bir sözcük, gövdesinde 300 karakterlik boşluksuz bir sözcük ve 300 karakterlik bir kod satırı olan bir makale vardır, görünüm genişliği 390 px'tir
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** gövde paragrafının yazı boyutu `18px` olur
- **AND** `.article-page` öğesinin `scrollWidth` değeri 390'ı aşmaz

### Requirement: İşlem çubuğu
Web uygulaması, favori, okuma listesi, link kopyalama, okuma ayarları ve yazar menüsü düğmelerini `İşlemler` adlı bir araç çubuğunda göstermelidir (SHALL). Çubuk 1100 px ve üstünde okuma kolonunun sağında, altında ekranın alt kenarında olmalı ve sayfa kaydırılınca görünür kalmalıdır (MUST). Düğmeler simgeli olabilir; erişilebilir adları değişmemelidir (MUST NOT).

#### Scenario: AC-article-layout-003 Geniş ekranda işlemler sağda
- **GIVEN** uzun gövdeli bir makale vardır ve görünüm 1280 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açıp sayfanın ortasına kaydırır
- **THEN** `İşlemler` araç çubuğu görünüm alanının içindedir
- **AND** çubuğun sol kenarı `.article-content` öğesinin sağ kenarından sağdadır

#### Scenario: AC-article-layout-004 Dar ekranda işlemler altta
- **GIVEN** uzun gövdeli bir makale vardır ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açıp sayfanın ortasına kaydırır
- **THEN** `İşlemler` araç çubuğunun alt kenarı görünümün alt kenarındadır
- **AND** çubukta `Favorilere Ekle`, `Sonra Oku`, `Linki Kopyala` ve `Okuma ayarları` adlı düğmeler görünür

#### Scenario: AC-article-layout-005 Alt çubuk içeriği örtmez
- **GIVEN** görünüm 390 px genişliğindedir ve ziyaretçi uzun gövdeli bir makalenin sayfasındadır
- **WHEN** sayfanın en sonuna kaydırır
- **THEN** `footer` öğesinin alt kenarı `İşlemler` araç çubuğunun üst kenarının üstünde ya da hizasındadır

#### Scenario: AC-article-layout-006 Butonlar birbirine değmez
- **GIVEN** yazar kendi yayımlanmış makalesinin sayfasındadır
- **WHEN** sayfa 360 px ve 1280 px genişlikte ayrı ayrı gösterilir
- **THEN** `.banner` ve `İşlemler` çubuğundaki `Makaleyi Düzenle`, `Linki Kopyala`, `Okuma ayarları` ve `Diğer işlemler` öğelerinin kutuları kesişmez
- **AND** bu dört öğenin her birinin yüksekliği en az 44 px'tir

#### Scenario: AC-article-layout-016 Okuma ayarları paneli ekrana sığar
- **GIVEN** uzun gövdeli bir makale vardır
- **WHEN** ziyaretçi makale sayfasını 360x740 px ve 1280x720 px görünümde ayrı ayrı açıp `Okuma ayarları` düğmesine basar
- **THEN** `Yazı boyutu`, `Yazı tipi` ve `Zemin` gruplarındaki bütün butonlar görünüm alanının içindedir

#### Scenario: AC-article-layout-017 Kâğıt zeminde çubuk beyaz kalmaz
- **GIVEN** açık temada, 390 px genişlikte bir ziyaretçi makale sayfasında `Okuma ayarları` panelini açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `İşlemler` çubuğunun görünen zemini `rgb(255, 255, 255)` olmaz
- **AND** açık panelin görünen zemini `rgb(255, 255, 255)` olmaz

### Requirement: Çubuk ve onay penceresi butonlarının biçimi
Web uygulaması, `İşlemler` çubuğunun ve silme onay penceresinin butonlarını hap biçiminde (köşe yarıçapı yüksekliğin en az yarısı), en az 44 px yüksekliğinde ve aralarında en az 8 px boşlukla göstermelidir (SHALL). Açılır menü öğeleri ve okuma ayarlarının seçenek butonları bu kuralın dışındadır.

#### Scenario: AC-article-layout-018 İşlem çubuğunun butonları
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** yazarı ve oturumsuz ziyaretçi makale sayfasını 360x740 px ve 1280x720 px görünümde ayrı ayrı açar
- **THEN** `İşlemler` çubuğunda görünen her butonun yüksekliği en az 44 px'tir
- **AND** her birinin `border-radius` değeri yüksekliğinin yarısından küçük değildir
- **AND** çubuktaki her iki buton arasında yatayda ya da dikeyde en az 8 px boşluk vardır

#### Scenario: AC-article-layout-019 Onay penceresinin butonları
- **GIVEN** görünüm 360x740 px'tir ve yazar makalesinin sayfasındadır
- **WHEN** menüden `Makaleyi Sil` seçerek onay penceresini açar
- **THEN** penceredeki `Vazgeç` ve `Makaleyi Sil` butonlarının yüksekliği en az 44 px'tir
- **AND** iki butonun `border-radius` değeri yüksekliğinin yarısından küçük değildir
- **AND** iki buton arasında yatayda ya da dikeyde en az 8 px boşluk vardır

### Requirement: Yazar menüsü
Web uygulaması, `İşlemler` çubuğunda yalnızca makalenin yazarına `Diğer işlemler` düğmesini göstermelidir (SHALL). Sabitleme, yorum kapatma ve silme düğmeleri yalnızca bu düğmeyle açılan menüde görünmelidir (MUST). Menü seçim yapılınca, `Escape` tuşuyla ve dışına tıklanınca kapanmalıdır (MUST).

#### Scenario: AC-article-layout-007 Yazar menüyü açar
- **GIVEN** yazar yayımlanmış, sabit olmayan, yorumlara açık makalesinin sayfasındadır ve görünüm 360 px genişliğindedir
- **WHEN** `Diğer işlemler` düğmesine basar
- **THEN** `Makaleyi Sabitle`, `Yorumları Kapat` ve `Makaleyi Sil` düğmeleri görünür
- **AND** bu üç düğme görünüm alanının içindedir

#### Scenario: AC-article-layout-008 Menü kapanır
- **GIVEN** yazar makalesinin sayfasında `Diğer işlemler` menüsünü açmıştır
- **WHEN** `Escape` tuşuna basar, menüyü yeniden açıp makale başlığına tıklar
- **THEN** her iki adımdan sonra `Makaleyi Sil` düğmesi görünmez

#### Scenario: AC-article-layout-009 Başkası menüyü görmez
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Diğer işlemler` düğmesi bulunmaz

#### Scenario: AC-article-layout-010 Taslağın menüsü
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** taslağın sayfasında `Diğer işlemler` düğmesine basar
- **THEN** `Makaleyi Sil` düğmesi görünür
- **AND** `Makaleyi Sabitle` ve `Yorumları Kapat` düğmeleri bulunmaz

### Requirement: Silme onayı
Web uygulaması, menüdeki `Makaleyi Sil` seçilince `Makale silinsin mi?` başlıklı bir onay penceresi (`dialog`) göstermeli, makaleyi yalnızca penceredeki `Makaleyi Sil` düğmesiyle silmelidir (SHALL). Pencere, silmenin kalıcı olduğunu söylememelidir (MUST NOT). `Vazgeç` düğmesi ve `Escape` tuşu pencereyi makaleyi silmeden kapatmalıdır (MUST).

#### Scenario: AC-article-layout-011 Silmeden vazgeçme
- **GIVEN** yazar makalesinin sayfasında menüden `Makaleyi Sil` seçmiştir
- **WHEN** onay penceresinde `Vazgeç` düğmesine basar
- **THEN** onay penceresi kapanır
- **AND** `GET /api/articles/<slug>` 200 döner

#### Scenario: AC-article-layout-012 Escape ile vazgeçme
- **GIVEN** yazar makalesinin sayfasında silme onay penceresini açmıştır
- **WHEN** `Escape` tuşuna basar
- **THEN** onay penceresi kapanır
- **AND** `GET /api/articles/<slug>` 200 döner

#### Scenario: AC-article-layout-020 Onay penceresi geri alınabileceğini söyler
- **GIVEN** yazar makalesinin sayfasındadır
- **WHEN** menüden `Makaleyi Sil` seçer
- **THEN** onay penceresinde `Yazı 30 gün saklanır, bu sürede geri alabilirsiniz.` metni görünür
- **AND** onay penceresinin metninde `kalıcı` sözcüğü geçmez

### Requirement: İçindekiler
Web uygulaması, gövdesinde ikinci düzey başlık (`##`) olan makalede bu başlıkları sırayla bağlantı olarak listeleyen `İçindekiler` bölümü göstermelidir (SHALL). Bölüm 1100 px ve üstünde kolonun solunda açık, altında metnin üstünde kapalı olmalıdır (MUST). Bağlantı, sayfa adresini değiştirmeden kendi başlığına kaydırmalıdır (MUST).

#### Scenario: AC-article-layout-013 Geniş ekranda başlığa gitme
- **GIVEN** aralarında uzun metin olan, ikisi de `Sonuç` adlı iki `##` başlıklı bir makale vardır ve görünüm 1280 px genişliğindedir
- **WHEN** ziyaretçi `İçindekiler` altındaki ikinci `Sonuç` bağlantısına tıklar
- **THEN** gövdedeki ikinci `Sonuç` başlığı görünüm alanının içindedir
- **AND** sayfanın adresi değişmez

#### Scenario: AC-article-layout-014 Dar ekranda içindekiler kapalı
- **GIVEN** `Giriş` adlı `##` başlığı olan bir makale vardır ve görünüm 390 px genişliğindedir
- **WHEN** ziyaretçi makale sayfasını açıp `İçindekiler` yazısına dokunur
- **THEN** dokunmadan önce görünmeyen `Giriş` bağlantısı görünür olur

#### Scenario: AC-article-layout-015 Başlıksız makale
- **GIVEN** gövdesinde `##` başlığı olmayan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** sayfada `İçindekiler` yazısı bulunmaz

### Requirement: İçindekiler'den gidilen başlığın üst boşluğu
Web uygulaması, `İçindekiler` bağlantısıyla gidilen başlığın üstünde, görünümün üst kenarıyla arasında boşluk bırakmalıdır (SHALL).

#### Scenario: AC-article-layout-021 Başlık en üste yapışmaz
- **GIVEN** iki `##` başlığı olan ve her başlığın altında ekrandan uzun metin bulunan bir makale vardır
- **WHEN** ziyaretçi sayfayı 390 px ve 1280 px genişlikte ayrı ayrı açıp `İçindekiler` altındaki ikinci bağlantıya basar
- **THEN** iki genişlikte de ikinci başlığın üst kenarı, görünümün üst kenarının en az 20 px altında olur
- **AND** iki genişlikte de ikinci başlığın üst kenarı, görünümün üst kenarının en çok 32 px altında olur

### Requirement: Favori ve okuma listesi hatası görünür
Web uygulaması, `İşlemler` çubuğundaki favori ya da okuma listesi isteği başarısız olunca `.error-messages` listesini görünüm alanına getirmelidir (SHALL). Başarılı istek sayfayı kaydırmamalıdır (MUST NOT).

#### Scenario: AC-article-layout-022 Telefonda aşağıdayken favori hatası
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasını 360x740 px görünümde sonuna doğru kaydırmıştır ve favori isteği 500 dönecektir
- **WHEN** `Favorilere Ekle` düğmesine basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir

#### Scenario: AC-article-layout-023 Geniş ekranda aşağıdayken okuma listesi hatası
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasını 1280x720 px görünümde sonuna doğru kaydırmıştır ve okuma listesi isteği 500 dönecektir
- **WHEN** `Sonra Oku` düğmesine basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir

#### Scenario: AC-article-layout-024 Aynı hata ikinci kez
- **GIVEN** favori hatası görünmüş ve kullanıcı sayfayı yeniden sonuna doğru kaydırmıştır
- **WHEN** `Favorilere Ekle` düğmesine yeniden basar ve istek yine 500 döner
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi yeniden görünüm alanının içindedir

#### Scenario: AC-article-layout-025 Başarılı işlem sayfayı kaydırmaz
- **GIVEN** oturumlu ve yazar olmayan kullanıcı, uzun gövdeli bir makalenin sayfasının ortasına kaydırmıştır
- **WHEN** `Favorilere Ekle` düğmesine basar ve istek başarılı olur
- **THEN** düğmenin adı `Favorilerden Çıkar (1)` olur
- **AND** sayfanın `scrollY` değeri değişmez
