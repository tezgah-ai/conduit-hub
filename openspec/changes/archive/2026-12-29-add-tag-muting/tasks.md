## conduit-api

- [ ] 1.1 Susturulan etiketler için model ve migration ekle (kullanıcı silinince kayıtlar da silinir); unit test ile doğrula
- [ ] 1.2 `POST`, `DELETE /api/tags/:tag/mute` ve `GET /api/tags/muted` endpoint'lerini etiket takibindeki kimlik ve etiket kontrolleriyle ekle
- [ ] 1.3 Susturmada takibi, takipte susturmayı aynı transaction'da kaldır; aynı anda gelen takip ve susturma isteklerinden sonra ikisinin birlikte kalmadığını ve sunucu hatası dönmediğini unit test ile doğrula
- [ ] 1.4 `GET /api/articles/feed` sonucundan ve sayısından susturulan etiketli makaleleri çıkar
- [ ] 1.5 `GET /api/articles` için `hideMuted=true` parametresini ekle (token sahibinin kendi makaleleri hariç tutulmaz); token'sız istekte parametrenin yok sayıldığını unit test ile doğrula
- [ ] 1.6 Dışa aktarma cevabına `mutedTags` alanını ekle
- [ ] 1.7 Yeni davranışlar için unit test yaz

## conduit-web

- [ ] 2.1 `Genel Akış` (bütün sayfaları) ve `En Beğenilenler` listelerini `hideMuted=true` ile iste; etiket ve profil listelerini değiştirme. Arama sonuçları `Genel Akış` içinde gösterilse de arama isteği, `period` ve `sort` seçimi ne olursa olsun (`En çok beğenilen` dahil), `hideMuted` göndermez
- [ ] 2.2 Etiket sayfasına susturma butonunu ekle; takip ve susturma butonlarının durumunu birlikte güncel tut
- [ ] 2.3 Ayarlara `Bildirimler`den sonra `Susturulan etiketler` bölümünü ekle; açıklaması `Bu etiketli yazılar ana sayfada ve akışınızda görünmez.` olsun
- [ ] 2.4 Uzun etiketin telefonda yatay kaydırma yaratmaması için stilleri ekle
- [ ] 2.5 Yeni davranışlar için unit test yaz
