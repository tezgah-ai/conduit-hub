## conduit-api

- [ ] 1.1 `comments` tablosuna nullable `edited_at` kolonunu ekleyen migration'ı yaz ve modeli güncelle; mevcut satırlar `null` kalsın
- [ ] 1.2 Comment cevabına `editedAt` alanını ekle (ekleme, listeleme, gizleme, açma, düzenleme)
- [ ] 1.3 `PUT /api/articles/{slug}/comments/{comment_id}` endpoint'ini ekle: kontrol sırası kimlik, makale, yorum, sahiplik, alanlar; `body` için yorum eklemedeki doğrulamayı kullan
- [ ] 1.4 Metin değiştiyse `edited_at` ve `updated_at` alanlarına aynı anı yaz, aynıysa ikisine de dokunma; `created_at`, `hidden` ve bildirimler değişmesin
- [ ] 1.5 Yorum düzenleme sırasında silinirse cevap sunucu hatası değil 404 `{"errors": {"comment": ["not found"]}}` olsun
- [ ] 1.6 Endpoint, kontrol sırası ve migration için testleri ekle

## conduit-web

- [ ] 2.1 `Comment` tipine `editedAt` alanını ve yorum güncelleme isteğini ekle
- [ ] 2.2 Yorum sahibine `Edit` düğmesini ve kart içinde `textarea`, `Save`, `Cancel` ile yerinde düzenlemeyi ekle; kart `.comment-form` sınıfını almasın, `textarea` `Write a comment...` placeholder'ını taşımasın
- [ ] 2.3 API hatasını `.error-messages` listesinde göster ve düzenlemeyi açık tut; istek sürerken `Save` düğmesini devre dışı bırak
- [ ] 2.4 `editedAt` dolu olan yorumda `Edited` yazısını göster
- [ ] 2.5 Düzenleme, vazgeçme, hata ve `Edited` yazısı için testleri ekle
