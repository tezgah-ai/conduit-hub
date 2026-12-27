## conduit-api

- [ ] 1.1 Yorum modeline boş olabilen üst yorum kolonunu ekle (üst yorum silinince veritabanı `NULL` yapar) ve migration'ını yaz; mevcut yorumlar boş kalır.
- [ ] 1.2 Bütün Comment cevaplarına `parentId` alanını ekle.
- [ ] 1.3 `POST /api/articles/:slug/comments/:id/replies` endpoint'ini spec'teki kontrol sırasıyla ekle; `body` doğrulaması ve makaleye `comment` bildirimi yorum eklemeyle aynı olsun.
- [ ] 1.4 `reply` bildirim türünü ekle; bu bildirimi alan kullanıcıyı etiket bildiriminden ve 10 kişi sınırından çıkar.
- [ ] 1.5 Cevap yazılırken üst yorumun silinmesi yarışını sunucu hatasız ele al (404 ya da üst yorumsuz cevap).
- [ ] 1.6 Unit test'leri yaz: kontrol sırası, taslak makale, üst yorum silme ve hesap silmede cevapların kalması, bildirim kuralları, migration ve eşzamanlı silme.

## conduit-web

- [ ] 2.1 Comment tipine `parentId` alanını ve cevap isteğini ekle.
- [ ] 2.2 Cevapları üst yorumun altında girintili, eskiden yeniye göster; üst yorumu listede olmayan cevabı üst düzeyde kendi tarihine göre göster.
- [ ] 2.3 `Cevapla` düğmesini ve `.reply-form` formunu ekle; form `.card` class'ı taşımasın.
- [ ] 2.4 `Bildirimler` sayfasında `reply` türünün metnini ve linkini ekle.
- [ ] 2.5 Unit test'leri yaz: sıralama ve girinti class'ı, form, hata, silme sonrası görünüm ve bildirim metni.
