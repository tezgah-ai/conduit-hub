# article-recommendations Specification

## Purpose

Kullanıcının beğendiği bir yazıyı kendisini takip eden bir kişiye kısa bir notla önermesini ve alıcının bundan bildirimle haberdar olmasını tanımlar.

## Requirements

### Requirement: Yazıyı takipçiye önerme
Sistem, geçerli token'lı `POST /api/articles/:slug/recommendations` isteğindeki `recommendation.recipient` takipçisine öneriyi kaydetmeli, 201 ile `recommendation` (`recipient`, `note`, `createdAt`) döndürmeli ve alıcıya `recommendation` türünde bildirim oluşturmalıdır (SHALL). `note` isteğe bağlıdır; kenar boşlukları atılmalı, boş kalırsa `null` olmalıdır (MUST).

#### Scenario: AC-article-recommendations-001 Notlu öneri alıcıya bildirilir
- **GIVEN** `veli`, `ali` kullanıcısını takip etmektedir ve yayımlanmış bir makale vardır
- **WHEN** `ali` `{"recommendation": {"recipient": "<veli>", "note": "  Bunu sevebilirsin  "}}` gövdesiyle öneri gönderir
- **THEN** HTTP status 201 döner
- **AND** `recommendation.recipient` `<veli>`, `recommendation.note` `Bunu sevebilirsin` olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notifications[0].type` `recommendation`, `notifications[0].actor.username` `<ali>` olur
- **AND** `notifications[0].article.slug` makalenin `slug` değeri, `notifications[0].recommendation.note` `Bunu sevebilirsin` olur

#### Scenario: AC-article-recommendations-002 Not isteğe bağlıdır
- **GIVEN** `veli` ve `ayse`, `ali` kullanıcısını takip etmektedir
- **WHEN** `ali` kendi yayımlanmış makalesini `veli` için `note` alanı olmadan, `ayse` için `note` değeri `"   "` ile önerir
- **THEN** iki istek de HTTP status 201 döner
- **AND** iki cevapta da `recommendation.note` `null` olur

### Requirement: Alıcının takipçi olması
Sistem, alıcı istek anında gönderenin takipçisi değilse, gönderenin kendisiyse ya da böyle bir kullanıcı yoksa 422 ve `{"errors": {"recipient": ["not a follower"]}}` döndürmeli, bildirim oluşturmamalıdır (SHALL). İki kullanıcıdan biri ötekini engellemişken de aynı cevap dönmelidir (MUST).

#### Scenario: AC-article-recommendations-003 Takipçi olmayana öneri
- **GIVEN** `veli`, `ali` kullanıcısını takip etmemektedir
- **WHEN** `ali` bir makaleyi sırayla `<veli>`, `<ali>` ve var olmayan bir username için önerir
- **THEN** üç istek de HTTP status 422 döner
- **AND** üç gövde de `{"errors": {"recipient": ["not a follower"]}}` olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur

#### Scenario: AC-article-recommendations-004 Engel varken öneri
- **GIVEN** `veli` ve `ayse`, `ali` kullanıcısını takip ederken `ali` `veli` kullanıcısını, `ayse` de `ali` kullanıcısını engellemiştir
- **WHEN** `ali` bir makaleyi `<veli>` ve `<ayse>` için önerir
- **THEN** iki istek de 422 ile `{"errors": {"recipient": ["not a follower"]}}` döner
- **AND** `veli` ve `ayse` bildirimlerinde `recommendation` türünde öğe bulunmaz

### Requirement: Aynı yazı aynı kişiye bir kez
Sistem, gönderen aynı makaleyi aynı alıcıya daha önce önerdiyse yeni isteği 422 ve `{"errors": {"recommendation": ["already sent"]}}` ile reddetmelidir (SHALL). Aynı anda gelen iki istekten yalnızca biri kabul edilmelidir (MUST).

#### Scenario: AC-article-recommendations-005 İkinci öneri reddedilir
- **GIVEN** `ali` bir makaleyi takipçisi `veli` için önermiştir
- **WHEN** `ali` aynı makaleyi `veli` için yeniden önerir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"recommendation": ["already sent"]}}` olur
- **AND** `veli` kullanıcısının `recommendation` türündeki bildirim sayısı `1` olur

#### Scenario: AC-article-recommendations-006 Aynı anda iki öneri
- **GIVEN** `veli`, `ali` kullanıcısını takip etmektedir
- **WHEN** `ali` aynı makaleyi `veli` için iki istekle aynı anda önerir
- **THEN** isteklerden biri 201, öteki 422 döner
- **AND** `veli` kullanıcısının `recommendation` türündeki bildirim sayısı `1` olur

### Requirement: Günlük öneri sınırı
Sistem, gönderenin son 24 saatte on kabul edilmiş önerisi varsa yenisini 422 ve `{"errors": {"recommendation": ["daily limit reached"]}}` ile reddetmelidir (SHALL). Önerilen makale kalıcı olarak ya da alıcının hesabı silinse de kabul edilmiş öneri sayılmaya devam etmelidir (MUST). Reddedilen istek sınırdan düşmemelidir (MUST NOT).

#### Scenario: AC-article-recommendations-007 On birinci öneri reddedilir
- **GIVEN** `ali` kullanıcısının takipçisi `veli` ve on bir yayımlanmış makale vardır; `ali` dokuz makaleyi `veli` için önermiş ve bunlardan birini yeniden önerip `already sent` almıştır
- **WHEN** `ali` onuncu ve on birinci makaleyi sırayla `veli` için önerir
- **THEN** onuncu makale için HTTP status 201 döner
- **AND** on birinci makale için 422 ile `{"errors": {"recommendation": ["daily limit reached"]}}` döner

#### Scenario: AC-article-recommendations-022 Makaleyi kalıcı silmek sınırı açmaz
- **GIVEN** `ali` kendi on makalesini takipçisi `veli` için önermiş, sonra bunlardan birini silip silinen yazılardan kalıcı olarak da silmiştir
- **WHEN** `ali` yayımlanmış başka bir makaleyi `veli` için önerir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"recommendation": ["daily limit reached"]}}` olur

#### Scenario: AC-article-recommendations-023 Alıcının hesabını silmesi sınırı açmaz
- **GIVEN** `veli` ve `ayse`, `ali` kullanıcısını takip etmektedir; `ali` on makaleyi `veli` için önermiş, sonra `veli` hesabını silmiştir
- **WHEN** `ali` bu makalelerden birini `ayse` için önerir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"recommendation": ["daily limit reached"]}}` olur

### Requirement: Öneri alanlarının doğrulanması
Sistem, `recipient` eksik ya da boşsa `can't be blank`, string değilse `is invalid` hatasını `errors.recipient` içinde; `note` string ya da `null` değilse `is invalid`, kenar boşlukları atıldıktan sonra 280 karakterden uzunsa `is too long (maximum is 280 characters)` hatasını `errors.note` içinde 422 ile döndürmelidir (SHALL).

#### Scenario: AC-article-recommendations-008 Eksik ve yanlış tipte alan
- **GIVEN** `veli`, `ali` kullanıcısını takip etmektedir
- **WHEN** `ali` sırayla `{}`, `{"recommendation": {"recipient": 5}}` ve `{"recommendation": {"recipient": "<veli>", "note": 5}}` gövdeli istekler gönderir
- **THEN** üç istek de HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"recipient": ["can't be blank"]}}`, `{"errors": {"recipient": ["is invalid"]}}` ve `{"errors": {"note": ["is invalid"]}}` olur

#### Scenario: AC-article-recommendations-009 Not uzunluk sınırı
- **GIVEN** `veli`, `ali` kullanıcısını takip etmektedir
- **WHEN** `ali` aynı makaleyi `veli` için önce 281, sonra 280 karakterlik notla önerir
- **THEN** ilk istek 422 ile `{"errors": {"note": ["is too long (maximum is 280 characters)"]}}` döner
- **AND** ikinci istek HTTP status 201 döner

### Requirement: Önerilebilen makaleler ve oturum
Öneri adresindeki `GET` ve `POST`, token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Makale yoksa, taslaksa, yayın zamanı gelmemişse ya da silinmişse, yazarı için de 404 ve `{"errors": {"article": ["not found"]}}` dönmelidir (MUST).

#### Scenario: AC-article-recommendations-010 Taslak ve olmayan makale
- **GIVEN** `ali` kullanıcısının bir taslağı ve takipçisi `veli` vardır
- **WHEN** `ali` taslağı ve var olmayan bir `slug` değerini `veli` için önerir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki gövde de `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-article-recommendations-011 Oturumsuz istek
- **GIVEN** yayımlanmış bir makale vardır
- **WHEN** istemci `Authorization` header'ı olmadan öneri adresine `GET` ve `POST` gönderir
- **THEN** iki istek de HTTP status 401 döner
- **AND** iki gövde de `{"errors": {"token": ["is missing"]}}` olur

### Requirement: Öneri alıcılarının listesi
`GET /api/articles/:slug/recommendations`, 200 ile token sahibinin bütün takipçilerini `followers` dizisinde username sırasıyla, `username`, `image` ve `recommended` alanlarıyla döndürmelidir (SHALL). Token sahibi, kendisini takip ettiği kayıtlı olsa da listede bulunmamalıdır (MUST NOT). `recommended`, bu makale o kişiye önerildiyse `true` olmalıdır (MUST).

#### Scenario: AC-article-recommendations-012 Takipçi listesi
- **GIVEN** `b-veli` ve `a-ayse` adlı kullanıcılar `ali` kullanıcısını takip etmektedir, `ali` bir makaleyi `b-veli` için önermiştir ve takip etmeyen başka bir kullanıcı vardır
- **WHEN** `ali` bu makale için `GET /api/articles/:slug/recommendations` çağırır
- **THEN** HTTP status 200 döner
- **AND** `followers` dizisindeki username'ler sırasıyla `a-ayse`, `b-veli` olur
- **AND** `recommended` değerleri sırasıyla `false`, `true` olur

### Requirement: Öneri bildirimini kapatma
Alıcı `recommendation` türünü kapatmışsa sistem bildirim oluşturmamalıdır (MUST NOT). Öneri yine 201 ile kabul edilmeli, bir kez kuralına ve günlük sınıra sayılmalıdır (SHALL). Gönderene alıcının tercihi bildirilmemelidir (MUST NOT).

#### Scenario: AC-article-recommendations-013 Kapatan bildirim almaz
- **GIVEN** takipçi `veli` `notificationPreferences.recommendation` değerini `false` yapmıştır
- **WHEN** `ali` bir makaleyi `veli` için iki kez önerir
- **THEN** ilk istek HTTP status 201 döner
- **AND** ikinci istek 422 ile `{"errors": {"recommendation": ["already sent"]}}` döner
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur

### Requirement: Hesap silinince öneriler
Gönderen ya da alıcı hesabını silince sistem ilgili önerileri ve bildirimlerini silmelidir (SHALL).

#### Scenario: AC-article-recommendations-014 Gönderen hesabını siler
- **GIVEN** `ali` başka bir yazarın makalesini takipçisi `veli` için önermiştir
- **WHEN** `ali` hesabını siler
- **THEN** HTTP status 204 döner
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` `0` olur

### Requirement: Makale sayfasından önerme
Web uygulaması, oturumlu kullanıcıya yayımlanmış makalenin `İşlemler` çubuğunda `Öner` butonunu göstermelidir (SHALL). Açılan panelde `select[name="recipient"]`, `textarea[name="note"]` ve `Gönder` bulunmalıdır. Başarıda `Öneri gönderildi` görünmeli, not boşalmalıdır (MUST). Oturumsuz ziyaretçide ve taslakta buton bulunmamalıdır (MUST NOT).

#### Scenario: AC-article-recommendations-015 Panelden öneri gönderme
- **GIVEN** `ali`, takipçisi `veli` varken bir makale sayfasındadır
- **WHEN** `Öner` butonuna basar, `select[name="recipient"]` alanında `<veli>` seçer, `textarea[name="note"]` alanına `Oku bunu` yazıp `Gönder` butonuna basar
- **THEN** sayfa yenilenmeden `Öneri gönderildi` metni görünür
- **AND** `textarea[name="note"]` alanı boşalır
- **AND** `<veli> (önerildi)` seçeneği seçilemez olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notifications[0].recommendation.note` `Oku bunu` olur

#### Scenario: AC-article-recommendations-016 Butonun görünmediği durumlar
- **GIVEN** `ali` kullanıcısının yayımlanmış bir makalesi ve bir taslağı vardır
- **WHEN** oturumsuz ziyaretçi makaleyi, `ali` de taslağını açar
- **THEN** iki sayfada da `Öner` butonu bulunmaz

#### Scenario: AC-article-recommendations-017 Takipçisi olmayan kullanıcı
- **GIVEN** takipçisi olmayan bir kullanıcı bir makale sayfasındadır
- **WHEN** `Öner` butonuna basar
- **THEN** `Önerebileceğiniz bir takipçiniz yok.` metni görünür
- **AND** `Gönder` butonu bulunmaz

#### Scenario: AC-article-recommendations-018 Dar ekranda panel
- **GIVEN** takipçisi olan oturumlu kullanıcı 360x740 px görünümde bir makale sayfasındadır
- **WHEN** `Öner` butonuna basar
- **THEN** `select[name="recipient"]`, `textarea[name="note"]` ve `Gönder` görünüm alanının içindedir
- **AND** sayfa yana kaymaz

### Requirement: Öneri panelinde öğeler yapışık durmaz
Web uygulaması `Öner` panelinde alıcı kutusu, not kutusu ve `Gönder` düğmesi arasında en az 8 px dikey boşluk bırakmalıdır (SHALL). `Gönder` düğmesi ile onay metni ya da hata listesi arasında da en az 8 px boşluk olmalıdır (MUST).

#### Scenario: AC-article-recommendations-021 Paneldeki boşluklar
- **GIVEN** takipçisi olan kullanıcı 1280x720 ve 360x740 px görünümlerde `Öner` panelini açıp alıcıyı seçmiştir
- **WHEN** önce 281 karakterlik, sonra kısa bir notla `Gönder` butonuna basar
- **THEN** `select[name="recipient"]` alanının alt kenarı ile `textarea[name="note"]` alanının üst kenarı arasında en az 8 px vardır
- **AND** `textarea[name="note"]` alanının alt kenarı ile `Gönder` butonunun üst kenarı arasında en az 8 px vardır
- **AND** ilk gönderimde `Gönder` butonu ile `.error-messages` listesi arasında en az 8 px dikey boşluk vardır
- **AND** ikinci gönderimde `Gönder` butonu ile `Öneri gönderildi` metni arasında en az 8 px dikey boşluk vardır

### Requirement: Öneri hataları
Web uygulaması, reddedilen öneride panelde `.error-messages` listesinde Türkçe mesajı göstermeli ve yazılan notu korumalıdır (SHALL): `Bu yazıyı bu kişiye zaten önerdiniz`, `Günde en fazla on öneri gönderebilirsiniz`, `Bu kişi takipçiniz değil`, `Metin en fazla 280 karakter olabilir`.

#### Scenario: AC-article-recommendations-019 Uzun not mesajı
- **GIVEN** takipçisi olan kullanıcı `Öner` panelinde alıcıyı seçmiştir
- **WHEN** 281 karakterlik notla `Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `Metin en fazla 280 karakter olabilir` görünür
- **AND** `textarea[name="note"]` alanında yazılan metin durur

### Requirement: Bildirimler sayfasında öneri
Web uygulaması, öneri bildirimini `/notifications` sayfasında `<username>, <başlık> makalesini size önerdi` cümlesiyle `.notification-item` öğesi olarak göstermelidir (SHALL). Not varsa öğede düz metin olarak görünmelidir (MUST). Öğedeki link makaleye gitmelidir (MUST).

#### Scenario: AC-article-recommendations-020 Öneri bildirimi makaleye götürür
- **GIVEN** `veli` kullanıcısının `<b>bak</b>` notlu bir öneri bildirimi vardır
- **WHEN** `veli` `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkte `<ali>, <başlık> makalesini size önerdi` cümlesi vardır
- **AND** aynı linkte `<b>bak</b>` metni yazıldığı gibi görünür
- **AND** adres `/article/<slug>` olur
