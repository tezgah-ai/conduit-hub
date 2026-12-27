## conduit-web

- [ ] 1.1 Navbar'a oturumlu ve oturumsuz kullanıcıya görünen `Koyu tema` butonunu (`.theme-toggle`, `type="button"`, `aria-pressed`) ekle
- [ ] 1.2 Seçimi `localStorage`'da `theme` anahtarında sakla ve `html` öğesine `data-theme` olarak uygula; `dark` dışındaki her değeri açık tema say
- [ ] 1.3 Saklanan temayı uygulama yüklenmeden, `index.html` içinde ilk çizimden önce uygula (koyu temada beyaz parlama olmasın)
- [ ] 1.4 `public/styles.css` içine `data-theme="dark"` için renkleri ekle: zemin, banner, kart, kart footer'ı, form alanı (disabled dahil), navbar, feed sekmeleri, sayfalama, etiketler (hover dahil), footer ve sabit koyu yazı renkleri; `color-scheme: dark` ver; açık temanın görünümünü değiştirme
- [ ] 1.5 Editor, ayarlar, profil, bildirimler, giriş, kayıt ve şifre sayfalarını koyu temada gözden geçir, açık kalan zemin ya da okunmayan yazı bırakma
- [ ] 1.6 Unit test ekle: varsayılan değer, geçiş, saklama, tanınmayan değer ve ilk çizimden önce uygulama
