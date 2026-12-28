## MODIFIED Requirements

### Requirement: Makale linkini kopyalama
Web uygulaması, yayımlanmış makalenin sayfasında `İşlemler` araç çubuğunda herkese `Linki Kopyala` butonu göstermelidir (SHALL). Butona basılınca panoya sitenin adresi ile makalenin güncel `/article/<slug>` yolundan oluşan tam adres yazılmalı, sorgu ve `#` parçası eklenmemelidir (MUST).

#### Scenario: AC-article-link-copy-001 Oturumsuz ziyaretçi linki kopyalar
- **GIVEN** yayımlanmış bir makale vardır ve ziyaretçi `/article/<slug>` sayfasındadır
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** panodaki metin sitenin adresi ile `/article/<slug>` yolundan oluşan tam adres olur
- **AND** sayfanın adresi değişmez

#### Scenario: AC-article-link-copy-002 Yazar kendi makalesinin linkini kopyalar
- **GIVEN** yazar yayımlanmış makalesinin sayfasındadır
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** panodaki metin makalenin tam `/article/<slug>` adresi olur

#### Scenario: AC-article-link-copy-003 Sorgu ve parça linke eklenmez
- **GIVEN** ziyaretçi makaleyi `/article/<slug>?ref=x#bolum` adresiyle açmıştır
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** panodaki metin sitenin adresi ile `/article/<slug>` yolundan oluşur

#### Scenario: AC-article-link-copy-004 Eski adresle açılan makale
- **GIVEN** bir makalenin başlığı değiştirilmiştir ve ziyaretçi eski `/article/<slug>` adresini açmıştır
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** panodaki metin güncel `slug` değerini taşıyan tam adres olur
