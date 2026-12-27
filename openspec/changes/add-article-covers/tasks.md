## conduit-web

- [ ] 1.1 docs/design prototipindeki `hash`, `pal` ve `art` kurallarını bir `Cover` bileşenine taşı (10×7 karo, altı renk çifti): desen başlıktan, renk ilk etiketten; etiketsiz makalede sabit bir renk anahtarı kullan. Öğe `.cover` class'ını ve `aria-hidden="true"` taşır, metin içermez; yeni dependency ekleme
- [ ] 1.2 `.cover` öğesini her `.article-preview` kartında (bütün listeler) ve makale sayfasının `.banner` alanında göster
- [ ] 1.3 Ana sayfa sekmelerinin ilk sayfasında dergi yerleşimini kur: `.lead-article`, en az dört makale varsa üç `.card-article`, ardından liste; etiket sayfası, arama ve sonraki sayfalar düz liste kalsın
- [ ] 1.4 Ana sayfadaki `.banner` alanını kaldır; sekmeler ve arama manşetin üstünde, `.sidebar` listenin yanında dursun (makale yokken ve listede satır kalmadığında da görünsün)
- [ ] 1.5 Manşet, kart ve küçük kapaklı satır stillerini docs/design'a göre `styles.css`'e ekle; 900 px altında tek kolona in; uzun başlık ve etiketler kartı taşırmasın; açık ve koyu temada metin kontrastı en az 4,5 olsun (manşet zemini kapağın rengi, yazısı o rengin yazı rengi)
- [ ] 1.6 Unit test'ler: kapak hesabının prototiple aynı sonucu verdiği, manşet/kart sınırları (0, 1, 3, 4, 5 makale); `.banner` bekleyen mevcut ana sayfa unit test'ini güncelle
