## conduit-api

- [ ] 1.1 Makaleye `draft` kolonunu ekleyen migration yaz: mevcut makaleler `false` olur, `drafts` slug'lı mevcut makaleye yeni bir benzersiz slug verilir
- [ ] 1.2 `POST` ve `PUT /api/articles` doğrulamasına boolean `draft` alanını ekle, `drafts` değerini ayrılmış slug yap ve bütün Article cevaplarına `draft` alanını ekle
- [ ] 1.3 Liste, süzgeç, akış ve etiket sorgularını yalnızca yayımlanmış makalelerle sınırla
- [ ] 1.4 Taslağı yazarı dışındakilere yokmuş gibi göster; favori ve yorum endpoint'lerinde taslağa 404 döndür
- [ ] 1.5 Yayımlamada `createdAt` ve `updatedAt` değerlerini yayım anı yap; yayımlanmış makalede `draft: true` isteğini 422 ile reddet
- [ ] 1.6 `GET /api/articles/drafts` endpoint'ini `/articles/{slug}` rotasından önce ekle
- [ ] 1.7 Yeni davranışlar için unit test'leri yaz

## conduit-web

- [ ] 2.1 API istemcisine `draft` alanını ve taslak listesi isteğini ekle
- [ ] 2.2 Editor'e `Save Draft` butonunu ekle ve `Publish Article` isteğinde `draft: false` gönder
- [ ] 2.3 Taslağın makale sayfasında `Draft` işaretini göster; yorum bölümünü ve favori düğmesini gösterme
- [ ] 2.4 Profile `Drafts` sekmesini ve `/profile/:username/drafts` sayfasını ekle; kartlarda favori düğmesi olmasın, başkasını profile yönlendir
- [ ] 2.5 Yeni davranışlar için unit test'leri yaz
