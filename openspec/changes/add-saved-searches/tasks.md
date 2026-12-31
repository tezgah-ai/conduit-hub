## conduit-api

- [ ] 1.1 Kayıtlı arama modelini ve migration'ını ekle (`user_id` silinince `CASCADE`; ad, Türkçe harf eşlemeli ad anahtarı, `q`, `period`, `sort`; kullanıcı ve ad anahtarı birlikte tekil)
- [ ] 1.2 `GET`, `POST /api/user/saved-searches` ile `PUT`, `DELETE /api/user/saved-searches/:id` endpoint'lerini ekle; ad hatalarını `searchName` alanında bildir; sayı olmayan ya da çok büyük `id` 404 alsın
- [ ] 1.3 10 sınırını ve ad tekliğini aynı anda gelen isteklerde de koru (sunucu hatası dönmesin, 10 aşılmasın); aynı anda silinen aramanın adını değiştirme 404 dönsün; unit test ekle
- [ ] 1.4 `GET /api/user/export` cevabına `savedSearches` alanını ekle
- [ ] 1.5 Hesap silinince kayıtlı aramaların silindiğini unit test ile doğrula

## conduit-web

- [ ] 2.1 `api.ts` içine kayıtlı arama isteklerini ve hata çevirilerini ekle (`searchName` → `Arama adı`, `savedSearches limit reached` → `En fazla 10 arama kaydedebilirsiniz`)
- [ ] 2.2 Ana sayfada oturumlu aramada `Aramayı Kaydet` düğmesini ve ad formunu ekle; `Arama adı` alanının `maxlength` değeri 50 olsun; istek sürerken `Kaydet` ikinci kez basılamasın
- [ ] 2.3 `.saved-searches` bölümünü ekle: linkler, `Düzenle` / `Bitti`, `Adını Değiştir`, `Sil`; liste alınamazsa bölümde `İstek tamamlanamadı` göster; zaten silinmiş aramayı silme (404) başarılı sayılsın
- [ ] 2.4 Bölümü açık ve koyu temada, 360 px genişlikte uzun adlar taşmayacak biçimde stillendir
