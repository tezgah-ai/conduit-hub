## conduit-web

- [ ] 1.1 Navbar'a oturumlu ve oturumsuz kullanıcıya görünen `Koyu tema` butonunu (`.theme-toggle`, `type="button"`, `aria-pressed` o an gösterilen temaya göre) ekle
- [ ] 1.2 Butonla yapılan seçimi `localStorage`'da `theme` anahtarında sakla ve temayı `html` öğesine `data-theme` olarak uygula; saklanan değer `dark` ya da `light` değilse `prefers-color-scheme` tercihine uy, bu durumda anahtara yazma ve tercih sayfa açıkken değişirse temayı güncelle; `window.matchMedia` yoksa açık temayı kullan
- [ ] 1.3 Temayı (saklanan seçim, yoksa cihaz tercihi) uygulama yüklenmeden, `index.html` içinde ilk çizimden önce uygula (koyu temada beyaz parlama olmasın)
- [ ] 1.4 `public/styles.css` içine `data-theme="dark"` için renkleri ekle: zemin, banner, kart, kart footer'ı, form alanı (disabled dahil), navbar, feed sekmeleri, sayfalama, etiketler (hover dahil), footer ve sabit koyu yazı renkleri; `color-scheme: dark` ver; açık temanın görünümünü değiştirme
- [ ] 1.5 Editor, ayarlar, profil, bildirimler, giriş, kayıt ve şifre sayfalarını koyu temada gözden geçir, açık kalan zemin ya da okunmayan yazı bırakma
- [ ] 1.6 Unit test ekle: cihaz tercihine göre varsayılan (`light`, `dark`, `matchMedia` yok), tercihin sayfa açıkken değişmesi, saklanan seçimin tercihten önce gelmesi (tercih sonradan değişse de), geçiş, saklama, tanınmayan değerde cihaz tercihine uyma ve ilk çizimden önce uygulama
