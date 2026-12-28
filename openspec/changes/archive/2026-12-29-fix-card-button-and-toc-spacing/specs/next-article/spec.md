## ADDED Requirements

### Requirement: Sıradaki yazı okuma sütunundadır
Web uygulaması, geniş ekranda `.next-article` bölümünü makale metniyle aynı sütunda göstermelidir (SHALL).

#### Scenario: AC-next-article-022 Geniş ekranda öneri metinle hizalıdır
- **GIVEN** sırayla `A` ve `R` makaleleri `x` etiketiyle yayımlanmıştır
- **WHEN** ziyaretçi `/article/<R>` adresini 1000 px ve 1280 px genişlikte ayrı ayrı açar
- **THEN** iki genişlikte de `.next-article` öğesinin sol kenarı ile `.article-content` öğesinin sol kenarı arasındaki fark en çok 1 px olur
- **AND** iki genişlikte de `.next-article` öğesinin sağ kenarı ile `.article-content` öğesinin sağ kenarı arasındaki fark en çok 1 px olur
