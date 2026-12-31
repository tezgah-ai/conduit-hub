# external-links Specification

## Purpose

Okuyucunun yazıdaki bir linkin başka siteye gittiğini basmadan anlaması ve o linke basınca okuduğu yazıyı kaybetmemesi.

## Requirements

### Requirement: Dış link yeni sekmede açılır
Yazı sayfasında gövdedeki ve `Kaynaklar` listesindeki dış linkler yeni sekmede açılmalıdır (SHALL). Dış link, alan adı ya da portu sitenin adresinden farklı olan `http` ya da `https` adresidir.

#### Scenario: AC-external-links-001 Gövdedeki dış link yazıyı kapatmaz
- **GIVEN** ziyaretçi, gövdesinde `[belge](https://example.com/docs)` olan bir yazının sayfasındadır
- **WHEN** `belge` linkine tıklar
- **THEN** `https://example.com/docs` yeni bir sekmede açılır
- **AND** ilk sekme yazının sayfasında kalır

#### Scenario: AC-external-links-002 Kaynak listesindeki dış link
- **GIVEN** ziyaretçi, `https://example.com/kaynak` adresli bir kaynağı olan yazının sayfasındadır
- **WHEN** kaynak linkine tıklar
- **THEN** adres yeni bir sekmede açılır
- **AND** ilk sekme yazının sayfasında kalır

#### Scenario: AC-external-links-003 Sitenin adresine benzeyen dış adresler
- **GIVEN** gövdesinde `//example.com/a` linki ve sorgu kısmında sitenin adresi geçen bir `https://example.com/?u=...` linki olan bir yazı vardır
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** iki linkin de `target` değeri `_blank` olur
- **AND** iki linkte de `.external-link-mark` görünür

### Requirement: Dış link işareti
Her dış link, metninin yanında küçük bir `.external-link-mark` işareti göstermelidir (SHALL). Linkin erişilebilir adı `yeni sekmede açılır` bilgisini içermelidir (MUST). İşaret linkin metnine yazı eklememelidir (MUST NOT).

#### Scenario: AC-external-links-004 İşaret ve ekran okuyucu bilgisi
- **GIVEN** gövdesinde `[belge](https://example.com/docs)` olan bir yazı vardır
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** `belge` linkinde `.external-link-mark` görünür
- **AND** linkin erişilebilir adı `belge` ve `yeni sekmede açılır` içerir
- **AND** linkin metin içeriği `belge` olur

#### Scenario: AC-external-links-005 Kaynak linkinde işaret
- **GIVEN** `https://example.com/kaynak` adresli bir kaynağı olan yazı vardır
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** kaynak linkinde `.external-link-mark` görünür
- **AND** linkin erişilebilir adı `yeni sekmede açılır` içerir
- **AND** linkin metin içeriği yalnızca kaynağın adresidir

#### Scenario: AC-external-links-006 Resimli dış link
- **GIVEN** gövdesinde alt metni `kedi` olan bir resmi `https://example.com/` adresine bağlayan link olan bir yazı vardır
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** linkte `.external-link-mark` görünür
- **AND** linkin erişilebilir adı `kedi` ve `yeni sekmede açılır` içerir

### Requirement: Sitenin kendi linkleri aynı kalır
Yazı sayfasında göreli adresli, sayfa içi, sitenin alan adı ve portunu taşıyan ve `mailto:` linkleri işaretsiz kalmalı ve bugünkü gibi yeni sekme açmamalıdır (MUST NOT).

#### Scenario: AC-external-links-007 Sitenin linki aynı sekmede açılır
- **GIVEN** ziyaretçi, gövdesinde `[kayıt](/register)` olan bir yazının sayfasındadır
- **WHEN** `kayıt` linkine tıklar
- **THEN** `/register` sayfası aynı sekmede açılır

#### Scenario: AC-external-links-008 Sitenin linklerinde işaret yok
- **GIVEN** gövdesinde göreli, `#` ile başlayan, sitenin tam adresini taşıyan ve `mailto:` linkleri, kaynağında da sitenin tam adresi olan bir yazı vardır
- **WHEN** ziyaretçi yazının sayfasını açar
- **THEN** bu linklerin hiçbirinde `.external-link-mark` bulunmaz
- **AND** hiçbirinde `target` değeri `_blank` değildir
- **AND** hiçbirinin erişilebilir adı `yeni sekmede açılır` içermez

### Requirement: Yazının öteki görünümleri
Paylaşılan taslak sayfası, eski sürüm görünümü ve editör önizlemesi gövdedeki ve gösterdikleri kaynaklardaki dış linkleri yazı sayfasındaki işaret ve yeni sekme davranışıyla göstermelidir (SHALL). Önizlemede sitenin linkleri bugünkü gibi yeni sekmede, işaretsiz açılmalıdır (MUST).

#### Scenario: AC-external-links-009 Paylaşılan taslakta dış link
- **GIVEN** gövdesinde `[belge](https://example.com/docs)` olan, paylaşım linkli bir taslak vardır
- **WHEN** ziyaretçi `/draft/:token` sayfasını açar
- **THEN** `belge` linkinde `.external-link-mark` görünür
- **AND** linkin `target` değeri `_blank` olur

#### Scenario: AC-external-links-010 Önizlemede işaret yalnızca dış linkte
- **GIVEN** yazar gövdeye `[belge](https://example.com/docs)` ve `[kayıt](/register)` yazmıştır
- **WHEN** `Önizle` butonuna basar
- **THEN** `belge` linkinde `.external-link-mark` görünür
- **AND** `kayıt` linkinde `.external-link-mark` bulunmaz
- **AND** `kayıt` linkinin `target` değeri `_blank` olur

### Requirement: İşaret kâğıda basılmaz
Yazdırma görünümünde dış link işareti görünmemelidir (MUST NOT).

#### Scenario: AC-external-links-011 Yazdırmada işaret yok
- **GIVEN** ziyaretçi, gövdesinde dış link olan bir yazının sayfasındadır
- **WHEN** sayfa yazdırma görünümüne geçer
- **THEN** `.external-link-mark` görünmez
- **AND** linkin metni görünür
