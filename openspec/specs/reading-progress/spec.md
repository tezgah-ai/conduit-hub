# reading-progress Specification

## Purpose

Giriş yapmış kullanıcının bir makalede nereye kadar okuduğunun saklanmasını, başka bir cihazda oradan devam etmesini ve okuma listesinde ilerlemeyi görmesini tanımlar.

## Requirements

### Requirement: İlerlemenin kaydedilmesi
Sistem, geçerli token'lı `PUT /api/articles/:slug/progress` isteğinde `progress` değerini (0-100 tam sayı) kullanıcı ve makale için saklayıp gövdesiz 204 döndürmelidir (SHALL). Saklanan değerden küçük bir değer onu düşürmemelidir (MUST NOT). Makalenin `updatedAt` değeri değişmemelidir (MUST NOT).

#### Scenario: AC-reading-progress-001 İlerleme kaydedilir
- **GIVEN** kullanıcının hiç okumadığı yayımlanmış bir makale vardır
- **WHEN** kullanıcı `PUT /api/articles/<slug>/progress` isteğini `{"progress": 40}` gövdesiyle gönderir
- **THEN** HTTP status 204 döner
- **AND** kullanıcının `GET /api/articles/<slug>` cevabında `article.readingProgress` alanı `40` olur
- **AND** `article.updatedAt` alanı önceki değeridir

#### Scenario: AC-reading-progress-002 Küçük değer ilerlemeyi düşürmez
- **GIVEN** kullanıcının bir makaledeki ilerlemesi `60` değeridir
- **WHEN** kullanıcı `{"progress": 20}` gövdesiyle ilerleme gönderir
- **THEN** HTTP status 204 döner
- **AND** kullanıcının `GET /api/articles/<slug>` cevabında `article.readingProgress` alanı `60` olur

### Requirement: İlerleme kişiye özeldir
Sistem, Article döndüren bütün cevaplarda `readingProgress` tam sayı alanını döndürmelidir (SHALL). Değer, geçerli token sahibinin o makaledeki ilerlemesidir; kayıt ya da token yoksa `0` olmalıdır (MUST).

#### Scenario: AC-reading-progress-003 Başkası ilerlemeyi görmez
- **GIVEN** yalnızca birinci kullanıcının bir makaledeki ilerlemesi `40` değeridir
- **WHEN** istemci `GET /api/articles/<slug>` isteğini ikinci kullanıcının token'ı ile ve token'sız gönderir
- **THEN** iki cevapta da `article.readingProgress` alanı `0` olur

#### Scenario: AC-reading-progress-004 Okuma listesinde ilerleme döner
- **GIVEN** kullanıcı bir makaleyi okuma listesine eklemiştir ve ilerlemesi `40` değeridir
- **WHEN** kullanıcı `GET /api/user/read-later` çağırır
- **THEN** listedeki makalenin `readingProgress` alanı `40` olur

### Requirement: İlerleme isteği kontrolleri
Sistem, ilerleme isteğinde sırasıyla token'ı (yoksa ya da geçersizse 401), makaleyi (yoksa ya da taslaksa 404) ve `progress` alanını kontrol etmelidir (SHALL). Eksik ya da `null` değer `can't be blank`, 0-100 arası tam sayı olmayan değer `is invalid` mesajıyla 422 döndürmeli ve saklanmamalıdır (MUST).

#### Scenario: AC-reading-progress-005 Geçersiz değer
- **GIVEN** kullanıcının bir makaledeki ilerlemesi `10` değeridir
- **WHEN** kullanıcı `progress` değeri sırayla `101`, `-1`, `40.5`, `"40"` ve `true` olan istekler gönderir
- **THEN** her cevapta HTTP status 422 döner
- **AND** her gövde `{"errors": {"progress": ["is invalid"]}}` olur
- **AND** kullanıcının gördüğü `readingProgress` `10` olarak kalır

#### Scenario: AC-reading-progress-006 Eksik değer
- **GIVEN** yayımlanmış bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı ilerleme isteğini `{}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"progress": ["can't be blank"]}}` olur

#### Scenario: AC-reading-progress-007 Token'sız istek
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci ilerleme isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-reading-progress-008 Olmayan makale ve taslak
- **GIVEN** kullanıcının kendi taslağı vardır ve `no-such-article` slug'lı bir makale yoktur
- **WHEN** kullanıcı bu iki slug için `{"progress": 40}` gönderir
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: İlerlemesi olan makale ve hesap silinebilir
Sistem, ilerleme kaydı bulunan bir makalenin ya da kullanıcı hesabının silinmesini sunucu hatası olmadan tamamlamalıdır (SHALL). Silinen makalenin ilerleme kayıtları geri getirme için saklanmalıdır (MUST). Kayıtlar, makale kalıcı olarak silindiğinde ya da kaydın sahibi hesabını sildiğinde silinmelidir (MUST).

#### Scenario: AC-reading-progress-009 İlerlemesi olan makale silinir
- **GIVEN** bir okuyucunun yazarın makalesinde ilerlemesi vardır
- **WHEN** yazar makaleyi siler
- **THEN** HTTP status 204 döner

#### Scenario: AC-reading-progress-010 İlerlemesi olan hesap silinir
- **GIVEN** bir kullanıcının başka bir yazarın makalesinde ilerlemesi vardır
- **WHEN** kullanıcı hesabını siler
- **THEN** HTTP status 204 döner

#### Scenario: AC-reading-progress-025 Geri gelen makalenin ilerlemesi döner
- **GIVEN** bir okuyucunun ilerlemesi `40` olan makaleyi yazarı silmiştir
- **WHEN** yazar makaleyi geri getirir
- **THEN** okuyucunun `GET /api/articles/<slug>` cevabında `article.readingProgress` alanı `40` olur
- **AND** okuyucunun `GET /api/user/export` cevabındaki `readingProgress` alanında makale `progress` değeri `40` ile bulunur

### Requirement: Makale sayfasında ilerlemenin bildirilmesi
Web uygulaması, yayımlanmış makalede oturumlu kullanıcının görünen alt sınırla gövdenin (`.article-content`) yüzde kaçına ulaştığını, kaydırma durduktan sonra en geç 2 saniye içinde kaydetmelidir (SHALL). Alt sınır 1100 px altında `İşlemler` çubuğunun üst kenarı, diğer genişliklerde ekranın alt kenarıdır (MUST). Etiketler ve yorumlar hesaba katılmamalıdır (MUST NOT). Oturumsuz ziyaretçi için istek gönderilmemelidir (MUST NOT).

#### Scenario: AC-reading-progress-011 Yarıda bırakılan yazı
- **GIVEN** oturumlu kullanıcı 390x844 px görünümde ekrandan çok uzun bir makalenin sayfasını açmıştır
- **WHEN** gövdenin ortası `İşlemler` çubuğunun üst kenarına gelene kadar kaydırıp 5 saniye bekler
- **THEN** kullanıcının gördüğü `readingProgress` `45` ile `55` arasında olur

#### Scenario: AC-reading-progress-012 Sonuna kadar okunan yazı
- **GIVEN** oturumlu kullanıcı 390x844 px görünümde yorumları olan uzun bir makalenin sayfasını açmıştır
- **WHEN** gövdenin sonu `İşlemler` çubuğunun üst kenarına gelene kadar kaydırıp 5 saniye bekler
- **THEN** kullanıcının gördüğü `readingProgress` `100` olur

#### Scenario: AC-reading-progress-013 Kaydırmadan açmak ilerleme yazmaz
- **GIVEN** kullanıcının hiç okumadığı, ekrandan çok uzun bir makale vardır
- **WHEN** kullanıcı sayfayı açar ve kaydırmadan 5 saniye bekler
- **THEN** kullanıcının gördüğü `readingProgress` `0` olur
- **AND** sayfada `Kaldığın yerden devam et` butonu bulunmaz

#### Scenario: AC-reading-progress-014 Ekrana sığan yazı okunmuş sayılır
- **GIVEN** gövdesi ekrana tamamen sığan bir makale vardır
- **WHEN** oturumlu kullanıcı sayfayı açar ve 5 saniye bekler
- **THEN** kullanıcının gördüğü `readingProgress` `100` olur

#### Scenario: AC-reading-progress-015 Oturumsuz ziyaretçi
- **GIVEN** oturumsuz ziyaretçi ekrandan uzun bir makalenin sayfasındadır
- **WHEN** gövdenin sonuna kadar kaydırıp 5 saniye bekler
- **THEN** tarayıcı `/progress` ile biten bir adrese istek göndermez

### Requirement: Kaldığı yerden devam butonu
`readingProgress` 1-99 ise ve o nokta açılışta görünen alt sınırın altında kalıyorsa web uygulaması makalenin üstünde `Kaldığın yerden devam et` butonu göstermelidir (SHALL). Sayfa kalınan yere kendiliğinden kaydırılmamalıdır (MUST NOT). Buton, o noktayı görünen alt sınıra getirmelidir (MUST). Butona basılınca ya da sayfa başından ekran yüksekliğinin yarısından fazla inilince buton kalkmalıdır (MUST). Buton bir `.btn` olmalıdır (MUST).

#### Scenario: AC-reading-progress-016 Başka cihazda buton çıkar, sayfa kaymaz
- **GIVEN** kullanıcı telefon boyutlu ekranda uzun bir makalenin yarısına kadar okumuştur
- **WHEN** aynı hesapla bilgisayar boyutlu başka bir tarayıcıda makaleyi açar ve 5 saniye bekler
- **THEN** `Kaldığın yerden devam et` butonu kaydırmadan, makale başlığının üstünde görünür
- **AND** sayfanın dikey kaydırma konumu `0` olur

#### Scenario: AC-reading-progress-017 Bitirilen yazıda buton yoktur
- **GIVEN** kullanıcının uzun bir makaledeki ilerlemesi `100` değeridir
- **WHEN** kullanıcı makaleyi açar ve 5 saniye bekler
- **THEN** sayfada `Kaldığın yerden devam et` butonu bulunmaz
- **AND** sayfanın dikey kaydırma konumu `0` olur

#### Scenario: AC-reading-progress-020 Butona basınca kaldığı yere gider
- **GIVEN** ilerlemesi `50` olan kullanıcı 390x844 px görünümde, tek satırlık paragraflardan oluşan çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir
- **WHEN** butona basar
- **THEN** gövdenin ortasındaki paragraf tamamen ekranın içinde ve `İşlemler` çubuğunun üst kenarından yukarıda görünür
- **AND** `Kaldığın yerden devam et` butonu sayfada bulunmaz

#### Scenario: AC-reading-progress-021 Baştan okumaya başlayınca buton kaybolur
- **GIVEN** ilerlemesi `50` olan kullanıcı çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir
- **WHEN** ekran yüksekliğinden fazla aşağı kaydırıp sayfanın başına geri döner
- **THEN** `Kaldığın yerden devam et` butonu sayfada bulunmaz
- **AND** 5 saniye sonra kullanıcının gördüğü `readingProgress` `50` olarak kalır

#### Scenario: AC-reading-progress-022 Küçük bir kaydırma butonu kaldırmaz
- **GIVEN** ilerlemesi `50` olan kullanıcı çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir ve ekran yüksekliği 720 px'tir
- **WHEN** 100 px aşağı kaydırıp sayfanın başına geri döner
- **THEN** `Kaldığın yerden devam et` butonu görünür

#### Scenario: AC-reading-progress-023 Kalınan yer zaten ekrandaysa buton çıkmaz
- **GIVEN** kullanıcının çok uzun bir makaledeki ilerlemesi `1` değeridir ve bu nokta açılışta ekrandadır
- **WHEN** kullanıcı makaleyi açar ve 5 saniye bekler
- **THEN** sayfada `Kaldığın yerden devam et` butonu bulunmaz

#### Scenario: AC-reading-progress-024 Devam butonu sitenin buton biçimindedir
- **GIVEN** kullanıcının çok uzun bir makaledeki ilerlemesi `50` değeridir
- **WHEN** kullanıcı makale sayfasını açar
- **THEN** `Kaldığın yerden devam et` butonu `.btn` class'ını taşır
- **AND** butonun yüksekliği en az 44 px'tir
- **AND** butonun `border-radius` değeri yüksekliğinin yarısından küçük değildir
- **AND** butonun `font-weight` değeri `700` olur

### Requirement: Okuma listesinde ilerleme
Web uygulaması, `/reading-list` kartlarında `.reading-progress` öğesinde `readingProgress` 1-99 ise `%<N> okundu`, `100` ise `Okundu` göstermelidir (SHALL). Değer `0` ise bu öğe bulunmamalıdır (MUST NOT). Öğe, kartta yazar satırından sonra durmalıdır (MUST).

#### Scenario: AC-reading-progress-018 Yarım ve bitmiş yazılar
- **GIVEN** okuma listesindeki `A` makalesinin ilerlemesi `40`, `B` makalesinin ilerlemesi `100` değeridir
- **WHEN** kullanıcı `/reading-list` adresini açar
- **THEN** `A` kartındaki `.reading-progress` metni `%40 okundu` olur
- **AND** `B` kartındaki `.reading-progress` metni `Okundu` olur
- **AND** iki kartta da `.reading-progress` öğesinin üst kenarı yazar satırının (`.article-meta`) alt kenarından yukarıda değildir

#### Scenario: AC-reading-progress-019 Hiç okunmamış yazı
- **GIVEN** okuma listesinde ilerlemesi olmayan bir makale vardır
- **WHEN** kullanıcı `/reading-list` adresini açar
- **THEN** o kartta `.reading-progress` öğesi bulunmaz

### Requirement: Devam butonunun çevresinde boşluk
`Kaldığın yerden devam et` butonu ile altındaki makale başlığı arasında ve butonun üstünde, kapaklar açıkken de gizliyken de, en az 12 px boşluk olmalıdır (SHALL). Butonun kalkması makale başlığını yerinden oynatmamalıdır (MUST NOT).

#### Scenario: AC-reading-progress-026 Buton başlığa yapışmaz
- **GIVEN** ilerlemesi `50` olan oturumlu kullanıcı vardır ve makale çok uzundur
- **WHEN** makale sayfasını 390x844 px ve 1280x720 px görünümlerde açar
- **THEN** iki görünümde de butonun alt kenarı ile başlığın üst kenarı arasında en az 12 px vardır
- **AND** 390 px'te butonun üst kenarı ile banddaki kapağın alt kenarı arasında en az 12 px vardır
- **AND** 1280 px'te butonun üst kenarı ile bandın üst kenarı arasında en az 12 px vardır

#### Scenario: AC-reading-progress-027 Buton kalkınca başlık yerinde kalır
- **GIVEN** ilerlemesi `50` olan kullanıcı çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir
- **WHEN** sayfa başından ekran yüksekliğinin yarısından fazla aşağı kaydırır
- **THEN** buton sayfada bulunmaz
- **AND** başlığın sayfa içindeki dikey konumu kaydırmadan önceki konumundan en çok 1 px farklıdır

#### Scenario: AC-reading-progress-028 Kapaklar gizliyken de buton nefes alır
- **GIVEN** kapakları gizlemiş kullanıcının çok uzun bir makaledeki ilerlemesi `50` değeridir
- **WHEN** makale sayfasını 390x844 px ve 1280x720 px görünümlerde açar
- **THEN** iki görünümde de butonun alt kenarı ile başlığın üst kenarı arasında en az 12 px vardır
- **AND** iki görünümde de butonun üst kenarı ile `.article-page .banner` üst kenarı arasında en az 12 px vardır

### Requirement: İlerleme yazısı yardımcı bilgi gibi görünür
Okuma listesindeki `.reading-progress` yazısı, iki temada da aynı kartın tarihiyle (`.article-meta .date`) aynı boyutta, kalınlıkta ve renkte olmalıdır (SHALL). Yazar satırı ile bu yazı arasında en az 8 px boşluk bulunmalıdır (MUST).

#### Scenario: AC-reading-progress-029 İlerleme yazısı tarih gibi küçük ve soluktur
- **GIVEN** okuma listesindeki `A` makalesinin ilerlemesi `40`, `B` makalesinin ilerlemesi `100` değeridir
- **WHEN** kullanıcı `/reading-list` adresini 360x740 ve 1280x720 görünümlerde, açık ve koyu temada açar
- **THEN** her kartta `.reading-progress` öğesinin `font-size` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.reading-progress` öğesinin `font-weight` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.reading-progress` öğesinin `color` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.article-meta` alt kenarı ile `.reading-progress` üst kenarı arasında en az 8 px vardır
