## conduit-api

- [ ] 1.1 Saklanan cümle modeli ve migration'ı ekle: kullanıcı, makale, `text`, `occurrence`, saklanma zamanı; kullanıcı ya da makale kalıcı silinince kayıtlar da silinsin (unit test)
- [ ] 1.2 `GET`, `POST`, `DELETE /api/articles/:slug/highlights[/:id]` endpoint'lerini sıra kimlik, yayımlanmış makale, doğrulama olacak şekilde ekle; `text` gönderildiği gibi saklansın; başkasının ya da olmayan `id` için `DELETE` hiçbir şey silmeden 204 dönsün; sayı olmayan `id` sunucu hatası üretmesin
- [ ] 1.3 Aynı anda gelen aynı `POST` isteklerinde tek kayıt kalsın ve 100 sınırı aşılmasın; kayıt sırasında makale ya da hesap silinirse sunucu hatası dönmesin (unit test)
- [ ] 1.4 `GET /api/user/export` cevabına `highlights` alanını ekle; silinmiş makalelerin cümlelerini alma

## conduit-web

- [ ] 2.1 `.article-content` içindeki seçimi oku: boşluk dizilerini tek boşluğa indir, baştaki ve sondaki boşluğu at, seçilen yerin aynı metnin kaçıncı geçişi olduğunu (`occurrence`) hesapla; seçim gövdeden taşıyorsa ya da kullanıcı oturumsuzsa `Sakla` gösterme
- [ ] 2.2 `Sakla` butonunu dar ekranda alt işlem çubuğunun üstünde ve ekran içinde kalacak biçimde ekle; butona basmak seçimi kaybettirmesin
- [ ] 2.3 Saklanan cümleleri gövdede büyük/küçük harfe duyarlı eşleştirip `mark.highlight` ile işaretle; birden çok öğeye yayılan ve üst üste binen işaretleri destekle; `occurrence` artık yoksa ilk geçişi işaretle; gövde yeniden çizilince işaretleri yeniden uygula; linkler, resim büyütme ve İçindekiler çalışmaya devam etsin
- [ ] 2.4 Etiketlerin altına `.article-highlights` listesini ekle: başlık `Sakladığım cümleler`, `Bunları yalnızca siz görürsünüz` satırı, `Kaldır` butonu, `Yazıda artık yok` notu; uzun metin alt satıra sarılsın; taslakta ve oturumsuzken gösterme
- [ ] 2.5 Hata cümlelerini ekle: `text` alanının adı `Cümle`, `highlights limit reached` için `Bir yazıda en fazla 100 cümle saklayabilirsiniz`
- [ ] 2.6 İşaret stilini açık tema, koyu tema ve kâğıt zemin için okunur yap; yazdırma görünümünde işaret zeminini kaldır
