## MODIFIED Requirements

### Requirement: Ayarlar sayfasının bölümleri
`/settings` sayfası `h2` başlıklı altı bölümden oluşmalıdır (SHALL): `Profil`, `Bildirimler`, `Verileriniz`, `Silinen yazılar`, `Oturum`, `Hesabı sil`. Her başlığın altında `docs/design/kanal.html`'deki kısa açıklaması, `Bildirimler` altında `Kapattığınız türden yeni bildirim gelmez.`, `Silinen yazılar` altında `Silinenler 30 gün saklanır.` bulunur; `Hesabı sil`de bugünkü uyarı kalır. 900 px ve üstünde başlık içeriğin solunda, altında üstünde durmalıdır (MUST).

#### Scenario: AC-settings-031 Bölüm başlıkları
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** sayfadaki `h2` başlıkları sırayla `Profil`, `Bildirimler`, `Verileriniz`, `Silinen yazılar`, `Oturum`, `Hesabı sil` olur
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
