## conduit-api

- [ ] 1.1 Kayıtlı aramaya varsayılanı `false` olan `notify` alanını migration ile ekle (mevcut aramalar da `false` olur); `savedSearch` cevaplarında ve veri dışa aktarmasında ver.
- [ ] 1.2 `PUT /api/user/saved-searches/:id/notification` endpoint'ini ekle: önce kimlik, sonra sahiplik, sonra gövde kontrolü; yalnızca boolean `savedSearch.notify` kabul et. Ad değiştirme isteğinin davranışı değişmez.
- [ ] 1.3 `search` bildirim türünü ekle; aynı alıcı ve yazı için tek kayıt olmasını veritabanı kısıtıyla sağla.
- [ ] 1.4 Üç yayım yolunda (yeni yazı, taslaktan yayım, zamanlanmış) takipçi bildirimlerinden sonra, aynı transaction'da, bildirimi açık aramaları eşleştir. Makale aramasıyla aynı eşleşme kurallarını kullan; o yazı için `article` bildirimi alanı, yazarın kendisini ve iki yönden birinde engeli olanları atla.
- [ ] 1.5 Bildirim ayarını değiştiren ve aramayı silen işlemlerden önce zamanı gelen yazıları yayımla; yayın zamanından sonraki ayar değişikliği o yazıyı etkilemesin.
- [ ] 1.6 Unit test yaz: yayım sırasında aramanın silinmesi ya da alıcının hesabının silinmesi ve ayar isteği sırasında aramanın silinmesi sunucu hatası vermesin; yayın zamanından sonra bildirimi kapatmak bildirimi önlemesin, açmak bildirim getirmesin; susturulan etiketli yazı da bildirilsin; migration mevcut aramaları `false` yapsın.

## conduit-web

- [ ] 2.1 `.saved-searches` düzenleme modunda her aramanın yanına `Yeni yazı bildirimi` onay kutusunu ekle; değişince kaydet, hata olursa eski değere dön ve `İstek tamamlanamadı` göster.
- [ ] 2.2 Bildirimler sayfasına `search` türünün metnini ve yazı linkini ekle.
- [ ] 2.3 Onay kutusu ve bildirim metni için unit test yaz; 360 px genişlikte yatay kaydırma oluşmadığını ve koyu temada okunur olduğunu kontrol et.
