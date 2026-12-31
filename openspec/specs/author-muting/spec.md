# author-muting Specification

## Purpose

Oturumlu kullanıcının bir yazarı engellemeden sessize alarak yazılarını ana sayfa listelerinden ve kişisel akışından çıkarmasını ve geri açmasını tanımlar.

## Requirements

### Requirement: Yazarı sessize alma ve geri açma
Sistem, geçerli token'lı `POST /api/profiles/:username/mute` ile yazarı sessize almalı, `DELETE` ile geri açmalı ve 200 ile `muted` alanlı Profile döndürmelidir (SHALL). Tekrarlanan istek aynı sonucu vermeli (MUST), kendini sessize alma kaydedilmemelidir (MUST NOT). `GET /api/user/muted-authors` sessize alınan username'leri alfabetik sırayla `authors` dizisinde döndürmelidir (MUST).

#### Scenario: AC-author-muting-001 Yazarı sessize alma
- **GIVEN** yeni `ali` kullanıcısı ile adları `a` ve `b` ile başlayan iki yazar vardır
- **WHEN** `ali` önce `b`, sonra `a` için `POST /api/profiles/:username/mute` çağırır
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevapta da `profile.muted` alanı `true` olur
- **AND** `ali` kullanıcısının `GET /api/user/muted-authors` cevabı `{"authors": ["<a>", "<b>"]}` olur
- **AND** `ali` token'ı ile `GET /api/profiles/<a>` cevabında `profile.muted` alanı `true` olur

#### Scenario: AC-author-muting-002 Yazarı geri açma
- **GIVEN** `ali` takip ettiği `veli` yazarını sessize almıştır ve `veli` kullanıcısının bir makalesi vardır
- **WHEN** `ali` `DELETE /api/profiles/<veli>/mute` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.muted` alanı `false` olur
- **AND** `ali` kullanıcısının `GET /api/user/muted-authors` cevabı `{"authors": []}` olur
- **AND** `ali` kullanıcısının `GET /api/articles/feed` cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-author-muting-003 Tekrar ve kendini sessize alma
- **GIVEN** yeni `ali` ve `veli` kullanıcıları vardır
- **WHEN** `ali` `veli` için iki kez `POST`, iki kez `DELETE` gönderir, sonra kendisi için `POST .../mute` çağırır
- **THEN** beş istek de HTTP status 200 döner
- **AND** `profile.muted` değerleri sırasıyla `true`, `true`, `false`, `false`, `false` olur
- **AND** `ali` kullanıcısının `GET /api/user/muted-authors` cevabı `{"authors": []}` olur

### Requirement: Sessize alma isteği kontrolleri
Sistem, `POST`, `DELETE /api/profiles/:username/mute` ve `GET /api/user/muted-authors` isteklerinde token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Kullanıcı yoksa `POST` ve `DELETE` 404 döndürmelidir (MUST). Kimlik kontrolü kullanıcı kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-author-muting-004 Oturumsuz istekler
- **GIVEN** API çalışıyor
- **WHEN** istemci `Authorization` header'ı olmadan `/api/profiles/nobody/mute` adresine `POST` ve `DELETE`, `/api/user/muted-authors` adresine `GET` gönderir
- **THEN** üç istek de HTTP status 401 döner
- **AND** üç cevabın gövdesi `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-author-muting-005 Olmayan kullanıcı
- **GIVEN** `ali` giriş yapmıştır
- **WHEN** `ali` `/api/profiles/nobody-<benzersiz>/mute` adresine `POST` ve `DELETE` gönderir
- **THEN** iki istek de HTTP status 404 döner
- **AND** iki cevabın gövdesi `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Sessize alma gizlidir ve ilişkileri değiştirmez
Sistem, sessize alma bilgisini yalnızca sessize alan kullanıcıya göstermelidir (MUST): başkasının token'ıyla ve oturumsuz okunan profilde `muted` alanı `false` olmalıdır (SHALL). Sessize alma takipleri değiştirmemeli, yazara bildirim üretmemelidir (MUST NOT).

#### Scenario: AC-author-muting-006 Yazar sessize alındığını göremez
- **GIVEN** `ali` ve `veli` birbirini takip etmektedir ve `ali` `veli` kullanıcısını sessize almıştır
- **WHEN** `veli` `ali` profilini, oturumsuz istemci `veli` profilini okur
- **THEN** iki cevapta da `profile.muted` alanı `false` olur
- **AND** `veli` için okunan `ali` profilinde `profile.following` alanı `true` olur
- **AND** `ali` token'ı ile `GET /api/profiles/<veli>` cevabında `profile.following` alanı `true` olur
- **AND** `veli` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı yalnızca `ali` kullanıcısının takibinden gelen bildirimle `1` olur

### Requirement: Listelerde ve akışta sessize alınan yazarlar
Sistem, token'lı `GET /api/articles?hideMuted=true` ve `GET /api/articles/feed` cevaplarında token sahibinin sessize aldığı yazarların makalelerini döndürmemeli ve `articlesCount` alanında saymamalıdır (SHALL NOT). `hideMuted=true` olmayan liste ve tekil makale cevabı değişmemelidir (MUST NOT).

#### Scenario: AC-author-muting-007 hideMuted listesi yazarı gizler
- **GIVEN** `ali` `x` yazarını sessize almıştır; `x` benzersiz `t` etiketiyle `A`, başka bir yazar aynı etiketle `B` makalesini yayımlamıştır
- **WHEN** `ali` `GET /api/articles?tag=<t>&hideMuted=true` isteğini `sort` olmadan ve `sort=favorites` ile gönderir
- **THEN** iki cevapta da `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** iki cevapta da `articlesCount` alanı `1` olur

#### Scenario: AC-author-muting-008 Akış yazarı gizler
- **GIVEN** `ali` `x` yazarını ve `t` etiketini takip etmekte, `x` yazarını sessize almıştır; `x` `t` etiketli `A` makalesini yayımlamıştır
- **WHEN** `ali` `GET /api/articles/feed` çağırır
- **THEN** `articles` alanı `[]` olur
- **AND** `articlesCount` alanı `0` olur

#### Scenario: AC-author-muting-009 Adresinden okuma ve süzgeçsiz liste
- **GIVEN** `ali` tek makalesi olan `x` yazarını sessize almıştır
- **WHEN** `ali` `GET /api/articles/:slug` ve `GET /api/articles?author=<x>` çağırır
- **THEN** iki istek de HTTP status 200 döner
- **AND** liste cevabında `articlesCount` alanı `1` olur

#### Scenario: AC-author-muting-010 Silinen hesap listeden düşer
- **GIVEN** `ali` `veli` kullanıcısını sessize almıştır
- **WHEN** `veli` hesabını siler ve `ali` `GET /api/user/muted-authors` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"authors": []}` olur

### Requirement: Ana sayfada sessize alınan yazarlar
Web uygulaması, `Genel Akış`, `En Beğenilenler` ve `Akışım` listelerinde oturumlu kullanıcının sessize aldığı yazarların makalelerini göstermemelidir (SHALL NOT). Arama sonuçları, etiket, profil ve makale sayfaları bu makaleleri göstermeye devam etmelidir (MUST).

#### Scenario: AC-author-muting-011 Ana sayfa ve akış gizler
- **GIVEN** oturumlu kullanıcı `x` ve `y` yazarlarını takip etmekte, `x` yazarını sessize almıştır; `x` az önce `A`, `y` az önce `B` makalesini yayımlamıştır
- **WHEN** `/` ve `/?feed=following` adreslerini sırayla açar
- **THEN** iki sayfada da `B` makalesinin `.article-preview` kartı görünür
- **AND** iki sayfada da `A` makalesinin kartı bulunmaz

#### Scenario: AC-author-muting-012 Yazı adresinden ve aramadan açılır
- **GIVEN** oturumlu kullanıcı, başlığında benzersiz `u` kelimesi olan `A` makalesinin yazarını sessize almıştır
- **WHEN** `/?q=<u>` adresini açar, ardından `A` makalesinin `/article/:slug` adresini açar
- **THEN** arama sayfasında `A` makalesinin kartı görünür
- **AND** makale sayfasında `A` başlığı görünür

### Requirement: Profil sayfasında sessize alma butonu
Web uygulaması, oturumlu kullanıcıya başkasının profilinde `Sessize al: {username}` ya da `Sessizden çıkar: {username}` butonunu göstermeli, buton sayfa yenilenmeden çalışmalıdır (SHALL). Kendi profilinde ve ziyaretçiye gösterilmemelidir (MUST NOT). İstek başarısızsa buton değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-author-muting-013 Profilden sessize alma
- **GIVEN** oturumlu kullanıcı, takip ettiği ve bir makalesi olan `veli` yazarının profilindedir
- **WHEN** `Sessize al: <veli>` butonuna basar
- **THEN** sayfa yenilenmeden `Sessizden çıkar: <veli>` butonu görünür
- **AND** `Takibi bırak: <veli>` butonu görünür
- **AND** yazarın makalesinin `.article-preview` kartı görünür
- **AND** sayfa yenilendikten sonra `Sessizden çıkar: <veli>` butonu görünür

#### Scenario: AC-author-muting-014 Profilden geri açma
- **GIVEN** oturumlu kullanıcı sessize aldığı `veli` yazarının profilindedir
- **WHEN** `Sessizden çıkar: <veli>` butonuna basar
- **THEN** sayfa yenilenmeden `Sessize al: <veli>` butonu görünür

#### Scenario: AC-author-muting-015 Butonun görünmediği durumlar
- **GIVEN** `ali` ve `veli` kullanıcıları vardır
- **WHEN** `ali` kendi profilini, oturumsuz ziyaretçi `veli` profilini açar
- **THEN** iki sayfada da `Sessize al:` ile başlayan bir buton bulunmaz

#### Scenario: AC-author-muting-016 Sessize alma isteği başarısız olur
- **GIVEN** oturumlu kullanıcı başkasının profilindedir ve sessize alma isteği 500 döner
- **WHEN** `Sessize al: <username>` butonuna basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Sessize al: <username>` butonu görünür

### Requirement: Ayarlarda sessize alınan yazarlar
Web uygulaması, `/settings` sayfasının `Sessize alınan yazarlar` bölümünde her yazarı `.muted-author` öğesinde profil linki ve `Sessizden çıkar: {username}` butonuyla göstermelidir (SHALL). Hiç yoksa `Sessize aldığınız yazar yok` görünmelidir (MUST). Buton sayfa yenilenmeden yazarı listeden çıkarmalıdır (MUST). Liste alınamaz ya da istek başarısızsa `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-author-muting-017 Ayarlardan görme ve geri açma
- **GIVEN** oturumlu kullanıcı, az önce `A` makalesini yayımlayan `veli` yazarını sessize almış ve `/settings` sayfasındadır
- **WHEN** `.muted-author` içinde `<veli>` linkini görüp `Sessizden çıkar: <veli>` butonuna basar
- **THEN** sayfa yenilenmeden `Sessize aldığınız yazar yok` metni görünür
- **AND** ardından açılan `/` sayfasında `A` makalesinin kartı görünür

#### Scenario: AC-author-muting-018 Liste alınamaz
- **GIVEN** oturumlu kullanıcı için `GET /api/user/muted-authors` isteği 500 döner
- **WHEN** `/settings` adresini açar
- **THEN** `Sessize alınan yazarlar` bölümünde `İstek tamamlanamadı` metni görünür
- **AND** sayfada `Sessize aldığınız yazar yok` metni bulunmaz

#### Scenario: AC-author-muting-019 Geri açma başarısız olur
- **GIVEN** oturumlu kullanıcı `veli` yazarını sessize almış, `/settings` sayfasındadır ve geri açma isteği 500 döner
- **WHEN** `Sessizden çıkar: <veli>` butonuna basar
- **THEN** `Sessize alınan yazarlar` bölümünde `İstek tamamlanamadı` metni görünür
- **AND** `Sessizden çıkar: <veli>` butonu görünür

#### Scenario: AC-author-muting-020 Telefonda uzun username
- **GIVEN** ekran 360x740 px'tir ve oturumlu kullanıcı 100 karakterlik boşluksuz username'li bir yazarı sessize almıştır
- **WHEN** `/settings` ve yazarın profil sayfasını sırayla açar
- **THEN** iki sayfada da `Sessizden çıkar: {username}` butonu görünür
- **AND** `/settings` sayfası yatay kaydırılamaz
