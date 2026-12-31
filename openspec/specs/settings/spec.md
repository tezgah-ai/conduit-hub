# settings Specification

## Purpose

Giriş yapmış kullanıcının kendi bilgilerini API ve `/settings` sayfası üzerinden değiştirmesini ve oturumunu kapatmasını tanımlar.

## Requirements

### Requirement: Kullanıcı bilgilerini güncelleme
Sistem, geçerli token taşıyan `PUT /api/user` isteğinde yalnızca `user` nesnesinde gönderilen `email`, `username`, `password`, `image`, `bio`, `hideCovers` ve `links` alanlarını değiştirmeli ve güncel User döndürmelidir (SHALL). `bio` ve `image` için `null` ya da boş string değeri `null` olarak saklanmalıdır (MUST). Gönderilmeyen alanlar değişmemelidir (MUST NOT).

#### Scenario: AC-settings-001 Gönderilen alanlar değişir
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "I like to skateboard", "image": "https://example.com/jake.png"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.bio` alanı `I like to skateboard` olur
- **AND** `user.image` alanı `https://example.com/jake.png` olur
- **AND** `user.username` alanı değişmez
- **AND** `user.email` alanı değişmez
- **AND** `user.token` alanı `GET /api/user` isteğinde 200 aldıran bir JWT'dir
- **AND** `user` nesnesinde `password` alanı bulunmaz

#### Scenario: AC-settings-002 Username ve e-posta değişir
- **GIVEN** `jake` kullanıcısı giriş yapmıştır ve yeni username ile e-posta kullanılmamıştır
- **WHEN** istemci `PUT /api/user` isteğini yeni `username` ve `email` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** aynı token ile `GET /api/user` yeni `username` değerini döner
- **AND** aynı token ile `GET /api/user` yeni `email` değerini döner

#### Scenario: AC-settings-003 Boş string ve null bio ile image'ı temizler
- **GIVEN** kullanıcının `bio` ve `image` değerleri doludur
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "", "image": null}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.bio` alanı `null` olur
- **AND** `user.image` alanı `null` olur

#### Scenario: AC-settings-004 Boş güncelleme hiçbir şeyi değiştirmez
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username`, `user.email`, `user.bio` ve `user.image` alanları önceki değerleridir

#### Scenario: AC-settings-005 Şifre değişikliği
- **GIVEN** kullanıcı `jakejake` şifresiyle kayıtlıdır ve giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"password": "newpassword"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `newpassword` ile `POST /api/users/login` 200 döner
- **AND** `jakejake` ile `POST /api/users/login` 401 döner

### Requirement: Güncellemede alan doğrulaması
Sistem, `PUT /api/user` isteğinde gönderilen `email`, `username` ya da `password` değeri `null` veya boş string ise `can't be blank`; bir metin alanı string değilse (`bio` ve `image` için `null` hariç), `hideCovers` boolean değilse ya da `email` biçimi hatalıysa `is invalid` mesajıyla 422 döndürmelidir (SHALL). Reddedilen istek hiçbir alanı değiştirmemelidir (MUST NOT).

#### Scenario: AC-settings-006 Boş ve null zorunlu alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"email": "", "username": null, "password": ""}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["can't be blank"], "username": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-settings-007 Geçersiz alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"email": "not-an-email", "bio": 5}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"], "bio": ["is invalid"]}}` olur

#### Scenario: AC-settings-008 Reddedilen istek kısmen uygulanmaz
- **GIVEN** `jake` kullanıcısının `bio` değeri `null` olarak durmaktadır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "yeni", "email": "not-an-email"}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** `GET /api/user` cevabında `user.bio` alanı `null` kalır

### Requirement: Güncellemede username ve e-posta tekliği
Sistem, başka bir kullanıcının `username` ya da `email` değerini harf büyüklüğüne bakılmadan isteyen güncellemeye `has already been taken` mesajıyla 409 döndürmeli ve hiçbir alanı değiştirmemelidir (SHALL). Kullanıcının kendi mevcut `username` ve `email` değeri, harfleri farklı yazılsa da kullanılmış sayılmamalıdır (MUST NOT).

#### Scenario: AC-settings-009 Başkasının username'i
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `username` değeriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"]}}` olur
- **AND** `GET /api/user` isteği yapan kullanıcının eski username'ini döner

#### Scenario: AC-settings-010 Başkasının e-postası
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `email` değeriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"email": ["has already been taken"]}}` olur

#### Scenario: AC-settings-011 Kendi username ve e-postası
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini kendi mevcut `username` ve `email` değerleriyle gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-settings-029 Başkasının değerleri farklı harflerle
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `username` ve `email` değerlerinin büyük harfli halleriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}` olur
- **AND** `GET /api/user` isteği yapan kullanıcının eski username'ini döner

#### Scenario: AC-settings-030 Kendi username'inin harflerini değiştirme
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"username": "Jake"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `Jake` olur

### Requirement: Güncelleme kimlik doğrulaması ister
Sistem, token'sız ya da geçersiz token'lı `PUT /api/user` isteğine 401 döndürmelidir (SHALL). Kimlik kontrolü alan doğrulamasından önce yapılmalıdır (MUST).

#### Scenario: AC-settings-012 Token'sız güncelleme
- **GIVEN** API çalışıyor
- **WHEN** istemci `PUT /api/user` isteğini `Authorization` header'ı olmadan `{"user": {"email": "not-an-email"}}` gövdesiyle gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-settings-013 Geçersiz token ile güncelleme
- **GIVEN** API çalışıyor
- **WHEN** istemci `PUT /api/user` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

### Requirement: Ayarlar sayfası formu
Web uygulaması, oturumlu kullanıcıya `/settings` sayfasında `input[name="image"]`, `input[name="username"]`, `textarea[name="bio"]`, `input[name="email"]` ve `input[name="password"]` alanlarını ve `Ayarları Kaydet` butonunu sunmalıdır (SHALL). Şifre alanı boş, öteki alanlar kullanıcının mevcut bilgileriyle dolu açılmalıdır (MUST).

#### Scenario: AC-settings-014 Form mevcut bilgilerle dolu açılır
- **GIVEN** `bio` ve `image` değerleri dolu olan `jake` kullanıcısı giriş yapmıştır
- **WHEN** `/settings` sayfasını açar
- **THEN** `input[name="username"]` değeri kullanıcının username'idir
- **AND** `input[name="email"]` değeri kullanıcının e-postasıdır
- **AND** `textarea[name="bio"]` değeri kullanıcının `bio` değeridir
- **AND** `input[name="image"]` değeri kullanıcının `image` değeridir
- **AND** `input[name="password"]` değeri boştur

### Requirement: Ayarların formdan kaydedilmesi
Web uygulaması, `Ayarları Kaydet` butonuna basılınca form değerlerini kaydetmeli, boş bırakılan şifreyi göndermemelidir (SHALL). Başarılı kayıttan sonra sayfa `/settings` adresinde kalmalı, form ve navbar güncel bilgileri göstermelidir (MUST). API hataları `.error-messages` listesinde Türkçe görünmelidir (MUST).

#### Scenario: AC-settings-015 Formdan kaydetme
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="username"]`, `textarea[name="bio"]` ve `input[name="image"]` alanlarını yeni değerlerle doldurup `Ayarları Kaydet` butonuna basar
- **THEN** adres `/settings` olarak kalır
- **AND** navbar'da yeni username görünür
- **AND** navbar'daki `.user-pic` resminin `src` değeri yeni `image` değeridir
- **AND** `GET /api/user` yeni `bio` değerini döner

#### Scenario: AC-settings-016 Şifre alanı boşken kaydetme
- **GIVEN** `bio` değeri `null` olan bir kullanıcı `/settings` sayfasındadır
- **WHEN** yalnızca `textarea[name="bio"]` alanını doldurup `Ayarları Kaydet` butonuna basar
- **THEN** sayfa yenilendiğinde `textarea[name="bio"]` yeni değeri gösterir
- **AND** kullanıcının eski şifresiyle `POST /api/users/login` 200 döner

#### Scenario: AC-settings-017 Formdan şifre değiştirme
- **GIVEN** kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="password"]` alanına yeni bir şifre yazıp `Ayarları Kaydet` butonuna basar
- **THEN** `input[name="password"]` alanı boşalır
- **AND** yeni şifreyle `POST /api/users/login` 200 döner
- **AND** eski şifreyle `POST /api/users/login` 401 döner

#### Scenario: AC-settings-018 Formda API hatası
- **GIVEN** iki kullanıcı kayıtlıdır ve biri `/settings` sayfasındadır
- **WHEN** `input[name="username"]` alanına ötekinin username'ini yazıp `Ayarları Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Kullanıcı adı zaten kullanılıyor` görünür
- **AND** adres `/settings` olarak kalır
- **AND** navbar'da eski username görünür

#### Scenario: AC-settings-019 Resmi silinen kullanıcı varsayılan avatar görür
- **GIVEN** `image` değeri dolu olan kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="image"]` alanını boşaltıp `Ayarları Kaydet` butonuna basar
- **THEN** navbar'daki `.user-pic` resminin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni kullanıcının username'inin büyük harfli ilk karakteridir

### Requirement: Navbar'da ayarlar linki
Web uygulaması, oturumlu kullanıcının navbar'ında `/settings` adresine giden `Ayarlar` linkini göstermelidir (SHALL).

#### Scenario: AC-settings-020 Navbar'da Settings linki
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** navbar'daki `Ayarlar` linkine tıklar
- **THEN** adres `/settings` olur

### Requirement: Oturumu kapatma
Web uygulaması, `/settings` sayfasındaki `Çıkış Yap` butonuna basılınca `localStorage`'daki `jwtToken` değerini silmeli, kullanıcıyı oturumsuz saymalı ve ana sayfayı açmalıdır (SHALL).

#### Scenario: AC-settings-021 Logout
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `Çıkış Yap` butonuna basar
- **THEN** adres `/` olur
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz
- **AND** `window.__conduit_debug__.getAuthState()` `unauthenticated` döner
- **AND** navbar'da `Giriş Yap` linki görünür
- **AND** navbar'da `Ayarlar` linki bulunmaz

### Requirement: Ayarlar sayfasına erişim
Web uygulaması, `/settings` adresini açan oturumsuz ziyaretçiyi `/login` sayfasına yönlendirmelidir (SHALL). Kayıtlı token ile oturum geri yüklenirken yönlendirme yapmamalıdır (MUST NOT). Oturum 5xx ya da ağ hatası yüzünden doğrulanamıyorsa adres `/settings` kalmalı ve form gösterilmemelidir (MUST).

#### Scenario: AC-settings-022 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/settings` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-settings-023 Geçersiz token
- **GIVEN** `localStorage`'da `jwtToken` değeri `abc.def.ghi` olarak durmaktadır
- **WHEN** ziyaretçi `/settings` adresini açar
- **THEN** adres `/login` olur

#### Scenario: AC-settings-024 Sayfa yenilemede oturum korunur
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** sayfayı yeniler
- **THEN** adres `/settings` olarak kalır
- **AND** `input[name="username"]` değeri `jake` olur

#### Scenario: AC-settings-025 Oturum doğrulanamıyor
- **GIVEN** `localStorage`'da bir `jwtToken` vardır ve `GET /api/user` HTTP 500 döner
- **WHEN** `/settings` adresi açılır
- **THEN** adres `/settings` olarak kalır
- **AND** sayfada `input[name="email"]` alanı bulunmaz
- **AND** `localStorage`'daki `jwtToken` değeri değişmez

### Requirement: Güncellemede kenar boşluğu ve uzunluk sınırı
Sistem, `PUT /api/user` isteğinde `username` ve `email` kenar boşluğunu atmalı (SHALL). Boş kalan alan `can't be blank`, 100 karakteri aşan `username` `is too long (maximum is 100 characters)`, 254 karakteri aşan `email` `is too long (maximum is 254 characters)` ile 422 almalı ve hiçbir alan değişmemelidir (MUST).

#### Scenario: AC-settings-026 Güncellemede kenar boşluğu atılır
- **GIVEN** `jake` kullanıcısı giriş yapmıştır ve yeni değerler kullanılmamıştır
- **WHEN** istemci `PUT /api/user` isteğini `username` değeri `"  JakeNew  "` ve `email` değeri `"  Jake.New@jake.jake  "` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `JakeNew` olur
- **AND** `user.email` alanı `Jake.New@jake.jake` olur

#### Scenario: AC-settings-027 Yalnızca boşluktan oluşan alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"username": "   ", "email": "   "}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["can't be blank"], "email": ["can't be blank"]}}` olur
- **AND** `GET /api/user` eski `username` değerini döner

#### Scenario: AC-settings-028 Sınırı aşan alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini 101 karakterlik `username`, 255 karakterlik `email` ve `bio` değeri `yeni` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["is too long (maximum is 100 characters)"], "email": ["is too long (maximum is 254 characters)"]}}` olur
- **AND** `GET /api/user` cevabında `user.bio` alanı değişmemiştir

### Requirement: Ayarlar sayfasının bölümleri
`/settings` sayfasında `h2` bölümleri olmalıdır (SHALL): `Profil`, `Bildirimler`, `Susturulan etiketler`, `Sessize alınan yazarlar`, `Verileriniz`, `Silinen yazılar`, `Oturum`, `Hesabı sil`. Altlarında açıklama, `Bildirimler`de `Kapattığınız türden yeni bildirim gelmez.`, `Silinen yazılar`da `Silinenler 30 gün saklanır.`, `Hesabı sil`de bugünkü uyarı bulunur. 900 px ve üstünde başlık içeriğin solunda, altında üstünde durur (MUST).

#### Scenario: AC-settings-031 Bölüm başlıkları
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** sayfadaki `h2` başlıkları sırayla `Profil`, `Bildirimler`, `Susturulan etiketler`, `Sessize alınan yazarlar`, `Verileriniz`, `Silinen yazılar`, `Oturum`, `Hesabı sil` olur
- **AND** `Ayarları Kaydet`, `Verilerimi İndir`, `Çıkış Yap` ve `Hesabı Sil` butonları sırayla `Profil`, `Verileriniz`, `Oturum` ve `Hesabı sil` başlıklarından sonra, bir sonraki başlıktan önce gelir

#### Scenario: AC-settings-032 Geniş ekranda başlık solda
- **GIVEN** kullanıcının penceresi 1280x720'dir
- **WHEN** `/settings` adresini açar
- **THEN** `Profil` başlığı `input[name="username"]` alanının solunda durur

#### Scenario: AC-settings-033 Dar ekranda başlık üstte
- **GIVEN** kullanıcının penceresi 360x740'tır
- **WHEN** `/settings` adresini açar
- **THEN** `Profil` başlığı `input[name="image"]` alanının üstünde durur
- **AND** sayfanın form alanları ve butonları ekran genişliğinin içinde kalır

### Requirement: Ayarlar butonları bölümlere binmez
`/settings` sayfasının her butonu kendi bölümünün içinde kalmalı ve bir sonraki bölümle arasında en az 16 px boşluk olmalıdır (SHALL). Butonlar en az 44 px yüksek olmalıdır (MUST).

#### Scenario: AC-settings-034 Geniş ekranda kaydet butonu binmez
- **GIVEN** kullanıcının penceresi 1280x720'dir
- **WHEN** `/settings` adresini açar
- **THEN** `Ayarları Kaydet` butonunun alt kenarı `Verileriniz` başlığının en az 16 px üstündedir
- **AND** `Ayarları Kaydet`, `Verilerimi İndir`, `Çıkış Yap` ve `Hesabı Sil` butonlarının yüksekliği en az 44 px'tir

#### Scenario: AC-settings-035 Dar ekranda kaydet butonu binmez
- **GIVEN** kullanıcının penceresi 360x740'tır
- **WHEN** `/settings` adresini açar
- **THEN** `Ayarları Kaydet` butonunun alt kenarı `Verileriniz` başlığının en az 16 px üstündedir
- **AND** buton `input[name="password"]` alanıyla üst üste binmez

### Requirement: Ayarlar sayfasının başlığı
`/settings` sayfasının `Ayarlarınız` başlığı bölümlerle aynı sol hizada durmalıdır (SHALL). Yazı boyutu ve kalınlığı `Bildirimler` sayfasının başlığıyla aynı olmalıdır (MUST).

#### Scenario: AC-settings-036 Başlık solda ve kalın
- **GIVEN** giriş yapmış kullanıcı vardır
- **WHEN** `/settings` ve `/notifications` adreslerini sırayla 1280 px ve 360 px genişlikte açar
- **THEN** iki genişlikte de `Ayarlarınız` yazısının sol kenarı ile `Profil` başlığının sol kenarı arasındaki fark en çok 1 px olur
- **AND** iki genişlikte de `Ayarlarınız` başlığının `font-weight` değeri `800` olur
- **AND** iki genişlikte de `Ayarlarınız` başlığının `font-size` değeri `Bildirimler` başlığınınkiyle aynıdır

### Requirement: Ayar kaydı hatası görünür
Web uygulaması, `Ayarları Kaydet` ile yapılan kayıt başarısız olunca `Profil` bölümünün `.error-messages` listesini görünüm alanına getirmeli ve formda yazılanları korumalıdır (SHALL). Başarılı kayıt sayfayı kaydırmamalıdır (MUST NOT).

#### Scenario: AC-settings-037 Telefonda reddedilen kayıt
- **GIVEN** beş adresi olan kullanıcı `/settings` sayfasını 360x740 px görünümde açmış, son adresin web adresini `example.com` yapmış ve `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `Web adresi geçersiz` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** son adresin `Web adresi` alanı `example.com` değerini korur

#### Scenario: AC-settings-038 Geniş ekranda reddedilen kayıt
- **GIVEN** beş adresi olan kullanıcı `/settings` sayfasını 1280x720 px görünümde açmış, `username` alanına başka bir kullanıcının adını ve `bio` alanına yeni bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `Kullanıcı adı zaten kullanılıyor` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** `input[name="username"]` yazılan adı korur
- **AND** `textarea[name="bio"]` yazılan metni korur

#### Scenario: AC-settings-039 Aynı hata ikinci kez
- **GIVEN** 360x740 px görünümde reddedilen bir kaydın hatası görünmüş ve kullanıcı yeniden `Ayarları Kaydet` butonuna kadar kaydırmıştır
- **WHEN** alanları değiştirmeden butona yeniden basar
- **THEN** aynı hatayı yazan `.error-messages` listesi yeniden görünüm alanının içindedir

#### Scenario: AC-settings-040 Sunucu hatasında kayıt
- **GIVEN** kullanıcı 360x740 px görünümde `bio` alanına yeni bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır ve kayıt isteği 500 dönecektir
- **WHEN** `Ayarları Kaydet` butonuna basar
- **THEN** `İstek tamamlanamadı` yazan `.error-messages` listesi görünüm alanının içindedir
- **AND** `textarea[name="bio"]` yazılan metni korur

#### Scenario: AC-settings-041 Başarılı kayıt sayfayı kaydırmaz
- **GIVEN** kullanıcı 360x740 px görünümde `bio` alanına geçerli bir metin yazıp `Ayarları Kaydet` butonuna kadar kaydırmıştır ve sayfada hata listesi yoktur
- **WHEN** `Ayarları Kaydet` butonuna basar ve kayıt başarılı olur
- **THEN** sayfanın dikey kaydırma konumu değişmez
