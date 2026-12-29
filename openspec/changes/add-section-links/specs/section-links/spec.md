## Purpose

Okuyan kişinin bir makalenin tek bir bölümünün adresini kopyalamasını ve o adresi açan kişinin doğrudan o bölümün başlığına gitmesini tanımlar.

## ADDED Requirements

### Requirement: Ara başlıkta bölüm linki düğmesi
Web uygulaması, yayımlanmış makalenin sayfasında gövdedeki her `##` başlığının yanında herkese link simgeli bir düğme göstermelidir (SHALL). Düğmenin erişilebilir adı `<başlık> bölümünün linkini kopyala` olmalıdır (MUST). Düğme başlığın metnini değiştirmemelidir (MUST NOT). Öteki başlık düzeylerinde ve taslakta düğme olmamalıdır (MUST NOT).

#### Scenario: AC-section-links-001 Ara başlığın yanında düğme görünür
- **GIVEN** gövdesinde `## Kurulum` ve `### Ayrıntı` başlıkları olan yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** `Kurulum bölümünün linkini kopyala` adlı düğme `Kurulum` başlığının satırında görünür
- **AND** sayfada `Ayrıntı bölümünün linkini kopyala` adlı düğme bulunmaz
- **AND** `Kurulum` başlığının metni `Kurulum` olur
- **AND** `İçindekiler` bağlantısının metni `Kurulum` olur

#### Scenario: AC-section-links-002 Taslakta düğme yoktur
- **GIVEN** yazarın gövdesinde `## Kurulum` başlığı olan bir taslağı vardır
- **WHEN** yazar taslağın `/article/<slug>` sayfasını açar
- **THEN** sayfada `Kurulum bölümünün linkini kopyala` adlı düğme bulunmaz

#### Scenario: AC-section-links-003 Telefonda düğmeye dokunulabilir
- **GIVEN** 100 karakterlik boşluksuz bir `##` başlığı olan yayımlanmış bir makale vardır ve görünüm 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** bölüm linki düğmesi fareyle üzerine gelmeden görünür
- **AND** düğmenin genişliği ve yüksekliği en az 44 px'tir
- **AND** `.article-page` öğesinin `scrollWidth` değeri 360'ı aşmaz

### Requirement: Bölüm adresini kopyalama
Bölüm linki düğmesine basılınca panoya makalenin tam adresi, `#` ve başlıktan türetilen bölüm adı yazılmalıdır (SHALL). Bölüm adı küçük harflidir; Türkçe harfler sade karşılıklarına, öteki karakter dizileri tek `-` işaretine çevrilir. Karakter kalmazsa `bolum` olur; yinelenen ada `-2`, `-3` eklenir. Sayfa adresi ve kaydırma konumu değişmemelidir (MUST NOT).

#### Scenario: AC-section-links-004 Bölümün adresi kopyalanır
- **GIVEN** gövdesinde `## İlk Kurulum: Ağ ve Şifre!` başlığı olan bir makale vardır ve ziyaretçi `/article/<slug>` sayfasındadır
- **WHEN** başlığın yanındaki düğmeye basar
- **THEN** panodaki metin sitenin adresi ile `/article/<slug>#ilk-kurulum-ag-ve-sifre` olur
- **AND** sayfanın adresi değişmez
- **AND** sayfanın `scrollY` değeri değişmez
- **AND** `Link Kopyalandı` yazısı görünür

#### Scenario: AC-section-links-005 Aynı adlı başlıkların adresi ayrıdır
- **GIVEN** gövdesinde iki `## Sonuç` başlığı olan bir makale vardır
- **WHEN** ziyaretçi ikinci başlığın yanındaki düğmeye basar
- **THEN** panodaki metin `#sonuc-2` ile biter

#### Scenario: AC-section-links-006 Panoya yazılamazsa adres elle kopyalanır
- **GIVEN** tarayıcı panoya yazmaya izin vermemektedir ve ziyaretçi `## Kurulum` başlıklı bir makalenin sayfasındadır
- **WHEN** başlığın yanındaki düğmeye basar
- **THEN** `Bölüm linki` adlı salt okunur alanda `/article/<slug>#kurulum` ile biten tam adres görünür
- **AND** `Link Kopyalandı` yazısı görünmez

### Requirement: Bölüm adresi başlığa götürür
`#` parçası bir `##` başlığının bölüm adıyla eşleşen makale adresi açılınca web uygulaması o başlığı görünüme getirmelidir (SHALL). Üstündeki içerik sonradan yüklense de başlık görünümde kalmalıdır (MUST). Eski `slug` yönlendirmesi parçayı korumalıdır (MUST). Eşleşmeyen parça sayfayı en üstte, hatasız bırakmalıdır (MUST).

#### Scenario: AC-section-links-007 Adresi açan başlığa gider
- **GIVEN** iki `##` başlığı olan ve her başlığın altında ekrandan uzun metin bulunan yayımlanmış bir makale vardır
- **WHEN** oturumsuz ziyaretçi ikinci başlığın bölüm adresini 390 px ve 1280 px genişlikte ayrı ayrı açar
- **THEN** ikinci başlığın üst kenarı görünümün üst kenarının en az 20 px altında olur
- **AND** ikinci başlığın üst kenarı görünümün üst kenarının en çok 32 px altında olur

#### Scenario: AC-section-links-008 Sonradan yüklenen içerik başlığı kaçırmaz
- **GIVEN** bir seriye ait makalede ilk `##` başlığının üstünde uzun resimler, altında ekrandan uzun metin vardır
- **WHEN** ziyaretçi ilk başlığın bölüm adresini açar ve 3 saniye bekler
- **THEN** ilk başlık görünüm alanının içindedir

#### Scenario: AC-section-links-009 Açık sayfada adresin parçası değişir
- **GIVEN** ziyaretçi iki `##` başlığı olan uzun bir makalenin sayfasının en üstündedir
- **WHEN** aynı sekmede adresin sonuna ikinci başlığın `#` parçasını ekler
- **THEN** ikinci başlık görünüm alanının içindedir

#### Scenario: AC-section-links-010 Eski adresle açılan bölüm
- **GIVEN** `## Kurulum` başlığı olan uzun bir makalenin başlığı (title) değiştirildiği için `slug` değeri değişmiştir
- **WHEN** ziyaretçi eski `/article/<slug>#kurulum` adresini açar
- **THEN** `Kurulum` başlığı görünüm alanının içindedir
- **AND** sayfanın adresi güncel `slug` ve `#kurulum` ile biter

#### Scenario: AC-section-links-011 Bulunmayan bölüm
- **GIVEN** `## Kurulum` başlığı olan yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makaleyi `#yok` ve bozuk kodlanmış `#%E0%A4%A` parçalarıyla ayrı ayrı açar
- **THEN** makalenin başlığı görünür
- **AND** sayfanın `scrollY` değeri `0` olur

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
