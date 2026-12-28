# visual-style Specification

## Purpose

Web uygulamasının yazı tiplerini ve açık ile koyu temadaki renklerini `docs/design` tasarımına göre tanımlar.

## Requirements

### Requirement: Tasarımın yazı tipleri siteden gelir
Web uygulaması, başlıkları ve arayüzü `Schibsted Grotesk`, makale metnini `Literata` yazı tipiyle göstermelidir (SHALL). Yazı tipleri sitenin kendi adresinden yüklenmeli, dış adresten yüklenmemelidir (MUST NOT).

#### Scenario: AC-visual-style-001 Başlık, arayüz ve makale metninin yazı tipi
- **GIVEN** gövdesinde Türkçe harfli bir paragraf olan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** makale başlığının ve navbar linklerinin hesaplanan `font-family` değerindeki ilk ad `Schibsted Grotesk` ile başlar
- **AND** gövde paragrafının hesaplanan `font-family` değerindeki ilk ad `Literata` ile başlar
- **AND** `document.fonts` içinde hem `Schibsted Grotesk` hem `Literata` ile başlayan ailelerden `loaded` durumunda bir yazı tipi vardır

#### Scenario: AC-visual-style-002 Dış adrese yazı tipi isteği yoktur
- **GIVEN** bir makale vardır
- **WHEN** ziyaretçi `/` ve makale sayfasını açar
- **THEN** yazı tipi dosyası isteklerinin hepsi sitenin kendi adresine gider
- **AND** `fonts.googleapis.com` ve `fonts.gstatic.com` adreslerine istek gitmez

### Requirement: Tasarımın açık ve koyu renkleri
Web uygulaması, zemin, metin, dolu ana buton ve tehlikeli buton renklerini iki temada da tasarımdaki değerlerle göstermelidir (SHALL). Açık temada metnin kendi zeminine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-visual-style-003 Açık temanın renkleri
- **GIVEN** açık tema seçilidir
- **WHEN** ziyaretçi `/register` adresini açar
- **THEN** `body` öğesinin zemin rengi `rgb(255, 255, 255)`, metin rengi `rgb(18, 21, 19)` olur
- **AND** `Kayıt Ol` butonunun zemin rengi `rgb(13, 92, 58)`, yazı rengi `rgb(255, 255, 255)` olur

#### Scenario: AC-visual-style-004 Koyu temanın renkleri
- **GIVEN** koyu tema seçilidir
- **WHEN** ziyaretçi `/register` adresini açar
- **THEN** `body` öğesinin zemin rengi `rgb(18, 20, 19)`, metin rengi `rgb(236, 238, 234)` olur
- **AND** `Kayıt Ol` butonunun zemin rengi `rgb(127, 220, 169)`, yazı rengi `rgb(6, 37, 26)` olur

#### Scenario: AC-visual-style-005 Tehlikeli butonun rengi
- **GIVEN** giriş yapmış kullanıcı açık temadadır
- **WHEN** `/settings` adresini açar ve ardından `Koyu tema` butonuna basar
- **THEN** butona basmadan önce `Hesabı Sil` butonunun yazı rengi `rgb(176, 44, 28)` olur
- **AND** butona bastıktan sonra `Hesabı Sil` butonunun yazı rengi `rgb(245, 154, 140)` olur

#### Scenario: AC-visual-style-006 Açık temada soluk metinler okunur
- **GIVEN** açık tema seçilidir ve ana sayfada etiketli en az bir makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** navbar linklerinin görünen zemine kontrast oranı en az `4.5` olur
- **AND** makale kartındaki tarih ve açıklama ile `.sidebar` içindeki etiketlerin görünen zemine kontrast oranı en az `4.5` olur
