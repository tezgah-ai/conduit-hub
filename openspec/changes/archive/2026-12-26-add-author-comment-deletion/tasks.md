## conduit-api

- [ ] 1.1 Yorum silme yetkisini yorum sahibine ve yorumun bulunduğu makalenin yazarına ver; kontrol sırasını (kimlik, makale, yorum, yetki) koru
- [ ] 1.2 Sahibi ile makale yazarı aynı yorumu aynı anda silerse sunucu hatası dönmemesini sağla; yorum zaten silinmişse cevap 204 ya da 404 olur
- [ ] 1.3 Makale yazarının silmeden 403 aldığını bekleyen testleri güncelle; yeni yetki, başka makaledeki yorum ve gizli yorum durumları için test ekle

## conduit-web

- [ ] 2.1 Silme simgesini yorum sahibine ek olarak makale yazarına da göster; `Edit` düğmesi yalnızca yorum sahibinde kalsın
- [ ] 2.2 Silme simgesinin görünürlüğü ve makale yazarının sayfadan silmesi için testleri ekle ya da güncelle
