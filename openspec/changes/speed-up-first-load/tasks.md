## conduit-web

- [ ] 1.1 `HomePage` dışındaki sayfaları `React.lazy` ile dinamik import et; `markdown-it` ana pakete girmesin
- [ ] 1.2 `READING_LIST_PATH` gibi menünün ve `App`'in kullandığı sabitleri sayfa dosyalarından ayır; hiçbir sayfa dosyası ana pakete statik import ile girmesin
- [ ] 1.3 Sayfa alanına, istemci içi gezinmede de "Yükleniyor…" gösteren bir `Suspense` sınırı ekle; menü ve footer yerinde kalsın
- [ ] 1.4 Sayfa kodu alınamayınca "Sayfa yüklenemedi" ve sayfayı baştan yükleyen "Yeniden dene" butonunu (`.btn`) gösteren bir error boundary ekle; adres değişince hata durumu sıfırlansın
- [ ] 1.5 Unit test'ler: her lazy sayfanın (kayıt, parola, profil, bildirimler, okuma listesi dahil) açıldığını, yükleniyor ve hata durumlarını doğrula; mevcut testleri sayfanın gelmesini bekleyecek biçimde güncelle
- [ ] 1.6 `vite build` çıktısında ana sayfanın indirdiği JavaScript'in sıkıştırılmış boyutunu bu işten önceki sürümle karşılaştır ve PR açıklamasına yaz
