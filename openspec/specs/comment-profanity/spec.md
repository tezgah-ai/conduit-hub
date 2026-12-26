# comment-profanity Specification

## Purpose

Yorum eklerken ve düzenlerken küfür içeren metnin reddedilmesini, küfürün nasıl tanındığını ve kullanıcının bunu nasıl gördüğünü tanımlar.

## Requirements

### Requirement: Küfürlü yorumun reddedilmesi
Sistem, `body` alanında küfür listesinden bir kelime bulunan yorum ekleme ve düzenleme isteğine 422 ve `{"errors": {"body": ["contains profanity"]}}` döndürmeli, yorum oluşturmamalı ve değiştirmemelidir (SHALL). Kimlik, makale, yorum ve sahiplik kontrolleri bundan önce yapılmalıdır (MUST).

#### Scenario: AC-comment-profanity-001 Küfürlü yorum eklenemez
- **GIVEN** yorumu olmayan bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {"body": "This is shit"}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["contains profanity"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comment-profanity-002 Düzenlemeyle küfür eklenemez
- **GIVEN** kullanıcının bir makalede `temiz metin` yorumu vardır
- **WHEN** yorum sahibi `{"comment": {"body": "siktir git"}}` gövdesiyle `PUT /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"body": ["contains profanity"]}}` olur
- **AND** yorum listesinde yorumun `body` değeri `temiz metin`, `editedAt` değeri `null` olur

### Requirement: Küfürün tanınması
Sistem, metni harf ve rakam dışındaki karakterlerden kelimelere ayırmalı ve yalnızca bir kelimenin tamamı küfür listesindeki bir kelimeye eşitse küfür saymalıdır (SHALL). Karşılaştırma büyük/küçük harfe duyarsız olmalı, `İ` ve `I` harfleri `i` sayılmalıdır (MUST). Küfürsüz metin gönderildiği gibi kaydedilmelidir (MUST).

#### Scenario: AC-comment-profanity-003 Listedeki her kelime reddedilir
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci şu kelimelerin her birini ayrı bir yorum olarak gönderir: `amk`, `aq`, `amına`, `orospu`, `piç`, `siktir`, `sikeyim`, `yavşak`, `göt`, `pezevenk`, `ibne`, `fuck`, `fucking`, `motherfucker`, `shit`, `bitch`, `asshole`, `bastard`, `cunt`
- **THEN** her istek HTTP status 422 döner
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comment-profanity-004 Büyük harf ve noktalama küfrü gizlemez
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `SİKTİR!`, `SHIT, no`, `Piç'in teki` ve `ne_amk` metinlerini ayrı yorumlar olarak gönderir
- **THEN** dört istek de HTTP status 422 döner
- **AND** dört cevabın gövdesi `{"errors": {"body": ["contains profanity"]}}` olur

#### Scenario: AC-comment-profanity-005 Benzer harfli temiz kelimeler engellenmez
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {"body": "Scunthorpe'ta sıkıntı yok, got it, nice pic"}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı `Scunthorpe'ta sıkıntı yok, got it, nice pic` olur

### Requirement: Makale sayfasında küfür hatası
Web uygulaması, küfür nedeniyle reddedilen yorumda `.error-messages` listesinde `body contains profanity` göstermeli ve yazılan metni alanda korumalıdır (SHALL).

#### Scenario: AC-comment-profanity-006 Sayfadan küfürlü yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına `This is shit` yazıp `Post Comment` butonuna basar
- **THEN** `.error-messages` listesinde `body contains profanity` görünür
- **AND** yorum alanında `This is shit` metni durur
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz
