## MODIFIED Requirements

### Requirement: Çıktıda yalnızca yazı vardır
Web uygulaması, makale sayfasının yazdırma görünümünde (`print` medya türü) yalnızca makalenin başlığını, yazarın adını, gövdesini ve adresini göstermelidir (SHALL). Menü, footer, butonlar, içindekiler, etiketler, sıradaki yazı, yorumlar ve başlık alanının öteki bilgileri görünmemelidir (MUST NOT). Makale gösterilemiyorsa ekrandaki bulunamadı ya da yükleme hatası mesajı çıktıda da görünmelidir (MUST).

#### Scenario: AC-article-print-001 Ziyaretçinin çıktısı
- **GIVEN** açıklaması, etiketi, `##` başlığı ve bir yorumu olan, altında `Sıradaki yazı` önerilen bir makalenin sayfası oturumsuz ziyaretçide açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** makale başlığı, yazarın username'i ve gövde paragrafı görünür
- **AND** `.navbar` ve `footer` görünmez
- **AND** `İşlemler` çubuğu ve `Takip et` butonu görünmez
- **AND** `İçindekiler`, etiketler, `Sıradaki yazı` ve yorum metni görünmez
- **AND** makalenin açıklaması, tarihi, okuma süresi ve yazarın avatarı görünmez

#### Scenario: AC-article-print-002 Yazarın çıktısı
- **GIVEN** yazar kendi yayımlanmış makalesinin sayfasında `Diğer işlemler` menüsünü açmıştır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** makale başlığı ve gövde paragrafı görünür
- **AND** `Makaleyi Düzenle`, `Makaleyi Sil` ve yorum yazma kutusu görünmez
- **AND** okuyucu sayısı görünmez

#### Scenario: AC-article-print-008 Devam butonu çıktıda yoktur
- **GIVEN** ilerlemesi `50` olan oturumlu kullanıcı çok uzun bir makalenin sayfasında `Kaldığın yerden devam et` butonunu görmektedir
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `Kaldığın yerden devam et` butonu görünmez
- **AND** makale başlığı ve gövde görünür

#### Scenario: AC-article-print-010 Olmayan makalenin çıktısı
- **GIVEN** ziyaretçi `/article/no-such-article` adresinde `Sayfa bulunamadı` ekranını görmektedir
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `Sayfa bulunamadı` metni görünür

#### Scenario: AC-article-print-011 Yüklenemeyen makalenin çıktısı
- **GIVEN** makale isteği 500 döndüğü için ziyaretçinin makale sayfasında `İstek tamamlanamadı` metni görünmektedir
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `İstek tamamlanamadı` metni görünür
- **AND** `.navbar` ve `footer` görünmez
