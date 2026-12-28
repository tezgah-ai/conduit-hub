## ADDED Requirements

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
