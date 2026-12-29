## MODIFIED Requirements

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
