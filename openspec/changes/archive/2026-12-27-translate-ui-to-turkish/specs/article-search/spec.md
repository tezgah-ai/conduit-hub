## MODIFIED Requirements

### Requirement: Ana sayfada arama kutusu
Web uygulaması, `/` adresinde oturum istemeden `.search-form` içinde `input[name="q"]` arama kutusu göstermelidir (SHALL). Kutuya yazıldıkça, Enter'a basmadan, `Genel Akış` içinde arama sonuçları gösterilmeli ve adres `/?q=<metin>` olmalıdır (MUST). Kutu boşaltılınca bütün makaleler geri gelmelidir (MUST).

#### Scenario: AC-article-search-011 Yazınca sonuçlar çıkar
- **GIVEN** yalnızca birinin başlığında benzersiz `u` kelimesi bulunan iki makale vardır ve oturumsuz ziyaretçi `/` sayfasındadır
- **WHEN** `.search-form` içindeki `input[name="q"]` kutusuna `u` yazar
- **THEN** sayfada yalnızca `u` içeren makalenin `.article-preview` kartı görünür
- **AND** adres `/?q=<u>` olur
- **AND** `Genel Akış` linki `active` class'ını taşır
- **AND** kutunun `maxlength` değeri `100` olur

#### Scenario: AC-article-search-012 Kutuyu boşaltmak listeyi geri getirir
- **GIVEN** ziyaretçi `/?q=no-match-<benzersiz>` sayfasındadır ve en az bir yayımlanmış makale vardır
- **WHEN** arama kutusunu boşaltır
- **THEN** adres `/` olur
- **AND** sayfada `.article-preview` kartları görünür

#### Scenario: AC-article-search-013 Arama adresi doğrudan açılır
- **GIVEN** başlığında benzersiz `u` kelimesi olan bir makale vardır
- **WHEN** ziyaretçi `/?q=<u>` adresini açar
- **THEN** `input[name="q"]` kutusunun değeri `u` olur
- **AND** sayfada yalnızca o makalenin kartı görünür

#### Scenario: AC-article-search-014 Sonuç yok
- **GIVEN** `no-match-<benzersiz>` metnini içeren makale yoktur
- **WHEN** ziyaretçi arama kutusuna bu metni yazar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-article-search-015 Your Feed sekmesinden arama
- **GIVEN** oturumlu kullanıcı `/?feed=following` sayfasındadır ve takip etmediği bir yazarın başlığında benzersiz `u` kelimesi olan makalesi vardır
- **WHEN** arama kutusuna `u` yazar
- **THEN** sayfada o makalenin kartı görünür
- **AND** `Genel Akış` linki `active` class'ını taşır

#### Scenario: AC-article-search-016 Global Feed linki aramayı temizler
- **GIVEN** ziyaretçi `/?q=no-match-<benzersiz>` sayfasındadır
- **WHEN** `Genel Akış` linkine tıklar
- **THEN** adres `/` olur
- **AND** `input[name="q"]` kutusu boş olur
