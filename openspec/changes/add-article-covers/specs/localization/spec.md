## MODIFIED Requirements

### Requirement: Türkçe sayfa dili ve sabit metinler
Web uygulaması, sayfanın dilini `tr` olarak bildirmeli ve arayüzün sabit metinlerini Türkçe göstermelidir (SHALL).

#### Scenario: AC-localization-001 Sayfa dili
- **GIVEN** web uygulaması çalışıyor
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `html` öğesinin `lang` değeri `tr` olur

#### Scenario: AC-localization-002 Ana sayfa metinleri
- **GIVEN** yayımlanmış en az bir makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.sidebar` içinde `Popüler Etiketler` metni görünür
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
