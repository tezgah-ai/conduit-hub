# drafts Specification

## Purpose

Yazarın makalesini yayımlamadan taslak olarak saklamasını, yalnızca kendisinin görmesini ve hazır olunca API ve web uygulaması üzerinden yayımlamasını tanımlar.

## Requirements

### Requirement: Taslak oluşturma ve draft alanı
Sistem, `POST /api/articles` isteğinde isteğe bağlı boolean `draft` alanını kabul etmeli, alan gönderilmezse ve makale `publishAt` ile zamanlanmıyorsa makaleyi yayımlamalı ve Article döndüren bütün cevaplarda (liste öğeleri dahil) `draft` alanını taşımalıdır (SHALL). Boolean olmayan `draft` (`null` dahil) 422 `is invalid` almalıdır (MUST). Taslak, yayımlanan makaleyle aynı alan doğrulamasından geçmelidir (MUST). `drafts` değeri makale `slug`'ı olarak kullanılmamalıdır (MUST NOT).

#### Scenario: AC-drafts-001 Taslak oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `true` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `true` olur

#### Scenario: AC-drafts-002 draft gönderilmeyen makale yayımlanır
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` alanı olmayan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `GET /api/articles?author=<username>` cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-drafts-003 draft false ile oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `false` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.draft` alanı `false` olur

#### Scenario: AC-drafts-004 Geçersiz draft değeri
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `draft` değeri `"true"` ya da `null` olan, öteki alanları geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"draft": ["is invalid"]}}` olur

#### Scenario: AC-drafts-005 Boş alanlı taslak reddedilir
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `{"article": {"draft": true}}` gövdesiyle `POST /api/articles` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["can't be blank"]}}` olur

#### Scenario: AC-drafts-006 Liste ve akış öğeleri draft alanını taşır
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın yayımlanmış tek bir makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles?author=<yazar>` ve `GET /api/articles/feed` çağırır
- **THEN** iki cevapta da `articles[0].draft` alanı `false` olur

#### Scenario: AC-drafts-007 drafts slug'ı ayrılmıştır
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `title` değeri `Drafts` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.slug` alanı `drafts` değerinden farklıdır

### Requirement: Taslağın listelerden gizlenmesi
Sistem, taslak makaleyi `GET /api/articles` (bütün süzgeçleriyle), `GET /api/articles/feed` ve `GET /api/tags` cevaplarına ve `articlesCount` değerine katmamalıdır (MUST NOT). Bu kural isteği taslağın yazarı gönderdiğinde de geçerli olmalıdır (SHALL).

#### Scenario: AC-drafts-008 Taslak listede yazarına da görünmez
- **GIVEN** yeni bir yazarın `A` başlıklı yayımlanmış bir makalesi ve `B` başlıklı bir taslağı vardır
- **WHEN** yazar kendi token'ı ile `GET /api/articles?author=<username>` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `A` olur
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-drafts-009 Taslağın etiketi görünmez
- **GIVEN** yeni `t` etiketi yalnızca bir taslakta vardır
- **WHEN** yazar kendi token'ı ile `GET /api/articles?tag=<t>` ve `GET /api/tags` çağırır
- **THEN** liste cevabı `{"articles": [], "articlesCount": 0}` olur
- **AND** `tags` dizisi `t` etiketini içermez

#### Scenario: AC-drafts-010 Taslak kişisel akışta görünmez
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın yalnızca bir taslağı vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Taslağa erişim
Sistem, taslağın `slug`'ına yazarı dışında gelen her isteğe o `slug`'da makale yokmuş gibi cevap vermelidir (SHALL). Yazar taslağı okuyabilmeli, düzenleyebilmeli ve silebilmelidir (MUST).

#### Scenario: AC-drafts-011 Yazar taslağını okur
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `GET /api/articles/<slug>` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `true` olur

#### Scenario: AC-drafts-012 Başkası taslağı okuyamaz
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** istemci `GET /api/articles/<slug>` isteğini token'sız, geçersiz token ile ya da başka bir kullanıcının token'ı ile gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-drafts-013 Başkasının taslağı güncellemesi
- **GIVEN** yazarın bir taslağı vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `PUT /api/articles/<slug>` isteğini `{"article": {"title": "", "draft": false}}` gövdesiyle gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.draft` alanı `true` olur

#### Scenario: AC-drafts-014 Başkasının taslağı silmesi
- **GIVEN** yazarın bir taslağı vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `DELETE /api/articles/<slug>` çağırır
- **THEN** HTTP status 404 döner
- **AND** yazarın `GET /api/articles/<slug>` isteği 200 döner

#### Scenario: AC-drafts-015 Oturumsuz değiştirme isteği
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** istemci `PUT` ya da `DELETE /api/articles/<slug>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-drafts-016 Yazar taslağını düzenler
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"body": "yeni gövde"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.body` alanı `yeni gövde` olur
- **AND** `article.draft` alanı `true` olur

#### Scenario: AC-drafts-017 Yazar taslağını siler
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın `GET /api/articles/<slug>` isteği 404 döner

### Requirement: Taslakta favori ve yorum yoktur
Sistem, taslağın favori ve yorum endpoint'lerine gelen geçerli token'lı her isteğe, yazardan gelse de, 404 döndürmelidir (SHALL). `GET /api/articles/:slug/comments` token olmadan da 404 döndürmelidir (MUST).

#### Scenario: AC-drafts-018 Taslak favorilenemez
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar ya da başka bir kullanıcı `POST /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-drafts-019 Taslakta favoriden çıkarma
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `DELETE /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-drafts-020 Taslak yorum almaz
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar ya da başka bir kullanıcı `POST /api/articles/<slug>/comments` isteğini `{"comment": {"body": "x"}}` gövdesiyle gönderir
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-drafts-021 Taslağın yorumları okunamaz
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `GET /api/articles/<slug>/comments` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Taslak listesi
Sistem, geçerli token taşıyan `GET /api/articles/drafts` isteğine 200 ile yalnızca token sahibinin taslaklarını, `updatedAt` değerine göre son güncellenen önce, Multiple Articles biçiminde (`body` alanı olmadan) `articles` ve `articlesCount` alanlarında döndürmelidir (SHALL). Token yoksa ya da geçersizse, parametre doğrulamasından önce 401 dönmelidir (MUST).

#### Scenario: AC-drafts-022 Yalnızca kendi taslakları son güncellenen önce
- **GIVEN** yeni bir yazar sırayla `A` ve `B` taslaklarını oluşturmuş, sonra `A` taslağını güncellemiştir; yazarın yayımlanmış bir makalesi ve başka bir kullanıcının bir taslağı da vardır
- **WHEN** yazar `GET /api/articles/drafts` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `A`, `B` olur
- **AND** `articlesCount` alanı `2` olur
- **AND** her öğede `draft` alanı `true` olur
- **AND** hiçbir öğede `body` alanı bulunmaz

#### Scenario: AC-drafts-026 Oturumsuz taslak listesi
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles/drafts?limit=abc` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-drafts-027 Geçersiz token ile taslak listesi
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/articles/drafts` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-drafts-028 Taslağı olmayan kullanıcı
- **GIVEN** yeni bir kullanıcının hiç taslağı yoktur
- **WHEN** kullanıcı `GET /api/articles/drafts` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Taslak listesinde sayfalama
Sistem, `GET /api/articles/drafts` isteğinde `limit` (varsayılan 20) ve `offset` (varsayılan 0) parametrelerini uygulamalı ve `articlesCount` alanında bunlardan bağımsız toplam taslak sayısını döndürmelidir (SHALL). Negatif ya da tam sayı olmayan değer 422 almalıdır (MUST).

#### Scenario: AC-drafts-023 Taslak listesinde limit ve offset
- **GIVEN** yeni bir yazar sırayla `A`, `B`, `C` taslaklarını oluşturmuştur
- **WHEN** yazar `GET /api/articles/drafts?limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-drafts-024 Taslak listesinde varsayılan limit
- **GIVEN** yeni bir yazarın 21 taslağı vardır
- **WHEN** yazar `GET /api/articles/drafts` çağırır
- **THEN** `articles` alanında 20 makale döner
- **AND** `articlesCount` alanı `21` olur

#### Scenario: AC-drafts-025 Taslak listesinde geçersiz parametre
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `GET /api/articles/drafts?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Taslağı yayımlama
Sistem, yazarın taslak için `draft: false` içeren `PUT /api/articles/:slug` isteğiyle makaleyi yayımlamalı ve `createdAt` değerini yayım anı yapmalıdır (SHALL). Yayımlanmış makalede `draft: true` 422 almalı ve hiçbir alanı değiştirmemelidir (MUST). Boolean olmayan `draft` 422 almalıdır (MUST).

#### Scenario: AC-drafts-029 Taslağı yayımlama
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"draft": false}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.draft` alanı `false` olur
- **AND** `article.createdAt` alanı taslağın önceki `createdAt` değerinden sonraki bir zamandır
- **AND** `article.slug` alanı değişmez
- **AND** `GET /api/articles/<slug>` token'sız 200 döner

#### Scenario: AC-drafts-030 Yayımlanan taslak listenin başında görünür
- **GIVEN** yeni bir yazar önce `A` taslağını oluşturmuş, sonra `B` makalesini yayımlamıştır
- **WHEN** yazar `A` taslağını `draft: false` ile yayımlar
- **THEN** `GET /api/articles?author=<username>` cevabındaki başlıklar sırasıyla `A`, `B` olur

#### Scenario: AC-drafts-031 Yayımlanmış makale taslağa çevrilemez
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"body": "yeni", "draft": true}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"draft": ["is invalid"]}}` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.body` alanı önceki değeridir
- **AND** `GET /api/articles/<slug>` cevabında `article.draft` alanı `false` olur

#### Scenario: AC-drafts-032 Yayımlanmış makalede draft false
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"draft": false}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.createdAt` alanı değişmez

#### Scenario: AC-drafts-033 Güncellemede geçersiz draft değeri
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"draft": null}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"draft": ["is invalid"]}}` olur

#### Scenario: AC-drafts-034 Geçersiz alanla yayımlama
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `PUT /api/articles/<slug>` isteğini `{"article": {"title": "", "draft": false}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.draft` alanı `true` olur

### Requirement: Editor'de taslak kaydetme
Web uygulaması, yeni makalede ve taslak düzenlerken editor'de `Makaleyi Yayımla` butonunun yanında `Taslak Kaydet` butonunu göstermeli, yayımlanmış makaleyi düzenlerken göstermemelidir (SHALL). `Taslak Kaydet` makaleyi taslak olarak kaydetmeli, `Makaleyi Yayımla` yayımlamalı ve ikisi de başarılı kayıttan sonra `/article/<slug>` sayfasını açmalıdır (MUST).

#### Scenario: AC-drafts-035 Yeni makaleyi taslak kaydetme
- **GIVEN** kullanıcı `/editor` sayfasında başlık, açıklama ve gövdeyi doldurmuştur
- **WHEN** `Taslak Kaydet` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** sayfada `Taslak` işareti görünür
- **AND** token'sız `GET /api/articles/<slug>` 404 döner

#### Scenario: AC-drafts-036 Taslağı düzenleyip yeniden kaydetme
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasındadır
- **WHEN** gövdeyi değiştirip `Taslak Kaydet` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-content` yeni gövdeyi gösterir
- **AND** yazarın `GET /api/articles/<slug>` cevabında `article.draft` alanı `true` olur

#### Scenario: AC-drafts-037 Editor'den taslağı yayımlama
- **GIVEN** yazar taslağının `/editor/<slug>` sayfasındadır
- **WHEN** `Makaleyi Yayımla` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** token'sız `GET /api/articles/<slug>` cevabında `article.draft` alanı `false` olur

#### Scenario: AC-drafts-038 Yayımlanmış makalede Save Draft yoktur
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `Makaleyi Yayımla` butonu görünür
- **AND** sayfada `Taslak Kaydet` butonu bulunmaz

#### Scenario: AC-drafts-039 Boş formu taslak kaydetme
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** hiçbir alanı doldurmadan `Taslak Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Başlık boş bırakılamaz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Taslağın makale sayfası
Web uygulaması, taslağın makale sayfasını yalnızca yazarına göstermeli ve sayfada `Taslak` yazmalıdır (SHALL). Taslak sayfasında yorum formu, yorum listesi ve favori düğmesi gösterilmemelidir (MUST NOT).

#### Scenario: AC-drafts-040 Yazar taslağın sayfasını görür
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe görünür
- **AND** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** sayfada `Favorilere Ekle` metinli düğme bulunmaz
- **AND** sayfada `.error-messages` öğesi bulunmaz
- **AND** sayfada `İstek tamamlanamadı` metni bulunmaz

#### Scenario: AC-drafts-041 Başkası taslağın sayfasını açar
- **GIVEN** yazarın bir taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/article/<slug>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** sayfada taslağın başlığı görünmez

#### Scenario: AC-drafts-042 Yayımlanmış makalede Draft yazmaz
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar `/article/<slug>` adresini açar
- **THEN** `.article-page` içinde metni `Taslak` olan bir öğe bulunmaz

### Requirement: Profilde Drafts sekmesi
Web uygulaması, kendi profilinde `/profile/:username/drafts` adresine giden `Taslaklar` sekmesini göstermeli, orada taslakları son güncellenen önce, favori düğmesiz `.article-preview` kartlarıyla, sayfa başına 20 listelemelidir (SHALL). Başkasının profilinde sekme gösterilmemeli, adresi açan başka kullanıcı ya da ziyaretçi `/profile/:username` sayfasına yönlendirilmelidir (MUST). Taslak yoksa `.empty-feed-message` gösterilmelidir (MUST).

#### Scenario: AC-drafts-043 Drafts sekmesi taslakları gösterir
- **GIVEN** yazar sırayla `A` ve `B` taslaklarını oluşturmuştur, yayımlanmış bir makalesi de vardır ve kendi profil sayfasındadır
- **WHEN** `Taslaklar` linkine tıklar
- **THEN** adres `/profile/<username>/drafts` olur
- **AND** `Taslaklar` linki `active` class'ını taşır
- **AND** `.article-preview` kartlarındaki başlıklar sırasıyla `B`, `A` olur
- **AND** `.article-preview` kartlarında `button` öğesi bulunmaz

#### Scenario: AC-drafts-044 Başkası Drafts sekmesini görmez
- **GIVEN** bir yazarın taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/profile/<yazar>` adresini açar
- **THEN** sayfada `Taslaklar` linki bulunmaz

#### Scenario: AC-drafts-045 Başkası drafts adresini açar
- **GIVEN** bir yazarın taslağı vardır
- **WHEN** oturumsuz ziyaretçi ya da başka bir kullanıcı `/profile/<yazar>/drafts` adresini açar
- **THEN** adres `/profile/<yazar>` olur
- **AND** sayfada taslağın başlığı görünmez

#### Scenario: AC-drafts-046 Sayfa yenilemede Drafts sayfası korunur
- **GIVEN** kullanıcı kendi `/profile/<username>/drafts` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/profile/<username>/drafts` olarak kalır
- **AND** `Taslaklar` linki `active` class'ını taşır

#### Scenario: AC-drafts-047 Boş Drafts sayfası
- **GIVEN** kullanıcının hiç taslağı yoktur
- **WHEN** kendi `/profile/<username>/drafts` adresini açar
- **THEN** `.empty-feed-message` görünür

#### Scenario: AC-drafts-048 Drafts sayfasında ikinci sayfa
- **GIVEN** kullanıcının 21 taslağı vardır ve kendi `/profile/<username>/drafts` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/profile/<username>/drafts?page=2` olur
- **AND** sayfada yalnızca en eski güncellenen taslağın kartı görünür
