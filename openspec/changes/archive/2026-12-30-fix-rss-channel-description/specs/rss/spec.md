## ADDED Requirements

### Requirement: RSS kanal metinleri düz metin görünür
RSS `channel` `description` değeri, HTML sayıldığında kullanıcı adını ya da etiketi yazıldığı gibi göstermelidir (SHALL): `<`, `>` ve `&` HTML escape edilir, tırnak işaretleri olduğu gibi kalır. `channel` `title` değeri HTML escape edilmez.

#### Scenario: AC-rss-014 HTML içeren kullanıcı adı
- **GIVEN** kullanıcı adında `<img src=x onerror=alert(1)>` bulunan bir yazar
- **WHEN** yazarın RSS adresi istenir ve XML ayrıştırılır
- **THEN** cevap 200 döner
- **AND** `channel` `description` metni `<` karakteri içermez
- **AND** `channel` `description` metnindeki HTML entity'leri çözülünce `<username> adlı yazarın son yazıları` elde edilir
- **AND** `channel` `title` metni `Conduit: <username>` olur

#### Scenario: AC-rss-015 HTML ve entity içeren etiket
- **GIVEN** `<b>gezi</b> &amp; not` etiketli yayımlanmış bir yazı
- **WHEN** etiketin RSS adresi istenir ve XML ayrıştırılır
- **THEN** cevap 200 döner
- **AND** `channel` `description` metni `<` karakteri içermez
- **AND** `channel` `description` metnindeki HTML entity'leri çözülünce `<b>gezi</b> &amp; not etiketli son yazılar` elde edilir
- **AND** `channel` `title` metni `Conduit: <b>gezi</b> &amp; not` olur

#### Scenario: AC-rss-016 Tırnak işaretli etiket
- **GIVEN** `Ankara'da "kış"` etiketli yayımlanmış bir yazı
- **WHEN** etiketin RSS adresi istenir ve XML ayrıştırılır
- **THEN** `channel` `description` metni `Ankara'da "kış" etiketli son yazılar` olur
