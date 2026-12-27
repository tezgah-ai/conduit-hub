## conduit-api

- [ ] 1.1 Token isteyen `GET /api/user/export` endpoint'ini ekle; cevabı `exportedAt`, `user`, `articles`, `comments`, `favorites`, `following`, `followers`, `notifications`, `readArticles`, `pinnedArticle` alanlarıyla üret
- [ ] 1.2 Bütün sorguları token sahibinin kimliğiyle sınırla; listeleri sayfalamadan döndür, `articles`, `comments` ve `notifications` listelerini eskiden yeniye sırala
- [ ] 1.3 Toplamadan önce yayın zamanı gelen taslakları öteki makale okumaları gibi yayımla; bildirimleri okunmuş yapma, okuma sayma
- [ ] 1.4 Kayıt sayısı arttıkça sorgu sayısı artmasın; istek sürerken hesap ya da ilişkili makale silinirse sunucu hatası dönmesin
- [ ] 1.5 Unit test'leri ekle: içerik alanları, başkasının verisinin sızmaması, zamanı gelen taslağın yayımlanmış görünmesi, eşzamanlı silme
- [ ] 1.6 Cevaba token sahibinin okuma listesini `readLaterArticles` (`{slug, title}`) alanıyla, en son kaydedilen başta olacak şekilde sayfalamadan ekle; unit test'ini yaz
- [ ] 1.7 Cevaba token sahibinin engellediği kullanıcıların username listesini `blockedUsers` alanıyla, username sırasıyla ve sayfalamadan ekle; token sahibini engelleyenleri ekleme; unit test'ini yaz
- [ ] 1.8 `comments` listesindeki her yoruma `parentId` alanını ekle (cevapta üst yorumun `id` değeri, doğrudan makaleye yazılan yorumda `null`); unit test'ini yaz

## conduit-web

- [ ] 2.1 `/settings` sayfasına `Verilerimi İndir` butonunu ekle; cevabı `conduit-verilerim.json` adıyla indir
- [ ] 2.2 İstek sürerken butonu devre dışı bırak; başarısızlıkta `.error-messages` içinde `İstek tamamlanamadı` göster
- [ ] 2.3 Unit test'leri ekle: indirme, hata durumu, istek sırasında devre dışı buton
