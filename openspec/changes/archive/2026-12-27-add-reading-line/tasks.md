## conduit-web

- [ ] 1.1 `.article-content` konumundan ve ekran yüksekliğinden ilerleme değerini (0-100 tam sayı) hesaplayan mantığı ekle: kaydırılan mesafe / (gövdenin alt kenarının sayfadaki konumu − ekran yüksekliği); payda 0 ya da küçükse çizgi yoktur
- [ ] 1.2 Makale sayfasına `.reading-line` (`role="progressbar"`, `aria-label` `Okuma ilerlemesi`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow`) ve içine `.reading-line-fill` ekle; makale yüklenmeden ve `Makale bulunamadı` durumunda gösterme
- [ ] 1.3 Çizgiyi ekranın üstüne sabitle: 3 px, ana renk (`--brand`), zeminsiz, tıklamaları engellemez (`pointer-events: none`), açık ve koyu temada görünür
- [ ] 1.4 Değeri kaydırmada, pencere boyutu değişince ve gövde yüksekliği değişince (resim yüklenmesi, okuma ayarları) güncelle; sayfadan ayrılınca dinleyicileri kaldır, başka makaleye geçince değeri yeniden hesapla
- [ ] 1.5 Unit test yaz: hesap (baş, orta, son, ekrana sığan gövde), gövde yüksekliği değişince güncelleme, başka makaleye geçiş ve bulunamayan makalede çizginin olmaması
