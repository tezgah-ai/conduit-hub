## REMOVED Requirements

### Requirement: Makale güncelleme
**Reason**: `slug` başlık değişince artık korunmuyor; `AC-articles-015` başlığı yanlış kalıyor.
**Migration**: Senaryolar aynı ID'lerle `Makale alanlarını güncelleme` gereksinimine taşındı.

## ADDED Requirements

### Requirement: Makale alanlarını güncelleme
Sistem, yazarın `PUT /api/articles/:slug` isteğinde yalnızca gönderilen `title`, `description`, `body`, `tagList`, `draft` ve `publishAt` alanlarını değiştirip 200 ile Article döndürmelidir (SHALL). Başlıktan üretilen slug metni değişirse `slug` yenilenmelidir (MUST). Gönderilen `tagList` eskisinin yerine geçmelidir (MUST). Doğrulama oluşturmadaki gibidir; reddedilen istek hiçbir şeyi değiştirmemelidir (MUST).

#### Scenario: AC-articles-014 Yalnızca gönderilen alan değişir
- **GIVEN** `jake` kullanıcısının etiketli bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"body": "yeni gövde"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.body` alanı `yeni gövde` olur
- **AND** `article.title`, `article.description` ve `article.tagList` alanları önceki değerleridir
- **AND** `article.createdAt` alanı değişmez
- **AND** `article.updatedAt` alanı önceki `updatedAt` değerinden sonraki bir zamandır

#### Scenario: AC-articles-015 Başlık değişince slug yenilenir
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar yalnızca, daha önce kullanılmamış `Yeni Ejderha <benzersiz ek>` değerindeki `title` ile `PUT /api/articles/:slug` çağırır
- **THEN** `article.title` alanı yeni başlık olur
- **AND** `article.slug` alanı `yeni-ejderha-<benzersiz ek>` olur
- **AND** eski `slug` ile `GET /api/articles/:slug` yeni başlığı döner

#### Scenario: AC-articles-016 Etiketleri değiştirme
- **GIVEN** yazarın `["a", "b"]` etiketli bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"tagList": []}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `GET /api/articles/:slug` cevabında `article.tagList` alanı `[]` olur

#### Scenario: AC-articles-017 Geçersiz güncelleme kısmen uygulanmaz
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/:slug` isteğini `{"article": {"body": "yeni", "title": "", "tagList": null}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "tagList": ["is invalid"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.body` alanı önceki değeridir

#### Scenario: AC-articles-058 Yalnızca harf ve noktalama düzeltmesi
- **GIVEN** yazarın `dragons <benzersiz ek>` başlıklı bir makalesi vardır
- **WHEN** yazar `title` değeri `Dragons <benzersiz ek>!` olan bir `PUT /api/articles/:slug` isteği gönderir
- **THEN** `article.title` alanı `Dragons <benzersiz ek>!` olur
- **AND** `article.slug` alanı değişmez

#### Scenario: AC-articles-059 Yeni başlık başka makalenin adresiyle çakışır
- **GIVEN** yazarın farklı başlıklı `A` ve `B` makaleleri vardır
- **WHEN** yazar `B` makalesinin `title` değerini `A` makalesinin başlığı yapar
- **THEN** HTTP status 200 döner
- **AND** `B` makalesinin yeni `slug` değeri `A` makalesinin `slug` değerinden farklıdır
- **AND** `A` makalesinin `slug` değeriyle `GET /api/articles/:slug` `A` makalesini döner

#### Scenario: AC-articles-060 Yeni başlık ayrılmış bir adrese denk gelir
- **GIVEN** yazarın bir makalesi vardır
- **WHEN** yazar `title` değeri `Feed` olan bir `PUT /api/articles/:slug` isteği gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.slug` alanı `feed` değerinden farklıdır

### Requirement: Eski makale adresleri
Sistem, makalenin eski bir `slug` değeriyle gelen `/api/articles/:slug` ve alt adres isteklerini güncel `slug` ile gelmiş gibi yanıtlamalı, makale cevabında güncel `slug` değerini döndürmelidir (SHALL). Eski `slug`, makale silinene kadar başka makaleye verilmemelidir (MUST NOT).

#### Scenario: AC-articles-061 Eski adres başka makaleye verilmez
- **GIVEN** bir makalenin başlığı `Eski <benzersiz ek>` iken değiştirilmiştir
- **WHEN** giriş yapmış bir kullanıcı `Eski <benzersiz ek>` başlığıyla yeni bir makale oluşturur
- **THEN** yeni makalenin `slug` değeri ilk makalenin eski `slug` değerinden farklıdır
- **AND** eski `slug` ile `GET /api/articles/:slug` ilk makaleyi döner

#### Scenario: AC-articles-062 Eski başlığa geri dönme
- **GIVEN** yazarın makalesinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı makalenin ilk `slug` değeri olur
- **AND** ara `slug` ile `GET /api/articles/:slug` 200 döner
- **AND** bu cevapta `article.slug` alanı ilk `slug` değeridir

#### Scenario: AC-articles-063 Eski adresle işlem yapma
- **GIVEN** yorumlu bir makalenin başlığı değiştirilmiştir
- **WHEN** yazar eski `slug` ile yorumları okur, makaleyi favorilerine ekler ve `body` alanını günceller
- **THEN** `GET /api/articles/:slug/comments` aynı yorumları döner
- **AND** `POST /api/articles/:slug/favorite` 200 ve güncel `slug` döner
- **AND** `PUT /api/articles/:slug` 200 ve güncel `slug` döner

#### Scenario: AC-articles-064 Silinen makalenin adresleri
- **GIVEN** yazarın başlığı değiştirilmiş bir makalesi vardır
- **WHEN** yazar eski `slug` ile `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** eski `slug` ile `GET /api/articles/:slug` 404 döner
- **AND** son `slug` ile `GET /api/articles/:slug` 404 döner

#### Scenario: AC-articles-065 Taslağın eski adresi başkasına kapalıdır
- **GIVEN** yazarın başlığı değiştirilmiş bir taslağı vardır
- **WHEN** istemci eski `slug` ile `GET /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Web'de güncel makale adresi
Web uygulaması, `/article/:slug` ya da `/editor/:slug` sayfası eski bir `slug` ile açıldığında adresi güncel `slug` ile değiştirmeli, editor'de başlık değiştirilip kaydedildiğinde yeni adresteki makale sayfasını açmalıdır (SHALL).

#### Scenario: AC-articles-066 Eski makale linki
- **GIVEN** bir makalenin başlığı değiştirilmiştir
- **WHEN** oturumsuz ziyaretçi eski `/article/<slug>` adresini açar
- **THEN** sayfada yeni başlık görünür
- **AND** adres güncel `/article/<slug>` olur

#### Scenario: AC-articles-067 Eski düzenleme linki
- **GIVEN** yazarın başlığı değiştirilmiş bir makalesi vardır
- **WHEN** yazar eski `/editor/<slug>` adresini açar
- **THEN** `input[name="title"]` değeri yeni başlıktır
- **AND** adres güncel `/editor/<slug>` olur

#### Scenario: AC-articles-068 Editor'de başlık değiştirme
- **GIVEN** yazar `/editor/<slug>` sayfasındadır
- **WHEN** başlığı daha önce kullanılmamış bir değerle değiştirip `Publish Article` butonuna basar
- **THEN** adres yeni `slug` değerinin `/article/<slug>` adresi olur
- **AND** sayfada yeni başlık görünür
