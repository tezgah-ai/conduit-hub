# scheduled-publishing Specification

## Purpose

Yazarın makalesini ileri bir zamanda kendiliğinden yayımlanacak şekilde zamanlamasını, bu zamanı değiştirmesini ya da iptal etmesini API ve web uygulaması üzerinden tanımlar.

## Requirements

### Requirement: Makaleyi zamanlama
Sistem, `POST /api/articles` ve `PUT /api/articles/:slug` isteklerinde isteğe bağlı `publishAt` alanını kabul etmeli; saat dilimi taşıyan ve gelecekte olan bir ISO 8601 tarih-saati verildiğinde makaleyi o zamana zamanlanmış taslak olarak saklamalıdır (SHALL). Article döndüren bütün cevaplar (liste öğeleri dahil) `publishAt` alanını UTC olarak taşımalı, zamanlanmamış ya da yayımlanmış makalede `null` döndürmelidir (MUST).

#### Scenario: AC-scheduled-publishing-001 Zamanlanmış makale oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` alanı olmayan, `publishAt` değeri `2099-01-15T15:30:00+03:00` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `true` olur
- **AND** `article.publishAt` alanı `2099-01-15T12:30:00Z` olur

#### Scenario: AC-scheduled-publishing-002 draft true ile zamanlama
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `true`, `publishAt` değeri gelecekte bir zaman olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `true` olur
- **AND** `article.publishAt` alanı gönderilen zamandır

#### Scenario: AC-scheduled-publishing-003 Mevcut taslağı zamanlama
- **GIVEN** yazarın zamanlanmamış bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini yalnızca gelecekte bir `publishAt` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `true` olur
- **AND** `article.publishAt` alanı gönderilen zamandır

#### Scenario: AC-scheduled-publishing-004 Zamanlanmamış ve yayımlanmış makalede publishAt null
- **GIVEN** yeni bir yazar giriş yapmıştır
- **WHEN** yazar `publishAt` alanı olmayan bir taslak ve `publishAt` değeri `null` olan, `draft` alanı olmayan bir makale oluşturur
- **THEN** iki cevapta da `article.publishAt` alanı `null` olur
- **AND** ikinci cevapta `article.draft` alanı `false` olur
- **AND** `GET /api/articles?author=<username>` cevabında `articles[0].publishAt` alanı `null` olur

### Requirement: Geçersiz yayın zamanı
Sistem, geçmişte olan, saat dilimi taşımayan ya da tarih-saat olmayan `publishAt` değerine, `draft: false` ile birlikte gönderilen tarih-saate ve yayımlanmış makaleye gönderilen tarih-saate `publishAt` için `is invalid` mesajıyla 422 döndürmeli ve hiçbir şeyi oluşturmamalı ya da değiştirmemelidir (SHALL). `publishAt: null` hata sayılmamalıdır (MUST NOT).

#### Scenario: AC-scheduled-publishing-005 Geçersiz publishAt değeri
- **GIVEN** yeni bir yazar giriş yapmıştır
- **WHEN** istemci öteki alanları geçerli `POST /api/articles` isteğini sırayla `publishAt` değeri `2020-01-01T00:00:00Z`, `2099-01-01T10:00:00`, `2099-01-01`, `yarın`, `""` ve `5` olacak şekilde gönderir
- **THEN** her isteğe HTTP status 422 döner
- **AND** her gövde `{"errors": {"publishAt": ["is invalid"]}}` olur
- **AND** `GET /api/articles/drafts` cevabında `articlesCount` alanı `0` olur

#### Scenario: AC-scheduled-publishing-006 draft false ile publishAt
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `draft` değeri `false`, `publishAt` değeri gelecekte bir zaman olacak şekilde gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"publishAt": ["is invalid"]}}` olur
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.draft` alanı `true` olur
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `null` olur

#### Scenario: AC-scheduled-publishing-007 Yayımlanmış makaleye publishAt
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `body` değeri `yeni`, `publishAt` değeri gelecekte bir zaman olacak şekilde gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"publishAt": ["is invalid"]}}` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.body` alanı önceki değeridir

#### Scenario: AC-scheduled-publishing-008 Yayımlanmış makaleye publishAt null
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"publishAt": null}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `article.createdAt` alanı değişmez

### Requirement: Zamanı gelmemiş makale taslaktır
Sistem, yayın zamanı gelmemiş makaleye taslağın bütün görünürlük kurallarını uygulamalıdır (SHALL).

#### Scenario: AC-scheduled-publishing-009 Zamanlanmış makale başkasına görünmez
- **GIVEN** yeni bir yazarın yeni `t` etiketli zamanlanmış bir makalesi vardır ve başka bir kullanıcı yazarı takip etmektedir
- **WHEN** öteki kullanıcı token'ı ile makaleyi, `GET /api/articles?author=<yazar>`, `GET /api/articles/feed` ve `GET /api/tags` adreslerini okur
- **THEN** `GET /api/articles/<slug>` cevabı 404 olur
- **AND** liste cevabında `articlesCount` alanı `0` olur
- **AND** akış cevabında `articlesCount` alanı `0` olur
- **AND** `tags` dizisi `t` etiketini içermez

#### Scenario: AC-scheduled-publishing-010 Yazar zamanlanmış makaleyi taslaklarında görür
- **GIVEN** yeni bir yazarın zamanlanmış bir makalesi vardır
- **WHEN** yazar `GET /api/articles/drafts` çağırır
- **THEN** `articles[0].draft` alanı `true` olur
- **AND** `articles[0].publishAt` alanı seçilen zamandır

### Requirement: Zamanı gelince yayımlama
Sistem, yayın zamanı gelen makaleyi başka bir istek ya da işlem gerekmeden yayımlanmış saymalı; `draft` değeri `false`, `publishAt` değeri `null`, `createdAt` ve `updatedAt` değerleri seçilen yayın zamanı olmalı, listeler ve kişisel akış makaleyi bu `createdAt` değerine göre sıralamalıdır (SHALL). Sunucu yayın anında kapalıysa makale sunucu açıldığında aynı değerlerle yayımlanmış görünmelidir (MUST).

#### Scenario: AC-scheduled-publishing-011 Zamanı gelen makale herkese görünür
- **GIVEN** yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçtikten sonra, arada başka istek olmadan, istemci `GET /api/articles/<slug>` isteğini token'sız gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `article.publishAt` alanı `null` olur
- **AND** `article.createdAt` alanı seçilen yayın zamanıdır
- **AND** `article.updatedAt` alanı seçilen yayın zamanıdır

#### Scenario: AC-scheduled-publishing-012 Yayın zamanına göre sıralama
- **GIVEN** yeni bir yazarı takip eden bir kullanıcı vardır; yazar birkaç saniye sonrasına `A` makalesini zamanlamış, sonra yayın zamanından önce `B` makalesini yayımlamıştır
- **WHEN** yayın zamanı geçtikten sonra kullanıcı `GET /api/articles?author=<yazar>` ve `GET /api/articles/feed` çağırır
- **THEN** liste cevabındaki başlıklar sırasıyla `A`, `B` olur
- **AND** akış cevabındaki başlıklar sırasıyla `A`, `B` olur

#### Scenario: AC-scheduled-publishing-013 Zamanı gelen makale yayımlanmış gibi davranır
- **GIVEN** yeni `t` etiketli, zamanlanmış bir makalenin yayın zamanı geçmiştir
- **WHEN** başka bir kullanıcı makaleyi favoriler ve ardından yazar taslaklarını, istemci de etiketleri okur
- **THEN** favori isteği 200 döner
- **AND** `GET /api/articles/drafts` cevabı makaleyi içermez
- **AND** `GET /api/tags` cevabındaki `tags` dizisi `t` etiketini içerir

### Requirement: Zamanlamayı değiştirme ve iptal
Sistem, yazarın zamanlanmış makalede yayın zamanını değiştirmesine, `publishAt: null` ile iptal etmesine (makale taslak kalır) ve `draft: false` ile hemen yayımlamasına izin vermelidir (SHALL). `publishAt` ve `draft: false` içermeyen güncelleme zamanlamayı korumalıdır (MUST).

#### Scenario: AC-scheduled-publishing-014 Yayın zamanını değiştirme
- **GIVEN** yazarın zamanlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini gelecekte başka bir `publishAt` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.publishAt` alanı yeni zamandır
- **AND** `article.draft` alanı `true` olur

#### Scenario: AC-scheduled-publishing-015 Zamanlamayı iptal etme
- **GIVEN** yazarın birkaç saniye sonrasına zamanlanmış bir makalesi vardır
- **WHEN** yazar yayın zamanından önce `PUT /api/articles/<slug>` isteğini `{"article": {"publishAt": null}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.publishAt` alanı `null` olur
- **AND** eski yayın zamanı geçtikten sonra token'sız `GET /api/articles/<slug>` 404 döner

#### Scenario: AC-scheduled-publishing-016 Hemen yayımlama
- **GIVEN** yazarın zamanlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"draft": false}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `article.publishAt` alanı `null` olur
- **AND** `article.createdAt` alanı seçilmiş yayın zamanından önceki yayım anıdır

#### Scenario: AC-scheduled-publishing-017 Başka alanı güncellemek zamanlamayı korur
- **GIVEN** yazarın zamanlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"body": "yeni gövde", "draft": true}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.publishAt` alanı önceki değeridir

### Requirement: Editor'de zamanlama alanı
Web uygulaması, yeni makalede ve taslak düzenlerken `input[name="publishAt"]` (`datetime-local`) alanını ve `Makaleyi Zamanla` düğmesini göstermeli, yayımlanmış makaleyi düzenlerken göstermemelidir (SHALL).

#### Scenario: AC-scheduled-publishing-024 Yayımlanmış makalede zamanlama yoktur
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `Makaleyi Yayımla` butonu görünür
- **AND** sayfada `input[name="publishAt"]` alanı bulunmaz
- **AND** sayfada `Makaleyi Zamanla` düğmesi bulunmaz

### Requirement: Editor'den zamanlama
Web uygulaması, `Makaleyi Zamanla` düğmesine basıldığında makaleyi tarayıcının yerel saatiyle girilen zamana zamanlayıp `/article/<slug>` sayfasını açmalıdır (SHALL).

#### Scenario: AC-scheduled-publishing-018 Editor'den zamanlama
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanına `2099-01-15T15:30` girip `Makaleyi Zamanla` düğmesine basar
- **THEN** adres `/article/<slug>` olur
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `2099-01-15T12:30:00Z` olur
- **AND** token'sız `GET /api/articles/<slug>` 404 döner

#### Scenario: AC-scheduled-publishing-019 Boş zamanla zamanlama
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanını boş bırakıp `Makaleyi Zamanla` düğmesine basar
- **THEN** `.error-messages` listesinde `Yayın zamanı geçersiz` görünür
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-scheduled-publishing-020 Geçmiş zamanla zamanlama
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="publishAt"]` alanına `2020-01-01T10:00` girip `Makaleyi Zamanla` düğmesine basar
- **THEN** `.error-messages` listesinde `Yayın zamanı geçersiz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Editor'de zamanlanmış makaleyi düzenleme
Web uygulaması, zamanlanmış makalede alanı mevcut zamanla (tarayıcının yerel saati) dolu açmalıdır (SHALL). `Makaleyi Zamanla` ve `Taslak Kaydet`, alan değiştirilmediyse zamanlamayı korumalı, değiştirildiyse yeni zamanı kaydetmelidir (MUST). `Taslak Kaydet` boşaltılmış alanla zamanlamayı iptal etmelidir (MUST). `Makaleyi Yayımla` alandaki değere bakmadan hemen yayımlamalıdır (MUST).

#### Scenario: AC-scheduled-publishing-021 Zamanlanmış makaleyi düzenleme
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar, yalnızca gövdeyi değiştirip `Taslak Kaydet` düğmesine basar
- **THEN** düzenleme formunda `input[name="publishAt"]` değeri `2099-01-15T15:30` olarak açılmıştır
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `2099-01-15T12:30:00Z` olur

#### Scenario: AC-scheduled-publishing-022 Editor'den zamanlamayı iptal etme
- **GIVEN** yazar zamanlanmış makalesinin `/editor/<slug>` sayfasındadır
- **WHEN** `input[name="publishAt"]` alanını boşaltıp `Taslak Kaydet` düğmesine basar
- **THEN** yazarın `GET /api/articles/<slug>` cevabında `article.publishAt` alanı `null` olur
- **AND** aynı cevapta `article.draft` alanı `true` olur

#### Scenario: AC-scheduled-publishing-023 Editor'den hemen yayımlama
- **GIVEN** yazar zamanlanmış makalesinin `/editor/<slug>` sayfasındadır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** token'sız `GET /api/articles/<slug>` cevabında `article.draft` alanı `false` olur
- **AND** aynı cevapta `article.publishAt` alanı `null` olur

### Requirement: Yayın zamanının yazara gösterimi
Web uygulaması, zamanlanmış makalenin `Taslaklar` sekmesindeki kartında ve makale sayfasında `Zamanlandı: YYYY-MM-DD HH:mm` metnini tarayıcının yerel saatiyle (24 saat) göstermeli, zamanlanmamış makalede göstermemelidir (SHALL).

#### Scenario: AC-scheduled-publishing-025 Drafts sekmesinde yayın zamanı
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış bir makalesi ile zamanlanmamış bir taslağı vardır
- **WHEN** yazar `/profile/<username>/drafts` adresini açar
- **THEN** zamanlanmış makalenin `.article-preview` kartında `Zamanlandı: 2099-01-15 15:30` metni görünür
- **AND** zamanlanmamış taslağın kartında `Zamanlandı:` metni bulunmaz

#### Scenario: AC-scheduled-publishing-026 Makale sayfasında yayın zamanı
- **GIVEN** tarayıcının saat dilimi `Europe/Istanbul`'dur ve yazarın `2099-01-15T12:30:00Z` zamanına zamanlanmış makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde `Zamanlandı: 2099-01-15 15:30` metni görünür
