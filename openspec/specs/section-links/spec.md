# section-links Specification

## Purpose

Okuyan kişinin bir makalenin tek bir bölümünün adresini kopyalamasını ve o adresi açan kişinin doğrudan o bölümün başlığına gitmesini tanımlar.

## Requirements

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
`#` parçası bir `##` başlığının bölüm adıyla eşleşen makale adresi açılınca web uygulaması o başlığı görünüme getirmelidir (SHALL). Üstündeki içerik sonradan yüklense de okuyan kaydırana kadar başlık görünümde kalmalıdır (MUST). Okuyan kaydırma çubuğuyla da kaydırsa sayfa onu geri çekmemelidir (MUST NOT). Eski `slug` yönlendirmesi parçayı korumalıdır (MUST). Eşleşmeyen parça sayfayı en üstte, hatasız bırakmalıdır (MUST).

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

#### Scenario: AC-section-links-012 Yukarı kaydıran okuyan geri çekilmez
- **GIVEN** ilk `##` başlığının üstünde geç yüklenen uzun bir resim, altında ekrandan uzun metin olan bir makalenin bölüm adresi açılmış ve başlık görünüme gelmiştir
- **WHEN** ziyaretçi resim yüklenmeden önce yalnızca kaydırma çubuğuyla sayfanın en üstüne gider ve resim yüklendikten sonra 1 saniye bekler
- **THEN** sayfanın `scrollY` değeri `0` olur

#### Scenario: AC-section-links-013 Aşağı kaydıran okuyan geri çekilmez
- **GIVEN** ilk `##` başlığının üstünde geç yüklenen uzun bir resim, altında ekrandan uzun metin olan bir makalenin bölüm adresi açılmış ve başlık görünüme gelmiştir
- **WHEN** ziyaretçi resim yüklenmeden önce yalnızca kaydırma çubuğuyla metnin son paragrafına gider ve resim yüklendikten sonra 1 saniye bekler
- **THEN** son paragraf görünüm alanının içindedir
- **AND** ilk başlık görünüm alanının dışındadır
