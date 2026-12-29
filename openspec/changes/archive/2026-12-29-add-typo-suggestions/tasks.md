## conduit-api

- [ ] 1.1 Yazım önerisi modeli ve migration'ı ekle: makale, gönderen, `original`, `correction`, `status`, `createdAt`; makale ve gönderen silinince öneri silinsin, aynı gönderen, makale ve iki metin için tek kayıt olsun
- [ ] 1.2 Gönderme, listeleme ve cevaplama endpoint'lerini spec'teki kontrol sırası ve doğrulamalarla ekle
- [ ] 1.3 `suggestion`, `suggestion_fixed`, `suggestion_declined` bildirimlerini ekle; bildirim öneriye bağlı olsun, cevap türlerinde `suggestion.original` dönsün, gönderen yazarı engellediyse cevap bildirimi oluşmasın
- [ ] 1.4 Eş zamanlı isteklerde sunucu hatası dönmemesini sağla: aynı önerinin iki kez gönderilmesi tek kayıt, iki farklı cevap tek kabul ve tek bildirim üretsin; gönderim ya da cevap sırasında hesap ya da makale silinebilsin; unit test yaz
- [ ] 1.5 Dışa aktarmaya `typoSuggestions` alanını ekle

## conduit-web

- [ ] 2.1 Makale sayfasında metnin altına `Yazım Hatası Bildir` butonu ve formunu ekle; API hatalarını Türkçe göster
- [ ] 2.2 Yazar için `Yazım önerileri` bölümünü ve `Düzelttim` / `Gerek yok` butonlarını ekle; cevap isteği başarısız olursa hata göster (`already answered` için `Bu öneri zaten cevaplanmış`)
- [ ] 2.3 Bölümlerin dar ekranda taşmamasını, koyu temada okunmasını ve yazdırma görünümünde gizlenmesini sağla
- [ ] 2.4 Bildirimler sayfasına üç yeni türün metnini ekle
