# button-style Specification

## Purpose

Web uygulamasındaki butonların `docs/design` tasarımındaki ortak biçimini ve birbirinden ayrı durmasını tanımlar.

## Requirements

### Requirement: Butonlar hap biçimindedir
Web uygulamasındaki her işlem butonu (`.btn`; buton görünümlü linkler dahil) hap biçiminde, en az 44 px yüksekliğinde ve 700 kalınlıkta yazılı olmalıdır (SHALL). Açılır menü öğeleri ve seçenek grubu butonları bu kuralın dışındadır.

#### Scenario: AC-button-style-001 Ana sayfadaki butonlar
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** görünen her `.btn` öğesinin yüksekliği en az 44 px'tir
- **AND** her birinin `border-radius` değeri yüksekliğinin yarısından küçük değildir
- **AND** her birinin `font-weight` değeri `700` olur

#### Scenario: AC-button-style-002 Makale ve yorum butonları
- **GIVEN** başka bir yazarın yorumlu makalesi vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı makale sayfasını açar
- **THEN** görünen her `.btn` öğesinin yüksekliği en az 44 px'tir
- **AND** her birinin `border-radius` değeri yüksekliğinin yarısından küçük değildir

#### Scenario: AC-button-style-003 Yazarın sayfalarındaki butonlar
- **GIVEN** giriş yapmış kullanıcının bir makalesi vardır
- **WHEN** kullanıcı makalesinin sayfasını, `/editor`, `/settings` ve kendi profilini açar
- **THEN** her sayfada görünen her `.btn` öğesinin yüksekliği en az 44 px'tir
- **AND** buton görünümlü linkler dahil her birinin `border-radius` değeri yüksekliğinin yarısından küçük değildir

### Requirement: Butonlar birbirine değmez
Aynı sayfada görünen iki işlem butonu (`.btn`) üst üste binmemeli, yan yana ya da alt alta durduklarında aralarında en az 8 px boşluk bulunmalıdır (SHALL).

#### Scenario: AC-button-style-004 Telefonda yazarın makale sayfası
- **GIVEN** yazarın yorumlu bir makalesi vardır, yorum yazarın kendisinindir ve pencere 360x740'tır
- **WHEN** yazar makale sayfasını açar
- **THEN** görünen hiçbir iki `.btn` öğesi kesişmez
- **AND** her iki `.btn` öğesi arasında yatayda ya da dikeyde en az 8 px boşluk vardır

#### Scenario: AC-button-style-005 Yorum düzenlerken Kaydet ile Vazgeç
- **GIVEN** kullanıcı kendi yorumunu düzenlemeye başlamıştır
- **WHEN** `Kaydet` ve `Vazgeç` butonlarına bakar
- **THEN** iki buton arasında en az 8 px boşluk vardır
