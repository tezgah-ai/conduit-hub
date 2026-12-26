## conduit-api

- [ ] 1.1 `DELETE /api/user` endpoint'ini ekle: önce oturumu, sonra `user.password` alanını doğrula (gövde yoksa boş say; uzunluk sınırı uygulama), şifreyi mevcut hash ile karşılaştır, başarıda 204 döndür
- [ ] 1.2 Kullanıcının bildirimlerini (alıcı ya da eylemi yapan), favorilerini, iki yöndeki takiplerini, yorumlarını, makalelerini ve hesabını tek transaction'da sil; makalelere bağlı kayıtların da silindiğini doğrula
- [ ] 1.3 Aynı anda gelen istekleri ele al: silinen kullanıcı ya da makalesi için eşzamanlı yazma (takip, favori, yorum, makale) ve ikinci silme isteği sunucu hatası döndürmemeli, sahipsiz kayıt bırakmamalı
- [ ] 1.4 Endpoint, silme kapsamı ve hata cevapları için unit test'leri yaz

## conduit-web

- [ ] 2.1 `api.ts`'e `DELETE /api/user` çağrısını ekle; hata cevabını mevcut `<alan> <mesaj>` biçimine çevir
- [ ] 2.2 `/settings` sayfasına, silmenin geri alınamayacağını ve makalelerle yorumların da silineceğini söyleyen bir açıklama, `input[name="currentPassword"]` (type `password`) alanı ve `Delete Account` butonu olan ayrı bir form ekle
- [ ] 2.3 Başarıda logout ile aynı yoldan oturumu kapatıp `/` adresine git; hatada mesajları `.error-messages` listesinde göster; istek sürerken butonu devre dışı bırak
- [ ] 2.4 Silme formu için unit test'leri yaz
