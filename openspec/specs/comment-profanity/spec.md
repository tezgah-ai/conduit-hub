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
Sistem, metni harf ve rakam dışındaki karakterlerden kelimelere ayırmalı, yalnızca tamamı listede olan kelimeyi küfür saymalıdır (SHALL). Bunu hem yazılan metinde hem de link yazımı yerine link metni konup `*`, `_` ve `\*`, `\_` çıkarılmış halinde yapmalıdır (MUST). Büyük/küçük harf fark etmemeli, `İ` ve `I` harfleri `i` sayılmalıdır (MUST). Küfürsüz metin gönderildiği gibi kaydedilmelidir (MUST).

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

#### Scenario: AC-comment-profanity-007 Araya konan yıldız ve alt çizgi küfrü gizlemez
- **GIVEN** yorumu olmayan bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `sh**it**`, `sh__it__`, `s*h*i*t`, `SİK_TİR` ve `sh\*it` metinlerini ayrı yorumlar olarak gönderir
- **THEN** beş istek de HTTP status 422 döner
- **AND** beş cevabın gövdesi `{"errors": {"body": ["contains profanity"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comment-profanity-008 Link yazımıyla bölünen küfür reddedilir
- **GIVEN** yorumu olmayan bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `sh[it](https://example.com)` ve `[**sh**](https://example.com)it` metinlerini ayrı yorumlar olarak gönderir
- **THEN** iki istek de HTTP status 422 döner
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur

#### Scenario: AC-comment-profanity-009 Düzenlemeyle bölünmüş küfür eklenemez
- **GIVEN** kullanıcının bir makalede `temiz metin` yorumu vardır
- **WHEN** yorum sahibi `{"comment": {"body": "sh**it**"}}` gövdesiyle `PUT /api/articles/:slug/comments/:id` çağırır
- **THEN** HTTP status 422 döner
- **AND** yorum listesinde yorumun `body` değeri `temiz metin`, `editedAt` değeri `null` olur

#### Scenario: AC-comment-profanity-010 Biçimli temiz metin kaydedilir
- **GIVEN** bir makale vardır ve kullanıcı giriş yapmıştır
- **WHEN** istemci `{"comment": {"body": "**Güzel** _yazı_, sh ** it, dosya_adi_son"}}` gövdesiyle yorum gönderir
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı `**Güzel** _yazı_, sh ** it, dosya_adi_son` olur

#### Scenario: AC-comment-profanity-011 Sayfadan bölünmüş küfür gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına `sh**it**` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin küfür içeriyor` görünür
- **AND** yorum alanında `sh**it**` metni durur
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

### Requirement: Makale sayfasında küfür hatası
Web uygulaması, küfür nedeniyle reddedilen yorumda `.error-messages` listesinde `Metin küfür içeriyor` göstermeli ve yazılan metni alanda korumalıdır (SHALL).

#### Scenario: AC-comment-profanity-006 Sayfadan küfürlü yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanına `This is shit` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin küfür içeriyor` görünür
- **AND** yorum alanında `This is shit` metni durur
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz
