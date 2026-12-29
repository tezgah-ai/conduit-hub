# my-notes Specification

## Purpose

Giriş yapmış kullanıcının yazılara düştüğü kendine özel notları tek sayfada görmesini, içlerinde aramasını ve nottan yazıya gitmesini tanımlar.

## Requirements

### Requirement: Kendi notlarını listeleme
Sistem, `GET /api/user/notes` isteğinde kullanıcının notlarını en son kaydedilen başta olacak şekilde `notes` ve `notesCount` alanlarıyla döndürmelidir (SHALL). Her not `body`, `updatedAt` ve `article` (`slug`, `title`, `author.username`) alanlarını taşımalıdır (MUST). `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (MUST).

#### Scenario: AC-my-notes-001 Notlar son yazılan başta gelir
- **GIVEN** yeni bir kullanıcı sırayla `A`, `B`, `C` yazılarına not düşmüştür
- **WHEN** kullanıcı `GET /api/user/notes` çağırır
- **THEN** HTTP status 200 döner
- **AND** `notes` alanındaki `article.title` değerleri sırasıyla `C`, `B`, `A` olur
- **AND** `notesCount` alanı `3` olur
- **AND** her notun `body` alanı o yazıya düşülen metindir
- **AND** her notta `article.slug`, `article.author.username` ve `updatedAt` alanları doludur

#### Scenario: AC-my-notes-002 Düzeltilen not başa geçer
- **GIVEN** kullanıcı sırayla `A` ve `B` yazılarına not düşmüştür
- **WHEN** `A` yazısındaki notunu değiştirip kaydeder ve `GET /api/user/notes` çağırır
- **THEN** `notes` alanındaki `article.title` değerleri sırasıyla `A`, `B` olur
- **AND** ilk notun `body` alanı yeni metindir

#### Scenario: AC-my-notes-003 Silinen not listede çıkmaz
- **GIVEN** kullanıcının yalnızca bir yazıda notu vardır
- **WHEN** notu siler ve `GET /api/user/notes` çağırır
- **THEN** gövde `{"notes": [], "notesCount": 0}` olur

#### Scenario: AC-my-notes-004 Liste sayfalanır
- **GIVEN** kullanıcı sırayla `A`, `B`, `C` yazılarına not düşmüştür
- **WHEN** kullanıcı `GET /api/user/notes?limit=1&offset=1` çağırır
- **THEN** `notes` alanındaki tek notun `article.title` değeri `B` olur
- **AND** `notesCount` alanı `3` olur

#### Scenario: AC-my-notes-005 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `GET /api/user/notes?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Not listesi yalnızca sahibinindir
`GET /api/user/notes` token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Cevap yalnızca token sahibinin notlarını içermeli; yazının yazarı dahil başka hiç kimsenin notu görünmemelidir (MUST NOT).

#### Scenario: AC-my-notes-006 Yazar ve başkası notu göremez
- **GIVEN** yeni bir okuyucu yeni bir yazarın yazısına not düşmüştür
- **WHEN** yazar ve yeni üçüncü bir kullanıcı `GET /api/user/notes` çağırır
- **THEN** iki cevapta da gövde `{"notes": [], "notesCount": 0}` olur

#### Scenario: AC-my-notes-007 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/notes` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Silinen yazının notu listede görünmez
Sistem, silinmiş bir yazıya ait notu `GET /api/user/notes` cevabında ve `notesCount` sayısında göstermemelidir (MUST NOT). Yazı geri getirilirse not yeniden görünmelidir (SHALL).

#### Scenario: AC-my-notes-008 Yazı silinir ve geri getirilir
- **GIVEN** kullanıcı başka bir yazarın yazısına not düşmüştür
- **WHEN** yazar yazıyı siler, sonra geri getirir ve kullanıcı her iki adımdan sonra `GET /api/user/notes` çağırır
- **THEN** silmeden sonraki cevapta gövde `{"notes": [], "notesCount": 0}` olur
- **AND** geri getirmeden sonraki cevapta not aynı `body` metniyle döner

### Requirement: Notların içinde arama
Sistem, `GET /api/user/notes` isteğindeki `q` parametresini boşluklardan kelimelere ayırmalı ve yalnızca not metninde bütün kelimeler geçen notları döndürmelidir (SHALL). Eşleşme büyük/küçük harfe bakmadan, metin parçası olarak yapılmalı; `notesCount` eşleşen not sayısı olmalıdır (MUST).

#### Scenario: AC-my-notes-009 Not metninde arama
- **GIVEN** kullanıcının `A` yazısındaki notunda küçük harfli `elma` ve `armut`, `B` yazısındaki notunda yalnızca `elma` vardır; `C` yazısının yalnızca başlığında `armut` geçer ve notunda bu iki kelime yoktur
- **WHEN** kullanıcı `GET /api/user/notes?q=ARMUT%20ELMA` çağırır
- **THEN** `notes` alanında yalnızca `A` yazısının notu döner
- **AND** `notesCount` alanı `1` olur

#### Scenario: AC-my-notes-010 Özel karakterler düz metindir
- **GIVEN** kullanıcının bir notunda `50%_`, öteki notunda `50ab` metni vardır
- **WHEN** kullanıcı `q` değeri `50%_` olan isteği URL kodlayarak gönderir
- **THEN** `notes` alanında yalnızca `50%_` içeren not döner

### Requirement: Not arama metninin sınırları
Sistem, `q` değerinin baştaki ve sondaki boşluklarını yok saymalı, boş kalan `q` değerini gönderilmemiş saymalıdır (SHALL). Kalan metin 100 karakterden uzunsa 422 dönmelidir (MUST). NUL karakteri içeren `q` hiçbir notla eşleşmemelidir (MUST).

#### Scenario: AC-my-notes-011 Boşluktan oluşan arama süzmez
- **GIVEN** kullanıcının iki notu vardır
- **WHEN** kullanıcı `GET /api/user/notes?q=%20%20%20` çağırır
- **THEN** `notesCount` alanı `2` olur

#### Scenario: AC-my-notes-012 Uzunluk sınırı ve NUL karakteri
- **GIVEN** kullanıcının bir notu vardır
- **WHEN** kullanıcı sırayla 101 adet `a`, 100 adet `a` ve `%00` değerli `q` ile `GET /api/user/notes` çağırır
- **THEN** ilk cevapta HTTP status 422 ve `{"errors": {"q": ["is too long (maximum is 100 characters)"]}}` döner
- **AND** ikinci cevapta HTTP status 200 döner
- **AND** üçüncü cevapta HTTP status 200 ve `{"notes": [], "notesCount": 0}` döner

### Requirement: Notlarım sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/notes` adresine giden `Notlarım` linkini göstermelidir (SHALL). `/notes` sayfası notları son kaydedilen üstte, yazı başlığı linki, yazarın adı ve notun tamamıyla göstermelidir (MUST). Not yoksa `.empty-feed-message` görünmeli, oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-my-notes-013 Okuma listesinden Notlarım'a
- **GIVEN** oturumlu kullanıcı sırayla `A` ve `B` yazılarına not düşmüştür ve `/reading-list` sayfasındadır
- **WHEN** `Notlarım` linkine tıklar
- **THEN** adres `/notes` olur
- **AND** başlık linkleri sırasıyla `B`, `A` olur
- **AND** her başlığın yanında yazarın adı ve o yazıdaki not metni görünür

#### Scenario: AC-my-notes-014 Nottan yazıya gitme
- **GIVEN** kullanıcının `A` yazısında notu vardır ve `/notes` sayfasındadır
- **WHEN** `A` başlık linkine tıklar
- **THEN** adres `/article/<A'nın slug'ı>` olur

#### Scenario: AC-my-notes-015 Hiç not yok
- **GIVEN** yeni bir kullanıcı hiçbir yazıya not düşmemiştir
- **WHEN** `/notes` adresini açar
- **THEN** `.empty-feed-message` metni `Henüz notunuz yok.` olur

#### Scenario: AC-my-notes-016 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/notes` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-my-notes-017 Uzun ve çok satırlı not telefonda taşmaz
- **GIVEN** kullanıcının notu iki satırdır ve ikinci satır 200 karakterlik boşluksuz bir metindir; ekran 360x740 px'tir
- **WHEN** `/notes` adresini açar
- **THEN** notun iki satırı ayrı satırlarda ve tamamı görünür
- **AND** sayfa yatay kaydırılamaz

### Requirement: Notlarım sayfasında arama
`/notes` sayfasındaki `Notlarda ara` kutusuna yazılan metin, sayfa yenilenmeden listeyi süzmeli ve adreste `q` parametresinde tutulmalıdır (SHALL). Kutu boşalınca bütün notlar dönmelidir (MUST). Eşleşme yoksa `.empty-feed-message` görünmelidir (MUST).

#### Scenario: AC-my-notes-018 Kutuya yazınca notlar süzülür
- **GIVEN** kullanıcının `A` notunda `elma`, `B` notunda `armut` vardır ve `/notes` sayfasındadır
- **WHEN** `Notlarda ara` kutusuna `elma` yazar
- **THEN** yalnızca `A` başlık linki görünür
- **AND** adresteki `q` parametresi `elma` olur
- **AND** sayfa yenilendikten sonra kutuda `elma` yazar ve yalnızca `A` görünür
- **AND** kutu boşaltılınca `A` ve `B` görünür

#### Scenario: AC-my-notes-019 Eşleşen not yok
- **GIVEN** kullanıcının notu vardır ve `/notes` sayfasındadır
- **WHEN** `Notlarda ara` kutusuna hiçbir notta geçmeyen bir metin yazar
- **THEN** `.empty-feed-message` metni `Aramanızla eşleşen not yok.` olur

### Requirement: Notlarım sayfasında sayfalama
`/notes` sayfası sayfa başına 20 not göstermeli ve sayfa numarasını adreste `page` parametresinde tutmalıdır (SHALL). Arama metni değişince ilk sayfaya dönülmelidir (MUST).

#### Scenario: AC-my-notes-020 İkinci sayfa ve arama
- **GIVEN** kullanıcının 21 notu vardır, yalnızca ilk yazdığında `elma` geçer ve `/notes` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar ve sonra `Notlarda ara` kutusuna `elma` yazar
- **THEN** tıklamadan sonra adres `/notes?page=2` olur ve yalnızca ilk not görünür
- **AND** aramadan sonra adreste `page` parametresi bulunmaz
- **AND** aramadan sonra ilk not görünür
