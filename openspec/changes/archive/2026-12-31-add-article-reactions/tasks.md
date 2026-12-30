## conduit-api

- [ ] 1.1 Tepki tablosu için model ve migration ekle: kullanıcı ve makale başına tek kayıt (unique), tür dört değerden biri, kullanıcı ya da makale kalıcı silinince kayıt da silinir
- [ ] 1.2 `GET`, `PUT`, `DELETE /api/articles/:slug/reactions` endpoint'lerini ekle; kontrol sırası: kimlik, yayımlanmış makale, yazarlık, engel (yalnızca `PUT`), `type`
- [ ] 1.3 Yazmayı aynı anda gelen isteklere dayanıklı yap: eşzamanlı `PUT` istekleri sunucu hatası vermeden tek kayıt bırakır, makale ya da hesap o sırada silinirse 500 dönmez
- [ ] 1.4 `GET /api/user/export` cevabına `reactions` alanını ekle; silinmiş makaledeki tepkiler dosyaya girmez
- [ ] 1.5 Unit test'ler: eşzamanlı `PUT`, silinmiş ve zamanlanmış makalede 404, geri alınan (restore) makalede ve başlığı değişen makalede tepkilerin korunması, migration

## conduit-web

- [ ] 2.1 Yazı sayfasında gövdenin altına `.article-reactions` alanını ekle: yayımlanmış yazıda dört düğme ve sayılar, seçili düğmede `aria-pressed`; seçili düğmeye basınca `DELETE`, başkasına basınca `PUT`
- [ ] 2.2 Oturumsuz ziyaretçiyi düğmeye basınca `/login` adresine yönlendir; yazara düğmesiz sayıları göster; taslakta alanı gösterme
- [ ] 2.3 İstek sürerken düğmeleri ikinci basışa kapat; hataları alanın içindeki `.error-messages` listesinde göster; tepkiler okunamazsa alanı gösterme
- [ ] 2.4 Dar ekran, koyu tema, `Kâğıt` zemini ve yazdırma görünümü için stilleri ekle
- [ ] 2.5 Unit test'ler: basma, değiştirme, kaldırma, oturumsuz, yazar, taslak ve hata durumları
