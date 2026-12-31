## conduit-api

- [ ] 1.1 Yorum seçimini saklayan migration ve model alanını ekle; makale başına en çok bir seçimi veritabanında garanti et
- [ ] 1.2 `POST` ve `DELETE /api/articles/:slug/comments/:id/pick` endpoint'lerini ekle: kontrol sırası kimlik, yayımdaki makale, yorum, makale yazarlığı; `POST` için sonra cevap ve gizli kontrolü
- [ ] 1.3 Bütün Comment cevaplarına (ekleme ve cevap yazma dahil) `picked` alanını ekle
- [ ] 1.4 Gizlemede seçimi kaldır; yorum silinince seçimin ve bildiriminin kalktığını doğrula
- [ ] 1.5 `pick` bildirimini ekle: kendi yorumunda ve yorum sahibi yazarı engellediyse oluşturma; seçim kalkınca ya da değişince sil; zaten seçiliyken yeniden oluşturma
- [ ] 1.6 Aynı anda iki seçim, seçim sırasında silme ya da gizleme ve hesap silme için sunucu hatası dönmediğini, tek seçim kaldığını ve gizli yorumun seçili kalmadığını unit test'le doğrula

## conduit-web

- [ ] 2.1 API istemcisine `picked` alanını, seçme ve kaldırma isteklerini ve `pick` bildirim türünü ekle
- [ ] 2.2 Seçili yorumu cevaplarıyla başa al, en çok beğenileni onun altında tut ve kartta `Yazarın seçimi` yazısını göster
- [ ] 2.3 Makale yazarına `Öne çıkar` ve `Seçimi kaldır` düğmelerini ekle; sayfa yenilenmeden güncelle, gizleme sonrası yazıyı kaldır, hataları listele
- [ ] 2.4 Yorum kartının alt satırının 360 px ekranda ve koyu temada taşmadan ve okunur kaldığını sağla
- [ ] 2.5 Bildirimler sayfasına `pick` cümlesini ekle
