## REMOVED Requirements

### Requirement: Makale gövdesinde Markdown öğeleri
**Reason**: Tablo yazımı artık düz metin kalmaz, tablo olarak gösterilir.
**Migration**: AC-articles-048 ve AC-articles-049 "Makale gövdesinde desteklenen Markdown öğeleri" gereksiniminde aynı ID ile yer alır.

## ADDED Requirements

### Requirement: Makale gövdesinde desteklenen Markdown öğeleri
Web uygulaması, makale gövdesindeki italik, üstü çizili, link, liste, alıntı, kod bloğu ve tablo yazımlarını karşılık gelen HTML öğeleriyle göstermelidir (SHALL).

#### Scenario: AC-articles-048 Desteklenen öğeler
- **GIVEN** gövdesi boş satırlarla ayrılmış `*eğik*`, `~~silik~~`, `[belge](https://example.com/docs)`, `- madde`, `> alıntı` parçalarını ve üç backtick ile çevrili `kod satırı` bloğunu içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `eğik` metinli bir `em` öğesi vardır
- **AND** `.article-content` içinde `silik` metinli bir `del` öğesi vardır
- **AND** `.article-content` içinde `href` değeri `https://example.com/docs`, metni `belge` olan bir link vardır
- **AND** `.article-content` içinde `madde` metinli bir `ul li` öğesi vardır
- **AND** `.article-content` içinde `alıntı` metnini içeren bir `blockquote` öğesi vardır
- **AND** `.article-content` içinde `kod satırı` metnini içeren bir `pre code` öğesi vardır

#### Scenario: AC-articles-049 Tablo yazımı tablo olur
- **GIVEN** gövdesi `| Alan | Uzunluk |`, `|---|---|` ve `| ad | 20 |` satırlarından oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `Alan` ve `Uzunluk` metinli iki `th` öğesi olan bir `table` vardır
- **AND** tabloda `ad` ve `20` metinli iki `td` öğesi vardır
- **AND** `.article-content` içinde `|` karakteri görünmez

### Requirement: Tablo hücresinde güvenli gösterim
Web uygulaması, tablo hücrelerine gövdenin öteki yerleriyle aynı güvenlik kurallarını uygulamalıdır (SHALL): ham HTML düz metin görünmeli, izin verilmeyen adresli linkin yalnızca metni görünmelidir (MUST).

#### Scenario: AC-articles-069 Hücrede ham HTML ve javascript linki
- **GIVEN** gövdesi, bir hücresinde `<b>ham</b>`, öteki hücresinde `[tıkla](javascript:window.__xss=3)` olan bir tablo içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** bir hücrede `<b>ham</b>` metni görünür
- **AND** öteki hücrenin metni `tıkla` olur
- **AND** tabloda `a` ve `b` öğesi bulunmaz

### Requirement: Tablo satırları yatay çizgilerle ayrılır
Web uygulaması tabloda yalnızca satırların arasına yatay çizgi koymalıdır (SHALL); dikey çizgi ve dış çerçeve olmamalıdır (MUST NOT). Başlık satırı kalın, altındaki çizgi öteki satır çizgilerinden kalın olmalıdır (MUST). Açık ve koyu temada çizgiler görünmeli, yazı kontrastı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-articles-070 Açık ve koyu temada tablo çizgileri
- **GIVEN** gövdesinde bir başlık satırı ve üç gövde satırı olan iki sütunlu bir tablo bulunan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açık temada ve koyu temada görür
- **THEN** iki temada da ardışık her iki gövde satırının arasında, zeminden farklı renkte 1 px'lik bir yatay çizgi vardır
- **AND** iki temada da başlık satırı ile ilk gövde satırının arasında, zeminden farklı renkte en az 2 px'lik bir yatay çizgi vardır
- **AND** tablonun ve hücrelerinin hiçbirinde sol ya da sağ kenar çizgisi görünmez
- **AND** başlık satırının üstünde ve son satırın altında çizgi görünmez
- **AND** her `th` yazısının hesaplanan `font-weight` değeri en az `700`, her `td` yazısınınki `400` olur
- **AND** iki temada da hücre yazılarının zemine kontrast oranı en az 4.5 olur

### Requirement: Geniş tablo kendi içinde kayar
Web uygulaması her tabloyu `.article-content` içinde `.table-scroll` öğesine koymalıdır (SHALL). Sığmayan tablo bu öğenin içinde yana kaymalı, sayfayı yana kaydırmamalıdır (MUST). Hücredeki sözcükler ortasından bölünmemelidir (MUST NOT).

#### Scenario: AC-articles-071 Telefonda geniş tablo
- **GIVEN** gövdesinde 8 sütunlu, her hücresinde 12 harfli tek bir sözcük olan bir tablo bulunan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar ve `.table-scroll` öğesini sonuna kadar yana kaydırır
- **THEN** sayfanın `scrollWidth` değeri 360'ı aşmaz
- **AND** son sütunun hücreleri `.table-scroll` öğesinin görünen alanının içindedir
- **AND** her hücredeki sözcük tek satırda durur

#### Scenario: AC-articles-072 Sığan tablo kaymaz
- **GIVEN** gövdesinde kısa metinli iki sütunlu bir tablo olan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerini aşmaz

#### Scenario: AC-articles-073 Geniş ekranda çok sütunlu tablo
- **GIVEN** gövdesinde 20 sütunlu, her hücresinde 12 harfli bir sözcük olan bir tablo bulunan bir makale vardır ve ekran 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** sayfanın `scrollWidth` değeri 1280'i aşmaz
- **AND** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerinden büyüktür

### Requirement: Çok büyük tablo sayfayı kilitlemez
Web uygulaması, kötü niyetle hazırlanmış büyük tablo yazımı olan makalenin sayfasını tarayıcıyı kilitlemeden açmalıdır (SHALL).

#### Scenario: AC-articles-074 Çok sütunlu, çok satırlı tablo
- **GIVEN** gövdesi 200 sütunlu bir başlık, ayırıcı satır ve ardından 5000 tane `|a|` satırından oluşan bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 10 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 10 saniye içinde `/` olur
