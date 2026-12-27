## ADDED Requirements

### Requirement: Ayarlar sayfasının bölümleri
`/settings` sayfası `h2` başlıklı dört bölümden oluşmalıdır (SHALL): `Profil`, `Verileriniz`, `Oturum`, `Hesabı sil`. Her başlığın altında `docs/design/kanal.html`'deki kısa açıklaması bulunur; `Hesabı sil` bölümünde bugünkü uyarı metni kalır. 900 px ve üstünde başlık içeriğin solunda, altında ise üstünde durmalıdır (MUST).

#### Scenario: AC-settings-031 Bölüm başlıkları
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** sayfadaki `h2` başlıkları sırayla `Profil`, `Verileriniz`, `Oturum`, `Hesabı sil` olur
- **AND** `Ayarları Kaydet`, `Verilerimi İndir`, `Çıkış Yap` ve `Hesabı Sil` butonları sırayla bu bölümlerin başlığından sonra, bir sonraki başlıktan önce gelir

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
