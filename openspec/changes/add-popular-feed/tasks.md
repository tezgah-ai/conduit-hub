## conduit-api

- [ ] 1.1 `GET /api/articles` endpoint'ine isteğe bağlı `sort` parametresini ekle; yalnızca birebir `favorites` değeri sıralamayı değiştirsin, diğer değerler yok sayılsın
- [ ] 1.2 `sort=favorites` için sorguyu favori sayısı (favorisi olmayan makale 0), sonra `created_at`, sonra `id` değerine göre azalan sırala; taslaklar hariç kalsın, süzgeçler, `limit`, `offset` ve `articlesCount` aynı çalışsın
- [ ] 1.3 Sıralama, eşitlik, sayfalama ve tanınmayan değer için unit test yaz

## conduit-web

- [ ] 2.1 Ana sayfa listelerinin (`Global Feed`, `Your Feed`, etiket sayfası) sayfa boyutunu 10 yap; profil, `Favorited Articles`, `Drafts` ve bildirim sayfaları 20 kalsın (ortak `Feed` ve `Pagination` sayfa boyutunu parametre olarak alsın)
- [ ] 2.2 API istemcisine `sort` parametresini ekle
- [ ] 2.3 `.feed-toggle` içine `Global Feed`'den sonra herkese görünen `Most Favorited` sekmesini ekle; `/?feed=popular` adresinde beğeni sıralı listeyi `/?feed=popular&page=N` sayfalamasıyla göster
- [ ] 2.4 Listede favori düğmesine basılınca yalnızca kartın sayısı güncellensin; sıra sayfa yeniden yüklenene kadar değişmesin
- [ ] 2.5 Sayfa boyutu ve yeni sekme için unit test'leri yaz, eski 20'lik beklentileri güncelle
