# localization Specification

## Purpose

Web uygulamasının arayüz metinlerini, tarihlerini ve hata mesajlarını kullanıcıya Türkçe göstermesini tanımlar.

## Requirements

### Requirement: Türkçe sayfa dili ve sabit metinler
Web uygulaması, sayfanın dilini `tr` olarak bildirmeli ve arayüzün sabit metinlerini Türkçe göstermelidir (SHALL).

#### Scenario: AC-localization-001 Sayfa dili
- **GIVEN** web uygulaması çalışıyor
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `html` öğesinin `lang` değeri `tr` olur

#### Scenario: AC-localization-002 Ana sayfa metinleri
- **GIVEN** yayımlanmış en az bir makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.banner` içinde `Bilginizi paylaşabileceğiniz bir yer.` metni görünür
- **AND** `.sidebar` içinde `Popüler Etiketler` metni görünür
- **AND** makale kartında `Devamını oku...` metni görünür

#### Scenario: AC-localization-003 Boş makale listesi
- **GIVEN** `no-tag-<benzersiz>` etiketli makale yoktur
- **WHEN** ziyaretçi `/tag/no-tag-<benzersiz>` adresini açar
- **THEN** `.empty-feed-message` metni `Henüz makale yok.` olur

#### Scenario: AC-localization-004 Kayıt sayfası metinleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/register` adresini açar
- **THEN** `/login` adresine giden linklerden birinin metni `Hesabınız var mı?` olur
- **AND** `input[name="username"]` alanının `placeholder` değeri `Kullanıcı adı` olur
- **AND** `input[name="email"]` alanının `placeholder` değeri `E-posta` olur
- **AND** `input[name="password"]` alanının `placeholder` değeri `Şifre` olur

#### Scenario: AC-localization-005 Giriş sayfası linki
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/login` adresini açar
- **THEN** `/register` adresine giden linklerden birinin metni `Hesabınız yok mu?` olur

#### Scenario: AC-localization-006 Editor alanları
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/editor` adresini açar
- **THEN** `input[name="title"]` alanının `placeholder` değeri `Makale başlığı` olur
- **AND** `input[name="description"]` alanının `placeholder` değeri `Makale ne hakkında?` olur
- **AND** `textarea[name="body"]` alanının `placeholder` değeri `Makalenizi yazın (Markdown)` olur
- **AND** `input[name="publishAt"]` alanının `aria-label` değeri `Yayın zamanı` olur

#### Scenario: AC-localization-007 Ayarlar sayfası metinleri
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** `h1` metni `Ayarlarınız` olur
- **AND** `input[name="image"]` alanının `placeholder` değeri `Profil resmi adresi (URL)` olur
- **AND** `input[name="username"]` alanının `placeholder` değeri `Kullanıcı adı` olur
- **AND** `textarea[name="bio"]` alanının `placeholder` değeri `Kısaca kendinizden bahsedin` olur
- **AND** `input[name="email"]` alanının `placeholder` değeri `E-posta` olur
- **AND** `input[name="password"]` alanının `placeholder` değeri `Yeni şifre` olur
- **AND** `input[name="currentPassword"]` alanının `placeholder` değeri `Mevcut şifre` olur
- **AND** sayfada `Hesabınızı silmek kalıcıdır ve geri alınamaz. Makaleleriniz (taslaklar dahil) ve yorumlarınız da silinir.` metni görünür

#### Scenario: AC-localization-008 Oturumsuz ziyaretçiye yorum çağrısı
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve bir makale vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** sayfada `Yorum eklemek için giriş yapın ya da kayıt olun.` metni görünür
- **AND** `.article-page` içinde `giriş yapın` metinli link `/login` adresine gider
- **AND** `.article-page` içinde `kayıt olun` metinli link `/register` adresine gider

#### Scenario: AC-localization-009 Yorum erişilebilirlik adları
- **GIVEN** yorum sahibi kendi yorumu olan makale sayfasındadır
- **WHEN** yorum kartındaki `Düzenle` düğmesine basar
- **THEN** yorum kartındaki `textarea` alanının `aria-label` değeri `Yorumu düzenle` olur
- **AND** `.ion-trash-a` simgesinin `aria-label` değeri `Yorumu sil` olur

#### Scenario: AC-localization-010 Boş bildirim metni
- **GIVEN** yeni bir kullanıcının hiç bildirimi yoktur
- **WHEN** kullanıcı `/notifications` adresini açar
- **THEN** `h1` metni `Bildirimler` olur
- **AND** `.empty-notifications-message` metni `Henüz bildirim yok.` olur

#### Scenario: AC-localization-016 Arama kutusu metinleri
- **GIVEN** web uygulaması çalışıyor
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `input[name="q"]` alanının `placeholder` değeri `Makale ara` olur
- **AND** `input[name="q"]` alanının `aria-label` değeri `Makale ara` olur

#### Scenario: AC-localization-017 Şifre yenileme sayfalarının metinleri
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi önce `/forgot-password`, sonra `/reset-password?token=abc` adresini açar
- **THEN** ilk sayfada `h1` metni `Şifremi unuttum` olur
- **AND** ilk sayfada `input[name="email"]` alanının `placeholder` değeri `E-posta` olur
- **AND** ikinci sayfada `h1` metni `Şifre yenileme` olur
- **AND** ikinci sayfada `input[name="password"]` alanının `placeholder` değeri `Yeni şifre` olur

#### Scenario: AC-localization-018 Token'sız yenileme adresi
- **GIVEN** ziyaretçi `/reset-password` adresini `token` parametresi olmadan açmıştır
- **WHEN** bir şifre yazıp `Şifreyi yenile` butonuna basar
- **THEN** `.error-messages` listesinde `Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş` görünür

### Requirement: Türkçe tarih biçimi
Web uygulaması, makale ve yorum tarihlerini gün, Türkçe ay adı ve yıl sırasıyla göstermelidir (SHALL).

#### Scenario: AC-localization-011 Makale ve yorum tarihi
- **GIVEN** API, `createdAt` değeri `2026-01-15T12:00:00Z` olan bir makale ve aynı değerli bir yorum döner
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.article-meta .date` metni `15 Ocak 2026` olur
- **AND** yorum kartındaki tarih metni `15 Ocak 2026` olur

### Requirement: Türkçe hata mesajları
Web uygulaması, `.error-messages` listesinde API'nin alan ve mesaj çiftini Türkçe bir cümle olarak göstermeli, karşılığı olmayan çift için `İstek tamamlanamadı` göstermelidir (SHALL). API cevapları değişmemelidir (MUST NOT).

#### Scenario: AC-localization-012 Geçersiz ve uzun alanlar
- **GIVEN** ziyaretçi `/register` sayfasındadır
- **WHEN** 101 karakterlik bir username, `not-an-email` e-postası ve bir şifre ile formu gönderir
- **THEN** `.error-messages` listesinde `Kullanıcı adı en fazla 100 karakter olabilir` görünür
- **AND** `.error-messages` listesinde `E-posta geçersiz` görünür

#### Scenario: AC-localization-013 Yetki hatası
- **GIVEN** yazar kendi makalesinin sayfasındadır ve silme isteği 403 ile `{"errors": {"article": ["forbidden"]}}` döner
- **WHEN** `Diğer işlemler` menüsünden `Makaleyi Sil` seçer ve onay penceresinde `Makaleyi Sil` butonuna basar
- **THEN** `.error-messages` listesinde `Bu makale için yetkiniz yok` görünür

#### Scenario: AC-localization-014 Karşılığı olmayan hata
- **GIVEN** yorum ekleme isteği 422 ile `{"errors": {"body": ["something unexpected"]}}` döner
- **WHEN** giriş yapmış kullanıcı `Yorum Gönder` butonuna basar
- **THEN** `.error-messages` listesinde `İstek tamamlanamadı` görünür
- **AND** sayfada `something unexpected` metni bulunmaz

### Requirement: Kullanıcı içeriği çevrilmez
Web uygulaması, kullanıcının yazdığı başlık, açıklama, gövde, etiket, yorum, `bio` ve username değerlerini yazıldığı gibi göstermelidir (SHALL).

#### Scenario: AC-localization-015 İngilizce içerik korunur
- **GIVEN** başlığı `Sign in`, etiketi `Settings` olan bir makale vardır
- **WHEN** ziyaretçi makale sayfasını açar
- **THEN** `.article-page` içinde `h1` metni `Sign in` olur
- **AND** `.tag-list` içinde `Settings` etiketi görünür
