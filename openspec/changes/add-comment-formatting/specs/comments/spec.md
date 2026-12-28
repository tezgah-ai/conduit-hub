## ADDED Requirements

### Requirement: Yorumdaki linkler tıklanır
Web uygulaması, yorum metnindeki `http://` ya da `https://` ile başlayan adresleri ve `[metin](adres)` yazımını link olarak göstermelidir (SHALL). `http`, `https`, `mailto` dışında scheme taşıyan adres link olmamalıdır (MUST NOT). `http://` ya da `https://` ile başlamayan çıplak adres kendiliğinden linke dönüşmemelidir (MUST NOT). Çıplak adresin link metni yazıldığı gibi olmalıdır (MUST).

#### Scenario: AC-comments-071 Yazılan adres tıklanır
- **GIVEN** metni `Kaynak: https://example.com/yazi.` olan bir yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** yorum kartında metni ve `href` değeri `https://example.com/yazi` olan bir link vardır
- **AND** yorum kartında metin `Kaynak: https://example.com/yazi.` olarak okunur ve sondaki nokta linkin dışındadır

#### Scenario: AC-comments-072 Adlandırılmış link
- **GIVEN** metni `[belge](https://example.com/docs) burada` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metni `belge`, `href` değeri `https://example.com/docs` olan bir link vardır
- **AND** yorum kartında metin `belge burada` olarak okunur

#### Scenario: AC-comments-073 Güvensiz adresli link
- **GIVEN** metni `[tıkla](javascript:window.__xss=1) ve [bak](data:text/html,x)` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartının metin alanında link bulunmaz
- **AND** yorum kartında metin `tıkla ve bak` olarak okunur

#### Scenario: AC-comments-074 Adresin içindeki alt çizgi korunur
- **GIVEN** metni `https://example.com/_ilk_/son_hali ve dosya_adi_son` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metni ve `href` değeri `https://example.com/_ilk_/son_hali` olan bir link vardır
- **AND** yorum kartında `dosya_adi_son` alt çizgileriyle görünür
- **AND** yorum kartında `em` öğesi bulunmaz

#### Scenario: AC-comments-075 Uzun link telefonda taşmaz
- **GIVEN** metni `https://example.com/` adresine boşluksuz 300 karakter eklenerek yazılmış bir yorum vardır
- **WHEN** 360 px genişlikteki ekranda makale sayfası açılır
- **THEN** sayfada yatay kaydırma oluşmaz
- **AND** link yorum kartının içinde kalır

#### Scenario: AC-comments-082 Adres çözülmeden görünür
- **GIVEN** metni `https://example.com/%73ayfa` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartındaki linkin metni `https://example.com/%73ayfa` olur

### Requirement: Yorumda kalın ve eğik yazı
Web uygulaması, yorum metnindeki `**metin**` ve `__metin__` yazımını kalın, `*metin*` ve `_metin_` yazımını eğik göstermelidir (SHALL). Cevap yorumları da aynı biçimde gösterilmelidir (MUST). Düzenleme alanı metni yazıldığı gibi göstermelidir (MUST).

#### Scenario: AC-comments-076 Kalın ve eğik yazı gönderme
- **GIVEN** giriş yapmış kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `**bir** __iki__ *üç* _dört_` yazıp `Yorum Gönder` butonuna basar
- **THEN** yorum kartında sayfa yenilenmeden `bir` ve `iki` metinli `strong` öğeleri görünür
- **AND** yorum kartında `üç` ve `dört` metinli `em` öğeleri görünür
- **AND** yorum kartında metin `bir iki üç dört` olarak okunur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri `**bir** __iki__ *üç* _dört_` olur

#### Scenario: AC-comments-077 Düzenlemede yazılan metin görünür
- **GIVEN** yorum sahibinin metni `**eski**` olan bir yorumu vardır ve sahibi makale sayfasındadır
- **WHEN** `Düzenle` düğmesine basar
- **THEN** yorum kartındaki `textarea` değeri `**eski**` olur
- **AND** metin `*yeni*` yapılıp `Kaydet` düğmesine basılınca kartta sayfa yenilenmeden `yeni` metinli bir `em` öğesi görünür

#### Scenario: AC-comments-078 Cevapta biçim
- **GIVEN** bir yoruma `**evet** https://example.com/a` metinli bir cevap yazılmıştır
- **WHEN** makale sayfası açılır
- **THEN** cevap kartında `evet` metinli bir `strong` öğesi vardır
- **AND** cevap kartında `href` değeri `https://example.com/a` olan bir link vardır

### Requirement: Yorumda başka biçim yoktur
Web uygulaması, yorum metninde link, kalın ve eğik dışındaki Markdown yazımlarını biçime çevirmemelidir (SHALL). Yorumda başlık, resim, liste, alıntı, kod, tablo ve üstü çizili öğesi oluşmamalıdır (MUST NOT).

#### Scenario: AC-comments-079 Başlık ve öteki yazımlar düz kalır
- **GIVEN** metni ayrı satırlarda `# Başlık`, `- madde`, `> alıntı`, `~~çizik~~` ve `` `kod` `` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında `# Başlık`, `- madde`, `> alıntı`, `~~çizik~~` ve `` `kod` `` metinleri yazıldığı gibi görünür
- **AND** yorum kartının metin alanında `h1`, `ul`, `blockquote`, `del`, `s` ve `code` öğeleri bulunmaz

#### Scenario: AC-comments-080 Resim yazımı resim göstermez
- **GIVEN** metni `![kedi](https://example.com/kedi.png)` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartının metin alanında `img` öğesi bulunmaz
- **AND** yorum kartında metni `kedi`, `href` değeri `https://example.com/kedi.png` olan bir link vardır

#### Scenario: AC-comments-081 Biçim sayılmayan işaretler
- **GIVEN** metni `2 * 3 * 4, **yarım, \*yıldız\*, www.example.com, notlar.md` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında metin `2 * 3 * 4, **yarım, *yıldız*, www.example.com, notlar.md` olarak okunur
- **AND** yorum kartının metin alanında `a`, `strong` ve `em` öğeleri bulunmaz

## MODIFIED Requirements

### Requirement: Makale sayfasında yorumları gösterme
Web uygulaması, `/article/:slug` sayfasında oturum istemeden makalenin, ziyaretçinin ya da kullanıcının görebildiği yorumlarını göstermeli, üst düzey yorumları en yeniden eskiye sıralamalıdır (SHALL). Her yorum `.card` içinde, metni `.card-block` içinde, sahibinin username'i ve `.comment-author-img` avatarı ile gösterilmelidir (MUST). Yorum metninde link, kalın ve eğik dışında biçim olmamalı, HTML çalışmamalıdır (MUST NOT).

#### Scenario: AC-comments-019 Ziyaretçi yorumları görür
- **GIVEN** bir makalede `jake` kullanıcısının `image` değeri olmadan eklediği bir yorum vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.card:not(.comment-form) .card-block` yorum metnini gösterir
- **AND** yorum kartında `jake` username'i görünür
- **AND** `.comment-author-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni `J` olur

#### Scenario: AC-comments-020 Yorumdaki HTML çalışmaz
- **GIVEN** metni `<img src="x" onerror="window.__xss = 1">` olan bir yorum vardır
- **WHEN** makale sayfası açılır
- **THEN** yorum kartında bu metin yazıldığı gibi görünür
- **AND** `window.__xss` tanımsız kalır
