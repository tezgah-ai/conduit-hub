# article-download Specification

## Purpose

Okuyucunun gördüğü bir yazıyı başlığı, yazarı, tarihi ve metniyle Markdown dosyası olarak bilgisayarına indirmesini tanımlar.

## Requirements

### Requirement: Yazıyı indirme
Web uygulaması, yazı sayfasında etiketlerin altında, sayfayı görebilen herkese `İndir` butonu göstermelidir (SHALL). Basılınca giriş istemeden `<slug>.md` adlı UTF-8 dosya inmelidir (MUST). `<slug>` yazının güncel adresidir. Buton yazdırma çıktısında görünmemelidir (MUST NOT).

#### Scenario: AC-article-download-001 Ziyaretçi yazıyı indirir
- **GIVEN** başlığı `Şehirde Yürümek` olan yayımlanmış bir yazı vardır
- **WHEN** oturumsuz ziyaretçi yazı sayfasında `İndir` butonuna basar
- **THEN** adı `<slug>.md` olan bir dosya iner
- **AND** sayfanın adresi `/article/<slug>` olarak kalır

#### Scenario: AC-article-download-002 Yazar kendi taslağını indirir
- **GIVEN** yazar kendi taslağının sayfasındadır
- **WHEN** `İndir` butonuna basar
- **THEN** adı `<slug>.md` olan bir dosya iner
- **AND** dosya taslağın gövdesini içerir

#### Scenario: AC-article-download-003 Başkasının taslağı indirilemez
- **GIVEN** bir yazarın taslağı vardır
- **WHEN** oturumsuz ziyaretçi ve başka bir kullanıcı `/article/<slug>` adresini ayrı ayrı açar
- **THEN** ikisi de bulunamadı sayfasını görür
- **AND** sayfada `İndir` butonu bulunmaz

#### Scenario: AC-article-download-004 Çıktıda buton yoktur
- **GIVEN** ziyaretçi yayımlanmış bir yazının sayfasındadır
- **WHEN** sayfa yazdırma görünümünde gösterilir
- **THEN** `İndir` butonu görünmez

### Requirement: Dosyanın içeriği
Dosya sırasıyla `# <başlık>` satırı, `- Yazar: <username>` ve `- Tarih: <tarih>` satırları ve gövdenin Markdown kaynağından oluşmalıdır (SHALL). Bu üç bölüm birer boş satırla ayrılmalıdır. Tarih sayfadaki biçimde olmalı, gövde değiştirilmeden yazılmalı ve dosya tek satır sonuyla bitmelidir (MUST).

#### Scenario: AC-article-download-005 Başlık, yazar, tarih ve metin
- **GIVEN** gövdesinde ara başlık, kalın metin, link, kod bloğu ve Türkçe harfler olan, satır sonuyla bitmeyen yayımlanmış bir yazı vardır
- **WHEN** ziyaretçi `İndir` butonuna basar
- **THEN** dosyanın içeriği tam olarak `# <başlık>`, boş satır, `- Yazar: <username>`, `- Tarih: <sayfadaki tarih>`, boş satır, gövdenin kaynağı ve bir satır sonudur

### Requirement: İçerik uyarılı yazının indirilmesi
İçerik uyarılı yazıda dosya, `Tarih` satırının hemen altında `- İçerik uyarısı: <uyarı>` satırını taşımalıdır (SHALL). Uyarıyı henüz onaylamamış okuyucuya `İndir` butonu gösterilmemelidir (MUST NOT).

#### Scenario: AC-article-download-006 Uyarı onaylanmadan indirilemez
- **GIVEN** içerik uyarılı yayımlanmış bir yazı vardır
- **WHEN** ziyaretçi yazı sayfasını açar ve uyarıyı onaylamaz
- **THEN** sayfada `İndir` butonu bulunmaz

#### Scenario: AC-article-download-007 Uyarı dosyaya yazılır
- **GIVEN** ziyaretçi içerik uyarılı bir yazının sayfasında `Yine de oku` butonuna basmıştır
- **WHEN** `İndir` butonuna basar
- **THEN** inen dosyada `- Tarih:` satırının hemen altındaki satır `- İçerik uyarısı: <uyarı>` olur
