## ADDED Requirements

### Requirement: Karttaki favori düğmesinde kalp
Makale kartındaki favori düğmesi, makale sayfasındaki kalp simgesini sayının yanında göstermeli; favorilenmişken kalbin içi dolu olmalıdır (SHALL). Erişilebilir adı `Favorilere Ekle (<sayı>)` ya da `Favorilerden Çıkar (<sayı>)` olmalıdır (MUST). Görünen yazısı yalnızca sayı olmalıdır (MUST).

#### Scenario: AC-favorites-035 Kartta kalp ve sayı
- **GIVEN** bir makaleyi başka bir kullanıcı favorilemiştir ve giriş yapmış kullanıcı yazarın profilinde makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** basmadan önce düğmede içi boş bir kalp simgesi ve `1` görünür
- **AND** basmadan önce düğmenin erişilebilir adı `Favorilere Ekle (1)` olur
- **AND** bastıktan sonra düğmede içi dolu bir kalp simgesi ve `2` görünür
- **AND** bastıktan sonra düğmenin erişilebilir adı `Favorilerden Çıkar (2)` olur
