# my-sentences Specification

## Purpose

Giriş yapmış okuyucunun yazılarda sakladığı cümleleri tek sayfada görmesini, içlerinde aramasını ve cümleden yazıya gitmesini tanımlar.

## Requirements

### Requirement: Saklanan cümleleri listeleme
Sistem, `GET /api/user/sentences` isteğinde kullanıcının sakladığı cümleleri en son saklanan başta olacak şekilde `sentences` ve `sentencesCount` alanlarıyla döndürmelidir (SHALL). Her kayıt `text`, `savedAt` ve `article` (`slug`, `title`, `author.username`) alanlarını taşımalıdır (MUST). `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (MUST).

#### Scenario: AC-my-sentences-001 Cümleler son saklanan başta gelir
- **GIVEN** yeni bir kullanıcı sırayla `A` yazısından bir cümle, `B` yazısından bir cümle ve yine `A` yazısından başka bir cümle saklamıştır
- **WHEN** kullanıcı `GET /api/user/sentences` çağırır
- **THEN** HTTP status 200 döner
- **AND** `sentences` alanındaki `text` değerleri saklama sırasının tersidir
- **AND** `sentencesCount` alanı `3` olur
- **AND** her kayıtta cümlenin alındığı yazının `article.slug`, `article.title`, `article.author.username` değerleri ve dolu bir `savedAt` alanı vardır

#### Scenario: AC-my-sentences-002 Kaldırılan cümle listede çıkmaz
- **GIVEN** kullanıcının saklı tek cümlesi vardır
- **WHEN** cümleyi kaldırır ve `GET /api/user/sentences` çağırır
- **THEN** gövde `{"sentences": [], "sentencesCount": 0}` olur

#### Scenario: AC-my-sentences-003 Liste sayfalanır
- **GIVEN** kullanıcı sırayla üç cümle saklamıştır
- **WHEN** kullanıcı `GET /api/user/sentences?limit=1&offset=1` çağırır
- **THEN** `sentences` alanındaki tek kayıt ikinci saklanan cümledir
- **AND** `sentencesCount` alanı `3` olur

#### Scenario: AC-my-sentences-004 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `GET /api/user/sentences?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Yazı değişse de saklanan cümle listede kalır
Sistem, yazar yazıyı değiştirip saklanan cümleyi metinden çıkarsa da cümleyi saklandığı metinle listelemelidir (SHALL). `article` alanı yazının güncel başlığını ve `slug` değerini taşımalıdır (MUST).

#### Scenario: AC-my-sentences-005 Yazar cümleyi ve başlığı değiştirir
- **GIVEN** kullanıcı başka bir yazarın yazısından bir cümle saklamıştır
- **WHEN** yazar o cümleyi metinden çıkarıp başlığı değiştirir ve kullanıcı `GET /api/user/sentences` çağırır
- **THEN** kaydın `text` alanı saklanan cümledir
- **AND** `article.title` ve `article.slug` yazının yeni değerleridir

### Requirement: Silinen yazının cümlesi listede görünmez
Sistem, silinmiş bir yazıdan saklanan cümleyi `GET /api/user/sentences` cevabında ve `sentencesCount` sayısında göstermemelidir (MUST NOT). Yazı geri getirilirse cümle yeniden görünmelidir (SHALL).

#### Scenario: AC-my-sentences-006 Yazı silinir ve geri getirilir
- **GIVEN** kullanıcı başka bir yazarın yazısından bir cümle saklamıştır
- **WHEN** yazar yazıyı siler, sonra geri getirir ve kullanıcı her iki adımdan sonra `GET /api/user/sentences` çağırır
- **THEN** silmeden sonraki cevapta gövde `{"sentences": [], "sentencesCount": 0}` olur
- **AND** geri getirmeden sonraki cevapta cümle aynı `text` değeriyle döner

### Requirement: Cümle listesi yalnızca sahibinindir
`GET /api/user/sentences` token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Cevap yalnızca token sahibinin sakladığı cümleleri içermeli; yazının yazarı dahil başka hiç kimsenin cümlesi görünmemelidir (MUST NOT).

#### Scenario: AC-my-sentences-007 Yazar ve başkası cümleyi göremez
- **GIVEN** yeni bir okuyucu yeni bir yazarın yazısından bir cümle saklamıştır
- **WHEN** yazar ve yeni üçüncü bir kullanıcı `GET /api/user/sentences` çağırır
- **THEN** iki cevapta da gövde `{"sentences": [], "sentencesCount": 0}` olur

#### Scenario: AC-my-sentences-008 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/sentences` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Cümlelerin içinde arama
Sistem, `GET /api/user/sentences` isteğindeki `q` parametresini boşluklardan kelimelere ayırmalı ve yalnızca cümle metninde bütün kelimeler geçen kayıtları döndürmelidir (SHALL). Eşleşme büyük/küçük harfe bakmadan, metin parçası olarak yapılmalı; `sentencesCount` eşleşen kayıt sayısı olmalıdır (MUST).

#### Scenario: AC-my-sentences-009 Cümle metninde arama
- **GIVEN** kullanıcının bir cümlesinde küçük harfli `elma` ve `armut`, ötekinde yalnızca `elma` geçer; üçüncü cümlesinde bu kelimeler yoktur ama alındığı yazının başlığında `armut` vardır
- **WHEN** kullanıcı `GET /api/user/sentences?q=ARMUT%20ELMA` çağırır
- **THEN** `sentences` alanında yalnızca iki kelimeyi de içeren cümle döner
- **AND** `sentencesCount` alanı `1` olur

#### Scenario: AC-my-sentences-010 Özel karakterler düz metindir
- **GIVEN** kullanıcının bir cümlesinde `50%_`, ötekinde `50ab` metni geçer
- **WHEN** kullanıcı `q` değeri `50%_` olan isteği URL kodlayarak gönderir
- **THEN** `sentences` alanında yalnızca `50%_` içeren cümle döner

### Requirement: Cümle arama metninin sınırları
Sistem, `q` değerinin baştaki ve sondaki boşluklarını yok saymalı, boş kalan `q` değerini gönderilmemiş saymalıdır (SHALL). Kalan metin 100 karakterden uzunsa 422 dönmelidir (MUST). NUL karakteri içeren `q` hiçbir cümleyle eşleşmemelidir (MUST).

#### Scenario: AC-my-sentences-011 Boşluktan oluşan arama süzmez
- **GIVEN** kullanıcının iki saklı cümlesi vardır
- **WHEN** kullanıcı `GET /api/user/sentences?q=%20%20%20` çağırır
- **THEN** `sentencesCount` alanı `2` olur

#### Scenario: AC-my-sentences-012 Uzunluk sınırı ve NUL karakteri
- **GIVEN** kullanıcının saklı bir cümlesi vardır
- **WHEN** kullanıcı sırayla 101 adet `a`, 100 adet `a` ve `%00` değerli `q` ile `GET /api/user/sentences` çağırır
- **THEN** ilk cevapta HTTP status 422 ve `{"errors": {"q": ["is too long (maximum is 100 characters)"]}}` döner
- **AND** ikinci cevapta HTTP status 200 döner
- **AND** üçüncü cevapta HTTP status 200 ve `{"sentences": [], "sentencesCount": 0}` döner

### Requirement: Cümlelerim sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/sentences` adresine giden `Cümlelerim` linkini göstermelidir (SHALL). `/sentences` sayfası cümleleri son saklanan üstte, cümlenin tamamı, yazı başlığı ve yazarın adıyla göstermelidir (MUST). Cümle ve başlık yazıya giden link olmalıdır (MUST).

#### Scenario: AC-my-sentences-013 Okuma listesinden Cümlelerim'e
- **GIVEN** oturumlu kullanıcı sırayla `A` ve `B` yazılarından birer cümle saklamıştır ve `/reading-list` sayfasındadır
- **WHEN** `Cümlelerim` linkine tıklar
- **THEN** adres `/sentences` olur
- **AND** cümleler sırasıyla `B` yazısının, `A` yazısının cümlesi olarak görünür
- **AND** her cümlenin yanında alındığı yazının başlığı ve yazarın adı görünür

#### Scenario: AC-my-sentences-014 Cümleden ve başlıktan yazıya gitme
- **GIVEN** kullanıcının `A` yazısından saklı cümlesi vardır ve `/sentences` sayfasındadır
- **WHEN** cümleye tıklar, `/sentences` sayfasına döner ve `A` başlığına tıklar
- **THEN** ilk tıklamadan sonra adres `/article/<A'nın slug'ı>` olur
- **AND** ikinci tıklamadan sonra adres yine `/article/<A'nın slug'ı>` olur

### Requirement: Cümlelerim sayfasının boş ve oturumsuz hali
`/sentences` sayfası saklı cümle yoksa `.empty-feed-message` göstermelidir (SHALL). Oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST). Uzun cümle dar ekranda sayfayı yatay kaydırmamalıdır (MUST NOT).

#### Scenario: AC-my-sentences-015 Hiç saklı cümle yok
- **GIVEN** yeni bir kullanıcı hiç cümle saklamamıştır
- **WHEN** `/sentences` adresini açar
- **THEN** `.empty-feed-message` metni `Henüz saklı cümleniz yok.` olur

#### Scenario: AC-my-sentences-016 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/sentences` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-my-sentences-017 Uzun cümle telefonda taşmaz
- **GIVEN** kullanıcının 200 karakterlik boşluksuz bir saklı cümlesi vardır; ekran 360x740 px'tir
- **WHEN** `/sentences` adresini açar
- **THEN** cümlenin tamamı görünür
- **AND** sayfa yatay kaydırılamaz

### Requirement: Cümlelerim sayfasında arama
`/sentences` sayfasındaki `Cümlelerde ara` kutusuna yazılan metin, sayfa yenilenmeden listeyi süzmeli ve adreste `q` parametresinde tutulmalıdır (SHALL). Kutu boşalınca bütün cümleler dönmelidir (MUST). Eşleşme yoksa `.empty-feed-message` görünmelidir (MUST).

#### Scenario: AC-my-sentences-018 Kutuya yazınca cümleler süzülür
- **GIVEN** kullanıcının birinde `elma`, ötekinde `armut` geçen iki saklı cümlesi vardır ve `/sentences` sayfasındadır
- **WHEN** `Cümlelerde ara` kutusuna `elma` yazar
- **THEN** yalnızca `elma` geçen cümle görünür
- **AND** adresteki `q` parametresi `elma` olur
- **AND** sayfa yenilendikten sonra kutuda `elma` yazar ve yalnızca o cümle görünür
- **AND** kutu boşaltılınca iki cümle de görünür

#### Scenario: AC-my-sentences-019 Eşleşen cümle yok
- **GIVEN** kullanıcının saklı cümlesi vardır ve `/sentences` sayfasındadır
- **WHEN** `Cümlelerde ara` kutusuna hiçbir cümlede geçmeyen bir metin yazar
- **THEN** `.empty-feed-message` metni `Aramanızla eşleşen cümle yok.` olur

### Requirement: Cümlelerim sayfasında sayfalama
`/sentences` sayfası sayfa başına 20 cümle göstermeli ve sayfa numarasını adreste `page` parametresinde tutmalıdır (SHALL). Arama metni değişince ilk sayfaya dönülmelidir (MUST).

#### Scenario: AC-my-sentences-020 İkinci sayfa ve arama
- **GIVEN** kullanıcının 21 saklı cümlesi vardır, yalnızca ilk sakladığında `elma` geçer ve `/sentences` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar ve sonra `Cümlelerde ara` kutusuna `elma` yazar
- **THEN** tıklamadan sonra adres `/sentences?page=2` olur ve yalnızca ilk saklanan cümle görünür
- **AND** aramadan sonra adreste `page` parametresi bulunmaz
- **AND** aramadan sonra ilk saklanan cümle görünür
