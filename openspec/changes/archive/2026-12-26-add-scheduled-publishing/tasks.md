## conduit-api

- [ ] 1.1 Makaleye boş bırakılabilen, saat dilimli yayın zamanı sütunu ekleyen migration'ı ve model alanını yaz
- [ ] 1.2 `POST` ve `PUT` için `publishAt` doğrulamasını ekle (biçim, saat dilimi, gelecek zaman, `draft: false` ve yayımlanmış makale kuralları)
- [ ] 1.3 Zamanlama, değiştirme, iptal ve hemen yayımlama davranışını service katmanında uygula
- [ ] 1.4 Zamanı gelen makaleyi arka plan işi olmadan bütün okuma, liste, akış, etiket, taslak, favori, yorum ve güncelleme yollarında yayımlanmış say (`createdAt` ve `updatedAt` yayın zamanı)
- [ ] 1.5 Article cevaplarına `publishAt` alanını ekle ve unit test'leri yaz

## conduit-web

- [ ] 2.1 API tiplerine ve isteklerine `publishAt` alanını ekle
- [ ] 2.2 Editor'e `publishAt` alanını ve `Schedule Article` düğmesini ekle; yerel saat dönüşümünü ve `Save Draft` ile `Publish Article` kurallarını uygula
- [ ] 2.3 `Drafts` kartlarında ve makale sayfasında `Scheduled for` metnini göster
- [ ] 2.4 Unit test'leri yaz
