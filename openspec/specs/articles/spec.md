# articles Specification

## Purpose

Kullanıcının makale yayımlamasını, düzenlemesini ve silmesini, herkesin makaleyi API ve web uygulaması üzerinden okumasını tanımlar.

## Requirements

### Requirement: Makale oluşturma
Sistem, geçerli token taşıyan ve `article` nesnesinde `title`, `description` ve `body` bulunan `POST /api/articles` isteğiyle makale oluşturmalı ve 201 ile Article döndürmelidir (SHALL). `tagList` isteğe bağlıdır; gönderilmezse boş dizi olmalı, gönderilirse sırası korunmalı ve tekrar eden etiket bir kez saklanmalıdır (MUST).

#### Scenario: AC-articles-001 Geçerli bilgilerle makale oluşturma
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `POST /api/articles` isteğini `{"article": {"title": "How to train your dragon", "description": "Ever wonder how?", "body": "It takes a Jacobian", "tagList": ["dragons", "training"]}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.title` alanı `How to train your dragon` olur
- **AND** `article.description` alanı `Ever wonder how?` olur
- **AND** `article.body` alanı `It takes a Jacobian` olur
- **AND** `article.tagList` alanı `["dragons", "training"]` olur
- **AND** `article.slug` alanı `^[a-z0-9]+(-[a-z0-9]+)*$` desenine uyar
- **AND** `article.createdAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `article.updatedAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `0` olur
- **AND** `article.author.username` alanı `jake` olur
- **AND** `article.author.bio` alanı yazarın `bio` değeridir
- **AND** `article.author.image` alanı yazarın `image` değeridir
- **AND** `article.author.following` alanı `false` olur

#### Scenario: AC-articles-002 Etiketsiz makale
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `tagList` alanı olmayan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.tagList` alanı `[]` olur

#### Scenario: AC-articles-003 Tekrar eden etiket
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `tagList` değeri `["b", "a", "b"]` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.tagList` alanı `["b", "a"]` olur

#### Scenario: AC-articles-004 Aynı başlıklı iki makale
- **GIVEN** `Dragons` başlıklı bir makale vardır
- **WHEN** giriş yapmış bir kullanıcı aynı `title` ile `POST /api/articles` çağırır
- **THEN** HTTP status 201 döner
- **AND** yeni makalenin `slug` değeri ilk makalenin `slug` değerinden farklıdır

#### Scenario: AC-articles-005 Başlıktan okunabilir slug üretilemeyen makale
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `title` değeri `!!!` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.slug` alanı `^[a-z0-9]+(-[a-z0-9]+)*$` desenine uyar

#### Scenario: AC-articles-006 Ayrılmış slug kullanılmaz
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `title` değeri `Feed` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.slug` alanı `feed` değerinden farklıdır

#### Scenario: AC-articles-007 Token'sız oluşturma
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/articles` isteğini `Authorization` header'ı olmadan `{"article": {}}` gövdesiyle gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Makale alan doğrulaması
Sistem, `POST /api/articles` isteğinde eksik, `null` ya da boş string olan `title`, `description` ve `body` için `can't be blank`, string olmayan alan için `is invalid` mesajıyla 422 döndürmelidir (SHALL). Gönderilen `tagList` boş olmayan string'lerden oluşan bir dizi değilse (`null` dahil) `tagList` için `is invalid` dönmelidir (MUST). `article` nesnesi yoksa bütün zorunlu alanlar eksik sayılmalıdır (MUST).

#### Scenario: AC-articles-008 Zorunlu alanlar eksik
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/articles` isteğini `{"article": {}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["can't be blank"]}}` olur

#### Scenario: AC-articles-009 Boş, null ve string olmayan alan
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/articles` isteğini `{"article": {"title": "", "description": null, "body": 5}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"title": ["can't be blank"], "description": ["can't be blank"], "body": ["is invalid"]}}` olur

#### Scenario: AC-articles-010 Geçersiz tagList
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci öteki alanları geçerli, `tagList` değeri `["a", ""]` olan bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"tagList": ["is invalid"]}}` olur

### Requirement: Makale okuma
Sistem, `GET /api/articles/:slug` isteğine oturum istemeden 200 ve Article döndürmeli, `Authorization` header'ı cevabı hataya çevirmemeli, olmayan `slug` için 404 döndürmelidir (SHALL). Taslak makale bunun istisnasıdır ve `drafts` capability'sindeki kurallara göre yalnızca yazarına dönmelidir (MUST).

#### Scenario: AC-articles-011 Oturumsuz okuma
- **GIVEN** `jake` kullanıcısının bir makalesi vardır
- **WHEN** istemci `GET /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `article` nesnesi oluşturma cevabındaki `article` nesnesine eşittir

#### Scenario: AC-articles-012 Geçersiz token ile okuma
- **GIVEN** bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-articles-013 Olmayan makale
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `GET /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Makale silme
Sistem, yazarın `DELETE /api/articles/:slug` isteğiyle makaleyi silmeli ve gövdesiz 204 döndürmelidir (SHALL).

#### Scenario: AC-articles-018 Yazar makaleyi siler
- **GIVEN** yazarın etiketli bir makalesi vardır
- **WHEN** yazar `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 204 döner
- **AND** cevap gövdesi boştur
- **AND** aynı `slug` ile `GET /api/articles/:slug` 404 döner

### Requirement: Makaleyi yalnızca yazarı değiştirir
Sistem, `PUT` ve `DELETE /api/articles/:slug` isteklerinde token yoksa ya da geçersizse 401, makale yoksa 404, istek yapan yazar değilse 403 döndürmeli ve makaleyi değiştirmemelidir (SHALL). Kontroller bu sırayla ve alan doğrulamasından önce yapılmalıdır (MUST). Taslak makalede yazar olmayan kullanıcıya 403 yerine 404 dönmelidir (MUST).

#### Scenario: AC-articles-019 Başkasının güncellemesi
- **GIVEN** `jake` kullanıcısının bir makalesi vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `PUT /api/articles/:slug` isteğini `{"article": {"title": ""}}` gövdesiyle gönderir
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` eski başlığı döner

#### Scenario: AC-articles-020 Başkasının silmesi
- **GIVEN** `jake` kullanıcısının bir makalesi vardır ve başka bir kullanıcı giriş yapmıştır
- **WHEN** öteki kullanıcı `DELETE /api/articles/:slug` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"article": ["forbidden"]}}` olur
- **AND** `GET /api/articles/:slug` 200 döner

#### Scenario: AC-articles-021 Oturumsuz güncelleme
- **GIVEN** bir makale vardır
- **WHEN** istemci `PUT /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-articles-022 Oturumsuz silme
- **GIVEN** bir makale vardır
- **WHEN** istemci `DELETE /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** `GET /api/articles/:slug` 200 döner

#### Scenario: AC-articles-023 Olmayan makaleyi güncelleme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `PUT /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-articles-024 Olmayan makaleyi silme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `DELETE /api/articles/no-such-article` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Editor ile makale yayımlama
Web uygulaması, oturumlu kullanıcıya `/editor` sayfasında `input[name="title"]`, `input[name="description"]`, `textarea[name="body"]`, `input[placeholder="Etiket girin"]` alanlarını ve `Makaleyi Yayımla` butonunu sunmalı, başarılı kayıttan sonra `/article/<slug>` sayfasını açmalıdır (SHALL).

#### Scenario: AC-articles-025 Formdan yayımlama
- **GIVEN** `jake` kullanıcısı `/editor` sayfasındadır
- **WHEN** başlık, açıklama ve gövdeyi doldurup `Makaleyi Yayımla` butonuna basar
- **THEN** adres oluşturulan makalenin `/article/<slug>` adresi olur
- **AND** sayfada makalenin başlığı görünür

### Requirement: Editor'de etiket ekleme ve çıkarma
Web uygulaması, editor'ün etiket alanında Enter'a basıldığında formu göndermeden etiketi `.tag-list` içine eklemeli, etiketteki `.ion-close-round` ikonuna tıklandığında etiketi çıkarmalıdır (SHALL).

#### Scenario: AC-articles-026 Etiket ekleme ve çıkarma
- **GIVEN** kullanıcı `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** etiket alanına sırayla `a` ve `b` yazıp her birinden sonra Enter'a basar, `a` etiketini çıkarır ve `Makaleyi Yayımla` butonuna basar
- **THEN** oluşan makalenin `GET /api/articles/:slug` cevabında `article.tagList` alanı `["b"]` olur

#### Scenario: AC-articles-027 Enter formu göndermez
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** etiket alanına `a` yazıp Enter'a basar
- **THEN** `.tag-list` içinde `a` etiketi görünür
- **AND** etiket alanı boşalır
- **AND** adres `/editor` olarak kalır

### Requirement: Editor'de API hataları
Web uygulaması, editor'den gönderilen kaydı API reddettiğinde hataları `.error-messages` listesinde Türkçe göstermeli ve editor sayfasında kalmalıdır (SHALL).

#### Scenario: AC-articles-028 Boş form
- **GIVEN** kullanıcı `/editor` sayfasındadır
- **WHEN** hiçbir alanı doldurmadan `Makaleyi Yayımla` butonuna basar
- **THEN** `.error-messages` listesinde `Başlık boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `Açıklama boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Editor ile makale düzenleme
Web uygulaması, `/editor/:slug` sayfasını yazara makalenin mevcut değerleriyle dolu açmalı, `Makaleyi Yayımla` ile değişiklikleri kaydedip `/article/<slug>` sayfasını açmalıdır (SHALL). Yazar olmayan oturumlu kullanıcı `/article/<slug>` sayfasına yönlendirilmelidir (MUST). Olmayan `slug` için form yerine `Makale bulunamadı` metni gösterilmelidir (MUST).

#### Scenario: AC-articles-029 Düzenleme formu dolu açılır
- **GIVEN** yazarın etiketli bir makalesi vardır
- **WHEN** yazar `/editor/<slug>` adresini açar
- **THEN** `input[name="title"]` değeri makalenin başlığıdır
- **AND** `input[name="description"]` değeri makalenin açıklamasıdır
- **AND** `textarea[name="body"]` değeri makalenin gövdesidir
- **AND** `.tag-list` makalenin etiketlerini gösterir

#### Scenario: AC-articles-030 Düzenlemeyi kaydetme
- **GIVEN** yazar `/editor/<slug>` sayfasındadır
- **WHEN** gövdeyi değiştirip bütün etiketleri çıkarır ve `Makaleyi Yayımla` butonuna basar
- **THEN** adres `/article/<slug>` olur
- **AND** `.article-content` yeni gövdeyi gösterir
- **AND** `GET /api/articles/:slug` cevabında `article.tagList` alanı `[]` olur

#### Scenario: AC-articles-031 Yazar olmayan kullanıcı düzenleme sayfasını açar
- **GIVEN** yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** makalenin `/editor/<slug>` adresini açar
- **THEN** adres `/article/<slug>` olur

#### Scenario: AC-articles-032 Olmayan makalenin düzenleme sayfası
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/editor/no-such-article` adresini açar
- **THEN** sayfada `Makale bulunamadı` metni görünür
- **AND** sayfada `input[name="title"]` alanı bulunmaz

### Requirement: Editor sayfasına erişim
Web uygulaması, `/editor` ve `/editor/:slug` adreslerini açan oturumsuz ziyaretçiyi `/login` sayfasına yönlendirmelidir (SHALL). Kayıtlı token ile oturum geri yüklenirken yönlendirme yapmamalıdır (MUST NOT). Oturumlu kullanıcının navbar'ında `/editor` adresine giden `Yeni Makale` linki görünmelidir (MUST).

#### Scenario: AC-articles-033 Oturumsuz ziyaretçi yeni makale sayfasını açar
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/editor` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-articles-034 Oturumsuz ziyaretçi düzenleme sayfasını açar
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/editor/<slug>` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-articles-035 Sayfa yenilemede editor korunur
- **GIVEN** `jake` kullanıcısı `/editor` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/editor` olarak kalır
- **AND** `input[name="title"]` alanı görünür

#### Scenario: AC-articles-036 Navbar'da New Article linki
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** navbar'daki `Yeni Makale` linkine tıklar
- **THEN** adres `/editor` olur

### Requirement: Makale sayfası
Web uygulaması, `/article/:slug` adresinde oturum istemeden `.article-page` içinde makalenin başlığını, yazarını, etiketlerini ve `.article-content` içinde Markdown'dan üretilmiş HTML gövdesini göstermelidir (SHALL). Gövdedeki HTML ve script çalıştırılmamalıdır (MUST NOT). Olmayan `slug` için `Sayfa bulunamadı` ekranı gösterilmelidir (MUST).

#### Scenario: AC-articles-037 Markdown gövde
- **GIVEN** gövdesi `## Başlık` satırı ve `**kalın**` metni içeren, `dragons` etiketli bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-content` içinde `Başlık` metinli bir `h2` öğesi vardır
- **AND** `.article-content` içinde `kalın` metinli bir `strong` öğesi vardır
- **AND** sayfada makalenin başlığı görünür
- **AND** sayfada yazarın username'i görünür
- **AND** sayfada `dragons` etiketi görünür

#### Scenario: AC-articles-038 Gövdedeki HTML ve script çalışmaz
- **GIVEN** gövdesi `<script>window.__xss = 1</script>` ve `<img src="x" onerror="window.__xss = 2">` içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `window.__xss` tanımsız kalır
- **AND** `.article-content` içinde `script` öğesi bulunmaz
- **AND** `.article-content` içinde `onerror` attribute'u taşıyan öğe bulunmaz

#### Scenario: AC-articles-039 javascript linki etkisizdir
- **GIVEN** gövdesi `[tıkla](javascript:window.__xss=3)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `href` değeri `javascript:` ile başlayan link bulunmaz

#### Scenario: AC-articles-040 Olmayan makalenin sayfası
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** ziyaretçi `/article/no-such-article` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** `.not-found-page` içinde `Ana sayfaya dön` linki görünür

### Requirement: Makale sayfasında yazar işlemleri
Web uygulaması, makale sayfasında `Makaleyi Düzenle` linkini ve `Makaleyi Sil` butonunu yalnızca makalenin yazarına göstermelidir (SHALL). `Makaleyi Sil` `Diğer işlemler` menüsünde olmalı; onaylanınca makaleyi silip ana sayfayı açmalıdır (MUST).

#### Scenario: AC-articles-041 Yazar düzenleme sayfasına gider
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Makaleyi Düzenle` linkine tıklar
- **THEN** adres `/editor/<slug>` olur

#### Scenario: AC-articles-042 Yazar makaleyi sayfadan siler
- **GIVEN** yazar kendi makalesinin sayfasındadır
- **WHEN** `Diğer işlemler` menüsünden `Makaleyi Sil` seçer ve onay penceresinde `Makaleyi Sil` butonuna basar
- **THEN** adres `/` olur
- **AND** `GET /api/articles/:slug` 404 döner

#### Scenario: AC-articles-043 Başka kullanıcı yazar işlemlerini görmez
- **GIVEN** yazar olmayan bir kullanıcı giriş yapmıştır
- **WHEN** makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz

#### Scenario: AC-articles-044 Oturumsuz ziyaretçi yazar işlemlerini görmez
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi bir makalenin `/article/<slug>` sayfasını açar
- **THEN** sayfada `Makaleyi Düzenle` linki bulunmaz
- **AND** sayfada `Makaleyi Sil` butonu bulunmaz

### Requirement: Uzun gövdeli makale sayfası
Web uygulaması, uzun ya da kötü niyetle hazırlanmış gövdeli bir makalenin sayfasını tarayıcıyı kilitlemeden açmalıdır (SHALL).

#### Scenario: AC-articles-045 Tekrar eden kalın işareti
- **GIVEN** gövdesi `**a ` parçasının 102400 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-046 Tekrar eden yarım link
- **GIVEN** gövdesi `[a](b` parçasının 81920 kez tekrarından oluşan (400 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 5 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 5 saniye içinde `/` olur

#### Scenario: AC-articles-047 Çok derin iç içe alıntı
- **GIVEN** gövdesi `> ` parçasının 102400 kez tekrarından oluşan (200 KB) bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** makalenin başlığı 5 saniye içinde görünür
- **AND** `.article-content` içinde en az bir `blockquote` öğesi vardır

### Requirement: Güvenli olmayan gövde içeriğinin gösterimi
Web uygulaması, gövdedeki ham HTML'i düz metin olarak göstermeli; `http`, `https`, `mailto` ya da göreli olmayan adresli linkin yalnızca metnini göstermelidir (SHALL).

#### Scenario: AC-articles-050 Ham HTML metin olarak görünür
- **GIVEN** gövdesi `<b>ham</b>` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `<b>ham</b>` metni görünür
- **AND** `.article-content` içinde `b` öğesi bulunmaz

#### Scenario: AC-articles-051 javascript linkinin yalnızca metni görünür
- **GIVEN** gövdesi `[tıkla](javascript:window.__xss=3)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` metni `tıkla` olur
- **AND** `.article-content` içinde `a` öğesi bulunmaz

#### Scenario: AC-articles-052 İzin verilmeyen scheme
- **GIVEN** gövdesi `[dosya](ftp://example.com/x)` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` metni `dosya` olur
- **AND** `.article-content` içinde `a` öğesi bulunmaz

### Requirement: Makale sayfasında okuma süresi
Web uygulaması, makale sayfasında `.article-meta` içindeki `.reading-time` öğesinde tahmini okuma süresini `<N> dk okuma` biçiminde göstermelidir (SHALL). `N`, gövdedeki sözcük sayısının 200'e bölümünün yukarı yuvarlanmışıdır ve en az 1'dir. Sözcük, boşluklarla ayrılan ve en az bir harf ya da rakam içeren parçadır.

#### Scenario: AC-articles-053 Uzun makalenin okuma süresi
- **GIVEN** gövdesi 450 sözcükten oluşan bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-meta .reading-time` metni `3 dk okuma` olur

#### Scenario: AC-articles-054 Tam 200 sözcük
- **GIVEN** gövdesi 200 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

#### Scenario: AC-articles-055 200 sözcüğün bir fazlası
- **GIVEN** gövdesi 201 sözcükten oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `2 dk okuma` olur

#### Scenario: AC-articles-056 Markdown işaretleri sözcük sayılmaz
- **GIVEN** gövdesi 200 sözcük ile bunlardan boşlukla ayrılmış `##`, `-` ve `>` işaretlerini içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

#### Scenario: AC-articles-057 Sözcük içermeyen gövde
- **GIVEN** gövdesi `***` olan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-meta .reading-time` metni `1 dk okuma` olur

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
Sistem, makalenin eski bir `slug` değeriyle gelen `/api/articles/:slug` ve alt adres isteklerini güncel `slug` ile gelmiş gibi yanıtlamalı, makale cevabında güncel `slug` değerini döndürmelidir (SHALL). Eski `slug` başka makaleye verilmemelidir (MUST NOT). Silinen makalenin `slug` değerleri kalıcı silmeye kadar ayrılmış kalmalıdır (MUST).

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
- **WHEN** başlığı daha önce kullanılmamış bir değerle değiştirip `Makaleyi Yayımla` butonuna basar
- **THEN** adres yeni `slug` değerinin `/article/<slug>` adresi olur
- **AND** sayfada yeni başlık görünür

### Requirement: Makale gövdesinde desteklenen Markdown öğeleri
Web uygulaması, makale gövdesindeki italik, üstü çizili, link, liste, alıntı, kod bloğu ve tablo yazımlarını karşılık gelen HTML öğeleriyle göstermelidir (SHALL).

#### Scenario: AC-articles-048 Desteklenen öğeler
- **GIVEN** gövdesi boş satırlarla ayrılmış `*eğik*`, `~~silik~~`, `[belge](https://example.com/docs)`, `- madde`, `> alıntı` parçalarını ve üç backtick ile çevrili `kod satırı` bloğunu içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `eğik` metinli bir `em` öğesi vardır
- **AND** `.article-content` içinde `silik` metinli bir `del` öğesi vardır
- **AND** `.article-content` içinde `href` değeri `https://example.com/docs`, metni `belge` olan bir link vardır
- **AND** `.article-content` içinde `madde` metinli bir `ul li` öğesi vardır
- **AND** `.article-content` içinde `alıntı` metnini içeren bir `blockquote` öğesi vardır
- **AND** `.article-content` içinde `kod satırı` metnini içeren bir `pre code` öğesi vardır

#### Scenario: AC-articles-049 Tablo yazımı tablo olur
- **GIVEN** gövdesi `| Alan | Uzunluk |`, `|---|---|` ve `| ad | 20 |` satırlarından oluşan bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** `.article-content` içinde `Alan` ve `Uzunluk` metinli iki `th` öğesi olan bir `table` vardır
- **AND** tabloda `ad` ve `20` metinli iki `td` öğesi vardır
- **AND** `.article-content` içinde `|` karakteri görünmez

### Requirement: Tablo hücresinde güvenli gösterim
Web uygulaması, tablo hücrelerine gövdenin öteki yerleriyle aynı güvenlik kurallarını uygulamalıdır (SHALL): ham HTML düz metin görünmeli, izin verilmeyen adresli linkin yalnızca metni görünmelidir (MUST).

#### Scenario: AC-articles-069 Hücrede ham HTML ve javascript linki
- **GIVEN** gövdesi, bir hücresinde `<b>ham</b>`, öteki hücresinde `[tıkla](javascript:window.__xss=3)` olan bir tablo içeren bir makale vardır
- **WHEN** `/article/<slug>` adresi açılır
- **THEN** bir hücrede `<b>ham</b>` metni görünür
- **AND** öteki hücrenin metni `tıkla` olur
- **AND** tabloda `a` ve `b` öğesi bulunmaz

### Requirement: Tablo satırları yatay çizgilerle ayrılır
Web uygulaması tabloda yalnızca satırların arasına yatay çizgi koymalıdır (SHALL); dikey çizgi ve dış çerçeve olmamalıdır (MUST NOT). Başlık satırı kalın, altındaki çizgi öteki satır çizgilerinden kalın olmalıdır (MUST). Açık ve koyu temada çizgiler görünmeli, yazı kontrastı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-articles-070 Açık ve koyu temada tablo çizgileri
- **GIVEN** gövdesinde bir başlık satırı ve üç gövde satırı olan iki sütunlu bir tablo bulunan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açık temada ve koyu temada görür
- **THEN** iki temada da ardışık her iki gövde satırının arasında, zeminden farklı renkte 1 px'lik bir yatay çizgi vardır
- **AND** iki temada da başlık satırı ile ilk gövde satırının arasında, zeminden farklı renkte en az 2 px'lik bir yatay çizgi vardır
- **AND** tablonun ve hücrelerinin hiçbirinde sol ya da sağ kenar çizgisi görünmez
- **AND** başlık satırının üstünde ve son satırın altında çizgi görünmez
- **AND** her `th` yazısının hesaplanan `font-weight` değeri en az `700`, her `td` yazısınınki `400` olur
- **AND** iki temada da hücre yazılarının zemine kontrast oranı en az 4.5 olur

### Requirement: Geniş tablo kendi içinde kayar
Web uygulaması her tabloyu `.article-content` içinde `.table-scroll` öğesine koymalıdır (SHALL). Sığmayan tablo bu öğenin içinde yana kaymalı, sayfayı yana kaydırmamalıdır (MUST). Hücredeki sözcükler ortasından bölünmemelidir (MUST NOT).

#### Scenario: AC-articles-071 Telefonda geniş tablo
- **GIVEN** gövdesinde 8 sütunlu, her hücresinde 12 harfli tek bir sözcük olan bir tablo bulunan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar ve `.table-scroll` öğesini sonuna kadar yana kaydırır
- **THEN** sayfanın `scrollWidth` değeri 360'ı aşmaz
- **AND** son sütunun hücreleri `.table-scroll` öğesinin görünen alanının içindedir
- **AND** her hücredeki sözcük tek satırda durur

#### Scenario: AC-articles-072 Sığan tablo kaymaz
- **GIVEN** gövdesinde kısa metinli iki sütunlu bir tablo olan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerini aşmaz

#### Scenario: AC-articles-073 Geniş ekranda çok sütunlu tablo
- **GIVEN** gövdesinde 20 sütunlu, her hücresinde 12 harfli bir sözcük olan bir tablo bulunan bir makale vardır ve ekran 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** sayfanın `scrollWidth` değeri 1280'i aşmaz
- **AND** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerinden büyüktür

### Requirement: Çok büyük tablo sayfayı kilitlemez
Web uygulaması, kötü niyetle hazırlanmış büyük tablo yazımı olan makalenin sayfasını tarayıcıyı kilitlemeden açmalıdır (SHALL).

#### Scenario: AC-articles-074 Çok sütunlu, çok satırlı tablo
- **GIVEN** gövdesi 200 sütunlu bir başlık, ayırıcı satır ve ardından 5000 tane `|a|` satırından oluşan bir makale vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` adresini açar ve başlık görününce navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** makalenin başlığı adres açıldıktan sonra 10 saniye içinde görünür
- **AND** adres, `/article/<slug>` açıldıktan sonra 10 saniye içinde `/` olur

### Requirement: Makale gövdesinde kod zemini
Web uygulaması makale gövdesindeki kod bloğunu ve satır içi kodu sayfadan ayrılan hafif bir zeminde göstermelidir (SHALL). Zemin açık temada `#f1f3f0`, koyu temada `#1d211f`, kâğıt zeminde `#ebe2cd` olmalıdır (MUST). Kod yazısı zeminine en az 4.5 kontrastla okunmalıdır (MUST).

#### Scenario: AC-articles-075 Açık ve koyu temada kod zemini
- **GIVEN** gövdesinde bir paragraf içinde satır içi kod ve ayrıca bir kod bloğu olan bir makale vardır, kâğıt zemin seçili değildir
- **WHEN** ziyaretçi makale sayfasını açık temada ve koyu temada görür
- **THEN** açık temada `pre` ve satır içi `code` öğelerinin hesaplanan `background-color` değeri `rgb(241, 243, 240)` olur
- **AND** koyu temada bu iki öğenin hesaplanan `background-color` değeri `rgb(29, 33, 31)` olur
- **AND** iki temada da bu iki öğenin yazısının kendi zeminine kontrast oranı en az 4.5 olur
- **AND** `pre code` öğesinin hesaplanan `background-color` değeri `rgba(0, 0, 0, 0)` olur

#### Scenario: AC-articles-076 Kâğıt zeminde kod zemini
- **GIVEN** gövdesinde satır içi kod ve bir kod bloğu olan bir makalenin sayfasında açık temadaki ziyaretçi okuma ayarları panelini açmıştır
- **WHEN** `Kâğıt` butonuna basar
- **THEN** `pre` ve satır içi `code` öğelerinin hesaplanan `background-color` değeri `rgb(235, 226, 205)` olur
- **AND** bu iki öğenin yazısının kendi zeminine kontrast oranı en az 4.5 olur

### Requirement: Uzun kod ekranın içinde kalır
Web uygulaması makale gövdesindeki kod bloğunun uzun satırını alt satıra sarmadan bloğun içinde yana kaydırmalıdır (SHALL). Uzun satır içi kod alt satıra sarılmalıdır (MUST). İkisi de sayfayı yana kaydırmamalıdır (MUST NOT).

#### Scenario: AC-articles-077 Uzun satır blok içinde kayar
- **GIVEN** gövdesinde 300 karakterlik tek satırlı bir kod bloğu olan bir makale vardır ve ekran 1280x720 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `pre` öğesinin `scrollWidth` değeri `clientWidth` değerinden büyüktür
- **AND** `pre code` öğesindeki metin tek satırda durur
- **AND** sayfanın `scrollWidth` değeri 1280'i aşmaz

#### Scenario: AC-articles-078 Telefonda uzun satır içi kod
- **GIVEN** gövdesindeki bir paragrafta 200 karakterlik boşluksuz satır içi kod olan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** satır içi `code` öğesi birden çok satıra sarılır
- **AND** sayfanın `scrollWidth` değeri 360'ı aşmaz

### Requirement: Kendi eski adresinin yeniden kullanılması
Güncelleme ya da sürüme dönme `slug`'ı yenilerken, makalenin yeni başlığa ait kendi eski `slug`'ı varsa (ek almış olsa da) sistem yeni ek üretmeden onu kullanmalıdır (SHALL). Başka makalenin güncel ya da eski `slug`'ı alınmamalıdır (MUST NOT).

#### Scenario: AC-articles-079 Ek almış ilk adres geri gelir
- **GIVEN** aynı benzersiz başlıkla önce `A`, sonra `B` makalesi oluşturulmuştur
- **AND** `B` makalesinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `B` makalesinin `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı `B` makalesinin ilk `slug` değeri olur
- **AND** `B` makalesinin ara `slug` değeriyle `GET /api/articles/:slug` cevabında `article.slug` alanı ilk `slug` değeridir
- **AND** `A` makalesinin `slug` değeriyle `GET /api/articles/:slug` `A` makalesini döner

#### Scenario: AC-articles-080 Ayrılmış başlığın ekli adresi geri gelir
- **GIVEN** `Feed` başlığıyla oluşturulan makalenin başlığı bir kez değiştirilmiştir
- **WHEN** yazar `title` değerini yeniden `Feed` yapar
- **THEN** `article.slug` alanı makalenin ilk `slug` değeri olur

#### Scenario: AC-articles-081 Eksiz adres boşalmış olsa da kendi adresi kullanılır
- **GIVEN** aynı benzersiz başlıkla önce `A`, sonra `B` makalesi oluşturulmuş ve `B` makalesinin başlığı değiştirilmiştir
- **AND** `A` makalesi silinmiş ve silinen yazılardan kalıcı olarak silinmiştir
- **WHEN** yazar `B` makalesinin `title` değerini yeniden ilk başlık yapar
- **THEN** `article.slug` alanı `B` makalesinin ilk `slug` değeri olur

#### Scenario: AC-articles-082 Sürüme dönünce ekli adres geri gelir
- **GIVEN** aynı benzersiz başlıkla iki makale oluşturulmuş ve ikincisinin başlığı bir kez değiştirilmiştir
- **WHEN** yazar ikinci makalede ilk sürüm için `POST /api/articles/:slug/versions/:id/restore` çağırır
- **THEN** `article.slug` alanı ikinci makalenin ilk `slug` değeri olur

### Requirement: Makalenin değişmeyen kimliği
Tek makale döndüren `/api/articles` cevapları `article.id` alanında makaleye özgü bir tam sayı vermelidir (SHALL). Değer; yayımlama, zamanlanmış yayım ve başlık değişikliği dahil makale var olduğu sürece değişmemelidir (MUST NOT).

#### Scenario: AC-articles-083 Her makalenin kendi kimliği vardır
- **GIVEN** giriş yapmış yazar `POST /api/articles` ile iki makale oluşturmuştur
- **WHEN** her biri için `GET /api/articles/<slug>` isteği yapılır
- **THEN** her cevabın `article.id` alanı, o makaleyi oluşturan cevaptaki `article.id` ile aynı tam sayıdır
- **AND** iki makalenin `article.id` değerleri birbirinden farklıdır

#### Scenario: AC-articles-084 Yayımlanınca ve başlık değişince kimlik aynı kalır
- **GIVEN** yazarın bir taslağı vardır ve `article.id` ile `article.createdAt` değerleri bilinmektedir
- **WHEN** yazar `PUT /api/articles/<slug>` ile yeni bir başlık ve `draft: false` gönderir
- **THEN** cevaptaki `article.id` öncekiyle aynıdır
- **AND** `article.createdAt` ve `article.slug` öncekinden farklıdır
