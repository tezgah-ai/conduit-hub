## ADDED Requirements

### Requirement: Devam butonunun çevresinde boşluk
`Kaldığın yerden devam et` butonu ile altındaki makale başlığı arasında ve butonun üstünde en az 12 px boşluk olmalıdır (SHALL). Butonun kalkması makale başlığını yerinden oynatmamalıdır (MUST NOT).

#### Scenario: AC-reading-progress-026 Buton başlığa yapışmaz
- **GIVEN** ilerlemesi `50` olan oturumlu kullanıcı vardır ve makale çok uzundur
- **WHEN** makale sayfasını 390x844 px ve 1280x720 px görünümlerde açar
- **THEN** iki görünümde de butonun alt kenarı ile başlığın üst kenarı arasında en az 12 px vardır
- **AND** 390 px'te butonun üst kenarı ile banddaki kapağın alt kenarı arasında en az 12 px vardır
- **AND** 1280 px'te butonun üst kenarı ile bandın üst kenarı arasında en az 12 px vardır

#### Scenario: AC-reading-progress-027 Buton kalkınca başlık yerinde kalır
- **GIVEN** ilerlemesi `50` olan kullanıcı çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir
- **WHEN** sayfa başından ekran yüksekliğinin yarısından fazla aşağı kaydırır
- **THEN** buton sayfada bulunmaz
- **AND** başlığın sayfa içindeki dikey konumu kaydırmadan önceki konumundan en çok 1 px farklıdır
