## conduit-api

- [ ] 1.1 `GET /api/articles` isteğine `period` parametresini ekle: `week`, `month`, `year` için `createdAt` değeri son 7, 30, 365 gün içinde olan makaleleri süz; başka değeri yok say. Süzgeç `articlesCount`, `sort=favorites` ve sayfalamayla birlikte uygulanmalı.
- [ ] 1.2 Unit test: `createdAt` değeri geçmişe çekilmiş makalelerle üç aralığın sınırının iki yanını, `articlesCount` alanını ve tanınmayan değeri doğrula.

## conduit-web

- [ ] 2.1 Makale listesi isteğine `period` parametresini ekle.
- [ ] 2.2 Ana sayfada arama metni varken `.search-filters` içinde etiketli `select[name="period"]` ve `select[name="sort"]` kutularını göster; değerleri adresten oku, tanınmayan değeri varsayılan say.
- [ ] 2.3 Seçim değişince adresi güncelle: varsayılan değerin parametresini sil, `page` parametresini kaldır. Henüz adrese işlenmemiş arama metni kaybolmamalı.
- [ ] 2.4 Seçimleri listeye ve sayfalama adreslerine uygula; arama kutusu boşaltılınca `period` ve `sort` parametrelerini sil. Arama isteği, `period` ve `sort` seçimi ne olursa olsun, susturulan etiketli yazıları gizlememeli: `hideMuted` parametresi (#490) eklenmişse arama sırasında gönderilmez.
- [ ] 2.5 Seçim kutularını mevcut form alanı stiline ve koyu temaya uydur; 360 px genişlikte sayfa yana kaymamalı.
- [ ] 2.6 Unit test: adres ile seçimlerin eşleşmesi ve yazarken seçim değiştirme.
