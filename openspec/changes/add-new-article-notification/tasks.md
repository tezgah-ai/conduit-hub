## conduit-api

- [ ] 1.1 `article` türünde bildirimi ekle: yazarın takipçilerine tek sorguyla (`INSERT ... SELECT`) yaz; aynı alıcı ve makale için tek kayıt tutan partial unique index'i migration ile ekle
- [ ] 1.2 Doğrudan yayımlamada ve taslak yayımlamada bildirimi makaleyle aynı transaction'da oluştur; `slug` çakışmasında yeniden denemede bildirim tekrar etmesin
- [ ] 1.3 Zamanı gelen taslakları yayımlayan adımda yalnızca o adımın yayımladığı makaleler için bildirim oluştur; bildirimin `created_at` değeri yayın zamanı olsun
- [ ] 1.4 Bildirim listesi, okunmuş yapma, takip ve takibi bırakma isteklerinde zamanı gelen taslakları önce yayımla (yayın zamanından sonra takip eden bildirim almasın, önce takip eden kaybetmesin)
- [ ] 1.5 Unit test'ler: AC-notifications-048–055 davranışları; yayın zamanından sonra, makale hiç okunmadan yapılan takip ve takibi bırakma; aynı anda gelen okumalarda tek bildirim; yayımlama sırasında takipçinin ya da yazarın hesabı silinirse sunucu hatası dönmemesi (deadlock dahil)

## conduit-web

- [ ] 2.1 Bildirim türlerine `article` ekle ve `<username>, <title> makalesini yayımladı` metnini makale linkiyle göster
- [ ] 2.2 Unit test: `article` bildiriminin metni ve linki
