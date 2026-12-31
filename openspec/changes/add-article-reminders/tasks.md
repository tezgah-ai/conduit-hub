## conduit-api

- [ ] 1.1 Hatırlatma tablosunu ve migration'ını ekle: kullanıcı ve makale başına benzersiz kayıt, `remind_at`; kullanıcı ya da makale silinince kayıt da silinsin (hesap silme adımı dahil).
- [ ] 1.2 `GET`, `PUT`, `DELETE /api/articles/<slug>/reminder` endpoint'lerini ekle. `remindAt` doğrulaması: saat dilimli, gelecekte, en çok 366 gün. Aynı anda gelen iki `PUT` tek kayıt bırakmalı; yazı o sırada siliniyorsa sunucu hatası dönmemeli.
- [ ] 1.3 `GET /api/user/reminders` endpoint'ini `limit`/`offset` ile ekle; silinmiş yazıları listeleme ve sayma.
- [ ] 1.4 Zamanı gelen hatırlatmayı, zamanlanmış makale yayımlama adımının çalıştığı yerde `reminder` bildirimine çevir (arka plan işi ekleme). Kayıt silme ve bildirim ekleme aynı transaction'da olsun; eşzamanlı okumalar tek bildirim üretsin.
- [ ] 1.5 Zamanı silinmişken geçen hatırlatmayı yazı geri getirilirken sil; yazı silinmeden önce zamanı gelmiş olanın bildirimi oluşmuş olsun. Bildirimin mevcut silinmiş-makale gizleme kuralına uyduğunu doğrula.
- [ ] 1.6 Veri dışa aktarmasına `reminders` alanını ekle.
- [ ] 1.7 Unit test'ler: eşzamanlı kurma ve teslim, hesap silme ve yazının kalıcı silinmesinde kayıtların silinmesi, migration.

## conduit-web

- [ ] 2.1 `İşlemler` çubuğuna öteki düğmeler gibi simgeli `Hatırlat` düğmesini ve panelini ekle (`Yarın`, `Haftaya`, `remindDate`, `Kur`, `Hatırlatmayı sil`); `Başa dön` son öğe kalsın, tek satır ve eşit aralık kuralları bozulmasın.
- [ ] 2.2 Seçilen günü yerel 09:00'a çevir; boş, bugün, geçmiş ya da 365 günden ileri gün için istek gönderme ve uyarıyı göster.
- [ ] 2.3 `/reminders` sayfasını (liste, `Sil`, sayfalama, boş durum, oturumsuz yönlendirme) ve `Okuma Listesi` sayfasındaki `Hatırlatmalarım` linkini ekle.
- [ ] 2.4 Bildirimler sayfasında `reminder` türünü `Hatırlatma: <title>` olarak göster.
- [ ] 2.5 Unit test'ler: gün hesabı (ay ve yıl sonu, yaz saati geçişi), 365 gün üst sınırı, panel ve liste.
