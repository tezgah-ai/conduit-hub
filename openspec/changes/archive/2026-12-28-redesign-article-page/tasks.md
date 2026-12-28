## conduit-web

- [ ] 1.1 Makale sayfasını yeniden yerleştir: üst bantta (`.banner`, `.article-meta`) başlık, açıklama, yazar, tarih, okuma süresi, okuyucu sayısı, takip ve düzenleme kalsın; `.article-content`, `.article-meta` ve mevcut class'lar korunsun
- [ ] 1.2 Okuma kolonunu ve metin ölçüsünü `docs/design`'a göre ayarla (660 px, `Normal` 20/18 px, 1,62); `--reading-step` kademeleri bu boyutların üstüne eklensin, liste, başlık ve kod boyutları değişmesin; uzun sözcük, kod bloğu ve resim kolondan taşmasın
- [ ] 1.3 `İşlemler` araç çubuğunu ekle (`role="toolbar"`): favori, okuma listesi, link kopyalama, okuma ayarları (`ReadingSettings` metnin üstünden buraya taşınsın; taslakta da görünsün), yazar menüsü; panel her genişlikte ekrana sığsın (kısa ekranda kendi içinde kaydırılsın), panel ile menü aynı anda açık kalmasın; 1100 px altında altta sabit olsun ve sayfa sonunu örtmesin
- [ ] 1.4 Favori, okuma listesi ve link kopyalama butonlarını simgeli yap; bugünkü metinleri butonun içinde (görsel olarak gizli olabilir) ve erişilebilir adı olarak kalsın, favori sayısı ile `.btn-primary`/`.btn-outline-primary` class'ları korunsun
- [ ] 1.5 Link kopyalanınca görünür `Link Kopyalandı` bildirimi göster; panoya yazılamazsa elle kopyalama alanı görünür kalsın
- [ ] 1.6 `Diğer işlemler` menüsünü ekle: `aria-expanded`, seçim, `Escape` ve dış tıklamayla kapanma; taslakta yalnızca silme
- [ ] 1.7 Silme onay penceresini ekle; istek sürerken onay butonu devre dışı olsun, hata dönerse pencere kapansın
- [ ] 1.8 Menüden yapılan işlem hata dönerse `.error-messages` listesini görünüm alanına getir
- [ ] 1.9 `İçindekiler` bölümünü gövdenin `h2` öğelerinden üret; aynı adlı başlıklar ayrı hedef alsın, tıklama adresi değiştirmesin, başka makaleye geçince liste yenilensin
- [ ] 1.10 Açık ve koyu temada ve kâğıt zeminde çubuk, okuma ayarları paneli, menü ve onay penceresi mevcut renklerle okunur olsun; kâğıt zeminde beyaz kalmasın
- [ ] 1.11 Unit test'leri yaz ve yeni yerleşime göre güncelle (çift silme isteği, silme hatası, panoya yazılamaması dahil)
- [ ] 1.14 `İşlemler` çubuğunun (`Okuma ayarları` dahil) ve silme onay penceresinin butonlarını ortak buton biçimine uydur: `.btn`, hap biçimi, en az 44 px, aralarında en az 8 px; simgeli butonlar da buna uysun, menü öğeleri ve okuma ayarlarının seçenek butonları hap biçimini almasın
