## conduit-api

- [ ] 1.1 Sessize alma modelini ve migration'ını ekle; iki kullanıcıdan biri silinince kayıt da silinsin (cascade), unit test ile doğrula
- [ ] 1.2 `POST` ve `DELETE /api/profiles/:username/mute` adreslerini ekle; tekrarlanan ve eşzamanlı istekler ile o sırada silinen hesap sunucu hatası vermesin
- [ ] 1.3 `GET /api/user/muted-authors` adresini ve profil cevabındaki `muted` alanını ekle
- [ ] 1.4 `hideMuted=true` listesinde ve kişisel akışta sessize alınan yazarları çıkar; unit test yaz
- [ ] 1.5 Dışa aktarmaya `mutedAuthors` alanını ekle

## conduit-web

- [ ] 2.1 Profil sayfasına `Sessize al` / `Sessizden çıkar` butonunu ekle; koyu temada metni okunur olsun
- [ ] 2.2 `/settings` sayfasına `Susturulan etiketler`den sonra `Sessize alınan yazarlar` bölümünü ekle; açıklaması `Bu yazarların yazıları ana sayfada ve akışınızda görünmez.` olsun
- [ ] 2.3 Uzun username'in 360 px genişlikte taşmamasını sağla
- [ ] 2.4 Unit test'leri yaz ve ayarlar bölüm listesini bekleyen mevcut testi güncelle
