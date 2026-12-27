# brand-mark Specification

## Purpose

Web uygulamasının menüsündeki marka işaretinin ve `conduit` yazısının `docs/design` tasarımına göre görünümünü tanımlar.

## Requirements

### Requirement: Menüde kanal işareti
Web uygulaması `.navbar-brand` linkinde `conduit` yazısının solunda `docs/design/kanal.html`'deki marka işaretini 30x30 px `svg` olarak göstermelidir (SHALL). İşaret `aria-hidden="true"` taşımalı, linkin adı `conduit` olarak kalmalıdır (MUST). Yazı 800 kalınlıkta, link en az 44 px yüksekliğinde olmalıdır (MUST).

#### Scenario: AC-brand-mark-001 İşaret yazının solunda durur
- **GIVEN** ziyaretçinin penceresi 1280x720'dir
- **WHEN** `/` adresini açar
- **THEN** `.navbar-brand` içinde 30x30 px bir `svg` görünür ve `aria-hidden="true"` taşır
- **AND** `svg`'nin sağ kenarı `conduit` metninin sol kenarından soldadır
- **AND** linkin erişilebilir adı `conduit` olur
- **AND** linkin `font-weight` değeri `800`, yüksekliği en az 44 px olur

#### Scenario: AC-brand-mark-002 İşarete basmak ana sayfayı açar
- **GIVEN** ziyaretçi `/login` sayfasındadır
- **WHEN** `.navbar-brand` içindeki `svg`'ye basar
- **THEN** adres `/` olur

#### Scenario: AC-brand-mark-003 Telefonda işaret görünür
- **GIVEN** ziyaretçinin penceresi 360x740'tır
- **WHEN** `/` adresini açar
- **THEN** `.navbar-brand` içindeki `svg` 30x30 px ve tamamen ekranın içindedir
- **AND** `conduit` metni tek satırda, tamamen ekranın içinde görünür

### Requirement: İşaretin renkleri
Marka işaretinin kanal çizgisi açık temada `#0d5c3a`, koyu temada `#7fdca9` renginde olmalıdır (SHALL). Ortadaki kısa çizgi iki temada da `#e8502f` olmalıdır (MUST).

#### Scenario: AC-brand-mark-004 İki temada renkler
- **GIVEN** ziyaretçi açık temada `/` sayfasındadır
- **WHEN** rengine bakar, sonra `Koyu tema` butonuna basar
- **THEN** ilk `path` öğesinin `stroke` rengi açık temada `rgb(13, 92, 58)` olur
- **AND** ilk `path` öğesinin `stroke` rengi koyu temada `rgb(127, 220, 169)` olur
- **AND** ikinci `path` öğesinin `stroke` rengi iki temada da `rgb(232, 80, 47)` olur
