## conduit-api

- [ ] 1.1 Kullanıcı ve makale başına tek satırlık okuma ilerlemesi tablosu ve migration'ı ekle; makale ya da hesap silinince satırlar silinsin.
- [ ] 1.2 `PUT /api/articles/:slug/progress` endpoint'ini ekle: sırasıyla kimlik, yayımlanmış makale, `progress` doğrulaması; saklanan değer yalnızca büyürse güncellensin, `0` için satır açılmasın.
- [ ] 1.3 Aynı anda gelen ilerleme isteklerinde büyük değer kalsın ve sunucu hatası oluşmasın; makale ya da hesap o sırada silinirse de sunucu hatası dönmesin. Unit test ekle.
- [ ] 1.4 Article döndüren bütün cevaplara `readingProgress` alanını ekle; listelerde bütün liste için tek sorgu kullan.
- [ ] 1.5 Dışa aktarma cevabına `readingProgress` listesini ekle.

## conduit-web

- [ ] 2.1 Makale sayfasında oturumlu kullanıcı için `.article-content` ilerlemesini hesapla ve kaydır durunca bildir; yalnızca büyüyen değeri gönder. Ölçümde alt sınır olarak 1100 px altında `İşlemler` çubuğunun üst kenarını (çubuğun gerçek yüksekliğiyle), diğer genişliklerde ekranın alt kenarını al; üstteki okuma çizgisinin (`ReadingLine`) hesabını değiştirme. Gövde alt sınırın üstüne sığıyorsa `100` gönder; ölçümü gövdedeki görseller yüklendikten sonra yap.
- [ ] 2.2 Bekleyen ilerlemeyi sayfadan ayrılırken (uygulama içi geçiş, sekmenin gizlenmesi) hemen gönder. İstek başarısız olursa sayfada hata gösterme. Unit test ekle.
- [ ] 2.3 `readingProgress` 1-99 ise ve gövde yerleştikten sonra o nokta 2.1'deki alt sınırın altında kalıyorsa makalenin üstünde `Kaldığın yerden devam et` butonunu göster; buton sitenin ortak `.btn` biçimini alsın. Sayfayı kendiliğinden kaydırma. Butona basılınca o noktayı alt sınıra getirecek kadar kaydır (dar ekranda çubuğun arkasında kalmasın). Butona basılınca ya da ekran yüksekliğinin yarısından fazla inilince butonu o ziyaret için kaldır; kaldırmak okunan metni yerinden oynatmasın. Unit test ekle.
- [ ] 2.4 Okuma listesi kartlarında `.reading-progress` metnini yazar satırından sonra göster; öteki listelerdeki kartlar değişmesin.
