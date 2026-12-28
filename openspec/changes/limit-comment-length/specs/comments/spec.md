## ADDED Requirements

### Requirement: Yorum uzunluk sınırı
Sistem, yorum ekleme, cevap yazma ve yorum düzenleme isteklerinde 5000 karakterden uzun `comment.body` için 422 ve `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` döndürmeli, yorum oluşturmamalı ve değiştirmemelidir (SHALL). Karakter Unicode code point'tir; boşluk ve satır sonu da sayılır (MUST). Uzun metinde küfür hatası dönmemelidir (MUST NOT).

#### Scenario: AC-comments-083 Tam 5000 karakterlik yorum
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `comment.body` değeri 5000 adet `a` karakteri olan yorum gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı gönderilen 5000 karakterin tamamıdır

#### Scenario: AC-comments-084 5001 karakterlik yorum
- **GIVEN** yorumu olmayan bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `comment.body` değeri 5001 adet `a` karakteri olan yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comments-085 Karakterlerin sayılması
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci önce 5000 adet `😀` karakterinden oluşan, sonra baştaki bir boşluk, 4999 adet `a` ve sondaki bir satır sonundan oluşan `comment.body` ile iki yorum gönderir
- **THEN** ilk istek HTTP status 201 döner
- **AND** ikinci istek HTTP status 422 döner
- **AND** ikinci gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur

#### Scenario: AC-comments-086 Cevapta uzunluk sınırı
- **GIVEN** bir makalede bir yorum vardır ve kullanıcı giriş yapmıştır
- **WHEN** kullanıcı bu yoruma önce 5001, sonra 5000 karakterlik cevap gönderir
- **THEN** ilk istek HTTP status 422 döner
- **AND** ilk gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** ikinci istek HTTP status 201 döner
- **AND** yorum listesinde bu yorumun tek bir cevabı bulunur

#### Scenario: AC-comments-087 Düzenlemede uzunluk sınırı
- **GIVEN** kullanıcının `kısa` metinli, hiç düzenlenmemiş bir yorumu vardır
- **WHEN** yorum sahibi 5001 karakterlik `comment.body` ile `PUT /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri `kısa`, `editedAt` değeri `null` olur
- **AND** aynı yoruma 5000 karakterlik metinle gönderilen `PUT` isteği 200 döner

#### Scenario: AC-comments-088 Hem uzun hem küfürlü metin
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci içinde küfür listesindeki bir kelime geçen, 5000 karakterden uzun bir yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["is too long (maximum is 5000 characters)"]}}` olur

### Requirement: Uzunluk hatasının web uygulamasında gösterilmesi
Web uygulaması, uzunluk sınırı yüzünden reddedilen yorumda, cevapta ya da düzenlemede `.error-messages` listesinde `Metin en fazla 5000 karakter olabilir` göstermeli ve listeyi görünüm alanına getirmelidir (SHALL). Yazılan metnin tamamı, kısaltılmadan alanında kalmalıdır (MUST).

#### Scenario: AC-comments-089 Uzun yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına 5001 karakter yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin en fazla 5000 karakter olabilir` görünür
- **AND** yorum alanının değeri yazılan 5001 karakterin tamamıdır
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

#### Scenario: AC-comments-090 Alttaki yoruma uzun cevap
- **GIVEN** on yorumu olan bir makalenin sayfası 360x740 px ekranda açıktır ve kullanıcı giriş yapmıştır
- **WHEN** en alttaki yorumda `Cevapla` düğmesine basar, cevap alanına 5001 karakter yazıp `Cevabı Gönder` butonuna basar
- **THEN** `Metin en fazla 5000 karakter olabilir` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** cevap alanının değeri yazılan 5001 karakterin tamamıdır

#### Scenario: AC-comments-091 Alttaki yorumu uzun metinle düzenleme
- **GIVEN** on yorumu olan bir makalenin en alttaki yorumunun sahibi sayfayı 360x740 px ekranda açmıştır
- **WHEN** o yorumda `Düzenle` düğmesine basar, metni 5001 karakter yapıp `Kaydet` düğmesine basar
- **THEN** `Metin en fazla 5000 karakter olabilir` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** düzenleme alanının değeri yazılan 5001 karakterin tamamıdır
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir

## MODIFIED Requirements

### Requirement: Yorum ekleme
Sistem, geçerli token taşıyan ve `comment` nesnesinde en çok 5000 karakterlik `body` bulunan `POST /api/articles/:slug/comments` isteğiyle yorum oluşturmalı ve 201 ile Comment döndürmelidir (SHALL). Yorumları kapalı makale ve makale yazarının engellediği kullanıcı bunun istisnasıdır.

#### Scenario: AC-comments-001 Geçerli yorum ekleme
- **GIVEN** bir makale vardır ve `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `POST /api/articles/:slug/comments` isteğini `{"comment": {"body": "It takes a Jacobian"}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.id` alanı bir tam sayıdır
- **AND** `comment.body` alanı `It takes a Jacobian` olur
- **AND** `comment.createdAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `comment.updatedAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `comment.author.username` alanı `jake` olur
- **AND** `comment.author.bio` alanı yorum sahibinin `bio` değeridir
- **AND** `comment.author.image` alanı yorum sahibinin `image` değeridir
- **AND** `comment.author.following` alanı `false` olur
