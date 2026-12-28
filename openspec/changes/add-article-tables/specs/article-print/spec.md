## ADDED Requirements

### Requirement: Tablo kâğıttan taşmaz
Web uygulaması, yazdırma görünümünde tablonun bütün sütunlarını sayfa genişliği içinde göstermelidir (SHALL). Sığmayan tabloda hücre metni alt satıra sarılmalıdır (MUST).

#### Scenario: AC-article-print-009 Geniş tablonun çıktısı
- **GIVEN** gövdesinde 8 sütunlu, her hücresinde 12 harfli bir sözcük olan bir tablo bulunan bir makalenin sayfası 794 px genişlikte açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** her hücrenin sağ kenarı 794 px'i aşmaz
- **AND** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerini aşmaz
