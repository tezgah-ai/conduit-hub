## Purpose

Makale sayfası kâğıda ya da PDF'e basıldığında neyin, hangi zemin ve yazı renkleriyle çıkacağını tanımlar.

## ADDED Requirements

### Requirement: Baskıda yalnızca başlık, yazar ve yazı
Web uygulaması, makale sayfasının baskı görünümünde (`print` media) yalnızca başlığı, yazar adını ve makale gövdesini göstermelidir (SHALL). Sayfadaki öteki her şey gizlenmelidir (MUST). Ekran görünümü bundan etkilenmemelidir (MUST NOT).

#### Scenario: AC-article-print-001 Ziyaretçinin baskısı
- **GIVEN** açıklaması, etiketi, `##` başlığı ve yorumu olan bir makale ile ardından gösterilecek sıradaki bir yazı vardır
- **WHEN** oturumsuz ziyaretçi `/article/<slug>` sayfası tamamen yüklendikten sonra `print` media'ya geçer
- **THEN** makalenin başlığı, yazar adı ve gövde metni görünür
- **AND** üst menü ve `footer` görünmez
- **AND** `İşlemler` araç çubuğu ve `İçindekiler` bölümü görünmez
- **AND** açıklama, avatar, tarih, okuma süresi ve `Takip et:` butonu görünmez
- **AND** etiketler ve `Sıradaki yazı` bölümü görünmez
- **AND** yorum metni ve yorum alanının giriş bağlantıları görünmez

#### Scenario: AC-article-print-002 Yazarın baskısı
- **GIVEN** yazar, yorumu ve okuyucu sayısı görünen kendi yayımlanmış makalesinin sayfasındadır
- **WHEN** `print` media'ya geçer
- **THEN** başlık, yazar adı ve gövde metni görünür
- **AND** `Makaleyi Düzenle` linki ve okuyucu sayısı görünmez
- **AND** yorum yazma kutusu ve yorum metni görünmez

#### Scenario: AC-article-print-003 Zamanlanmış taslağın baskısı
- **GIVEN** yazar, ileri tarihe zamanlanmış taslağının sayfasındadır
- **WHEN** `print` media'ya geçer
- **THEN** başlık, yazar adı ve gövde metni görünür
- **AND** `Taslak` etiketi ve yayın zamanı yazısı görünmez

#### Scenario: AC-article-print-004 Ekran görünümü değişmez
- **GIVEN** koyu temada bir ziyaretçi yorumlu bir makalenin sayfasındadır
- **WHEN** `print` media'ya geçip sonra `screen` media'ya döner
- **THEN** üst menü, `İşlemler` araç çubuğu ve yorum metni görünür
- **AND** sayfa zemini yine koyudur

### Requirement: Baskıda beyaz zemin ve koyu yazı
Web uygulaması, makale sayfasının baskı görünümünde seçili tema ve okuma zemini ne olursa olsun zemini beyaz bırakmalı ve yazıyı koyu göstermelidir (SHALL).

#### Scenario: AC-article-print-005 Koyu temada baskı
- **GIVEN** koyu temada, gövdesinde paragraf, `##` başlığı, liste, alıntı ve kod bloğu olan bir makalenin sayfası açıktır
- **WHEN** ziyaretçi `print` media'ya geçer
- **THEN** başlık, yazar adı ve gövde metninin görünen zemini `rgb(255, 255, 255)` olur
- **AND** başlığın ve yazar adının zemine WCAG kontrast oranı en az `4.5` olur
- **AND** paragraf, `##` başlığı, liste öğesi, alıntı ve kod yazısının zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-article-print-006 Kâğıt zemin seçiliyken baskı
- **GIVEN** açık temada `Kâğıt` zemini seçmiş bir ziyaretçi bir makalenin sayfasındadır
- **WHEN** `print` media'ya geçer
- **THEN** başlık ve gövde metninin görünen zemini `rgb(255, 255, 255)` olur

### Requirement: Baskıda uzun satır kesilmez
Web uygulaması, makale sayfasının baskı görünümünde kod bloğunun uzun satırlarını alt satıra geçirmeli, gövdenin hiçbir parçası sayfa genişliğinin dışında kalmamalıdır (SHALL).

#### Scenario: AC-article-print-007 Uzun kod satırı sarılır
- **GIVEN** gövdesinde 300 karakterlik boşluksuz bir kod satırı olan bir makalenin sayfası 700 px genişliğindeki görünümde açıktır
- **WHEN** ziyaretçi `print` media'ya geçer
- **THEN** kod bloğunun `scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** sayfanın `scrollWidth` değeri 700'ü aşmaz
