## conduit-api

- [ ] 1.1 `follow_groups` tablosuna başta `false` olan `notify` sütununu ve `group` bildirimi için alıcı ile yazı başına unique partial index'i ekleyen migration'ı yaz; mevcut gruplar `false` kalır.
- [ ] 1.2 Grubu döndüren cevaplara `notify` alanını ekle; `PUT /api/user/groups/:id/notify` isteğini sırasıyla oturum (401), sahiplik (404) ve gövde doğrulamasıyla (422) ekle.
- [ ] 1.3 Dışa aktarmanın `followGroups` öğelerine `notify` alanını ekle.
- [ ] 1.4 Yayım bildirimlerine, takipçi ve kayıtlı arama bildirimlerinden sonra çalışan tek sorguluk grup bildirimini ekle: yazarı takip eden ve `notify` açık grubunda tutan alıcıya, o yazının `article` ya da `search` bildirimi yoksa, alıcı başına bir `group` kaydı yaz. Sessize alma bu sorguyu etkilemez. Alıcı satırlarını öteki yayım bildirimleri gibi kilitle.
- [ ] 1.5 Grup ayarını ya da üyeliğini değiştiren ve grubu silen işlemlerden önce zamanı gelen yazıların yayımlanmasını (`publish_due`) çağır.
- [ ] 1.6 Unit test'leri yaz: zamanlanmış yazıda ayar, üyelik ve silmenin yayın zamanından sonraki değişikliği; grup o sırada silinirken yayımlamanın sunucu hatası vermemesi; hesabı aynı anda silinen alıcının atlanması; migration. Grup cevabını ya da `followGroups` öğesini birebir karşılaştıran mevcut test'leri `notify` alanına göre güncelle.

## conduit-web

- [ ] 2.1 `/groups/:id` sayfasına `Yeni yazı bildirimi: <grup adı>` onay kutusunu ekle; değişince kaydet, hata olursa eski değere dön ve `İstek tamamlanamadı` göster. Uzun grup adı 360 px ekranda yatay kaydırma yaratmasın.
- [ ] 2.2 Bildirimler sayfasına `group` türünün metnini ve yazı linkini ekle.
- [ ] 2.3 Kutu ve bildirim metni için unit test'leri yaz.
