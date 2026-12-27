## MODIFIED Requirements

### Requirement: Makale sayfasından yorum ekleme
Web uygulaması, oturumlu kullanıcıya `textarea[placeholder="Yorum yazın..."]` alanı ve `Yorum Gönder` butonu içeren `.comment-form` formunu sunmalı, eklenen yorumu sayfayı yenilemeden göstermeli ve alanı boşaltmalıdır (SHALL). API yorumu reddederse hata `.error-messages` listesinde Türkçe gösterilmelidir (MUST). Yorumları kapalı makalede form sunulmaz.

#### Scenario: AC-comments-021 Yorum ekleme
- **GIVEN** giriş yapmış kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `Harika yazı` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.card:not(.comment-form) .card-block` sayfa yenilenmeden `Harika yazı` metnini gösterir
- **AND** yorum alanı boşalır
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunur

#### Scenario: AC-comments-022 Boş yorum gönderme
- **GIVEN** giriş yapmış kullanıcı yorumu olmayan bir makalenin sayfasındadır
- **WHEN** yorum alanını boş bırakıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** sayfada `.card:not(.comment-form)` öğesi bulunmaz

### Requirement: Oturumsuz ziyaretçiye yorum formu yerine linkler
Web uygulaması, oturumsuz ziyaretçiye yorum formu yerine `/login` ve `/register` adreslerine giden linkleri göstermelidir (SHALL). Yorumları kapalı makalede bu linkler gösterilmez.

#### Scenario: AC-comments-025 Giriş ve kayıt linkleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** sayfada `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** `.article-page` içinde `href` değeri `/login` olan bir link vardır
- **AND** `.article-page` içinde `href` değeri `/register` olan bir link vardır

### Requirement: Makale sayfasından yorum düzenleme
Web uygulaması `Düzenle` düğmesini yalnızca yorum sahibine göstermeli, düğme kartta metni `textarea` içinde `Kaydet` ve `Vazgeç` düğmeleriyle açmalıdır (SHALL). `Kaydet` sayfa yenilenmeden kaydetmeli, `Vazgeç` istek göndermeden vazgeçmelidir (MUST). API reddederse hata `.error-messages` listesinde Türkçe gösterilmeli ve düzenleme açık kalmalıdır (MUST).

#### Scenario: AC-comments-039 Edit düğmesi yalnızca sahibindedir
- **GIVEN** bir makalede bir kullanıcının yorumu vardır ve makale yazarı başka bir kullanıcıdır
- **WHEN** yorum sahibi, makale yazarı ve oturumsuz ziyaretçi makale sayfasını ayrı ayrı açar
- **THEN** yorum sahibi yorum kartında `Düzenle` düğmesini görür
- **AND** makale yazarının gördüğü yorum kartında `Düzenle` düğmesi bulunmaz
- **AND** ziyaretçinin gördüğü yorum kartında `Düzenle` düğmesi bulunmaz

#### Scenario: AC-comments-040 Yerinde düzenleyip kaydetme
- **GIVEN** yorum sahibi makale sayfasındadır
- **WHEN** `Düzenle` düğmesine basar, yorum kartındaki `textarea` metnini `düzeltilmiş metin` yapıp `Kaydet` düğmesine basar
- **THEN** `.card:not(.comment-form) .card-block` sayfa yenilenmeden `düzeltilmiş metin` gösterir
- **AND** yorum kartında `textarea` kalmaz
- **AND** yorum kartında `Düzenlendi` yazısı görünür
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri `düzeltilmiş metin` olur

#### Scenario: AC-comments-041 Vazgeçme
- **GIVEN** yorum sahibi `Düzenle` düğmesine basmıştır ve yorum kartındaki `textarea` yorumun mevcut metnini gösterir
- **WHEN** metni değiştirip `Vazgeç` düğmesine basar
- **THEN** yorum kartı eski metni gösterir
- **AND** yorum kartında `Düzenlendi` yazısı bulunmaz
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir

#### Scenario: AC-comments-042 Boş metni kaydetme
- **GIVEN** yorum sahibi yorumunu düzenlemeye açmıştır
- **WHEN** `textarea` alanını boşaltıp `Kaydet` düğmesine basar
- **THEN** `.error-messages` listesinde `Metin boş bırakılamaz` görünür
- **AND** yorum kartında `textarea` ile `Kaydet` ve `Vazgeç` düğmeleri durur
- **AND** `GET /api/articles/:slug/comments` cevabında yorumun `body` değeri eskisidir

### Requirement: Düzenlenmiş yorum işareti
Web uygulaması, `editedAt` değeri `null` olmayan yorumun kartında herkese `Düzenlendi` yazısını göstermeli, `editedAt` değeri `null` olan yorumda göstermemelidir (SHALL).

#### Scenario: AC-comments-043 Ziyaretçi Edited yazısını görür
- **GIVEN** bir makalede biri düzenlenmiş, biri hiç düzenlenmemiş iki yorum vardır
- **WHEN** oturumsuz ziyaretçi makale sayfasını açar
- **THEN** düzenlenmiş yorumun kartında `Düzenlendi` yazısı görünür
- **AND** öteki yorumun kartında `Düzenlendi` yazısı bulunmaz

### Requirement: Makale sayfasından yorumları kapatma
Web uygulaması, yayımlanmış makalenin sayfasında yalnızca yazarına, yorumlar açıkken `Yorumları Kapat`, kapalıyken `Yorumları Aç` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST).

#### Scenario: AC-comments-058 Yazar yorumları sayfadan kapatır
- **GIVEN** yazar yorumlara açık makalesinin sayfasındadır
- **WHEN** `Yorumları Kapat` düğmesine basar
- **THEN** sayfada yenilenmeden `Yorumlar kapalı` metni görünür
- **AND** `textarea[placeholder="Yorum yazın..."]` alanı kalkar
- **AND** `Yorumları Kapat` yerine `Yorumları Aç` düğmesi görünür
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `true` olur

#### Scenario: AC-comments-059 Yazar yorumları sayfadan açar
- **GIVEN** yazar yorumları kapalı makalesinin sayfasındadır
- **WHEN** `Yorumları Aç` düğmesine basar
- **THEN** `textarea[placeholder="Yorum yazın..."]` alanı sayfa yenilenmeden görünür
- **AND** `Yorumlar kapalı` metni kalkar
- **AND** `GET /api/articles/:slug` cevabında `article.commentsClosed` alanı `false` olur

#### Scenario: AC-comments-060 Başkası düğmeyi görmez
- **GIVEN** yorumlara açık bir makale vardır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Yorumları Kapat` düğmesi bulunmaz
- **AND** sayfada `Yorumları Aç` düğmesi bulunmaz

### Requirement: Kapalı makalenin sayfası
Web uygulaması, yorumları kapalı makalenin sayfasında ziyaretçiye ve oturumlu kullanıcıya yorum formu ve giriş linkleri yerine `Yorumlar kapalı` metnini göstermeli, mevcut yorumları listelemeye devam etmelidir (SHALL).

#### Scenario: AC-comments-061 Kapalı makaleyi okuma
- **GIVEN** bir yorumu olan makale yorumlara kapatılmıştır
- **WHEN** oturumsuz ziyaretçi ve yazar olmayan bir kullanıcı makale sayfasını ayrı ayrı açar
- **THEN** sayfada `Yorumlar kapalı` metni görünür
- **AND** `textarea[placeholder="Yorum yazın..."]` alanı bulunmaz
- **AND** `.article-page` içinde yorum eklemek için `/login` ya da `/register` linki gösteren paragraf bulunmaz
- **AND** `.card:not(.comment-form) .card-block` mevcut yorumun metnini gösterir

#### Scenario: AC-comments-062 Sayfa açıkken kapatılan makaleye yorum
- **GIVEN** bir kullanıcı makale sayfasındayken yazar yorumları kapatmıştır
- **WHEN** kullanıcı yorum alanına `geç kaldım` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Yorumlar kapalı` görünür
- **AND** yorum alanında `geç kaldım` metni durur
- **AND** `GET /api/articles/:slug/comments` cevabında bu yorum bulunmaz
