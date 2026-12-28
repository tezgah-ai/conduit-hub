# form-fields Specification

## Purpose

Web uygulamasının bütün sayfalarındaki yazı kutularının yüksekliğini, yazı boyutunu ve köşe yuvarlaklığını tanımlar.

## Requirements

### Requirement: Tek satırlık kutular aynı boydadır
Web uygulaması bütün tek satırlık yazı kutularını her ekran genişliğinde 46 px yüksekliğinde, 16 px yazı boyutunda ve 10 px köşe yarıçapıyla göstermelidir (SHALL). Onay kutusu bu kuralın dışındadır.

#### Scenario: AC-form-fields-001 Editör kutuları
- **GIVEN** giriş yapmış kullanıcı vardır
- **WHEN** `/editor` adresini sırayla 1280 px ve 360 px genişlikte açar
- **THEN** başlık, açıklama, etiket ve yayın zamanı kutularının her biri iki genişlikte de 46 px yüksekliğindedir
- **AND** bu kutuların her birinin `font-size` değeri `16px` olur
- **AND** bu kutuların her birinin `border-radius` değeri `10px` olur

#### Scenario: AC-form-fields-002 Ayarlar kutuları
- **GIVEN** giriş yapmış kullanıcı vardır
- **WHEN** `/settings` adresini sırayla 1280 px ve 360 px genişlikte açar
- **THEN** `image`, `username`, `email`, `password` ve `currentPassword` kutularının her biri iki genişlikte de 46 px yüksekliğindedir
- **AND** bu kutuların her birinin `font-size` değeri `16px` olur
- **AND** bu kutuların her birinin `border-radius` değeri `10px` olur

#### Scenario: AC-form-fields-003 Giriş, kayıt ve şifre kutuları
- **GIVEN** oturumsuz ziyaretçi vardır
- **WHEN** `/login`, `/register`, `/forgot-password` ve `/reset-password?token=abc` adreslerini açar
- **THEN** her sayfadaki her kutu 46 px yüksekliğindedir
- **AND** her kutunun `font-size` değeri `16px` olur
- **AND** her kutunun `border-radius` değeri `10px` olur

#### Scenario: AC-form-fields-004 Arama kutusu
- **GIVEN** ziyaretçi vardır
- **WHEN** `/` adresini sırayla 1280 px ve 360 px genişlikte açar
- **THEN** `Makale ara` kutusu iki genişlikte de 46 px yüksekliğindedir
- **AND** kutunun `font-size` değeri `16px` olur
- **AND** kutunun `border-radius` değeri `10px` olur

### Requirement: Çok satırlı kutuların yazısı aynı boydadır
Web uygulaması çok satırlı bütün yazı kutularında yazıyı tek satırlık kutulardaki gibi 16 px göstermelidir (SHALL).

#### Scenario: AC-form-fields-005 Makale metni, biyografi ve yorum kutuları
- **GIVEN** giriş yapmış kullanıcı ve yorum yazılabilen bir makale vardır
- **WHEN** `/editor`, `/settings` ve makale sayfasını açar
- **THEN** makale metni kutusunun `font-size` değeri `16px` olur
- **AND** biyografi kutusunun `font-size` değeri `16px` olur
- **AND** yorum kutusunun `font-size` değeri `16px` olur
