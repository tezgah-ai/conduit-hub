## ADDED Requirements

### Requirement: Yazılanın tarayıcıda saklanması
Editör, formdaki değerler açılıştakinden farklıyken başlığı, açıklamayı, gövdeyi, etiketleri, seri adını ve yayın zamanını en geç 1 saniye içinde tarayıcıda saklamalıdır (SHALL). Yeni makalenin ve düzenlenen her makalenin kopyası ayrıdır. Kopya varken sayfa açılınca `Kaydedilmemiş yazın var` uyarısı `Geri getir` ve `At` butonlarıyla görünmeli (MUST), seçim yapılana kadar form kilitli kalmalıdır (MUST).

#### Scenario: AC-editor-010 Sekme kapanınca yazı için uyarı çıkar
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama ve gövde yazmış, 1 saniye beklemiş ve sekmeyi kaydetmeden kapatmıştır
- **WHEN** aynı tarayıcıda `/editor` adresini yeniden açar
- **THEN** `Kaydedilmemiş yazın var` metni `Geri getir` ve `At` butonlarıyla görünür
- **AND** `input[name="title"]` alanı boştur
- **AND** `input[name="title"]`, `textarea[name="body"]` ve `Makaleyi Yayımla` butonu devre dışıdır

#### Scenario: AC-editor-011 Geri getirmek bütün alanları doldurur
- **GIVEN** yazar `/editor` sayfasında başlık, açıklama, gövde, bir etiket, seri adı ve yayın zamanı girmiş, sonra sayfayı kaydetmeden yenilemiştir
- **WHEN** `Geri getir` butonuna basar
- **THEN** başlık, açıklama, gövde, seri adı ve yayın zamanı alanları girilen değerleri gösterir
- **AND** `.tag-list` girilen etiketi gösterir
- **AND** uyarı kaybolur ve form alanları yazılabilir olur

#### Scenario: AC-editor-012 Atmak kopyayı siler
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** `At` butonuna basar
- **THEN** uyarı kaybolur ve form boş, yazılabilir olur
- **AND** sayfa yenilenince uyarı görünmez

#### Scenario: AC-editor-013 Seçim yapmadan ayrılmak kopyayı korur
- **GIVEN** yazar `/editor` sayfasında `Kaydedilmemiş yazın var` uyarısını görmektedir
- **WHEN** hiçbir butona basmadan sayfayı yeniler
- **THEN** uyarı yine görünür
- **AND** `Geri getir` butonuna basınca yazılan gövde `textarea[name="body"]` alanında görünür

#### Scenario: AC-editor-014 Boşaltılan yazı saklanmaz
- **GIVEN** yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiştir
- **WHEN** başlığı tamamen siler, 1 saniye bekler ve sayfayı yeniler
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-015 Düzenlenen makalenin kopyası ayrıdır
- **GIVEN** yazar yayımlanmış makalesinin `/editor/<slug>` sayfasında gövdeyi değiştirmiş, 1 saniye beklemiş ve sekmeyi kaydetmeden kapatmıştır
- **WHEN** aynı tarayıcıda `/editor/<slug>` adresini yeniden açar
- **THEN** uyarı görünür ve `textarea[name="body"]` makalenin kayıtlı gövdesini gösterir
- **AND** `Geri getir` butonuna basınca `textarea[name="body"]` değiştirilen gövdeyi gösterir
- **AND** `/editor` adresinde uyarı görünmez

### Requirement: Kaydedilen yazının kopyasının silinmesi
Yayımlama, taslak kaydetme ya da zamanlama başarılı olunca editör o yazının saklanan kopyasını silmelidir (SHALL). Kayıt reddedilirse ya da tamamlanamazsa kopya korunmalıdır (MUST).

#### Scenario: AC-editor-016 Yayımlanan yazı için uyarı çıkmaz
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurup 1 saniye beklemiştir
- **WHEN** `Makaleyi Yayımla` butonuna basar, makale sayfası açılınca `/editor` adresine döner
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `input[name="title"]` alanı boştur

#### Scenario: AC-editor-017 Taslağa kaydedilen yazı için uyarı çıkmaz
- **GIVEN** yazar `/editor` sayfasında zorunlu alanları doldurup 1 saniye beklemiştir
- **WHEN** `Taslak Kaydet` butonuna basar, makale sayfası açılınca `/editor` adresine döner
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez

#### Scenario: AC-editor-018 Düzenleme kaydedilince uyarı çıkmaz
- **GIVEN** yazar makalesinin `/editor/<slug>` sayfasında gövdeyi değiştirip 1 saniye beklemiştir
- **WHEN** `Makaleyi Yayımla` butonuna basar, makale sayfası açılınca `/editor/<slug>` adresine döner
- **THEN** uyarı görünmez
- **AND** `textarea[name="body"]` kaydedilen yeni gövdeyi gösterir

#### Scenario: AC-editor-019 Reddedilen kayıtta kopya korunur
- **GIVEN** yazar `/editor` sayfasında açıklamayı boş bırakıp başlık ve gövde yazmış, `Makaleyi Yayımla` butonuna basıp `.error-messages` listesini görmüştür
- **WHEN** sayfayı yeniler
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür

### Requirement: Saklanan kopya yalnızca yazan hesaba aittir
Editör saklanan kopyayı yalnızca onu yazan hesaba göstermelidir (SHALL). Çıkış yapmak kopyayı silmemelidir (MUST NOT). Hesap bu tarayıcıdan silinince hesabın buradaki kopyaları silinmelidir (MUST).

#### Scenario: AC-editor-020 Başka hesap kopyayı görmez
- **GIVEN** birinci yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiş ve çıkış yapmıştır
- **WHEN** aynı tarayıcıda ikinci kullanıcı giriş yapıp `/editor` adresini açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünmez
- **AND** `input[name="title"]` alanı boştur

#### Scenario: AC-editor-021 Yazar yeniden giriş yapınca kopyasını bulur
- **GIVEN** yazar `/editor` sayfasında başlık yazıp 1 saniye beklemiş ve çıkış yapmıştır
- **WHEN** aynı tarayıcıda yeniden giriş yapıp `/editor` adresini açar
- **THEN** `Kaydedilmemiş yazın var` uyarısı görünür
