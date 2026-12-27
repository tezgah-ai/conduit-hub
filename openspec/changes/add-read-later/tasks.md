## conduit-api

- [ ] 1.1 Kullanıcı-makale çifti başına tek okuma listesi kaydı (kaydedilme zamanıyla) tutan model ve migration'ı ekle; kullanıcı ya da makale silinince kayıt da silinsin (`ondelete="CASCADE"`)
- [ ] 1.2 Tekrarlanabilir `POST` ve `DELETE /api/articles/:slug/read-later` endpoint'lerini ekle (sıra: kimlik, yayımlanmış makale); tekrar eklemede ilk kaydedilme zamanı korunsun
- [ ] 1.3 `GET /api/user/read-later` endpoint'ini mevcut sayfalama doğrulamasıyla, en son kaydedilen başta olacak şekilde ekle
- [ ] 1.4 Article döndüren bütün cevaplara `readLater` alanını ekle; listede bütün makaleler için tek sorgu kullan
- [ ] 1.5 Unit test'ler: endpoint'ler, hesap silinince kayıtların silinmesi, eşzamanlı aynı ekleme ve ekleme sırasında makalenin silinmesi (sunucu hatası dönmemeli), migration

## conduit-web

- [ ] 2.1 API istemcisine `readLater` alanını, ekleme/çıkarma ve listeleme çağrılarını ekle
- [ ] 2.2 Makale sayfasına yazar olmayanlar için `Sonra Oku` / `Okuma Listesinden Çıkar` düğmesini ekle; istek sürerken düğme pasif olsun, taslakta gösterilmesin, favori düğmesinin `.btn-primary` ve `.btn-outline-primary` class'larını kullanmasın
- [ ] 2.3 `/reading-list` sayfasını mevcut kart listesi ve sayfalamayla ekle (`h1`: `Okuma Listesi`, boş metin: `Okuma listeniz boş.`); oturumsuz ziyaretçiyi `/login`'e yönlendir, oturum doğrulanamıyorsa `İstek tamamlanamadı` göster
- [ ] 2.4 Navbar'a oturumlu kullanıcı için `Okuma Listesi` linkini ekle
- [ ] 2.5 Unit test'ler: düğme, sayfa, navbar linki
