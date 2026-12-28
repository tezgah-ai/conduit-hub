# article-series Specification

## Purpose

Yazarın makalelerini bir seride toplamasını ve okuyanın makale sayfasında serideki yerini görüp öteki bölümlere geçmesini tanımlar.

## Requirements

### Requirement: Makaleye seri adı verme
Sistem, `POST /api/articles` ve `PUT /api/articles/:slug` isteklerindeki isteğe bağlı `series` adını kenar boşlukları atılmış ve ardışık boşlukları teke indirilmiş olarak saklamalı, Article cevaplarında `series` alanında döndürmelidir (SHALL). Serisiz makalede alan `null` olmalıdır (MUST). `PUT` isteğinde `null` ya da boş ad makaleyi seriden çıkarmalı, gönderilmeyen alan seriyi değiştirmemelidir (MUST).

#### Scenario: AC-article-series-001 Seriyle makale oluşturma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `series` değeri `"  Go   dersleri "` olan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.series` alanı `Go dersleri` olur
- **AND** `GET /api/articles/:slug` cevabında `article.series` alanı `Go dersleri` olur

#### Scenario: AC-article-series-002 Serisiz makale
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `series` alanı olmayan geçerli bir `POST /api/articles` isteği gönderir
- **THEN** HTTP status 201 döner
- **AND** `article.series` alanı `null` olur

#### Scenario: AC-article-series-003 Gönderilmeyen alan seriyi korur
- **GIVEN** yazarın `series` değeri `Go dersleri` olan bir makalesi vardır
- **WHEN** yazar yalnızca `body` alanıyla `PUT /api/articles/:slug` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.series` alanı `Go dersleri` olur

#### Scenario: AC-article-series-004 Boş ad seriden çıkarır
- **GIVEN** yazarın bir seride olan bir makalesi vardır
- **WHEN** yazar `series` değeri `"   "` olan bir `PUT /api/articles/:slug` isteği gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.series` alanı `null` olur
- **AND** `GET /api/articles/:slug/series` cevabının gövdesi `{"series": null}` olur

### Requirement: Seri adı doğrulaması
Sistem, string ya da `null` olmayan `series` değeri için `is invalid`, boşlukları düzenlendikten sonra 100 karakterden uzun ad için `is too long (maximum is 100 characters)` mesajıyla 422 döndürmeli ve hiçbir şeyi değiştirmemelidir (SHALL).

#### Scenario: AC-article-series-005 String olmayan seri adı
- **GIVEN** yazarın `series` değeri `Go dersleri` olan bir makalesi vardır
- **WHEN** yazar `{"article": {"series": 5, "body": "yeni"}}` gövdesiyle `PUT /api/articles/:slug` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"series": ["is invalid"]}}` olur
- **AND** `GET /api/articles/:slug` cevabında `article.body` ve `article.series` önceki değerleridir

#### Scenario: AC-article-series-006 Uzunluk sınırı
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci önce 100 karakterlik, sonra 101 karakterlik `series` değeriyle geçerli birer `POST /api/articles` isteği gönderir
- **THEN** ilk cevapta HTTP status 201 döner
- **AND** ikinci cevapta HTTP status 422 döner
- **AND** ikinci gövde `{"errors": {"series": ["is too long (maximum is 100 characters)"]}}` olur

### Requirement: Serinin bölümlerini okuma
Sistem, yayımlanmış makalenin `GET /api/articles/:slug/series` isteğine oturum istemeden 200 ve `series` nesnesi döndürmelidir (SHALL): `name` bu makalenin seri adı, `articles` serinin yayımlanmış yazılarının `{slug, title}` listesidir ve `createdAt` sırasıyla eskiden yeniye dizilir. Serisiz makalede `series` `null` olmalı; taslak ya da olmayan makalede 404 dönmelidir (MUST).

#### Scenario: AC-article-series-007 Bölümler yayım sırasıyla döner
- **GIVEN** yazar `series` değeri `Go dersleri` olan `A`, `B` ve `C` makalelerini sırayla yayımlamıştır
- **WHEN** oturumsuz istemci `B` için `GET /api/articles/:slug/series` çağırır
- **THEN** HTTP status 200 döner
- **AND** `series.name` alanı `Go dersleri` olur
- **AND** `series.articles` sırasıyla `A`, `B` ve `C` makalelerinin `{"slug": <slug>, "title": <title>}` öğelerinden oluşur

#### Scenario: AC-article-series-008 Serisiz makale
- **GIVEN** `series` değeri `null` olan yayımlanmış bir makale vardır
- **WHEN** istemci `GET /api/articles/:slug/series` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"series": null}` olur

#### Scenario: AC-article-series-009 Taslak yayımlanınca sona eklenir
- **GIVEN** yazar aynı seride önce `A` taslağını kaydetmiş, sonra `B` makalesini yayımlamıştır
- **WHEN** istemci `B` için seriyi okur, yazar `A` taslağını yayımlar ve istemci seriyi yeniden okur
- **THEN** ilk cevapta `series.articles` yalnızca `B` makalesini içerir
- **AND** ikinci cevapta `series.articles` sırasıyla `B` ve `A` makalelerini içerir

#### Scenario: AC-article-series-010 Başka yazarın aynı adlı serisi ayrıdır
- **GIVEN** iki farklı yazarın `series` değeri `Go dersleri` olan birer makalesi vardır
- **WHEN** istemci ilk yazarın makalesi için `GET /api/articles/:slug/series` çağırır
- **THEN** `series.articles` yalnızca ilk yazarın makalesini içerir

#### Scenario: AC-article-series-011 Harf farkı aynı seridir
- **GIVEN** yazar sırayla `series` değeri `İleri Go` olan `A` ve `ileri  go` olan `B` makalesini yayımlamıştır
- **WHEN** istemci `B` için `GET /api/articles/:slug/series` çağırır
- **THEN** `series.articles` sırasıyla `A` ve `B` makalelerini içerir
- **AND** `series.name` alanı `ileri go` olur

#### Scenario: AC-article-series-012 Silinen yazı seriden düşer, geri alınınca döner
- **GIVEN** yazarın aynı seride sırayla yayımlanmış `A`, `B` ve `C` makaleleri vardır
- **WHEN** yazar `B` makalesini siler, `A` için seriyi okur, `B` makalesini geri alır ve seriyi yeniden okur
- **THEN** ilk cevapta `series.articles` sırasıyla `A` ve `C` makalelerini içerir
- **AND** ikinci cevapta `series.articles` sırasıyla `A`, `B` ve `C` makalelerini içerir

#### Scenario: AC-article-series-013 Taslağın serisi okunamaz
- **GIVEN** yazarın bir seride olan bir taslağı vardır
- **WHEN** oturumsuz istemci taslak için `GET /api/articles/:slug/series` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Editor'de seri alanı
Web uygulaması, editor'de `Seri adı` yer tutuculu, isteğe bağlı `input[name="series"]` alanını sunmalı, düzenlemede makalenin seri adıyla dolu açmalı ve kayıtta göndermelidir (SHALL). Seri adı reddedilirse hata Türkçe gösterilmelidir (MUST).

#### Scenario: AC-article-series-014 Yazarken seriye ekleme
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="series"]` alanına `Go dersleri` yazıp `Makaleyi Yayımla` butonuna basar
- **THEN** açılan makale sayfasında `.article-series` içinde `Go dersleri` görünür

#### Scenario: AC-article-series-015 Düzenlerken seriden çıkarma
- **GIVEN** yazar `series` değeri `Go dersleri` olan makalesinin `/editor/<slug>` sayfasındadır
- **WHEN** `input[name="series"]` alanının `Go dersleri` ile dolu olduğunu görür, alanı boşaltıp `Makaleyi Yayımla` butonuna basar
- **THEN** makale sayfasında `.article-series` öğesi bulunmaz
- **AND** `GET /api/articles/:slug` cevabında `article.series` alanı `null` olur

#### Scenario: AC-article-series-016 Çok uzun seri adı
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="series"]` alanına 101 karakter yazıp `Makaleyi Yayımla` butonuna basar
- **THEN** `.error-messages` listesinde `Seri en fazla 100 karakter olabilir` görünür
- **AND** adres `/editor` olarak kalır

### Requirement: Makale sayfasında seri bölümü
Web uygulaması, serideki yayımlanmış makalenin sayfasında gövdenin üstünde `.article-series` bölümünde seri adını, `Serinin <n>. yazısı (toplam <m> yazı)` metnini ve bütün bölümlerin numaralı listesini göstermelidir (SHALL). Listede okunan yazı `aria-current="page"` ile işaretli düz metin, ötekiler kendi sayfalarına bağlantı olmalıdır (MUST). Serisiz makalede bölüm bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-series-017 Okuyan yerini görür ve bölüm değiştirir
- **GIVEN** aynı seride sırayla yayımlanmış `A`, `B` ve `C` makaleleri vardır
- **WHEN** oturumsuz ziyaretçi `B` sayfasını açar ve `.article-series` içindeki `C` bağlantısına tıklar
- **THEN** `B` sayfasında `.article-series` içinde `Serinin 2. yazısı (toplam 3 yazı)` metni görünür
- **AND** `B` sayfasındaki liste sırasıyla `A`, `B` ve `C` başlıklarını gösterir
- **AND** `B` sayfasında `aria-current="page"` taşıyan öğe `B` başlığıdır ve bağlantı değildir
- **AND** tıklamadan sonra adres `C` makalesinin `/article/<slug>` adresi olur
- **AND** `.article-series` içinde `Serinin 3. yazısı (toplam 3 yazı)` metni görünür

#### Scenario: AC-article-series-018 Bölüm metnin üstündedir
- **GIVEN** bir seride olan yayımlanmış bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.article-series` öğesinin alt kenarı `.article-content` öğesinin üst kenarının üstünde ya da hizasındadır

#### Scenario: AC-article-series-019 Tek yazılık seri
- **GIVEN** serisinde başka yayımlanmış yazı olmayan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.article-series` içinde `Serinin 1. yazısı (toplam 1 yazı)` metni görünür

#### Scenario: AC-article-series-020 Serisiz makalede bölüm yoktur
- **GIVEN** serisiz bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** sayfada `.article-series` öğesi bulunmaz

#### Scenario: AC-article-series-021 Telefonda uzun seri adı sığar
- **GIVEN** seri adı 100 karakterlik boşluksuz bir sözcük olan bir makale vardır ve ekran 360x740 px'tir
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** sayfanın `scrollWidth` değeri 360'ı aşmaz

### Requirement: Yazarın seri adlarını listeleme
Sistem, oturumlu kullanıcının `GET /api/user/series` isteğine 200 ile `{"series": [<ad>, ...]}` döndürmelidir (SHALL). Listede yalnızca kendi silinmemiş yazılarının (taslaklar dahil) seri adları bulunmalı; her seri bir kez, en yeni yazısındaki yazımıyla ve en yeni `createdAt` önce gelecek biçimde dizilmelidir (MUST). Token yoksa ya da geçersizse 401 dönmelidir (MUST).

#### Scenario: AC-article-series-022 Kullanılan adlar tekrarsız döner
- **GIVEN** yeni bir yazar sırayla `series` değeri `İleri Go` olan bir makale, `Rust notları` olan bir taslak ve `ileri go` olan bir makale oluşturmuştur; bir de serisiz makalesi vardır
- **WHEN** yazar `GET /api/user/series` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"series": ["ileri go", "Rust notları"]}` olur

#### Scenario: AC-article-series-023 Başkasının seri adları görünmez
- **GIVEN** bir yazarın `series` değeri `Go dersleri` olan bir makalesi vardır ve yeni bir kullanıcının hiç makalesi yoktur
- **WHEN** yeni kullanıcı `GET /api/user/series` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"series": []}` olur

#### Scenario: AC-article-series-024 Silinen yazının seri adı önerilmez
- **GIVEN** yazarın `Go dersleri` serisinde tek bir makalesi vardır
- **WHEN** yazar makaleyi siler, `GET /api/user/series` çağırır, makaleyi geri alır ve listeyi yeniden okur
- **THEN** ilk cevabın gövdesi `{"series": []}` olur
- **AND** ikinci cevabın gövdesi `{"series": ["Go dersleri"]}` olur

#### Scenario: AC-article-series-025 Oturumsuz istek
- **GIVEN** istemcinin oturumu yoktur
- **WHEN** `Authorization` header'ı olmadan `GET /api/user/series` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Editor'de seri adı önerileri
Web uygulaması, `input[name="series"]` odaktayken yazarın önceki seri adlarından yazılanı içerenleri, harf farkı gözetmeden, `.series-suggestions` listesinde göstermelidir (SHALL). Alan boşsa hepsi gösterilmeli; alandakiyle birebir aynı ad ve boş liste gösterilmemelidir. Tıklanan öneri alanı doldurup listeyi kapatmalı, listede olmayan ad da kaydedilebilmelidir (MUST).

#### Scenario: AC-article-series-026 Öneriden seçme
- **GIVEN** yeni bir yazar sırayla `Go dersleri` ve `Rust notları` serilerinde birer makale yayımlamış, `/editor` sayfasında zorunlu alanları doldurmuştur
- **WHEN** `input[name="series"]` alanına tıklar, `Go dersleri` önerisine tıklar ve `Makaleyi Yayımla` butonuna basar
- **THEN** alana tıklayınca `.series-suggestions` içindeki `role="option"` öğeleri sırasıyla `Rust notları` ve `Go dersleri` olur
- **AND** öneriye tıklayınca alanın değeri `Go dersleri` olur
- **AND** öneriye tıklayınca `.series-suggestions` görünmez
- **AND** açılan makale sayfasında `Serinin 2. yazısı (toplam 2 yazı)` metni görünür

#### Scenario: AC-article-series-027 Yazdıkça daralan liste
- **GIVEN** yazarın `İleri Go` ve `Rust notları` adlı serileri vardır ve yazar `/editor` sayfasındadır
- **WHEN** `input[name="series"]` alanına önce `ileri` yazar, sonra alanı `Python` ile değiştirir
- **THEN** `ileri` yazılıyken listede yalnızca `İleri Go` önerisi görünür
- **AND** `Python` yazılıyken `.series-suggestions` görünmez
- **AND** alanın değeri `Python` olarak kalır

#### Scenario: AC-article-series-028 Serisi olmayan yazar öneri görmez
- **GIVEN** yeni bir yazar `/editor` sayfasındadır
- **WHEN** `input[name="series"]` alanına tıklar
- **THEN** `.series-suggestions` görünmez

#### Scenario: AC-article-series-029 Telefonda uzun öneri sığar
- **GIVEN** yazarın serisinin adı 100 karakterlik boşluksuz bir sözcüktür ve ekran 360x740 px'tir
- **WHEN** yazar `/editor` sayfasında `input[name="series"]` alanına tıklar
- **THEN** öneri görünür
- **AND** sayfanın `scrollWidth` değeri 360'ı aşmaz

### Requirement: Seri önerilerinin klavyeyle kullanımı
Web uygulaması, açık öneri listesinde ok tuşlarıyla bir öneriyi işaretlemeli (`aria-selected="true"`), `Enter` ile işaretli adı alana yazmalı, `Escape` ile listeyi kapatmalıdır (SHALL). Alandan `Tab` ile çıkılınca liste kapanmalıdır. Seri alanında `Enter` formu göndermemelidir (MUST NOT).

#### Scenario: AC-article-series-030 Klavyeyle seçme
- **GIVEN** yazarın `Go dersleri` adlı serisi vardır ve yazar `/editor` sayfasında zorunlu alanları doldurup seri alanına odaklanmıştır
- **WHEN** `ArrowDown` ve ardından `Enter` tuşuna basar
- **THEN** alanın değeri `Go dersleri` olur
- **AND** `.series-suggestions` görünmez
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-article-series-031 Enter yayımlamaz, Escape ve Tab kapatır
- **GIVEN** yazarın `Go dersleri` adlı serisi vardır ve yazar `/editor` sayfasında zorunlu alanları doldurup seri alanına `Go` yazmıştır
- **WHEN** hiçbir öneriyi işaretlemeden `Enter`, sonra `Escape` tuşuna basar, alana `Go d` yazar ve `Tab` tuşuna basar
- **THEN** `Enter` sonrasında adres `/editor` olarak kalır
- **AND** `Escape` sonrasında `.series-suggestions` görünmez
- **AND** `Tab` sonrasında `.series-suggestions` görünmez

### Requirement: Telefonda seri önerileri görünür kalır
Web uygulaması, 360x740 px ekranda seri alanının öneri listesi açıldığında alanı ve listeyi tamamen görünür alanın içinde tutmalıdır (SHALL). Yayımla çubuğu (`.publish-bar`) alanı ya da önerileri örtmemeli, her öneri dokunularak seçilebilmelidir (MUST).

#### Scenario: AC-article-series-032 Çubuğun hemen üstündeki alanda öneriler
- **GIVEN** yazarın üç serisi vardır, ekran 360x740 px'tir ve `/editor` sayfası `input[name="series"]` alanının alt kenarı yapışık `.publish-bar` çubuğunun üst kenarına gelecek biçimde kaydırılmıştır
- **WHEN** yazar alana tıklar
- **THEN** alan ve `.series-suggestions` listesi tamamen ekranın içindedir
- **AND** alanın orta noktasında en üstteki öğe alanın kendisidir
- **AND** üç önerinin her birinin orta noktasında en üstteki öğe o öneridir

#### Scenario: AC-article-series-033 Çubuğun arkasındaki alana odaklanma
- **GIVEN** yazarın üç serisi vardır, ekran 360x740 px'tir ve `/editor` sayfasında `input[name="series"]` alanı yapışık `.publish-bar` çubuğunun arkasında kalacak biçimde kaydırılmıştır
- **WHEN** alan tıklanmadan odaklanır
- **THEN** alanın orta noktasında en üstteki öğe alanın kendisidir
- **AND** `.series-suggestions` listesi tamamen ekranın içindedir
- **AND** üç önerinin her birinin orta noktasında en üstteki öğe o öneridir
