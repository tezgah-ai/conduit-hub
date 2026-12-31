# saved-searches Specification

## Purpose

Giriş yapmış kullanıcının ana sayfadaki aramasını seçimleriyle birlikte adlandırıp kendine özel olarak kaydetmesini, açmasını ve yönetmesini tanımlar.

## Requirements

### Requirement: Arama kaydetme ve kayıtlı aramaları görme
Sistem, `POST /api/user/saved-searches` isteğindeki `savedSearch` nesnesinin `name`, `q`, `period` ve `sort` değerlerini kaydedip 201 ile `savedSearch` döndürmeli, `GET /api/user/saved-searches` isteğinde kullanıcının aramalarını `savedSearches` alanında ilk kaydedilen başta vermelidir (SHALL). `name` ve `q` kenar boşlukları atılarak saklanmalı, gönderilmeyen `period` ve `sort` `null` olmalıdır (MUST).

#### Scenario: AC-saved-searches-001 Aramayı süzgeçleriyle kaydetme
- **GIVEN** yeni bir kullanıcının kayıtlı araması yoktur
- **WHEN** istemci `POST /api/user/saved-searches` isteğini `{"savedSearch": {"name": "  Go yazıları  ", "q": "  golang  ", "period": "week", "sort": "favorites"}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `savedSearch.name` alanı `Go yazıları` olur
- **AND** `savedSearch.q` alanı `golang` olur
- **AND** `savedSearch.period` alanı `week`, `savedSearch.sort` alanı `favorites` olur
- **AND** `savedSearch.id` alanı bir tam sayıdır

#### Scenario: AC-saved-searches-002 Kayıt sırasıyla listeleme
- **GIVEN** yeni bir kullanıcı sırayla `B` adlı (süzgeçli) ve `A` adlı (`period` ve `sort` gönderilmeden) iki arama kaydetmiştir
- **WHEN** kullanıcı `GET /api/user/saved-searches` çağırır
- **THEN** HTTP status 200 döner
- **AND** `savedSearches` alanındaki adlar sırasıyla `B`, `A` olur
- **AND** `A` öğesinin `period` ve `sort` alanları `null` olur

### Requirement: Kayıtlı arama alanlarının sınırları
Sistem, geçersiz alanlı kaydetme isteğine 422 dönmeli ve bir şey kaydetmemelidir (SHALL). `name` 1-50 karakter, `q` 1-100 karakter olmalıdır (MUST). `period` `week`, `month`, `year` ya da `null`, `sort` `favorites` ya da `null` olmalıdır (MUST). Ad hataları `searchName` alanında bildirilmelidir (MUST).

#### Scenario: AC-saved-searches-003 Geçersiz alanlar
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı, öteki alanları geçerli olan ve sırasıyla `name` değeri yalnızca boşluk, `name` değeri 51 karakter, `q` değeri yalnızca boşluk, `q` değeri 101 karakter, `period` değeri `abc`, `sort` değeri `5` olan altı kaydetme isteği gönderir
- **THEN** altı cevapta da HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"searchName": ["can't be blank"]}}`, `{"errors": {"searchName": ["is too long (maximum is 50 characters)"]}}`, `{"errors": {"q": ["can't be blank"]}}`, `{"errors": {"q": ["is too long (maximum is 100 characters)"]}}`, `{"errors": {"period": ["is invalid"]}}` ve `{"errors": {"sort": ["is invalid"]}}` olur
- **AND** `GET /api/user/saved-searches` cevabında `savedSearches` alanı `[]` olur

### Requirement: Ad tekliği ve on arama sınırı
Bir kullanıcının kayıtlı arama adları büyük/küçük harf dışında da birbirinden farklı olmalıdır (MUST); harf eşlemesi Türkçedir (`İ`-`i`, `I`-`ı`). Sistem, bir kullanıcının en çok 10 aramasını saklamalı ve on birinci kaydetme isteğine 422 dönmelidir (SHALL).

#### Scenario: AC-saved-searches-004 Aynı ad ikinci kez kullanılamaz
- **GIVEN** kullanıcının `İş` adlı bir kayıtlı araması vardır
- **WHEN** kullanıcı `iş` adıyla bir arama daha kaydetmek ister
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"searchName": ["has already been taken"]}}` olur
- **AND** başka bir kullanıcının `İş` adıyla kaydetme isteği HTTP status 201 döner

#### Scenario: AC-saved-searches-005 En çok on arama
- **GIVEN** kullanıcının 10 kayıtlı araması vardır
- **WHEN** kullanıcı yeni adlı bir arama daha kaydetmek ister
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"savedSearches": ["limit reached"]}}` olur
- **AND** `savedSearches` alanında 10 öğe bulunmaya devam eder
- **AND** bir arama silindikten sonra aynı kaydetme isteği HTTP status 201 döner

### Requirement: Kayıtlı aramanın adını değiştirme ve silme
Sistem, `PUT /api/user/saved-searches/:id` isteğinde yalnızca `savedSearch.name` değerini kaydetmedeki ad kurallarıyla değiştirip 200 ve `savedSearch`, `DELETE /api/user/saved-searches/:id` isteğinde aramayı silip 204 döndürmelidir (SHALL).

#### Scenario: AC-saved-searches-006 Ad değiştirme
- **GIVEN** kullanıcının `q` değeri `golang`, `period` değeri `week` olan `Go` adlı araması vardır
- **WHEN** kullanıcı `{"savedSearch": {"name": "Gopher", "q": "rust"}}` gövdesiyle adı değiştirir
- **THEN** HTTP status 200 döner
- **AND** `savedSearch.name` alanı `Gopher` olur
- **AND** `savedSearch.q` alanı `golang`, `savedSearch.period` alanı `week` olarak kalır

#### Scenario: AC-saved-searches-007 Var olan ada ya da boş ada değiştirilemez
- **GIVEN** kullanıcının `Tatil` ve `İş` adlı kayıtlı aramaları vardır
- **WHEN** kullanıcı `İş` aramasının adını önce `tatil`, sonra yalnızca boşluk, sonra `İŞ` yapmak ister
- **THEN** ilk iki cevapta HTTP status 422 döner
- **AND** ilk iki gövde sırasıyla `{"errors": {"searchName": ["has already been taken"]}}` ve `{"errors": {"searchName": ["can't be blank"]}}` olur
- **AND** üçüncü cevapta HTTP status 200 döner

#### Scenario: AC-saved-searches-008 Silme
- **GIVEN** kullanıcının `Tatil` ve `İş` adlı kayıtlı aramaları vardır
- **WHEN** kullanıcı `Tatil` aramasını siler
- **THEN** HTTP status 204 döner
- **AND** `savedSearches` alanında yalnızca `İş` bulunur
- **AND** aynı `DELETE` isteği yinelenince HTTP status 404 ve `{"errors": {"savedSearch": ["not found"]}}` döner

### Requirement: Kayıtlı aramalar yalnızca sahibinindir
Kayıtlı arama istekleri token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Başkasının aramasına yapılan istek, olmayan arama gibi 404 almalı ve aramayı değiştirmemelidir (MUST). Hiçbir cevap başka bir kullanıcının kayıtlı aramalarını göstermemelidir (MUST NOT).

#### Scenario: AC-saved-searches-009 Başkasının araması
- **GIVEN** birinci kullanıcının `Tatil` adlı bir kayıtlı araması vardır
- **WHEN** ikinci kullanıcı bu aramanın adını değiştirmek ve aramayı silmek ister
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki gövde de `{"errors": {"savedSearch": ["not found"]}}` olur
- **AND** ikinci kullanıcının `savedSearches` alanı `[]` olur
- **AND** birinci kullanıcının araması `Tatil` adıyla durur

#### Scenario: AC-saved-searches-010 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET` ve `POST /api/user/saved-searches` ile `PUT` ve `DELETE /api/user/saved-searches/1` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** dört cevapta da HTTP status 401 döner
- **AND** dört gövde de `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Kayıtlı aramaları dışa aktarma
`GET /api/user/export` cevabı, en üst düzeydeki `savedSearches` alanında kullanıcının kayıtlı aramalarını ilk kaydedilen başta `{name, q, period, sort, notify}` öğeleri olarak içermelidir (SHALL). Başkalarının aramaları bulunmamalıdır (MUST NOT).

#### Scenario: AC-saved-searches-011 Kayıtlı aramalar dosyada bulunur
- **GIVEN** yeni `ali` kullanıcısı sırayla `B` (`q` `golang`, `period` `week`, `sort` `favorites`) ve `A` (`q` `rust`) aramalarını kaydetmiş, yeni `veli` kullanıcısının araması yoktur
- **WHEN** ikisi de `GET /api/user/export` çağırır
- **THEN** `ali` cevabındaki `savedSearches` alanı `[{"name": "B", "q": "golang", "period": "week", "sort": "favorites", "notify": false}, {"name": "A", "q": "rust", "period": null, "sort": null, "notify": false}]` olur
- **AND** `veli` cevabındaki `savedSearches` alanı `[]` olur

### Requirement: Ana sayfadan aramayı kaydetme
Web uygulaması, `/` sayfasında arama metni varken oturumlu kullanıcıya `Aramayı Kaydet` düğmesi göstermelidir (SHALL). Düğme `Arama adı` alanını `Kaydet` ve `Vazgeç` düğmeleriyle açmalı, `Kaydet` görünen aramayı seçimleriyle saklamalıdır (MUST). Başarısız istekte form açık kalmalı ve hata görünmelidir (MUST). Oturumsuz ziyaretçiye düğme gösterilmemelidir (MUST NOT).

#### Scenario: AC-saved-searches-012 Görünen aramayı kaydetme
- **GIVEN** oturumlu kullanıcı `/?q=<u>&period=week&sort=favorites` sayfasındadır
- **WHEN** `Aramayı Kaydet` düğmesine basar, `Arama adı` alanına `Haftanın iyileri` yazıp `Kaydet` düğmesine basar
- **THEN** `.saved-searches` içinde `Haftanın iyileri` metinli bir link görünür
- **AND** adres değişmez
- **AND** kullanıcının `GET /api/user/saved-searches` cevabındaki öğenin `q`, `period` ve `sort` değerleri `<u>`, `week` ve `favorites` olur

#### Scenario: AC-saved-searches-013 Düğme yalnızca oturumlu aramada görünür
- **GIVEN** kayıtlı araması olmayan oturumlu kullanıcı `/` sayfasındadır, sayfada `Aramayı Kaydet` düğmesi ve `.saved-searches` yoktur
- **WHEN** arama kutusuna `<u>` yazar
- **THEN** `Aramayı Kaydet` düğmesi görünür
- **AND** aynı `/?q=<u>` adresini açan oturumsuz ziyaretçinin sayfasında `Aramayı Kaydet` düğmesi bulunmaz

#### Scenario: AC-saved-searches-014 Kaydedilemeyen arama
- **GIVEN** 10 kayıtlı araması olan kullanıcı `/?q=<u>` sayfasında `Arama adı` formunu açmıştır
- **WHEN** sırayla boş adla, kayıtlı bir aramanın adıyla ve yeni bir adla `Kaydet` düğmesine basar
- **THEN** ilk basışta `Arama adı boş bırakılamaz` metni görünür
- **AND** ikinci basışta `Arama adı zaten kullanılıyor` metni görünür
- **AND** üçüncü basışta `En fazla 10 arama kaydedebilirsiniz` metni görünür
- **AND** `Arama adı` alanı açık kalır

### Requirement: Kayıtlı aramayı tek tıkla açma
Web uygulaması, kayıtlı araması olan oturumlu kullanıcıya `/` sayfasında arama kutusunun altında `.saved-searches` bölümünü göstermeli, her aramayı adıyla bir link olarak ilk kaydedilen başta sunmalıdır (SHALL). Linke tıklamak aramayı kayıtlı `q`, `period` ve `sort` değerleriyle ilk sayfadan açmalıdır (MUST).

#### Scenario: AC-saved-searches-015 Tek tıkla açma
- **GIVEN** başlığında benzersiz `u` kelimesi olan bir makale vardır ve `q` `<u>`, `period` `week`, `sort` `favorites` olan `Go` aramasını kaydetmiş kullanıcı `/` sayfasındadır
- **WHEN** `.saved-searches` içindeki `Go` linkine tıklar
- **THEN** adres `/?q=<u>&period=week&sort=favorites` olur
- **AND** `input[name="q"]` kutusunun değeri `<u>` olur
- **AND** `select[name="period"]` kutusunda `Son bir hafta`, `select[name="sort"]` kutusunda `En çok beğenilen` seçili görünür
- **AND** sayfada o makalenin kartı görünür

### Requirement: Ana sayfada kayıtlı aramaları yönetme
`.saved-searches` bölümündeki `Düzenle` düğmesi, her aramanın yanında `Adını Değiştir` ve `Sil` düğmelerini göstermelidir (SHALL). `Adını Değiştir`, `Arama adı` alanını `Kaydet` ve `Vazgeç` ile açmalıdır (MUST). Başarısız istekte liste değişmemeli ve hata görünmelidir (MUST).

#### Scenario: AC-saved-searches-016 Sayfadan ad değiştirme
- **GIVEN** `Go` adlı araması olan kullanıcı `/` sayfasındadır
- **WHEN** `Düzenle`, ardından `Adını Değiştir` düğmesine basar, `Arama adı` alanına `Gopher` yazıp `Kaydet` düğmesine basar
- **THEN** `.saved-searches` içinde `Gopher` linki görünür
- **AND** sayfa yenilendikten sonra da `Gopher` linki görünür
- **AND** `Go` adlı link bulunmaz

#### Scenario: AC-saved-searches-017 Sayfadan silme
- **GIVEN** yalnızca `Go` adlı araması olan kullanıcı `/` sayfasındadır
- **WHEN** `Düzenle`, ardından `Sil` düğmesine basar
- **THEN** sayfada `.saved-searches` bulunmaz
- **AND** kullanıcının `GET /api/user/saved-searches` cevabında `savedSearches` alanı `[]` olur

#### Scenario: AC-saved-searches-018 Silme isteği başarısız olur
- **GIVEN** `Go` adlı araması olan kullanıcı `/` sayfasındadır ve silme isteği 500 döner
- **WHEN** `Düzenle`, ardından `Sil` düğmesine basar
- **THEN** `İstek tamamlanamadı` metni görünür
- **AND** `Go` linki görünmeye devam eder

#### Scenario: AC-saved-searches-019 Telefonda uzun adlar
- **GIVEN** her biri 50 karakterlik boşluksuz adlı 10 araması olan kullanıcı `/` sayfasını 360x740 px görünümde açmıştır
- **WHEN** `Düzenle` düğmesine basar
- **THEN** sayfada yatay kaydırma oluşmaz
- **AND** ilk aramanın `Adını Değiştir` ve `Sil` düğmeleri görünüm alanının genişliği içindedir
