## conduit-api

- [ ] 1.1 Güncel ve eski bütün `slug`'ları tek bir unique index altında makaleye bağlayan tabloyu ve migration'ını ekle; mevcut makalelerin `slug`'larını tabloya taşı, makale silinince kayıtları da silinsin (cascade)
- [ ] 1.2 Makaleyi güncel ya da eski `slug` ile bulacak şekilde okumayı değiştir; taslak görünürlüğü ve yetki kontrolleri aynı kalsın
- [ ] 1.3 Güncellemede, yeni başlıktan üretilen slug metni eski başlıktan üretilenden farklıysa `slug`'ı oluşturmadaki kurallarla yenile ve eskisini sakla; makale kendi eski `slug`'ını geri alabilsin, başka makalenin güncel ya da eski `slug`'ı kullanılmasın
- [ ] 1.4 Aynı anda gelen istekler aynı `slug`'ı almaya çalışırsa ya da aynı makalenin başlığı birlikte değişirse sunucu hatası dönmeden yeniden dene
- [ ] 1.5 `slug`'ın değişmediğini söyleyen mevcut testi güncelle; yeni davranış ve migration için unit test ekle

## conduit-web

- [ ] 2.1 Makale sayfasında cevaptaki `slug` adresteki `slug`'dan farklıysa adresi geçmişe yeni kayıt eklemeden (replace) güncelle
- [ ] 2.2 Aynı davranışı editor sayfasına ekle ve iki sayfa için unit test yaz
