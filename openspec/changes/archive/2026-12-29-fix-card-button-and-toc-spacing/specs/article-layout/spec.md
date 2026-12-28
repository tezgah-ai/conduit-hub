## ADDED Requirements

### Requirement: İçindekiler'den gidilen başlığın üst boşluğu
Web uygulaması, `İçindekiler` bağlantısıyla gidilen başlığın üstünde, görünümün üst kenarıyla arasında boşluk bırakmalıdır (SHALL).

#### Scenario: AC-article-layout-021 Başlık en üste yapışmaz
- **GIVEN** iki `##` başlığı olan ve her başlığın altında ekrandan uzun metin bulunan bir makale vardır
- **WHEN** ziyaretçi sayfayı 390 px ve 1280 px genişlikte ayrı ayrı açıp `İçindekiler` altındaki ikinci bağlantıya basar
- **THEN** iki genişlikte de ikinci başlığın üst kenarı, görünümün üst kenarının en az 20 px altında olur
- **AND** iki genişlikte de ikinci başlığın üst kenarı, görünümün üst kenarının en çok 32 px altında olur
