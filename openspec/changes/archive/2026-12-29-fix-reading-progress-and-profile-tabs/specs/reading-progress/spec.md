## ADDED Requirements

### Requirement: İlerleme yazısı yardımcı bilgi gibi görünür
Okuma listesindeki `.reading-progress` yazısı, iki temada da aynı kartın tarihiyle (`.article-meta .date`) aynı boyutta, kalınlıkta ve renkte olmalıdır (SHALL). Yazar satırı ile bu yazı arasında en az 8 px boşluk bulunmalıdır (MUST).

#### Scenario: AC-reading-progress-029 İlerleme yazısı tarih gibi küçük ve soluktur
- **GIVEN** okuma listesindeki `A` makalesinin ilerlemesi `40`, `B` makalesinin ilerlemesi `100` değeridir
- **WHEN** kullanıcı `/reading-list` adresini 360x740 ve 1280x720 görünümlerde, açık ve koyu temada açar
- **THEN** her kartta `.reading-progress` öğesinin `font-size` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.reading-progress` öğesinin `font-weight` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.reading-progress` öğesinin `color` değeri o kartın `.article-meta .date` öğesininkine eşittir
- **AND** her kartta `.article-meta` alt kenarı ile `.reading-progress` üst kenarı arasında en az 8 px vardır
