# article-notes Specification

## Purpose

Giriş yapmış kullanıcının yayımlanmış bir yazıda yalnızca kendisinin gördüğü tek bir notu yazmasını, değiştirmesini ve silmesini tanımlar.

## Requirements

### Requirement: Yazı başına kişisel not
Sistem, giriş yapmış kullanıcının yayımlanmış bir makalede tek bir notunu `PUT /api/articles/:slug/note` ile kaydetmeli, `GET` ile 200 `{"note": {"body": <metin>}}` ya da not yoksa `{"note": null}` döndürmeli, `DELETE` ile silip 204 döndürmelidir (SHALL).

#### Scenario: AC-article-notes-001 Not kaydedilir ve okunur
- **GIVEN** yeni bir kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı `{"note": {"body": "ilk not"}}` gövdesiyle `PUT` isteği gönderir
- **THEN** HTTP status 200 ve gövde `{"note": {"body": "ilk not"}}` döner
- **AND** sonraki `GET` cevabı `{"note": {"body": "ilk not"}}` olur

#### Scenario: AC-article-notes-002 Not yoksa boş döner
- **GIVEN** kullanıcı makaleye not yazmamıştır
- **WHEN** kullanıcı `GET /api/articles/:slug/note` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"note": null}` olur

#### Scenario: AC-article-notes-003 İkinci kayıt notu değiştirir
- **GIVEN** kullanıcının makalede `ilk not` metinli notu vardır
- **WHEN** kullanıcı `body` değeri `yeni not` olan `PUT` isteği gönderir
- **THEN** HTTP status 200 döner
- **AND** sonraki `GET` cevabı `{"note": {"body": "yeni not"}}` olur

#### Scenario: AC-article-notes-004 Silme tekrarlanabilir
- **GIVEN** kullanıcının makalede notu vardır
- **WHEN** kullanıcı `DELETE /api/articles/:slug/note` isteğini iki kez gönderir
- **THEN** iki cevapta da HTTP status 204 döner
- **AND** sonraki `GET` cevabı `{"note": null}` olur

### Requirement: Not yalnızca sahibine görünür
Sistem, bir kullanıcının notunu makalenin yazarı dahil başka hiç kimseye döndürmemelidir (MUST NOT). Not adresine token'sız ya da geçersiz token'lı istek 401 almalıdır (SHALL).

#### Scenario: AC-article-notes-005 Yazar ve başkaları notu göremez
- **GIVEN** `ali` kullanıcısının `veli` kullanıcısının makalesinde notu vardır
- **WHEN** `veli` aynı makale için `GET /api/articles/:slug/note` ve `GET /api/articles/:slug` çağırır
- **THEN** not cevabı `{"note": null}` olur
- **AND** iki cevabın metninde `ali` kullanıcısının notu geçmez

#### Scenario: AC-article-notes-006 Başkasının yazması ve silmesi notu etkilemez
- **GIVEN** `ali` ve `ayse` kullanıcılarının aynı makalede ayrı notları vardır
- **WHEN** `ayse` önce notunu değiştirir, sonra siler
- **THEN** `ali` kullanıcısının `GET` cevabında kendi ilk metni bulunur

#### Scenario: AC-article-notes-007 Oturumsuz istek
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci not adresine `GET`, `PUT` ve `DELETE` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** üç cevapta da HTTP status 401 döner
- **AND** her gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Not metninin sınırları
Sistem, not metni eksik, boş ya da yalnızca boşluksa, string değilse ya da 5000 karakterden uzunsa 422 döndürmeli ve var olan notu değiştirmemelidir (SHALL). Geçerli metin gönderildiği gibi saklanmalıdır (MUST).

#### Scenario: AC-article-notes-008 Boş not reddedilir
- **GIVEN** kullanıcının makalede `ilk not` metinli notu vardır
- **WHEN** kullanıcı `body` değeri yalnızca boşluk ve satır sonu olan `PUT` isteği gönderir
- **THEN** HTTP status 422 ve gövde `{"errors": {"body": ["can't be blank"]}}` döner
- **AND** sonraki `GET` cevabında metin `ilk not` olur

#### Scenario: AC-article-notes-009 Uzunluk sınırı
- **GIVEN** kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce 5000, sonra 5001 karakterlik metinle `PUT` isteği gönderir
- **THEN** ilk cevapta HTTP status 200 döner
- **AND** ikinci cevap 422 `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** sonraki `GET` cevabında 5000 karakterlik metin bulunur

#### Scenario: AC-article-notes-010 Bozuk gövde
- **GIVEN** kullanıcı ve yayımlanmış bir makale vardır
- **WHEN** kullanıcı önce `{}`, sonra `{"note": {"body": 5}}` gövdesiyle `PUT` isteği gönderir
- **THEN** ilk cevap 422 `{"errors": {"body": ["can't be blank"]}}` olur
- **AND** ikinci cevap 422 `{"errors": {"body": ["is invalid"]}}` olur

### Requirement: Not yayımlanmış makaleye bağlıdır
Sistem, taslak, silinmiş ya da olmayan makalenin not adresine gelen isteklere 404 `{"errors": {"article": ["not found"]}}` döndürmelidir (SHALL). Silinen makale geri getirilince not korunmuş olmalıdır (MUST).

#### Scenario: AC-article-notes-011 Taslağa ve olmayan makaleye not yazılamaz
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar taslağın ve olmayan bir `slug` değerinin not adresine geçerli gövdeyle `PUT` isteği gönderir
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** her gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-article-notes-012 Geri getirilen yazıda not durur
- **GIVEN** kullanıcının notu olan makaleyi yazarı silmiştir ve not adresi 404 döner
- **WHEN** yazar makaleyi geri getirir
- **THEN** kullanıcının `GET` cevabında not metni bulunur

### Requirement: Yazı sayfasında not alanı
Web uygulaması, yayımlanmış makale sayfasında giriş yapmış kullanıcıya etiketlerin altında `Notum` başlıklı, `Bu notu yalnızca siz görürsünüz` yazılı `.article-note` alanını göstermelidir (SHALL). Ziyaretçiye ve taslakta alan bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-notes-013 Not eklenir
- **GIVEN** giriş yapmış kullanıcı, notu olmayan bir makalenin sayfasındadır
- **WHEN** `Not Ekle` butonuna basar, `Notunuz` alanına metin yazar ve `Notu Kaydet` butonuna basar
- **THEN** `.article-note` içinde metin görünür
- **AND** sayfa yenilenince metin yine görünür

#### Scenario: AC-article-notes-014 Ziyaretçi ve başka kullanıcı notu görmez
- **GIVEN** `ali` kullanıcısının bir makalede notu vardır
- **WHEN** sayfayı önce ziyaretçi, sonra makalenin yazarı açar
- **THEN** ziyaretçinin sayfasında `.article-note` alanı yoktur
- **AND** yazarın sayfasında `ali` kullanıcısının not metni görünmez

#### Scenario: AC-article-notes-015 Taslakta not alanı yoktur
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar taslağın sayfasını açar
- **THEN** `.article-note` alanı yoktur

### Requirement: Notu sayfada düzenleme ve silme
Web uygulaması, var olan notu `Notu Düzenle` ve `Notu Sil` butonlarıyla göstermelidir (SHALL). Düzenleme alanı kayıtlı metinle açılmalı, `Vazgeç` değişikliği atmalı, `Notu Sil` notu onay sormadan silmelidir (MUST).

#### Scenario: AC-article-notes-016 Not düzenlenir
- **GIVEN** kullanıcı notu olan makalenin sayfasındadır
- **WHEN** `Notu Düzenle` butonuna basar, metni değiştirir ve `Notu Kaydet` butonuna basar
- **THEN** `.article-note` içinde yeni metin görünür
- **AND** sayfa yenilenince yeni metin görünür

#### Scenario: AC-article-notes-017 Vazgeçince not değişmez
- **GIVEN** kullanıcı not düzenleme alanında metni değiştirmiştir
- **WHEN** `Vazgeç` butonuna basar
- **THEN** `.article-note` içinde eski metin görünür

#### Scenario: AC-article-notes-018 Not silinir
- **GIVEN** kullanıcı notu olan makalenin sayfasındadır
- **WHEN** `Notu Sil` butonuna basar
- **THEN** `.article-note` içinde `Not Ekle` butonu görünür
- **AND** sayfa yenilenince eski metin görünmez

### Requirement: Not hataları
Web uygulaması, not kaydedilemez ya da silinemezse `.article-note` içindeki `.error-messages` listesinde Türkçe hata göstermeli ve yazılan metni korumalıdır (SHALL). Not yüklenemezse var olan notun üzerine yazılmasın diye `Not Ekle` sunulmamalıdır (MUST NOT).

#### Scenario: AC-article-notes-019 Uzun not kaydedilmez
- **GIVEN** kullanıcı `Notunuz` alanına 5001 karakterlik metin yazmıştır
- **WHEN** `Notu Kaydet` butonuna basar
- **THEN** `.article-note .error-messages` listesinde `Metin en fazla 5000 karakter olabilir` görünür
- **AND** yazılan metin alanda durur

#### Scenario: AC-article-notes-020 Not yüklenemez
- **GIVEN** not okuma isteği 500 döner
- **WHEN** kullanıcı makale sayfasını açar
- **THEN** `.article-note .error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** `Not Ekle` butonu yoktur

### Requirement: Not metninin görünümü
Web uygulaması, not metnini düz yazı olarak, satır sonlarını koruyarak ve uzun sözcükleri alt satıra sararak göstermelidir (SHALL). Not, sayfanın yazdırma görünümünde bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-notes-021 Metin biçimlendirilmeden gösterilir
- **GIVEN** kullanıcının notu `<b>kalın</b>` satırı ile 300 karakterlik boşluksuz bir satırdan oluşur
- **WHEN** kullanıcı makale sayfasını 360 px genişlikte açar
- **THEN** `<b>kalın</b>` yazısı olduğu gibi görünür
- **AND** iki satır ayrı satırlarda görünür
- **AND** sayfa yatay kaymaz

#### Scenario: AC-article-notes-022 Not yazdırılmaz
- **GIVEN** kullanıcı notu olan makalenin sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `.article-note` alanı görünmez
