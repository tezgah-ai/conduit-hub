## conduit-api

- [ ] 1.1 #489'un liste modeline bağlı, liste başına tek token tutan tabloyu ve migration'ını ekle; liste ya da hesap silinince kayıt da silinsin
- [ ] 1.2 Listenin API adresine `share-link` için `GET`, `POST` ve `DELETE` ekle; kimlik ve sahiplik kontrollerini uygula, token'ı taslak paylaşım linkindeki gibi üret
- [ ] 1.3 Oturum istemeyen `GET /api/shared-lists/:token` adresini sayfalama, `X-Robots-Tag: noindex` ve `Cache-Control: no-store` ile ekle; silinmiş, taslak ve yayın zamanı gelmemiş yazıları döndürme
- [ ] 1.4 Eşzamanlı iki link oluşturmanın tek token verdiğini ve link oluşturulurken ya da okunurken liste silinirse sunucu hatası oluşmadığını unit test ile doğrula

## conduit-web

- [ ] 2.1 Liste sayfasına, taslak sayfasındaki paylaşım bölümüyle aynı davranışta liste paylaşım bölümünü ekle
- [ ] 2.2 `/shared-list/:token` sayfasını ekle: ad, sahip, düğmesiz makale kartları, sayfalama, boş liste metni, bulunamadı durumu ve `noindex` etiketi
- [ ] 2.3 Paylaşılan liste sayfasının 360 piksel genişlikte ve koyu temada düzgün yerleştiğini sağla
