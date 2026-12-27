# article-link-copy Specification

## Purpose

Okuyan kişinin bir makalenin adresini, başkasına gönderebilmek için makale sayfasından tek tıkla panoya kopyalamasını tanımlar.

## Requirements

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

### Requirement: Kopyalama geri bildirimi
Web uygulaması, link panoya yazıldığında buton metnini `Link Kopyalandı` yapmalı ve birkaç saniye içinde yeniden `Linki Kopyala` metnine döndürmelidir (SHALL).

#### Scenario: AC-article-link-copy-005 Buton kopyalandığını gösterir
- **GIVEN** ziyaretçi yayımlanmış bir makalenin sayfasındadır
- **WHEN** `Linki Kopyala` butonuna basar
- **THEN** buton metni `Link Kopyalandı` olur
- **AND** buton metni 5 saniye içinde yeniden `Linki Kopyala` olur

### Requirement: Taslakta link kopyalama sunulmaz
Web uygulaması, taslak makalenin sayfasında `Linki Kopyala` butonunu göstermemelidir (MUST NOT).

#### Scenario: AC-article-link-copy-006 Yazar taslağını açar
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar taslağın `/article/<slug>` sayfasını açar
- **THEN** sayfada `Linki Kopyala` butonu bulunmaz
