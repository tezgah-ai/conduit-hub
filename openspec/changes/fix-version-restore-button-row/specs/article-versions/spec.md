## ADDED Requirements

### Requirement: Dönüş butonu etiketlerden ayrı satırdadır
Web uygulaması, açılan sürümde `Bu Sürüme Dön` butonunu etiketlerin altında, onlardan boşlukla ayrılmış bir satırda göstermelidir (SHALL).

#### Scenario: AC-article-versions-023 Buton etiketlerin altında durur
- **GIVEN** `["a", "b"]` etiketli makalesinin gövdesini bir kez değiştirmiş yazar sürüm listesindedir
- **WHEN** o sürümü önce 1280x800 px, sonra 360x740 px ekranda açar
- **THEN** iki genişlikte de `Bu Sürüme Dön` butonunun üst kenarı, `.version-content` içindeki en alttaki etiketin alt kenarından en az 8 px aşağıdadır
