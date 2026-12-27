## Purpose
Web uygulamasının dar ekranda alttaki menüyü kaydırma sırasında nasıl gösterdiğini tanımlar.

## ADDED Requirements

### Requirement: Alt menü kaydırınca yerinde kalır
Web uygulaması, 900 px'ten dar ekranda alt menüsü olan sayfalarda menüyü kaydırmanın yönü ve miktarı ne olursa olsun ekranın alt kenarında göstermelidir (SHALL). Alt menü sayfanın sonundaki içeriği örtmemelidir (MUST NOT).

#### Scenario: AC-responsive-layout-021 Kaydırırken menü yerinde kalır
- **GIVEN** giriş yapmış kullanıcı 360x740 px ekrandadır ve ana sayfada ekrandan uzun bir makale listesi vardır
- **WHEN** 600 px aşağı, ardından 100 px yukarı kaydırır
- **THEN** her iki kaydırmadan sonra `.navbar` içindeki `Ana Sayfa`, `Okuma Listesi`, `Yeni Makale`, `Bildirimler` ve `Profil` linkleri ekranın alt kenarında, tamamen ekranın içinde görünür

#### Scenario: AC-responsive-layout-022 Sayfanın sonunda menü içeriği örtmez
- **GIVEN** 360x740 px ekranda ana sayfada ekrandan uzun bir makale listesi vardır
- **WHEN** ziyaretçi sayfanın en sonuna kaydırır
- **THEN** `.navbar` içindeki `Ana Sayfa` linki ekranın alt kenarında görünür
- **AND** `footer` içindeki `API` metninin alt kenarı alt menünün üst kenarından yukarıdadır

#### Scenario: AC-responsive-layout-023 Oturumsuz ziyaretçinin menüsü de yerinde kalır
- **GIVEN** oturumsuz ziyaretçi 360x740 px ekrandadır ve ana sayfada ekrandan uzun bir makale listesi vardır
- **WHEN** 600 px aşağı kaydırır
- **THEN** `.navbar` içindeki `Ana Sayfa`, `Giriş Yap` ve `Kayıt Ol` linkleri ekranın alt kenarında, tamamen ekranın içinde görünür
