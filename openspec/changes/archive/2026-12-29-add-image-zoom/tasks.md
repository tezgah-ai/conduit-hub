## conduit-web

- [ ] 1.1 `Markdown` bileşenine yalnızca makale sayfasının açtığı bir büyütme seçeneği ekle: link içinde olmayan resimlere `tabindex`, düğme rolü ve `Resmi büyüt: <alt metni>` (alt boşsa `Resmi büyüt`) adını HTML üretilirken ver (sonradan DOM'a yazılan öznitelik yeniden çizimde silinebilir). Paylaşılan taslak sayfası ve sürüm önizlemesi değişmez
- [ ] 1.2 Resim penceresini yerel `dialog` ve `showModal` ile yap: ekranı kaplayan koyu zemin (iki temada da), ekrana sığan ve gerçek boyutunu aşmayan resim, resmin üstünde kalan görünür `Kapat` butonu, telefonda güvenli alan boşlukları
- [ ] 1.3 Makale sayfasında tıklama, `Enter` ve boşluk ile pencereyi aç (boşluk sayfayı kaydırmasın); `Esc`, resmin dışı ve `Kapat` ile kapat; kapanınca odağı kaydırma konumunu değiştirmeden açan resme döndür
- [ ] 1.4 Pencere açıkken arkadaki sayfanın kaymasını engelle; sayfadan ayrılınca (tarayıcıda geri dahil) pencereyi ve kaydırma kilidini kaldır
- [ ] 1.5 Yazdırma görünümünde pencereyi gizle
- [ ] 1.6 Unit test'ler: düğme öznitelikleri, link içindeki resim, taslak sayfası ve sürüm önizlemesinde düğme olmaması, kapatma yolları, sayfadan ayrılınca kilidin kalkması, yazdırmada gizlenme
