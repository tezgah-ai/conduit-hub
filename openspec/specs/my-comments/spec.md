# my-comments Specification

## Purpose

Giriş yapmış kullanıcının kendi yazdığı yorumları tek sayfada görmesini ve listeden makale sayfasındaki o yoruma gitmesini tanımlar.

## Requirements

### Requirement: Kendi yorumlarını listeleme
Sistem, `GET /api/user/comments` isteğinde kullanıcının yorum ve cevaplarını en son yazılan başta olacak şekilde `comments` ve `commentsCount` alanlarıyla döndürmelidir (SHALL). Her kayıt `id`, `body`, `createdAt`, `hidden` ve `article` (`slug`, `title`, `author.username`) alanlarını taşımalıdır (MUST). `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (MUST).

#### Scenario: AC-my-comments-001 Yorum ve cevaplar son yazılan başta gelir
- **GIVEN** yeni bir kullanıcı sırayla `A` yazısına yorum, `B` yazısındaki bir yoruma cevap ve `C` yazısına yorum yazmıştır
- **WHEN** kullanıcı `GET /api/user/comments` çağırır
- **THEN** HTTP status 200 döner
- **AND** `comments` alanındaki `article.title` değerleri sırasıyla `C`, `B`, `A` olur
- **AND** `commentsCount` alanı `3` olur
- **AND** her kaydın `id` ve `body` değerleri yorum yazılırken dönen değerlerdir
- **AND** her kayıtta `createdAt`, `article.slug` ve `article.author.username` alanları doludur
- **AND** her kayıtta `hidden` alanı `false` olur

#### Scenario: AC-my-comments-002 Düzenleme sırayı değiştirmez
- **GIVEN** kullanıcı sırayla `A` ve `B` yazılarına yorum yazmıştır
- **WHEN** `A` yazısındaki yorumunu düzenler ve `GET /api/user/comments` çağırır
- **THEN** `comments` alanındaki `article.title` değerleri sırasıyla `B`, `A` olur
- **AND** ikinci kaydın `body` alanı yeni metindir

#### Scenario: AC-my-comments-003 Silinen yorum listede çıkmaz
- **GIVEN** kullanıcı başka bir yazarın yazısına iki yorum yazmıştır
- **WHEN** yorumlardan birini kullanıcı, ötekini yazar siler ve kullanıcı `GET /api/user/comments` çağırır
- **THEN** gövde `{"comments": [], "commentsCount": 0}` olur

#### Scenario: AC-my-comments-004 Gizlenen yorum sahibinin listesinde kalır
- **GIVEN** kullanıcı başka bir yazarın yazısına yorum yazmıştır ve yazar yorumu gizlemiştir
- **WHEN** kullanıcı `GET /api/user/comments` çağırır
- **THEN** yorum aynı `body` değeriyle döner
- **AND** kaydın `hidden` alanı `true` olur

#### Scenario: AC-my-comments-005 Liste sayfalanır
- **GIVEN** kullanıcı sırayla `A`, `B`, `C` yazılarına yorum yazmıştır
- **WHEN** kullanıcı `GET /api/user/comments?limit=1&offset=1` çağırır
- **THEN** `comments` alanındaki tek kaydın `article.title` değeri `B` olur
- **AND** `commentsCount` alanı `3` olur

#### Scenario: AC-my-comments-006 Geçersiz limit ve offset
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `GET /api/user/comments?limit=-1&offset=abc` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"limit": ["is invalid"], "offset": ["is invalid"]}}` olur

### Requirement: Yorum listesi yalnızca sahibinindir
`GET /api/user/comments` token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Cevap yalnızca token sahibinin yazdığı yorumları içermeli; yazının yazarı dahil başka hiç kimsenin listesinde bu yorumlar görünmemelidir (MUST NOT).

#### Scenario: AC-my-comments-007 Yazar ve başkası listede göremez
- **GIVEN** yeni bir okuyucu yeni bir yazarın yazısına yorum yazmıştır
- **WHEN** yazar ve yeni üçüncü bir kullanıcı `GET /api/user/comments` çağırır
- **THEN** iki cevapta da gövde `{"comments": [], "commentsCount": 0}` olur

#### Scenario: AC-my-comments-008 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/comments` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Silinen yazıdaki yorum listede görünmez
Sistem, silinmiş bir yazıdaki yorumu `GET /api/user/comments` cevabında ve `commentsCount` sayısında göstermemelidir (MUST NOT). Yazı geri getirilirse yorum yeniden görünmelidir (SHALL).

#### Scenario: AC-my-comments-009 Yazı silinir ve geri getirilir
- **GIVEN** kullanıcı başka bir yazarın yazısına yorum yazmıştır
- **WHEN** yazar yazıyı siler, sonra geri getirir ve kullanıcı her iki adımdan sonra `GET /api/user/comments` çağırır
- **THEN** silmeden sonraki cevapta gövde `{"comments": [], "commentsCount": 0}` olur
- **AND** geri getirmeden sonraki cevapta yorum aynı `body` metniyle döner

### Requirement: Yorumlarım sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/comments` adresine giden `Yorumlarım` linkini göstermelidir (SHALL). `/comments` sayfası yorumları son yazılan üstte; yazı başlığı, yazarın adı, yorum tarihi, yorumun tamamı ve `Yoruma git` linkiyle göstermelidir (MUST). Gizlenmiş yorumun satırında `Gizli` yazmalıdır (MUST).

#### Scenario: AC-my-comments-010 Okuma listesinden Yorumlarım'a
- **GIVEN** oturumlu kullanıcı sırayla `A` ve `B` yazılarına yorum yazmıştır ve `/reading-list` sayfasındadır
- **WHEN** `Yorumlarım` linkine tıklar
- **THEN** adres `/comments` olur
- **AND** başlık linkleri sırasıyla `B`, `A` olur
- **AND** her satırda yazarın adı, yorum tarihi, yorum metni ve `Yoruma git` linki görünür

#### Scenario: AC-my-comments-011 Gizli yorum işaretlidir
- **GIVEN** kullanıcının iki yorumundan birini yazının yazarı gizlemiştir
- **WHEN** kullanıcı `/comments` adresini açar
- **THEN** gizlenen yorumun satırında `Gizli` yazısı görünür
- **AND** öteki satırda `Gizli` yazısı bulunmaz

#### Scenario: AC-my-comments-012 Uzun yorum telefonda taşmaz
- **GIVEN** kullanıcının yorumu iki satırdır ve ikinci satır 200 karakterlik boşluksuz bir metindir; ekran 360x740 px'tir
- **WHEN** `/comments` adresini açar
- **THEN** yorumun iki satırı ayrı satırlarda ve tamamı görünür
- **AND** sayfa yatay kaydırılamaz

### Requirement: Yorumlarım sayfasının boş ve oturumsuz hali
Hiç yorum yoksa `/comments` sayfası `.empty-feed-message` içinde `Henüz yorumunuz yok.` göstermelidir (SHALL). Oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-my-comments-013 Hiç yorum yok
- **GIVEN** yeni bir kullanıcı hiç yorum yazmamıştır
- **WHEN** `/comments` adresini açar
- **THEN** `.empty-feed-message` metni `Henüz yorumunuz yok.` olur

#### Scenario: AC-my-comments-014 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/comments` adresini açar
- **THEN** adres `/login` olur

### Requirement: Yorumlarım sayfasında sayfalama
`/comments` sayfası sayfa başına 20 yorum göstermeli ve sayfa numarasını adreste `page` parametresinde tutmalıdır (SHALL).

#### Scenario: AC-my-comments-015 İkinci sayfa
- **GIVEN** kullanıcının 21 yorumu vardır ve `/comments` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/comments?page=2` olur
- **AND** yalnızca ilk yazdığı yorum görünür

### Requirement: Listeden yoruma gitme
`/comments` sayfasındaki yazı başlığı ve `Yoruma git` linki `/article/<slug>#yorum_<id>` adresine gitmelidir (SHALL). Makale sayfası bu adreste yorumlar yüklenince o yorumu görünüm alanına getirmeli ve kartına `comment-target` class'ı vermelidir (MUST).

#### Scenario: AC-my-comments-016 Yoruma git
- **GIVEN** kullanıcı uzun bir yazıya yorum yazmış, ardından aynı yazıya başkaları 10 yorum daha yazmıştır ve kullanıcı `/comments` sayfasındadır
- **WHEN** `Yoruma git` linkine tıklar
- **THEN** adres `/article/<slug>#yorum_<id>` olur
- **AND** kullanıcının yorum kartı görünüm alanındadır
- **AND** yalnızca bu kartta `comment-target` class'ı vardır

#### Scenario: AC-my-comments-017 Başlıktan cevaba gitme
- **GIVEN** kullanıcı uzun bir yazıdaki bir yoruma cevap yazmıştır ve `/comments` sayfasındadır
- **WHEN** satırdaki yazı başlığı linkine tıklar
- **THEN** cevap kartı görünüm alanındadır
- **AND** cevap kartında `comment-target` class'ı vardır

### Requirement: Uyarılı yazıda ve bulunamayan yorumda davranış
İçerik uyarısı ekranı çıkan yazıda sistem, `Yine de oku` butonuna basıldıktan sonra adresteki yorumu görünüm alanına getirmelidir (SHALL). Adresteki yorum sayfada yoksa makale hata göstermeden, hiçbir kart işaretlenmeden açılmalıdır (MUST).

#### Scenario: AC-my-comments-018 Uyarılı yazıdaki yoruma gitme
- **GIVEN** kullanıcının yorum yazdığı uzun yazı içerik uyarılıdır ve tarayıcıda onay kaydı yoktur
- **WHEN** kullanıcı `/article/<slug>#yorum_<id>` adresini açar ve `Yine de oku` butonuna basar
- **THEN** kullanıcının yorum kartı görünüm alanındadır

#### Scenario: AC-my-comments-019 Silinmiş yorumun adresi
- **GIVEN** kullanıcının bir yorumu silinmiştir
- **WHEN** kullanıcı o yorumun `/article/<slug>#yorum_<id>` adresini açar
- **THEN** makale başlığı görünür
- **AND** sayfada `comment-target` class'lı bir öğe bulunmaz
- **AND** sayfada `.error-messages` öğesi bulunmaz
