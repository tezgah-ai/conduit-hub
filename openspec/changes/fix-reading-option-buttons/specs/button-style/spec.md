## ADDED Requirements

### Requirement: Okuma ayarları seçenek butonları sade biçimdedir
`Okuma ayarları` panelindeki `Yazı boyutu`, `Yazı tipi` ve `Zemin` butonları ortak buton biçiminin yüksekliğini, kalınlığını ve dolgusunu almamalıdır (MUST NOT). Bu butonlarda en az yükseklik `0px`, yazı kalınlığı normal ve dolgu 0.25rem 0.5rem olmalıdır (SHALL).

#### Scenario: AC-button-style-006 Okuma ayarlarındaki seçenek butonları
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makale sayfasını 360x740 px ve 1280x720 px görünümde ayrı ayrı açıp `Okuma ayarları` düğmesine basar
- **THEN** üç gruptaki her butonun `min-height` değeri `0px` olur
- **AND** her birinin yüksekliği 32 px'ten küçüktür
- **AND** her birinin `font-weight` değeri `400` olur
- **AND** her birinin dolgusu üstte ve altta `4px`, sağda ve solda `8px` olur
- **AND** her birinin `border-radius` değeri yüksekliğinin yarısından küçüktür
- **AND** `Okuma ayarları` düğmesinin yüksekliği en az 44 px'tir
