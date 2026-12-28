## conduit-api

- [ ] 1.1 `POST` ve `DELETE .../comments/:id/hide` cevabını, işlem sırasında yorum ya da yorum sahibinin hesabı silinse de sunucu hatası vermeyecek biçimde düzelt: cevap 200 ya da 404 `comment not found` olur
- [ ] 1.2 Gizleme ve açmanın her SQL ifadesinden önce yorumu ve yorum sahibinin hesabını silen unit test'ler ekle; hidden değeri zaten istenen değerde olan yorumu da dene
- [ ] 1.3 Dışa aktarmada veriler okunduktan sonra hesabın hâlâ var olduğunu veritabanından denetle; yoksa 401 `token is invalid` döndür
- [ ] 1.4 `tests/test_data_export_concurrency.py` testini sıkılaştır: hesap silme ile yarışan dışa aktarma ya eksiksiz veriyle 200 ya da 401 döner; yayın zamanı gelmiş makalesi ve takipçisi olan kullanıcıyı da dene
