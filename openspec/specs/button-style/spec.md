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

### Requirement: Okuma ayarlarında yalnızca seçili seçenek kalındır
`Okuma ayarları` panelindeki `Yazı boyutu`, `Yazı tipi` ve `Zemin` butonlarından yalnızca seçili olan (`aria-pressed="true"`) 700, ötekiler normal kalınlıkta yazılmalıdır (SHALL). Bu butonların dolgusu 0.25rem 0.5rem olmalı, yükseklikleri ve genişlikleri 44 px'ten az olmamalıdır (MUST).

#### Scenario: AC-button-style-006 Okuma ayarlarındaki seçenek butonları
- **GIVEN** yayımlanmış bir makale vardır ve okuma ayarları hiç değiştirilmemiştir
- **WHEN** ziyaretçi makale sayfasını 360x740 px ve 1280x720 px görünümde ayrı ayrı açıp `Okuma ayarları` düğmesine basar
- **THEN** `Normal`, `Tırnaklı` ve `Beyaz` butonlarının `font-weight` değeri `700` olur
- **AND** üç gruptaki öteki butonların `font-weight` değeri `400` olur
- **AND** üç gruptaki her butonun dolgusu üstte ve altta `4px`, sağda ve solda `8px` olur
- **AND** her birinin yüksekliği en az 44 px'tir
- **AND** her birinin genişliği en az 44 px'tir
- **AND** her birinin `border-radius` değeri yüksekliğinin yarısından küçüktür

#### Scenario: AC-button-style-007 Seçim değişince kalın yazı seçilene geçer
- **GIVEN** ziyaretçi bir makale sayfasında `Okuma ayarları` panelini açmıştır ve `Normal` seçilidir
- **WHEN** `Büyük` butonuna basar
- **THEN** `Büyük` butonunun `font-weight` değeri `700` olur
- **AND** `Normal` butonunun `font-weight` değeri `400` olur
