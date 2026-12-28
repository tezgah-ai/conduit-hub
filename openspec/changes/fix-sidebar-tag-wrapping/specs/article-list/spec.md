## ADDED Requirements

### Requirement: Kenar çubuğunda etiket tek parçadır
Web uygulaması, `.sidebar` içindeki her etiket linkinde adı ve sayıyı tek satırda, kutunun içinde göstermelidir (SHALL). Satırın kalanına sığmayan etiket bütün olarak alt satıra geçmelidir (MUST). Tek başına kutudan uzun etikette adın sonu `…` ile kısaltılmalı, sayı tam görünmeli ve linkin `title` değeri tam ad olmalıdır (MUST).

#### Scenario: AC-article-list-042 Etiketin adı ve sayısı aynı satırdadır
- **GIVEN** `etiket-<8 rastgele karakter>` biçiminde yeni bir etiket ve boşlukla ayrılmış üç kelimeden oluşan, en çok 24 karakterlik yeni bir etiket birer yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/` adresini sırayla 360 px, 900 px ve 1280 px genişlikte açar
- **THEN** her genişlikte iki etiketin link metni tek satırdadır
- **AND** her genişlikte iki etiketin linki yatayda tamamen `.sidebar` içindedir
- **AND** her genişlikte iki linkin metni `<etiket> (1)` olur

#### Scenario: AC-article-list-043 Kutudan uzun ad kısaltılır
- **GIVEN** 80 karakterlik boşluksuz yeni bir etiket bir yayımlanmış makalede vardır
- **WHEN** ziyaretçi `/` adresini sırayla 360 px, 900 px ve 1280 px genişlikte açar
- **THEN** her genişlikte etiketin adı tek satırda kesilir ve `…` ile biter
- **AND** her genişlikte `(1)` adla aynı satırda ve tamamen görünür
- **AND** her genişlikte etiketin linki yatayda tamamen `.sidebar` içindedir
- **AND** her genişlikte `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** linkin `title` değeri etiketin tam adıdır

#### Scenario: AC-article-list-044 Kısaltılmış etiket kendi sayfasını açar
- **GIVEN** 80 karakterlik boşluksuz yeni bir etiket bir yayımlanmış makalede vardır ve ziyaretçi `/` sayfasını 900 px genişlikte açmıştır
- **WHEN** `.sidebar` içinde bu etiketin linkine tıklar
- **THEN** adres etiketin tam adını taşıyan `/tag/<etiket>` olur
