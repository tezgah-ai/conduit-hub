# blocking Specification

## Purpose

Kullanıcının kendisini rahatsız eden birini API ve web uygulaması üzerinden engellemesini, engeli kaldırmasını ve engel sürerken nelerin yapılamayacağını tanımlar.

## Requirements

### Requirement: Kullanıcıyı engelleme ve engeli kaldırma
Sistem, geçerli token'lı `POST /api/profiles/:username/block` ile kullanıcıyı engellemeli, `DELETE` ile engeli kaldırmalı ve 200 ile güncel Profile döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermelidir (MUST). Kendini engelleme kaydedilmemelidir (MUST NOT). Profil cevaplarındaki `blocking`, yalnızca token sahibi o kullanıcıyı engelliyorsa `true` olmalıdır (MUST).

#### Scenario: AC-blocking-001 Kullanıcıyı engelleme
- **GIVEN** `ali` giriş yapmıştır ve `veli` kullanıcısı vardır
- **WHEN** `ali` `POST /api/profiles/<veli>/block` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.username` alanı `<veli>` olur
- **AND** `profile.blocking` alanı `true` olur
- **AND** `ali` token'ı ile `GET /api/profiles/<veli>` cevabında `profile.blocking` alanı `true` olur

#### Scenario: AC-blocking-002 Engeli kaldırma
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir ve `ali` kullanıcısının bir makalesi vardır
- **WHEN** `ali` `DELETE /api/profiles/<veli>/block` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.blocking` alanı `false` olur
- **AND** `veli` kullanıcısının bu makaleye yorum isteği 201 döner

#### Scenario: AC-blocking-003 Tekrarlanan istekler
- **GIVEN** `ali` giriş yapmıştır ve `veli` kullanıcısı vardır
- **WHEN** `ali` `/api/profiles/<veli>/block` adresine sırayla iki kez `POST`, sonra iki kez `DELETE` gönderir
- **THEN** dört istek de HTTP status 200 döner
- **AND** `profile.blocking` değerleri sırasıyla `true`, `true`, `false`, `false` olur

#### Scenario: AC-blocking-004 Kendini engelleme isteği
- **GIVEN** `ali` giriş yapmıştır
- **WHEN** `ali` `POST /api/profiles/<ali>/block` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.blocking` alanı `false` olur

#### Scenario: AC-blocking-005 Engel başkasına görünmez
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli`, `ali` profilini ve oturumsuz bir istemci `veli` profilini okur
- **THEN** iki cevap da HTTP status 200 döner
- **AND** iki cevapta da `profile.blocking` alanı `false` olur

### Requirement: Engelleme isteği kontrolleri
Sistem, `POST` ve `DELETE /api/profiles/:username/block` isteklerinde token yoksa ya da geçersizse 401, kullanıcı yoksa 404 döndürmelidir (SHALL). Kimlik kontrolü kullanıcı kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-blocking-006 Oturumsuz engelleme
- **GIVEN** `veli` kullanıcısı vardır
- **WHEN** istemci `Authorization` header'ı olmadan `.../<veli>/block` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-blocking-007 Olmayan kullanıcıyı engelleme
- **GIVEN** `ali` giriş yapmıştır
- **WHEN** `ali` `/api/profiles/nobody-<benzersiz>/block` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Engelin takiplere etkisi
Sistem, engelleme anında iki kullanıcı arasındaki takipleri iki yönde de kaldırmalıdır (SHALL). Engel sürerken ikisinden birinin ötekine gönderdiği takip isteği 403 ve `{"errors": {"profile": ["blocked"]}}` döndürmeli, takip oluşturmamalıdır (MUST). Engelin kaldırılması eski takipleri geri getirmemelidir (MUST NOT).

#### Scenario: AC-blocking-008 Engelleme takipleri kaldırır
- **GIVEN** yeni `ali` ve `veli` kullanıcıları birbirini takip etmektedir
- **WHEN** `ali`, `veli` kullanıcısını engeller
- **THEN** engelleme cevabında `profile.following` alanı `false` olur
- **AND** `veli` token'ı ile `GET /api/profiles/<ali>` cevabında `profile.following` alanı `false` olur
- **AND** aynı cevapta `profile.followersCount` alanı `0` olur
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-blocking-009 Engel varken takip
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` `ali` kullanıcısını, `ali` de `veli` kullanıcısını `POST .../follow` ile takip etmeyi dener
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"profile": ["blocked"]}}` olur
- **AND** `GET /api/profiles/<ali>` cevabında `profile.followersCount` alanı `0` olur

#### Scenario: AC-blocking-010 Engel kalkınca takip
- **GIVEN** `veli`, `ali` kullanıcısını takip ederken `ali` onu engellemiş, sonra engeli kaldırmıştır
- **WHEN** `veli` `ali` profilini okur ve sonra `POST /api/profiles/<ali>/follow` çağırır
- **THEN** okuma cevabında `profile.following` alanı `false` olur
- **AND** takip isteği HTTP status 200 döner

### Requirement: Engellenen kullanıcının yorumları
Sistem, makale yazarının engellediği kullanıcının o makaleye yorum ekleme isteğine 403 ve `{"errors": {"comments": ["blocked"]}}`, kendi yorumunu düzenleme isteğine 403 ve `{"errors": {"comment": ["blocked"]}}` döndürmelidir (SHALL). Bu kontrol `body` doğrulamasından önce yapılmalıdır (MUST). Mevcut yorumlar değişmemeli, sahibi onları silebilmelidir (MUST).

#### Scenario: AC-blocking-011 Engellenen kullanıcı yorum yazamaz
- **GIVEN** `ali` kullanıcısının yorumsuz bir makalesi vardır ve `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` makaleye önce `x`, sonra boş `body` ile yorum gönderir
- **THEN** iki istek de HTTP status 403 döner
- **AND** iki cevabın gövdesi `{"errors": {"comments": ["blocked"]}}` olur
- **AND** `GET /api/articles/:slug/comments` cevabında `comments` alanı `[]` olur
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-blocking-012 Eski yorum düzenlenemez, silinebilir
- **GIVEN** `veli`, `ali` kullanıcısının makalesine yorum yazdıktan sonra `ali` onu engellemiştir
- **WHEN** `veli` yorumu yeni bir metinle `PUT` eder ve sonra siler
- **THEN** düzenleme isteği 403 ile `{"errors": {"comment": ["blocked"]}}` döner
- **AND** silme isteği HTTP status 204 döner

#### Scenario: AC-blocking-013 Eski yorum yerinde kalır
- **GIVEN** `veli`, `ali` kullanıcısının makalesine yorum yazmıştır
- **WHEN** `ali`, `veli` kullanıcısını engeller ve oturumsuz istemci yorumları okur
- **THEN** yorum `comments` dizisinde aynı `body` değeriyle bulunur

#### Scenario: AC-blocking-014 Engel başka yorumları kapsamaz
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir; `veli` kullanıcısının ve üçüncü bir kullanıcının birer makalesi vardır
- **WHEN** `veli` üçüncü kullanıcının makalesine, `ali` de `veli` kullanıcısının makalesine yorum yazar
- **THEN** iki istek de HTTP status 201 döner

### Requirement: Engellenen kullanıcının bildirim üretmemesi
Sistem, engellenen kullanıcının favori ve etiketleme eylemlerinden engelleyene bildirim oluşturmamalıdır (MUST NOT). Eylemin kendisi başarılı olmalıdır (MUST). Engelden önceki favori ve yorum bildirimleri silinmemelidir (MUST NOT).

#### Scenario: AC-blocking-015 Favori bildirim üretmez
- **GIVEN** `ali` kullanıcısının bir makalesi vardır ve `ali`, `veli` kullanıcısını engellemiştir
- **WHEN** `veli` makaleyi favoriler
- **THEN** favori cevabında `article.favorited` alanı `true` olur
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-blocking-016 Etiket bildirim üretmez
- **GIVEN** `ali`, `veli` kullanıcısını engellemiştir ve üçüncü bir kullanıcının makalesi vardır
- **WHEN** `veli` bu makaleye `@<ali>` metinli yorum yazar
- **THEN** HTTP status 201 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-blocking-017 Eski bildirim kalır
- **GIVEN** `veli`, `ali` kullanıcısının makalesine yorum yazmıştır
- **WHEN** `ali`, `veli` kullanıcısını engeller ve bildirimlerini okur
- **THEN** `notificationsCount` alanı `1` olur

### Requirement: Profil sayfasında engelleme düğmesi
Web uygulaması, oturumlu kullanıcıya başkasının profilinde duruma göre `Engelle: {username}` ya da `Engeli kaldır: {username}` düğmesini göstermelidir (SHALL). Düğme sayfa yenilenmeden çalışmalıdır (MUST). Kendi profilinde ve oturumsuz ziyaretçiye gösterilmemelidir (MUST NOT). İstek başarısızsa düğme değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-blocking-018 Profilden engelleme
- **GIVEN** `ali`, takip ettiği ve tek takipçisi olduğu `veli` kullanıcısının profilindedir
- **WHEN** `Engelle: <veli>` düğmesine basar
- **THEN** sayfa yenilenmeden `Engeli kaldır: <veli>` düğmesi görünür
- **AND** `Takip et: <veli>` ve `Takibi bırak: <veli>` düğmeleri bulunmaz
- **AND** `.followers-count` içinde `Takipçi: 0` metni görünür
- **AND** sayfa yenilendikten sonra `Engeli kaldır: <veli>` düğmesi görünür

#### Scenario: AC-blocking-019 Profilden engeli kaldırma
- **GIVEN** `ali`, engellediği `veli` kullanıcısının profilindedir
- **WHEN** `Engeli kaldır: <veli>` düğmesine basar
- **THEN** `Engelle: <veli>` düğmesi görünür
- **AND** `Takip et: <veli>` düğmesi görünür

#### Scenario: AC-blocking-020 Düğmenin görünmediği durumlar
- **GIVEN** `ali` ve `veli` kullanıcıları vardır
- **WHEN** `ali` kendi profilini, oturumsuz ziyaretçi `veli` profilini açar
- **THEN** iki sayfada da `Engelle:` ile başlayan bir düğme bulunmaz

#### Scenario: AC-blocking-021 Engelleme isteği başarısız olur
- **GIVEN** oturumlu kullanıcı başkasının profilindedir ve engelleme isteği 500 döner
- **WHEN** `Engelle: <username>` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Engelle: <username>` düğmesi görünür

### Requirement: Koyu temada engelleme düğmesi
Koyu temada web uygulaması, `Engelle: {username}` ve `Engeli kaldır: {username}` düğmelerinin metnini okunur göstermelidir (SHALL): metnin görünen zemine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-blocking-024 Koyu temada engelleme düğmeleri okunur
- **GIVEN** tarayıcıda koyu tema seçilidir ve `ali` giriş yapmıştır; `veli` kullanıcısını engellemiş, `ayse` kullanıcısını engellememiştir
- **WHEN** `ali` `veli` ve `ayse` profillerini açar
- **THEN** `Engeli kaldır: <veli>` düğmesinin metninin görünen zemine kontrast oranı en az `4.5` olur
- **AND** `Engelle: <ayse>` düğmesinin metninin görünen zemine kontrast oranı en az `4.5` olur

### Requirement: Engellenen kullanıcıya yorum hatası
Web uygulaması, engel nedeniyle reddedilen yorum ekleme ve düzenleme isteklerinde `.error-messages` listesinde `Bu makaleye yorum yapamazsınız` göstermeli ve yazılan metni korumalıdır (SHALL).

#### Scenario: AC-blocking-022 Sayfadan yorum ekleme reddedilir
- **GIVEN** makale yazarının engellediği kullanıcı makale sayfasındadır
- **WHEN** yorum alanına `merhaba` yazıp `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Bu makaleye yorum yapamazsınız` görünür
- **AND** yorum alanında `merhaba` metni durur

#### Scenario: AC-blocking-023 Sayfadan düzenleme reddedilir
- **GIVEN** makale yazarının engellediği kullanıcı, eski yorumunun olduğu makale sayfasındadır
- **WHEN** `Düzenle` düğmesine basar, metni `yeni` yapıp `Kaydet` düğmesine basar
- **THEN** `.error-messages` listesinde `Bu makaleye yorum yapamazsınız` görünür
- **AND** yorum kartındaki `textarea` alanında `yeni` metni durur
