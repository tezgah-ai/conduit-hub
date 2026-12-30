## conduit-api

- [ ] 1.1 `users` tablosuna boş bırakılabilen haftalık okuma hedefi sütununu ekleyen migration'ı ve model alanını yaz
- [ ] 1.2 `goal` doğrulamasını (1–100 tam sayı; `bool` ve ondalık sayı geçersiz) ve `GET`, `PUT`, `DELETE /api/user/reading-goal` adreslerini ekle; `articlesCount` değerini okuma özetinin hafta hesabından al
- [ ] 1.3 İstek sırasında hesap silinirse sunucu hatası yerine 401 dönmesini mevcut yeniden deneme yoluyla sağla
- [ ] 1.4 `GET /api/user/export` cevabına `weeklyReadingGoal` alanını ekle ve mevcut alan listesi testini güncelle
- [ ] 1.5 Unit test'leri yaz: hafta sınırı (Türkiye saatiyle Pazartesi 00:00 öncesi okuma sayılmaz, hedef yeni haftada korunur), sınır değerleri, migration ve hedefi olan hesabın silinmesi

## conduit-web

- [ ] 2.1 Hedefi okuma, kaydetme ve silme API çağrılarını ekle
- [ ] 2.2 `/reading-summary` sayfasının üstüne `.reading-goal` bölümünü ekle; bölümde `.reading-week` class'ını kullanma, tarayıcının yerleşik form doğrulaması gönderimi engellemesin
- [ ] 2.3 422 cevabında ve boş alanda `Hedef 1 ile 100 arasında bir tam sayı olmalı`, öteki hatalarda `İstek tamamlanamadı` mesajını göster; hedef okunamazsa haftalık liste yine görünsün
- [ ] 2.4 Geçmiş kapalıyken açıklamayı ve `Okuma geçmişini aç` linkini göster
- [ ] 2.5 Unit test'leri yaz
