## conduit-web

- [ ] 1.1 Çizilmiş gövdeden okunacak metni çıkaran kodu yaz: `pre`, `code`, `button` ve resimleri atla, linklerin yalnızca yazısını al, paragraf, başlık, liste maddesi ve tablo hücresi sınırlarını cümle sınırı say; unit test ekle
- [ ] 1.2 Metni en çok 200 karakterlik parçalara böl (önce cümle, sığmazsa sözcük sınırından; sınırsız tek sözcük de bölünür) ve sırayla standart `speechSynthesis` / `SpeechSynthesisUtterance` ile `tr-TR` olarak okut; önce başlık; unit test ekle
- [ ] 1.3 Makale sayfasında gövdenin üstüne, `.article-content` dışında `Dinle`, `Duraklat`, `Sürdür`, `Durdur` düğmelerini ekle; `speechSynthesis` ya da `SpeechSynthesisUtterance` yoksa hiçbirini gösterme
- [ ] 1.4 `Duraklat` için okumayı iptal edip bulunulan parçayı hatırla, `Sürdür` ile o cümlenin başından yeniden okut (tarayıcıların `pause`/`resume` davranışı tutarsızdır); iptalden gelen `end` ve `error` olaylarını yok say
- [ ] 1.5 Bileşen kaldırılınca ve `pagehide` olayında okumayı iptal et; tarayıcının geri/ileri önbelleğinden dönülünce düğmeleri `Dinle` durumuna getir (unit test)
- [ ] 1.6 `interrupted` ve `canceled` dışındaki okuma hatasında `Sesli okunamadı` yazısını göster
- [ ] 1.7 Düğmeler değişirken klavye odağını kaybetme, düğmeleri yazdırmada gizle, 360 px genişlikte sayfanın yana kaymadığından ve iki temada okunduklarından emin ol
