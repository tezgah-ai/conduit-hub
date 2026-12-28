## ADDED Requirements

### Requirement: Telefonda bölünmeyen sütun başlıkları
Web uygulaması, 360 px genişliğindeki ekranda istatistik tablosunun `Yazı`, `Okunma`, `Beğeni` ve `Yorum` sütun başlıklarının her birini sözcüğü bölmeden tek satırda göstermelidir (SHALL). Uzun yazı başlığı yine satır kırmalı ve sayfa yatay kaydırılmamalıdır (MUST).

#### Scenario: AC-article-stats-018 Telefonda başlıklar tek satırdadır
- **GIVEN** yazarın başlığı boşluksuz 100 karakter olan yayımlanmış bir yazısı vardır ve ekran 360x740 px'tir
- **WHEN** yazar `/stats` adresini açar
- **THEN** `Yazı`, `Okunma`, `Beğeni` ve `Yorum` başlıklarının her biri tek satırda görünür
- **AND** sayfa yatay kaydırılamaz
