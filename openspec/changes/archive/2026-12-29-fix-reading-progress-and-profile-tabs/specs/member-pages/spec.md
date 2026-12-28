## ADDED Requirements

### Requirement: Telefonda profil sekmeleri tek satırdadır
360 px genişlikte kendi profilindeki `Makaleler`, `Favori Makaleler` ve `Taslaklar` sekmeleri, hangisi etkin olursa olsun, tek satırda ve tamamen ekranın içinde durmalıdır (SHALL). Sekme adları alt satıra bölünmemelidir (MUST NOT).

#### Scenario: AC-member-pages-019 Üç sekme yan yana sığar
- **GIVEN** kullanıcı giriş yapmıştır ve pencere 360x740'tır
- **WHEN** kendi profilini açıp sırayla `Makaleler`, `Favori Makaleler` ve `Taslaklar` sekmelerine basar
- **THEN** her adımda üç sekmenin üst kenarları arasındaki fark en çok 1 px'tir
- **AND** her adımda üç sekme yatayda tamamen ekranın içindedir
- **AND** her adımda her sekmenin adı tek satırdadır
- **AND** her adımda her sekmenin yüksekliği en az 44 px'tir
