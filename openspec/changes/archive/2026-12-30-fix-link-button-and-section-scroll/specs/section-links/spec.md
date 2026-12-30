## MODIFIED Requirements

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
