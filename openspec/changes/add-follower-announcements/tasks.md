## conduit-api

- [ ] 1.1 Duyuru tablosunu ve `users.notify_announcement` sütununu (varsayılan `true`) migration ile ekle; bildirime duyuru bağlantısı ekle
- [ ] 1.2 `POST /api/announcements` endpoint'ini doğrulama (kenar boşluğu atılmış 1-280 karakter) ve 24 saatlik sınırla ekle; aynı kullanıcının eşzamanlı isteklerini kullanıcı satırı kilidiyle sırala
- [ ] 1.3 Yayımlamayla aynı transaction'da, `announcement` türü açık takipçilere bildirim oluştur; bildirim cevabına `announcement.body` ekle
- [ ] 1.4 `GET /api/announcements/latest?author=` ve `DELETE /api/announcements/:id` endpoint'lerini ekle; silmede metni ve bildirimleri sil, günlük sınır için yalnızca zaman kaydını tut; sayı olmayan ya da aralık dışı `id` 404 alsın
- [ ] 1.5 Yazarın engellediği alıcıdan duyuruyu ve duyuru bildirimlerini (liste, sayılar, okunmuş yapma, dışa aktarma) okuma anında gizle
- [ ] 1.6 `notificationPreferences` ve dışa aktarmaya `announcement` türünü, dışa aktarmaya `announcements` listesini ekle; hesap silmede duyuruları sil
- [ ] 1.7 Unit test'ler: 24 saat dolunca yeni duyuruya izin verilir ve 24 saatten önce verilmez; ikinci duyurudan sonra `latest` yenisini döner; sonuncu silinince eskisi geri gelmeyip `null` döner; dışa aktarmada `announcements` en yeni başta gelir; silinen duyurunun metni veritabanında kalmaz; yayımlama sırasında silinen takipçi hesabı sunucu hatası üretmez

## conduit-web

- [ ] 2.1 Profil sayfasına son duyuruyu gösteren `.announcement` bölümünü ekle (düz metin, satır sonları korunur, dar ekranda kırılır, açık ve koyu temada okunur)
- [ ] 2.2 Kendi profiline yazma alanını, açıklamasını, `Duyuru Yayımla` ve `Duyuruyu Sil` butonlarını ekle; istek sürerken butonları devre dışı bırak; silinirken duyuru zaten yoksa bölümü kaldır
- [ ] 2.3 Duyuru hatalarının Türkçe cümlelerini ekle (`daily limit reached`, `body`, `not found`, `forbidden`)
- [ ] 2.4 Bildirimler sayfasına `announcement` türünü, ayarlara `Takip ettiklerimden duyuru` kutusunu ekle
