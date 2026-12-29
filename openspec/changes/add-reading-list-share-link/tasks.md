## conduit-api

- [ ] 1.1 `reading_lists` tablosuna bağlı, liste başına tek token tutan tabloyu ve migration'ını ekle; liste ya da hesap silinince kayıt veritabanında da silinsin
- [ ] 1.2 `/api/user/lists/{list_id}/share-link` için `GET`, `POST` ve `DELETE` ekle; kimlik ve sahiplik kontrollerini öteki liste adreslerindeki sırayla uygula, token'ı taslak paylaşım linkindeki gibi üret
- [ ] 1.3 Oturum istemeyen `GET /api/shared-lists/{token}` adresini, sahibin liste sayfasındaki sıra ve süzmeyle (`find_in_reading_list`), oturumsuz makale listesi biçiminde, sayfalama, `X-Robots-Tag: noindex` ve `Cache-Control: no-store` ile ekle
- [ ] 1.4 Eşzamanlı iki link oluşturmanın tek token verdiğini ve link oluşturulurken ya da okunurken liste silinirse sunucu hatası oluşmadığını unit test ile doğrula

## conduit-web

- [ ] 2.1 `/lists/:id` sayfasına, taslak sayfasındaki paylaşım bölümüyle (`ShareLinkSection`) aynı davranışta liste paylaşım bölümünü ekle
- [ ] 2.2 `/shared-list/:token` sayfasını öteki sayfalar gibi sonradan yüklenen route olarak ekle: ad, sahip, liste sayfasıyla aynı yerleşimde kartlar, sayfalama, boş liste metni, bulunamadı durumu ve `noindex` etiketi
- [ ] 2.3 `ArticleCard` bileşenine favori düğmesini gizleme seçeneği ekle ve yalnızca paylaşılan liste sayfasında kullan; öteki listelerdeki kartlar değişmesin
- [ ] 2.4 Paylaşım bölümünün ve paylaşılan liste sayfasının 360 piksel genişlikte ve koyu temada düzgün yerleştiğini sağla
