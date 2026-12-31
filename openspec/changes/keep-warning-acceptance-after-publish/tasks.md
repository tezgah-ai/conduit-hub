## conduit-api

- [ ] 1.1 `GET /api/draft-links/:token` cevabındaki `article` nesnesine makalenin `id` değerini ekle; unit test yaz.

## conduit-web

- [ ] 2.1 `SharedArticle` tipine `id` alanını ekle.
- [ ] 2.2 `useContentWarning` onayı `createdAt` yerine yazının `id` değeriyle saklasın ve okusun; hem makale sayfasında hem paylaşılan taslak sayfasında. `ContentWarning.tsx` içindeki `createdAt` değerini değişmez sayan yorumu düzelt.
- [ ] 2.3 `id` anahtarında kayıt yoksa eski `createdAt` anahtarını da oku; uyarı metni eşleşiyorsa onayı geçerli say ve `id` anahtarına da yaz (böylece eski taslak onayı yayımdan sonra da kalır). Bu geçiş için unit test yaz.
