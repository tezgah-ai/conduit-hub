# article-print Specification

## Purpose

Makale sayfası kâğıda ya da PDF'e yazdırılırken çıktıda neyin, hangi renklerle ve hangi adresle yer alacağını tanımlar.

## Requirements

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

### Requirement: Çıktının altında yazının adresi
Web uygulaması, yazdırma görünümünde gövdenin altında makalenin tam adresini (sitenin kökü ve `/article/<slug>`) bir kez yazı olarak göstermelidir (SHALL). Bu adres satırı ekran görünümünde görünmemelidir (MUST NOT).

#### Scenario: AC-article-print-003 Adres gövdenin altındadır
- **GIVEN** ziyaretçi yayımlanmış bir makalenin sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** sitenin kökü ve `/article/<slug>` ile oluşan adresin tamamı görünür
- **AND** adres, gövdenin son paragrafının altındadır

#### Scenario: AC-article-print-004 Adres ekranda görünmez
- **GIVEN** ziyaretçi yayımlanmış bir makalenin sayfasındadır
- **WHEN** sayfa ekran görünümünde gösterilir
- **THEN** makalenin tam adresi sayfada yazı olarak görünmez

### Requirement: Çıktı beyaz zemine basılır
Web uygulaması, makale sayfasının yazdırma görünümünü tema ve zemin seçimi ne olursa olsun beyaz zeminde göstermelidir (SHALL). Başlık, yazar adı, gövde yazıları ve adres beyaza en az 4.5 kontrastla okunmalıdır (MUST).

#### Scenario: AC-article-print-005 Koyu temada çıktı
- **GIVEN** koyu temadaki ziyaretçi, gövdesinde paragraf, bağlantı ve kod bloğu olan bir makalenin sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** başlığın, yazar adının, paragrafın, bağlantının, kodun ve adresin arkasındaki görünen zemin `rgb(255, 255, 255)` olur
- **AND** bu yazıların her birinin o zemine kontrast oranı en az 4.5 olur

#### Scenario: AC-article-print-006 Kâğıt zemin seçiliyken çıktı
- **GIVEN** ziyaretçi makale sayfasında `Kâğıt` zeminini seçmiştir
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** başlığın ve gövde paragrafının arkasındaki görünen zemin `rgb(255, 255, 255)` olur

### Requirement: Uzun satırlar kâğıttan taşmaz
Web uygulaması, yazdırma görünümünde uzun kod satırlarını ve boşluksuz uzun sözcükleri alt satıra sarmalıdır (SHALL).

#### Scenario: AC-article-print-007 Uzun kod satırı ve uzun sözcük
- **GIVEN** başlığında 100, gövdesinde 300 karakterlik boşluksuz bir sözcük ve 300 karakterlik bir kod satırı olan bir makalenin sayfası 794 px genişlikte açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** kod bloğunun `scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** `.article-page` öğesinin `scrollWidth` değeri 794'ü aşmaz

### Requirement: Tablo kâğıttan taşmaz
Web uygulaması, yazdırma görünümünde tablonun bütün sütunlarını sayfa genişliği içinde göstermelidir (SHALL). Sığmayan tabloda hücre metni alt satıra sarılmalıdır (MUST).

#### Scenario: AC-article-print-009 Geniş tablonun çıktısı
- **GIVEN** gövdesinde 8 sütunlu, her hücresinde 12 harfli bir sözcük olan bir tablo bulunan bir makalenin sayfası 794 px genişlikte açıktır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** her hücrenin sağ kenarı 794 px'i aşmaz
- **AND** `.table-scroll` öğesinin `scrollWidth` değeri `clientWidth` değerini aşmaz
