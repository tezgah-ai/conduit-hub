## conduit-api

- [ ] 1.1 Yorum metninden etiketleri çıkaran fonksiyonu yaz: `@` metnin başında ya da harf ve rakam olmayan bir karakterden sonra gelir; aday, sonraki boşluğa kadar olan metindir. Aday bir kullanıcıyla eşleşmezse sondaki noktalama tek tek ve kesme işaretiyle başlayan ek atılarak yeniden denenir.
- [ ] 1.2 Adayları kullanıcılarla harf büyüklüğüne bakmadan eşleştir; aday sayısı kadar ayrı sorgu atma, toplu sorgu kullan.
- [ ] 1.3 Yorum oluşturulurken, aynı transaction'da, etiketlenen kullanıcılara `mention` bildirimi yaz: yorumu yazanı ve makalenin yazarını atla, tekrarları birle, metindeki sıraya göre ilk 10 kullanıcıyı al. Düzenlemede bildirim yazma.
- [ ] 1.4 Etiketlenen kullanıcının hesabı aynı anda silinirse yorum isteğinin sunucu hatası dönmediğini sağla.
- [ ] 1.5 Unit test'ler: etiket ayrıştırma sınır durumları (metin başı, satır sonu, noktalama içeren username, yalnızca `@`, çok uzun aday), sınır, tekrar, eşzamanlı hesap silme ve etiketlenen kullanıcının hesabı silinince bildirimin silinmesi.

## conduit-web

- [ ] 2.1 `Notification` tipine `mention` türünü ekle.
- [ ] 2.2 Bildirimler sayfasında `mention` için `<username>, <title> makalesindeki bir yorumda sizden bahsetti` metnini ve makale linkini göster.
- [ ] 2.3 Unit test: `mention` bildiriminin metni ve linki.
