## conduit-api

- [ ] 1.1 Makaleye silinme zamanını tutan alanı migration ile ekle; `DELETE /api/articles/:slug` satırı silmek yerine bu alanı doldursun, bağlı kayıtlar (okuma ilerlemesi dahil) ve `slug` değerleri kalsın
- [ ] 1.2 Silinmiş makaleyi bütün okuma ve yazma yollarından çıkar: tek makale ve alt adresleri, listeler, akış, taslaklar, okuma listesi, sıradaki yazı (`find_next`), etiket sayıları, sabit makale, bildirim listesi ve sayıları, toplu okunmuş yapma, ilerleme kaydetme, dışa aktarma (`readingProgress` listesi dahil)
- [ ] 1.3 Zamanlanmış yayın silinmiş makaleyi yayımlamasın ve bildirmesin
- [ ] 1.4 `GET /api/user/deleted-articles`, `POST /api/user/deleted-articles/:slug/restore` ve `DELETE /api/user/deleted-articles/:slug` endpoint'lerini ekle; yayın zamanı geçmiş taslakta `publishAt` alanını geri getirirken boşalt; NUL karakterli `slug` 404 dönsün
- [ ] 1.5 30 günü dolan makaleleri bağlı kayıtlarıyla kalıcı sil: arka plan işi yoktur, `publish_due` gibi makale okuyan ve silinen yazılar işlemlerinden önce çalışsın. Süresi dolan makale listede görünmesin, geri getirilemesin ve `slug` değeri serbest kalsın
- [ ] 1.6 Unit test: saati ileri alarak 30 günden önce geri getirmenin çalıştığını, 30 günden sonra listeleme, geri getirme, kalıcı silme ve `slug` serbest kalmasını doğrula; kalıcı silmenin (elle ve süre dolunca) okuma ilerlemesi kayıtlarını da sildiğini doğrula
- [ ] 1.7 Eşzamanlı istekler sunucu hatası döndürmesin: iki geri getirme, iki kalıcı silme, geri getirme ile kalıcı silme, silme ile favori ya da yorum ekleme, silinmiş makalesi olan hesabın silinmesi

## conduit-web

- [ ] 2.1 `/settings` sayfasında `Verileriniz` ile `Oturum` arasına `Silinen yazılar` bölümünü ekle: liste, kalıcı silinme tarihi, `Geri Getir` ve `Kalıcı Sil` butonları, boş durum metni
- [ ] 2.2 `Kalıcı Sil` için onay penceresi (`dialog`) ekle: başlık `Yazı kalıcı olarak silinsin mi?`, metin `Yazı ve yorumları geri getirilemez.`, `Kalıcı Sil` ve `Vazgeç` butonları; `Escape` de vazgeçsin
- [ ] 2.3 Makale sayfasından silmenin ardından ana sayfanın üstünde `Yazı silindi · Geri al` satırını (`.undo-delete`, `role="status"`) 10 saniye göster; bilgi geçmiş kaydından bir kez okunup temizlensin, yenileme ve geri/ileri gezinme satırı yeniden göstermesin. `Geri al` basıldıktan sonra süre dolsa da istek tamamlansın ve hata görünsün
- [ ] 2.4 Geri getirme, kalıcı silme ve listeleme hatalarını `.error-messages` içinde Türkçe göster; istek sürerken ilgili butonları devre dışı bırak
- [ ] 2.5 Yeni butonlar ortak `.btn` biçimini kullansın; bölüm, onay penceresi ve geri alma satırı koyu temada okunsun, 360 px genişlikte uzun başlıklarla yatay kaydırma oluşturmasın; `Silinen yazılar` butonları `Oturum` başlığından en az 16 px yukarıda kalsın
- [ ] 2.6 Silme onay penceresindeki (`AuthorMenu.tsx`) "Makale ve yorumları kalıcı olarak silinir." metnini `Yazı 30 gün saklanır, bu sürede geri alabilirsiniz.` yap
