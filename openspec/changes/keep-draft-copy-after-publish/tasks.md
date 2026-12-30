## conduit-api

- [ ] 1.1 Tek makale döndüren cevaplara (`_article_response`) makalenin `id` değerini `article.id` alanı olarak ekle; liste cevaplarını, paylaşılan taslak cevabını ve veri dışa aktarmayı değiştirme
- [ ] 1.2 Unit test: `id` alanı oluşturma, okuma, elle yayımlama, zamanlanmış yayım ve başlık değişikliğinden sonra aynı kalır; iki makalede farklıdır

## conduit-web

- [ ] 2.1 Makale tipine `id` alanını ekle; `EditorPage` ve `editorDrafts` düzenlenen makalenin kopyasını `createdAt` yerine `id` ile okusun, yazsın ve silsin (yeni makalenin `new` anahtarı ve hesap ön eki aynı kalır)
- [ ] 2.2 Editör açılırken `id` anahtarında kopya yoksa ve eski `createdAt` anahtarında kopya varsa onu `id` anahtarına taşı; `id` anahtarında kopya varsa eskisinin üzerine yazmasına izin verme. `localStorage` kapalı ya da doluysa eski kopya silinmesin ve editör çalışmaya devam etsin
- [ ] 2.3 Yayımlanmış makalede kopyanın `publishAt` değerini yok say: yalnızca bu alan farklıysa kopyayı sil ve uyarı gösterme; `Geri getir` bu alanı doldurmasın
- [ ] 2.4 Unit test: yayımlanınca (`createdAt` değişince) uyarı çıkar; eski anahtardaki kopya taşınır; taşıma yazılamazsa kopya kaybolmaz; yayın zamanı farkı tek başına uyarı çıkarmaz; hesap silinince yeni anahtardaki kopyalar da silinir
