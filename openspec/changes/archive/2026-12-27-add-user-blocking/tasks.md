## conduit-api

- [ ] 1.1 Engel kaydı için model, repository ve migration ekle: (engelleyen, engellenen) çifti tekil olsun; iki hesaptan biri silinince kayıt da silinsin (unit test ile doğrula)
- [ ] 1.2 `POST` ve `DELETE /api/profiles/:username/block` endpoint'lerini ekle (`/` içeren username'ler dahil); profil cevaplarına `blocking` alanını ekle. `author` nesnelerine ekleme
- [ ] 1.3 Engellerken iki yöndeki takipleri ve bunların takip bildirimlerini aynı transaction'da kaldır; engel varken takip isteğini 403 ile reddet
- [ ] 1.4 Aynı anda gelen iki engelleme ya da engelleme ile takip isteği sunucu hatası vermesin ve engel varken takip kaydı kalmasın; unit test yaz
- [ ] 1.5 Yorum ekleme ve düzenlemede engel kontrolünü ekle. Ekleme sırası: 401, 404, kapalı (403 `closed`), engel, alan doğrulama. Düzenleme sırası: 401, 404, sahiplik 403, engel, alan doğrulama. Kapalı ve engelli durumun sırasını unit test ile doğrula
- [ ] 1.6 Favori ve etiket bildirimlerinde alıcı eylemi yapanı engellediyse bildirim oluşturma. Atlanan alıcı 10 etiket sınırına sayılmasın (unit test)

## conduit-web

- [ ] 2.1 `Profile` tipine `blocking` alanını ve engelleme isteğini ekle
- [ ] 2.2 Profil sayfasına `Engelle: {username}` / `Engeli kaldır: {username}` düğmesini ekle; engellenen profilde takip düğmesini gizle; `following` ve takipçi sayısını cevaptan güncelle
- [ ] 2.3 `comments blocked` ve `comment blocked` hatalarını `Bu makaleye yorum yapamazsınız` olarak çevir; yorum formu ve düzenleme alanı metni korusun
- [ ] 2.4 `Engelle` / `Engeli kaldır` düğmeleri iki temada da okunur olsun: takip düğmesinin sınıflarını (`btn btn-sm btn-outline-secondary action-btn`) kullan, sabit renk yazma
