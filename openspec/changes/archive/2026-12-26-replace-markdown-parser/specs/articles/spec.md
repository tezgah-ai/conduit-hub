## ADDED Requirements

### Requirement: Uzun gövdeli makale sayfası
Web uygulaması, uzun ya da kötü niyetle hazırlanmış gövdeli bir makalenin sayfasını tarayıcıyı kilitlemeden açmalıdır (SHALL).

#### Scenario: AC-articles-045 Tekrar eden kalın işareti
- **GIVEN** gövdesi `**a ` parçasının 102400 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Home` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-046 Tekrar eden yarım link
- **GIVEN** gövdesi `[a](b` parçasının 81920 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Home` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-047 Çok derin iç içe alıntı
- **GIVEN** gövdesi `> ` parçasının 102400 kez tekrarından oluşan (200 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** makalenin başlığı 5 saniye içinde görünür
- **AND** `.article-content` içinde en az bir `blockquote` öğesi vardır

### Requirement: Makale gövdesinde Markdown öğeleri
Web uygulaması, makale gövdesindeki italik, üstü çizili, link, liste, alıntı ve kod bloğu yazımlarını karşılık gelen HTML öğeleriyle göstermeli, tablo yazımını düz metin bırakmalıdır (SHALL).

#### Scenario: AC-articles-048 Desteklenen öğeler
- **GIVEN** gövdesi boş satırlarla ayrılmış `*eğik*`, `~~silik~~`, `[belge](https://example.com/docs)`, `- madde`, `> alıntı` parçalarını ve üç backtick ile çevrili `kod satırı` bloğunu içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `eğik` metinli bir `em` öğesi vardır
- **AND** `.article-content` içinde `silik` metinli bir `del` öğesi vardır
- **AND** `.article-content` içinde `href` değeri `https://example.com/docs`, metni `belge` olan bir link vardır
- **AND** `.article-content` içinde `madde` metinli bir `ul li` öğesi vardır
- **AND** `.article-content` içinde `alıntı` metnini içeren bir `blockquote` öğesi vardır
- **AND** `.article-content` içinde `kod satırı` metnini içeren bir `pre code` öğesi vardır

#### Scenario: AC-articles-049 Tablo yazımı düz metin kalır
- **GIVEN** gövdesi `| a | b |` ve `|---|---|` satırlarından oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `table` öğesi bulunmaz
- **AND** `.article-content` içinde `| a | b |` metni görünür

### Requirement: Güvenli olmayan gövde içeriğinin gösterimi
Web uygulaması, gövdedeki ham HTML'i düz metin olarak göstermeli; `http`, `https`, `mailto` ya da göreli olmayan adresli linkin yalnızca metnini göstermelidir (SHALL).

#### Scenario: AC-articles-050 Ham HTML metin olarak görünür
- **GIVEN** gövdesi `<b>ham</b>` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `<b>ham</b>` metni görünür
- **AND** `.article-content` içinde `b` öğesi bulunmaz

#### Scenario: AC-articles-051 javascript linkinin yalnızca metni görünür
- **GIVEN** gövdesi `[tıkla](javascript:window.__xss=3)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` metni `tıkla` olur
- **AND** `.article-content` içinde `a` öğesi bulunmaz

#### Scenario: AC-articles-052 İzin verilmeyen scheme
- **GIVEN** gövdesi `[dosya](ftp://example.com/x)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` metni `dosya` olur
- **AND** `.article-content` içinde `a` öğesi bulunmaz
