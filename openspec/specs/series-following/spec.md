# series-following Specification

## Purpose

Kullanıcının yazarı takip etmeden bir yazı serisini takip etmesini, serinin yeni yazılarından bildirimle haberdar olmasını ve yazarın serisinin takipçi sayısını görmesini tanımlar.

## Requirements

### Requirement: Seriyi takip etme ve takibi bırakma
Sistem, geçerli token'lı `POST /api/articles/:slug/series/follow` ile yazının serisini takip ettirmeli, `DELETE` ile takibi bırakmalıdır (SHALL). `GET`, `POST` ve `DELETE` 200 ile `{"series": {"following": <bool>}}` döndürmelidir (SHALL). Takip yazara değil seriye aittir ve tekrarlanabilir olmalıdır (MUST). Kendi serisini takip kaydedilmemelidir (MUST NOT).

#### Scenario: AC-series-following-001 Seriyi takip etme
- **GIVEN** `ali` kullanıcısının `series` değeri `Go dersleri` olan yayımlanmış bir yazısı vardır ve `ayse` `ali` kullanıcısını takip etmemektedir
- **WHEN** `ayse` `POST /api/articles/<slug>/series/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"series": {"following": true}}` olur
- **AND** `ayse` token'ı ile `GET /api/articles/<slug>/series/follow` cevabında `series.following` alanı `true` olur
- **AND** `ayse` token'ı ile `GET /api/profiles/<ali>` cevabında `profile.following` alanı `false` olur

#### Scenario: AC-series-following-002 Takibi bırakma
- **GIVEN** `ayse` `ali` kullanıcısının bir serisini takip etmektedir
- **WHEN** `ayse` `DELETE /api/articles/<slug>/series/follow` çağırır ve ardından `ali` seride yeni bir yazı yayımlar
- **THEN** silme cevabında `series.following` alanı `false` olur
- **AND** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-series-following-003 Tekrarlanan istekler
- **GIVEN** `ali` kullanıcısının bir seride yayımlanmış yazısı vardır ve `ayse` giriş yapmıştır
- **WHEN** `ayse` `.../series/follow` adresine sırayla iki kez `POST`, sonra iki kez `DELETE` gönderir
- **THEN** dört istek de HTTP status 200 döner
- **AND** `series.following` değerleri sırasıyla `true`, `true`, `false`, `false` olur

#### Scenario: AC-series-following-004 Kendi serisi
- **GIVEN** `ali` kullanıcısının bir seride yayımlanmış yazısı vardır
- **WHEN** `ali` `POST /api/articles/<slug>/series/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `series.following` alanı `false` olur

### Requirement: Takibin bağlandığı seri
Sistem, seri takibini yazarın hesabına ve seri adına bağlamalıdır (SHALL). Adlar, serinin bölümlerinde olduğu gibi harf ve boşluk farkı gözetilmeden eşleşmelidir (MUST). Yazarın username değiştirmesi takibi etkilememelidir (MUST NOT). Yazıların seri adının değiştirilmesi takibi yeni ada taşımamalıdır (MUST NOT).

#### Scenario: AC-series-following-020 Harf ve boşluk farkı aynı seridir
- **GIVEN** `ayse` `ali` kullanıcısının `series` değeri `İleri Go` olan yazısından seriyi takip etmektedir
- **WHEN** `ali` `series` değeri `ileri  go` olan yeni bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-series-following-021 Seri adı değişince takip eski adda kalır
- **GIVEN** `ayse`, `ali` kullanıcısının `series` değeri `Go dersleri` olan tek yazısından seriyi takip etmektedir
- **WHEN** `ali` bu yazının `series` değerini `Rust notları` yapar, `Rust notları` serisinde yeni bir yazı, sonra `Go dersleri` serisinde yeni bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `notifications[0].article.title` alanı `Go dersleri` serisindeki yeni yazının başlığıdır
- **AND** `ayse` token'ı ile taşınan yazının `GET .../series/follow` cevabında `series.following` alanı `false` olur

#### Scenario: AC-series-following-022 Yazar username değiştirir
- **GIVEN** `ayse` `ali` kullanıcısının bir serisini takip etmektedir
- **WHEN** `ali` `PUT /api/user` ile username'ini değiştirir ve seride yeni bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `notifications[0].actor.username` alanı yazarın yeni username'idir

### Requirement: Seri takibi isteği kontrolleri
Sistem, `.../series/follow` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Yazı yoksa ya da yayımlanmamışsa 404 ve `{"errors": {"article": ["not found"]}}`, yazı bir seride değilse 404 ve `{"errors": {"series": ["not found"]}}` döndürmelidir (MUST). Kimlik kontrolü önce yapılmalıdır (MUST).

#### Scenario: AC-series-following-005 Oturumsuz istek
- **GIVEN** bir seride yayımlanmış bir yazı vardır
- **WHEN** istemci `.../series/follow` adresine `Authorization` header'ı olmadan `GET`, `POST` ve `DELETE` gönderir
- **THEN** üç istek de HTTP status 401 döner
- **AND** üç cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-series-following-006 Seride olmayan, olmayan ya da taslak yazı
- **GIVEN** seride olmayan yayımlanmış bir yazı ile bir seride olan bir taslak vardır ve `ayse` giriş yapmıştır
- **WHEN** `ayse` sırayla bu yazı, var olmayan bir `slug` ve taslak için `POST .../series/follow` çağırır
- **THEN** üç istek de HTTP status 404 döner
- **AND** ilk cevabın gövdesi `{"errors": {"series": ["not found"]}}` olur
- **AND** ikinci ve üçüncü cevabın gövdesi `{"errors": {"article": ["not found"]}}` olur

### Requirement: Serinin yeni yazısının bildirimi
Sistem, seriye ait bir yazı ilk kez yayımlandığında serinin takipçilerine `article` türünde bildirim oluşturmalıdır (SHALL). Alıcı yazarı da takip ediyorsa o yazı için tek bildirim olmalıdır (MUST). Yazarın seri dışındaki ya da başka serisindeki yazıları ve takipten önce yayımlananlar bildirilmemelidir (MUST NOT).

#### Scenario: AC-series-following-007 Yeni yazı seri takipçisine bildirilir
- **GIVEN** `ayse` `ali` kullanıcısını takip etmeden onun bir serisini takip etmektedir
- **WHEN** `ali` aynı seride yeni bir yazı yayımlar ve `ayse` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `article` olur
- **AND** `notifications[0].actor.username` alanı `<ali>` olur
- **AND** `notifications[0].article` alanı yeni yazının `{"slug": <slug>, "title": <title>}` değeri olur
- **AND** `notifications[0].read` alanı `false` olur

#### Scenario: AC-series-following-008 Taslak yayımlanınca bildirilir
- **GIVEN** `ayse` `ali` kullanıcısının bir serisini takip etmektedir ve `ali` bu seride bir taslak oluşturmuştur
- **WHEN** `ayse` `GET /api/notifications` çağırır, `ali` taslağı `draft: false` ile yayımlar ve `ayse` yeniden çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` alanı `1` olur

#### Scenario: AC-series-following-009 Zamanlanmış yazı bildirilir
- **GIVEN** `ayse` bir seriyi takip etmektedir ve yazar bu seride birkaç saniye sonrasına bir yazı zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan `ayse` `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `article` olur
- **AND** `notifications[0].createdAt` alanı seçilen yayın zamanıdır

#### Scenario: AC-series-following-010 Yazarı da seriyi de takip eden
- **GIVEN** `ayse` hem `ali` kullanıcısını hem onun bir serisini takip etmektedir ve bildirimi yoktur
- **WHEN** `ali` seride yeni bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-series-following-011 Takip edilmeyen yazılar
- **GIVEN** `ali` kullanıcısının `Go dersleri` ve `Rust notları` serileri vardır ve `ayse` yalnızca `Go dersleri` serisini takip etmektedir
- **WHEN** `ali` `Rust notları` serisinde bir yazı ve seride olmayan bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-series-following-012 Geçmiş yazılar bildirilmez
- **GIVEN** `ali` kullanıcısının bir seride yayımlanmış iki yazısı vardır
- **WHEN** `ayse` seriyi takip eder ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Engelleme ve hesap silmenin seri takibine etkisi
Sistem, iki kullanıcıdan biri ötekini engellediğinde aralarındaki seri takiplerini iki yönde de kaldırmalıdır (SHALL). Engel sürerken `POST .../series/follow` 403 ve `{"errors": {"series": ["blocked"]}}` döndürmelidir (MUST). Takipçinin hesabı silinirken seri takipleri de silinmelidir (MUST).

#### Scenario: AC-series-following-013 Engelleme seri takibini kaldırır
- **GIVEN** `ayse` `ali` kullanıcısının bir serisini takip etmektedir
- **WHEN** `ali` `ayse` kullanıcısını engeller, sonra seride yeni bir yazı yayımlar
- **THEN** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur
- **AND** `ayse` token'ı ile `GET .../series/follow` cevabında `series.following` alanı `false` olur

#### Scenario: AC-series-following-014 Engel varken takip
- **GIVEN** `ayse` seri yazarı `ali` kullanıcısını engellemiştir
- **WHEN** `ayse` `POST /api/articles/<slug>/series/follow` çağırır
- **THEN** HTTP status 403 döner
- **AND** gövde `{"errors": {"series": ["blocked"]}}` olur

#### Scenario: AC-series-following-015 Seri takipçisi hesabını siler
- **GIVEN** `ayse` bir seriyi takip etmektedir
- **WHEN** `ayse` hesabını siler
- **THEN** HTTP status 204 döner
- **AND** seriye yeni bir yazı yayımlama isteği HTTP status 201 döner

### Requirement: Makale sayfasında seri takip butonu
Web uygulaması, yazı sayfasının `.article-series` bölümünde duruma göre `Seriyi takip et` ya da `Seriyi takibi bırak` butonunu göstermeli, buton sayfa yenilenmeden çalışmalıdır (SHALL). Kendi yazısında, serisiz yazıda ve takip durumu alınamadığında buton bulunmamalıdır (MUST NOT). Oturumsuz ziyaretçi butona basınca `/login` sayfasına gitmelidir (MUST).

#### Scenario: AC-series-following-016 Butonla takip etme ve bırakma
- **GIVEN** `ayse` `ali` kullanıcısının seriye ait yazısının sayfasındadır
- **WHEN** `.article-series` içindeki `Seriyi takip et` butonuna basar, sayfayı yeniler ve `Seriyi takibi bırak` butonuna basar
- **THEN** ilk basıştan sonra `.article-series` içinde `Seriyi takibi bırak` butonu görünür
- **AND** sayfa yenilendikten sonra `Seriyi takibi bırak` butonu görünür
- **AND** ikinci basıştan sonra `Seriyi takip et` butonu görünür

#### Scenario: AC-series-following-017 Oturumsuz ziyaretçi
- **GIVEN** ziyaretçi oturum açmadan seriye ait bir yazının sayfasındadır
- **WHEN** `.article-series` içindeki `Seriyi takip et` butonuna basar
- **THEN** adres `/login` olur

#### Scenario: AC-series-following-018 Butonun görünmediği durumlar
- **GIVEN** `ali` kullanıcısının seriye ait bir yazısı ve seride olmayan bir yazısı vardır
- **WHEN** `ali` seriye ait yazısını, `ayse` seride olmayan yazıyı açar
- **THEN** `ali` kullanıcısının sayfasında `.article-series` bölümü görünür
- **AND** iki sayfada da `Seriyi takip et` ve `Seriyi takibi bırak` butonları bulunmaz

### Requirement: Seri takip butonunun açıklaması
Web uygulaması, seri takip butonu gösterildiği her durumda butonun yanında, `.article-series` içinde `Yeni yazı çıkınca bildirim gelir` metnini göstermelidir (SHALL). Metin takipten önce de sonra da görünmeli ve butonun adının parçası olmamalıdır (MUST). Butonun bulunmadığı sayfada metin de bulunmamalıdır (MUST NOT).

#### Scenario: AC-series-following-027 Açıklama takipten önce ve sonra görünür
- **GIVEN** `ayse` `ali` kullanıcısının seriye ait yazısının sayfasındadır ve seriyi takip etmemektedir
- **WHEN** `.article-series` içindeki `Seriyi takip et` butonuna basar, sayfayı yeniler ve `Seriyi takibi bırak` butonuna basar
- **THEN** ilk basıştan önce `.article-series` içinde `Yeni yazı çıkınca bildirim gelir` metni görünür
- **AND** ilk basıştan sonra metin `Seriyi takibi bırak` butonunun yanında görünür
- **AND** sayfa yenilendikten sonra metin görünür
- **AND** ikinci basıştan sonra metin `Seriyi takip et` butonunun yanında görünür

#### Scenario: AC-series-following-028 Oturumsuz ziyaretçi açıklamayı görür
- **GIVEN** seriye ait yayımlanmış bir yazı vardır
- **WHEN** ziyaretçi yazının sayfasını oturum açmadan açar
- **THEN** `.article-series` içinde `Seriyi takip et` butonunun yanında `Yeni yazı çıkınca bildirim gelir` metni görünür

#### Scenario: AC-series-following-029 Buton yoksa açıklama da yoktur
- **GIVEN** `ali` kullanıcısının seriye ait bir yazısı ve seride olmayan bir yazısı vardır
- **WHEN** `ali` seriye ait yazısını, `ayse` seride olmayan yazıyı açar
- **THEN** `ali` kullanıcısının sayfasında `.article-series` bölümü görünür
- **AND** iki sayfada da `Yeni yazı çıkınca bildirim gelir` metni bulunmaz

### Requirement: Seri takibi başarısız olduğunda hata
Web uygulaması, seri takip ya da bırakma isteği başarısız olursa butonu değiştirmemeli ve `İstek tamamlanamadı` metnini göstermelidir (SHALL).

#### Scenario: AC-series-following-019 Takip isteği başarısız
- **GIVEN** oturumlu kullanıcı seriye ait bir yazının sayfasındadır ve seri takip isteği 500 döner
- **WHEN** `Seriyi takip et` butonuna basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Seriyi takip et` butonu görünür

### Requirement: İstatistik cevabında seri takipçi sayısı
Sistem, `GET /api/user/article-stats` cevabının her öğesinde `seriesFollowersCount` alanını döndürmelidir (SHALL): yazı bir serideyse o serinin o andaki takipçi sayısı, serisizse `null`. Takibi bırakan, engelleme yüzünden takibi kaldırılan ve hesabını silen kullanıcı sayılmamalıdır (MUST NOT).

#### Scenario: AC-series-following-023 Serinin takipçi sayısı
- **GIVEN** `ali` kullanıcısının `series` değeri `İleri Go` olan `A`, `ileri  go` olan `B`, `Rust notları` olan `C` ve serisiz `D` yazısı yayımlanmıştır; `ayse` ve `veli` `A` yazısından seriyi takip etmektedir
- **WHEN** `ali` `GET /api/user/article-stats` çağırır
- **THEN** `A` öğesinin `seriesFollowersCount` değeri `2` olur
- **AND** `B` öğesinin `seriesFollowersCount` değeri `2` olur
- **AND** `C` öğesinin `seriesFollowersCount` değeri `0` olur
- **AND** `D` öğesinin `seriesFollowersCount` değeri `null` olur

#### Scenario: AC-series-following-024 Ayrılan takipçi sayılmaz
- **GIVEN** `ali` kullanıcısının bir serisini üç kullanıcı takip etmektedir
- **WHEN** biri takibi bırakır, `ali` ikincisini engeller, üçüncüsü hesabını siler ve `ali` `GET /api/user/article-stats` çağırır
- **THEN** serideki yazının `seriesFollowersCount` değeri `0` olur

### Requirement: İstatistik tablosunda seri takipçi sayısı
Web uygulaması, `/stats` tablosunda seriye ait yazının `Yazı` hücresinde, başlık linkinin yanında `.series-followers` öğesiyle `Seri takipçisi: <n>` metnini göstermelidir (SHALL). Sayı sıfırsa da gösterilmeli, serisiz yazıda öğe bulunmamalıdır (MUST). Metin linkin parçası olmamalı ve tabloya sütun eklenmemelidir (MUST NOT).

#### Scenario: AC-series-following-025 Tabloda takipçi sayısı
- **GIVEN** yazarın iki serisinde birer yazısı ve serisiz bir yazısı vardır; serilerden yalnızca birinin bir takipçisi vardır
- **WHEN** yazar `/stats` adresini açar
- **THEN** takip edilen serideki yazının `Yazı` hücresinde `Seri takipçisi: 1` metni görünür
- **AND** öteki serideki yazının `Yazı` hücresinde `Seri takipçisi: 0` metni görünür
- **AND** serisiz yazının satırında `.series-followers` öğesi bulunmaz
- **AND** takip edilen serideki yazının link metni yalnızca yazının başlığıdır
- **AND** tablonun sütun başlıkları sırayla `Yazı`, `Okunma`, `Beğeni`, `Yorum` olur

#### Scenario: AC-series-following-026 Telefonda takipçi sayısı sığar
- **GIVEN** yazarın seriye ait, başlığı boşluksuz 100 karakter olan yayımlanmış bir yazısı vardır ve ekran 360x740 px'tir
- **WHEN** yazar `/stats` adresini açar
- **THEN** `.series-followers` öğesi tamamen ekranın içinde görünür
- **AND** sayfa yatay kaydırılamaz
