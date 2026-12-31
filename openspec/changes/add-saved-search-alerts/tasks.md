## conduit-api

- [ ] 1.1 Kayıtlı aramaya varsayılanı `false` olan `notify` alanını migration ile ekle; güncelleme isteğinde yalnızca boolean kabul et, okuma cevabında ve veri dışa aktarmasında ver.
- [ ] 1.2 `search` bildirim türünü ekle; aynı alıcı ve yazı için tek kayıt olmasını veritabanı kısıtıyla sağla.
- [ ] 1.3 Üç yayım yolunda (yeni yazı, taslaktan yayım, zamanlanmış) takipçi bildirimlerinden sonra, aynı transaction'da, bildirimi açık aramaları eşleştir. Arama ile aynı eşleşme kurallarını kullan; `article` bildirimi alanı, yazarın kendisini ve iki yönden birinde engeli olanları atla.
- [ ] 1.4 Kayıtlı aramayı güncelleyen ve silen işlemlerden önce zamanı gelen yazıları yayımla; yayın zamanından sonraki ayar değişikliği o yazıyı etkilemesin.
- [ ] 1.5 Unit test yaz: yayım sırasında aramanın silinmesi ya da alıcının hesabının silinmesi sunucu hatası vermesin; yayın zamanından sonra bildirimi kapatmak bildirimi önlemesin, açmak bildirim getirmesin.

## conduit-web

- [ ] 2.1 Her kayıtlı aramanın yanına `Yeni yazı bildirimi` onay kutusunu ekle; değişince kaydet, hata olursa eski değere dön ve `İstek tamamlanamadı` göster.
- [ ] 2.2 Bildirimler sayfasına `search` türünün metnini ve yazı linkini ekle.
- [ ] 2.3 Onay kutusu ve bildirim metni için unit test yaz; 360 px genişlikte ve koyu temada okunur olduğunu kontrol et.
