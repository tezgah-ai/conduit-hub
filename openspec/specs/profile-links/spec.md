# profile-links Specification

## Purpose

Kullanıcının profiline, başka yerlerde bulunabileceği adresleri ad ve web adresiyle sıralı bir liste olarak eklemesini ve herkesin bunları profil sayfasında görmesini tanımlar.

## Requirements

### Requirement: Adreslerin kaydedilmesi
Sistem, `PUT /api/user` ile gönderilen `user.links` listesini (`name`, `url` çiftleri) eski listenin yerine gönderilen sırayla saklamalıdır (SHALL). `user` ve `profile` cevapları listeyi `links` alanında taşımalı; adres yoksa alan boş dizi olmalıdır (MUST).

#### Scenario: AC-profile-links-001 Adres ekleme
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `PUT /api/user` isteğini iki öğeli `user.links` ile gönderir, sonra istemci `GET /api/profiles/<username>` isteğini token'sız gönderir
- **THEN** ilk cevap 200 döner ve `user.links` iki öğeyi gönderilen sırayla içerir
- **AND** profil cevabındaki `profile.links` aynı `name` ve `url` değerlerini aynı sırayla içerir

#### Scenario: AC-profile-links-002 Adresi olmayan kullanıcı
- **GIVEN** yeni kayıt olmuş bir kullanıcı vardır
- **WHEN** istemci `GET /api/user` ve `GET /api/profiles/<username>` çağırır
- **THEN** `user.links` alanı `[]` olur
- **AND** `profile.links` alanı `[]` olur

#### Scenario: AC-profile-links-003 Sırayı değiştirme
- **GIVEN** kullanıcının `A`, `B`, `C` sırasında üç adresi vardır
- **WHEN** kullanıcı `PUT /api/user` ile aynı adresleri `C`, `A`, `B` sırasında gönderir
- **THEN** `GET /api/profiles/<username>` cevabında adresler `C`, `A`, `B` sırasındadır

#### Scenario: AC-profile-links-004 Adres silme
- **GIVEN** kullanıcının `A` ve `B` adresleri vardır
- **WHEN** kullanıcı `PUT /api/user` isteğini önce yalnızca `B` ile, sonra `links` değeri `[]` olarak gönderir
- **THEN** ilk cevapta `user.links` yalnızca `B` adresini içerir
- **AND** ikinci cevapta `user.links` alanı `[]` olur

#### Scenario: AC-profile-links-005 Alan gönderilmeyen güncelleme
- **GIVEN** kullanıcının iki adresi vardır
- **WHEN** kullanıcı `PUT /api/user` isteğini yalnızca `bio` ile gönderir
- **THEN** cevaptaki `user.links` iki adresi aynı sırayla içerir

### Requirement: Adres sayısı ve alanlarının sınırları
Sistem en çok 5 adres kabul etmelidir (SHALL). `name` ve `url` kenar boşluğu atılarak saklanmalı, boş olmamalı; `name` en çok 50, `url` en çok 2000 karakter olmalı; `url` `http://` ya da `https://` ile başlayan, boşluksuz bir adres olmalıdır (MUST). Geçersiz istek 422 almalı ve hiçbir alanı değiştirmemelidir (MUST).

#### Scenario: AC-profile-links-006 Beş adres sınırı
- **GIVEN** kullanıcının bir adresi vardır
- **WHEN** kullanıcı `PUT /api/user` isteğini önce 6, sonra 5 adresle gönderir
- **THEN** ilk istek 422 ve `{"errors": {"links": ["can't have more than 5 items"]}}` döner
- **AND** ikinci istek 200 döner ve `user.links` 5 adres içerir

#### Scenario: AC-profile-links-007 Eksik ya da boş alan
- **GIVEN** kullanıcının hiç adresi yoktur
- **WHEN** kullanıcı `name` değeri yalnızca boşluk olan bir adresle ve `url` alanı olmayan bir adresle iki ayrı `PUT /api/user` isteği gönderir
- **THEN** ilk istek 422 ve `{"errors": {"linkName": ["can't be blank"]}}` döner
- **AND** ikinci istek 422 ve `{"errors": {"linkUrl": ["can't be blank"]}}` döner

#### Scenario: AC-profile-links-008 Bozuk adres
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `url` değeri sırasıyla `javascript:alert(1)`, `example.com` ve `https://example.com/a b` olan adreslerle üç `PUT /api/user` isteği gönderir
- **THEN** üç istek de 422 ve `{"errors": {"linkUrl": ["is invalid"]}}` döner

#### Scenario: AC-profile-links-009 Uzunluk sınırları
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı 51 karakterlik `name` ile, 2001 karakterlik `url` ile ve 50 karakterlik `name` ile 2000 karakterlik `url` taşıyan adresle üç `PUT /api/user` isteği gönderir
- **THEN** ilk istek 422 ve `{"errors": {"linkName": ["is too long (maximum is 50 characters)"]}}` döner
- **AND** ikinci istek 422 ve `{"errors": {"linkUrl": ["is too long (maximum is 2000 characters)"]}}` döner
- **AND** üçüncü istek 200 döner

#### Scenario: AC-profile-links-010 Yanlış tipte değer
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `links` değeri sırasıyla `"x"`, `null` ve `[1]` olan üç `PUT /api/user` isteği gönderir
- **THEN** üç istek de 422 ve `{"errors": {"links": ["is invalid"]}}` döner

#### Scenario: AC-profile-links-011 Kenar boşluğu atılır
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `name` değeri `  Blogum  `, `url` değeri `  https://example.com/blog  ` olan bir adres gönderir
- **THEN** `user.links[0].name` değeri `Blogum` olur
- **AND** `user.links[0].url` değeri `https://example.com/blog` olur

#### Scenario: AC-profile-links-012 Reddedilen istek kısmen uygulanmaz
- **GIVEN** `bio` değeri `null` olan kullanıcının bir adresi vardır
- **WHEN** kullanıcı `PUT /api/user` isteğini `bio` değeri `yeni` ve `url` değeri `example.com` olan bir adresle gönderir
- **THEN** HTTP status 422 döner
- **AND** `GET /api/user` cevabında `user.bio` `null` kalır ve `user.links` eski adresi içerir

### Requirement: Profil sayfasında adresler
Web uygulaması, adresi olan kullanıcının profil sayfasında `.user-info` içindeki `.profile-links` listesinde her adresi, metni adı ve hedefi web adresi olan bir link olarak kayıtlı sırayla herkese göstermelidir (SHALL). Adres yoksa liste bulunmamalıdır (MUST NOT).

#### Scenario: AC-profile-links-013 Ziyaretçi adresleri görür
- **GIVEN** iki adresi olan bir kullanıcı vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<username>` adresini açar
- **THEN** `.profile-links` içinde iki link adlarıyla kayıtlı sırada görünür
- **AND** her linkin `href` değeri o adresin `url` değeridir

#### Scenario: AC-profile-links-014 Adres yoksa liste yoktur
- **GIVEN** adresi olmayan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** sayfada `.profile-links` öğesi bulunmaz

#### Scenario: AC-profile-links-015 Telefonda uzun ad
- **GIVEN** bir adresinin adı 50 karakterlik boşluksuz metin olan bir kullanıcı vardır
- **WHEN** ziyaretçi profil sayfasını 360 piksel genişliğinde açar
- **THEN** sayfa yatay olarak kaymaz

### Requirement: Ayarlardan adres düzenleme
`/settings` sayfasının `Profil` bölümü `Adres ekle` butonuyla `Adres adı` ve `Web adresi` alanlı satır eklemeli; her satırda `Yukarı taşı`, `Aşağı taşı` ve `Adresi sil` butonları bulunmalıdır (SHALL). Değişiklikler `Ayarları Kaydet` ile kaydedilmelidir (MUST).

#### Scenario: AC-profile-links-016 Ayarlardan ekleme
- **GIVEN** adresi olmayan kullanıcı `/settings` sayfasındadır
- **WHEN** `Adres ekle` ile iki adres girer ve `Ayarları Kaydet` butonuna basar
- **THEN** sayfa yenilendiğinde iki satır girilen değerleri girilen sırayla gösterir
- **AND** kullanıcının profil sayfasında `.profile-links` iki linki aynı sırayla gösterir

#### Scenario: AC-profile-links-017 Ayarlardan sıralama
- **GIVEN** `A` ve `B` adresleri olan kullanıcı `/settings` sayfasındadır
- **WHEN** ikinci satırda `Yukarı taşı` butonuna basar ve `Ayarları Kaydet` butonuna basar
- **THEN** profil sayfasında linkler `B`, `A` sırasındadır

#### Scenario: AC-profile-links-018 Ayarlardan silme
- **GIVEN** tek adresi olan kullanıcı `/settings` sayfasındadır
- **WHEN** `Adresi sil` butonuna basar ve `Ayarları Kaydet` butonuna basar
- **THEN** profil sayfasında `.profile-links` öğesi bulunmaz

### Requirement: Ayarlarda adres satırlarının sınırları
`/settings` sayfasında 5 adres satırı varken `Adres ekle` devre dışı olmalıdır (SHALL). İki alanı da boş satır kaydedilmemeli; reddedilen kayıtta hata `.error-messages` listesinde Türkçe görünmeli ve yazılanlar korunmalıdır (MUST).

#### Scenario: AC-profile-links-019 Beşinci satırdan sonrası
- **GIVEN** kullanıcının dört adresi vardır ve `/settings` sayfasındadır
- **WHEN** `Adres ekle` butonuna basar
- **THEN** beş adres satırı görünür
- **AND** `Adres ekle` butonu devre dışıdır

#### Scenario: AC-profile-links-020 Formda bozuk adres
- **GIVEN** kullanıcı `/settings` sayfasındadır
- **WHEN** adı `Blogum`, web adresi `example.com` olan bir satır ekleyip `Ayarları Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Web adresi geçersiz` görünür
- **AND** satırın alanları `Blogum` ve `example.com` değerlerini korur

#### Scenario: AC-profile-links-021 Boş satır kaydedilmez
- **GIVEN** adresi olmayan kullanıcı `/settings` sayfasındadır
- **WHEN** `Adres ekle` butonuna basar ve alanları doldurmadan `Ayarları Kaydet` butonuna basar
- **THEN** `GET /api/user` cevabında `user.links` alanı `[]` olur
- **AND** `.error-messages` listesi görünmez

#### Scenario: AC-profile-links-022 Telefonda adres satırları
- **GIVEN** beş adresi olan kullanıcının penceresi 360x740'tır
- **WHEN** `/settings` adresini açar
- **THEN** sayfa yatay olarak kaymaz
- **AND** `Adres ekle`, `Yukarı taşı`, `Aşağı taşı` ve `Adresi sil` butonlarının yüksekliği en az 44 px'tir
