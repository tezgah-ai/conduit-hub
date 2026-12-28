## ADDED Requirements

### Requirement: Üç kartın üstünde çizgi yoktur
900 px ve daha geniş ekranda yan yana duran `.card-article` kartlarının üst kenarında çizgi bulunmamalıdır (MUST NOT).

#### Scenario: AC-magazine-home-019 Geniş ekranda kartlar çizgisizdir
- **GIVEN** en az beş yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini 1280 px genişlikte açar
- **THEN** üç `.card-article` öğesinin her birinde görünen bir üst kenar çizgisi yoktur
