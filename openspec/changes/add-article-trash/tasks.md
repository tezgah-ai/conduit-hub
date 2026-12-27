## conduit-api

- [ ] 1.1 Makaleye silinme zamanını tutan alanı migration ile ekle; `DELETE /api/articles/:slug` satırı silmek yerine bu alanı doldursun, bağlı kayıtlar ve `slug` değerleri kalsın
- [ ] 1.2 Silinmiş makaleyi bütün okuma ve yazma yollarından çıkar: tek makale ve alt adresleri, listeler, akış, taslaklar, okuma listesi, etiket sayıları, sabit makale, bildirim listesi ve sayıları, toplu okunmuş yapma, dışa aktarma
- [ ] 1.3 Zamanlanmış yayın silinmiş makaleyi yayımlamasın ve bildirmesin
- [ ] 1.4 `GET /api/user/deleted-articles` ve `POST /api/user/deleted-articles/:slug/restore` endpoint'lerini ekle; yayın zamanı geçmiş taslakta `publishAt` alanını geri getirirken boşalt; NUL karakterli `slug` 404 dönsün
- [ ] 1.5 30 günü dolan makaleleri bağlı kayıtlarıyla kalıcı sil: arka plan işi yoktur, `publish_due` gibi makale okuyan ve silinen yazılar işlemlerinden önce çalışsın. Süresi dolan makale listede görünmesin, geri getirilemesin ve `slug` değeri serbest kalsın
- [ ] 1.6 Unit test: saati ileri alarak 30 günden önce geri getirmenin çalıştığını, 30 günden sonra listeleme, geri getirme, kalıcı silme ve `slug` serbest kalmasını doğrula
- [ ] 1.7 Eşzamanlı istekler sunucu hatası döndürmesin: iki geri getirme, geri getirme ile kalıcı silme, silme ile favori ya da yorum ekleme, silinmiş makalesi olan hesabın silinmesi

## conduit-web

- [ ] 2.1 `/settings` sayfasında `Verileriniz` ile `Oturum` arasına `Silinen yazılar` bölümünü ekle: liste, kalıcı silinme tarihi, `Geri Getir` butonu, boş durum metni
- [ ] 2.2 Geri getirme ve listeleme hatalarını `.error-messages` içinde Türkçe göster; istek sürerken butonu devre dışı bırak
- [ ] 2.3 Bölümün 360 px genişlikte uzun başlıklarla yatay kaydırma oluşturmadığından emin ol; buton en az 44 px yüksek olsun
