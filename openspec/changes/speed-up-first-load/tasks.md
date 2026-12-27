## conduit-web

- [ ] 1.1 `HomePage` dışındaki sayfaları (`ArticlePage` dahil) `React.lazy` ile dinamik import et; `markdown-it` ana pakete girmesin
- [ ] 1.2 `READING_LIST_PATH` gibi menünün ve `App`'in kullandığı sabitleri sayfa dosyalarından ayır; hiçbir sayfa dosyası ana pakete statik import ile girmesin
- [ ] 1.3 `/` ve `/tag/:tag` sayfasında makale listesi isteği sonuçlandıktan sonra `ArticlePage` paketini (bağımlılıklarıyla) arkadan indir; liste bu indirmeyi beklemesin, indirme hatası ekrana yansımasın
- [ ] 1.4 Arkadan indirme başarısız olduysa makale açılırken kodu yeniden al; tarayıcı başarısız dinamik import'u sakladığı için gerekirse makale adresini tam sayfa yükle (döngüye girmeden)
- [ ] 1.5 Sayfa alanına, istemci içi gezinmede de "Yükleniyor…" gösteren bir `Suspense` sınırı ekle; menü ve footer yerinde kalsın. Arkadan inmiş makale sayfası açılırken "Yükleniyor…" yanıp sönmesin
- [ ] 1.6 Sayfa kodu alınamayınca "Sayfa yüklenemedi" ve sayfayı baştan yükleyen "Yeniden dene" butonunu (`.btn`) gösteren bir error boundary ekle; adres değişince hata durumu sıfırlansın
- [ ] 1.7 Unit test'ler: her lazy sayfanın (kayıt, parola, profil, bildirimler, okuma listesi dahil) açıldığını, arkadan indirmeyi, yükleniyor ve hata durumlarını doğrula; mevcut testleri sayfanın gelmesini bekleyecek biçimde güncelle
- [ ] 1.8 `vite build` çıktısında ana sayfanın listeyi göstermeden önce indirdiği JavaScript'in sıkıştırılmış boyutunu bu işten önceki sürümle karşılaştır ve PR açıklamasına yaz
