## conduit-api

- [ ] 1.1 1.000 yayımlanmış, etiketli makale ile `GET /api/articles?limit=20&offset=0` (oturumsuz ve token'lı) ve `GET /api/tags` sürelerini ölç
- [ ] 1.2 Yayımlanmış makaleleri `created_at` ve `id` azalan sırada tutan index'i modele ve yeni bir migration'a ekle
- [ ] 1.3 Makale listesi sorgularında `body` kolonunu yükleme; liste cevaplarının alanları ve sırası aynı kalsın, makale başına ek sorgu çalışmasın
- [ ] 1.4 Ölçümü tekrarla; 500 ms'yi aşan sorgu kalırsa cevabı değiştirmeden iyileştir
- [ ] 1.5 Migration ve liste cevabının değişmediği için unit test'leri ekle
