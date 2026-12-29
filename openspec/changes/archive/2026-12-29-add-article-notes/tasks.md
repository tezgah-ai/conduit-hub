## conduit-api

- [ ] 1.1 Not tablosunu ve migration'ını ekle: kullanıcı ile makale çifti tekil, kullanıcı ya da makale kalıcı silinince kayıt veritabanınca silinir (`ON DELETE CASCADE`)
- [ ] 1.2 `GET`, `PUT` ve `DELETE /api/articles/:slug/note` endpoint'lerini ekle; denetim sırası kimlik, yayımlanmış makale, gövde. Not metni küfür filtresinden geçmez, bildirim üretmez
- [ ] 1.3 Aynı anda gelen iki `PUT` isteğinde ve kayıt sırasında makalenin ya da hesabın silinmesinde sunucu hatası dönmemesini sağla; unit test yaz
- [ ] 1.4 Dışa aktarmaya `articleNotes` alanını ekle
- [ ] 1.5 Unit test yaz: hesap silinince, makale kalıcı silinince ve 30 günlük süre dolunca not silinir; silinmiş makalenin notu dışa aktarmada yoktur

## conduit-web

- [ ] 2.1 Makale sayfasında etiketlerin altına, sıradaki yazıdan önce `.article-note` alanını ekle (yalnızca giriş yapmış kullanıcı ve yayımlanmış makale); notu olmayan yazıda yalnızca `Not Ekle` butonu görünür
- [ ] 2.2 Ekleme, düzenleme, silme, `Vazgeç`, hata ve yükleme hatası durumlarını uygula; istek sürerken butonları pasif yap
- [ ] 2.3 Başka makaleye geçilince ya da oturum değişince alanın durumunu sıfırla; önceki makalenin ya da kullanıcının notu görünmesin
- [ ] 2.4 Metni düz yazı olarak satır sonlarıyla göster; koyu temada okunmasını, dar ekranda taşmamasını ve yazdırmada gizlenmesini sağla
