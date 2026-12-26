## conduit-api

- [ ] 1.1 Kayıt ve ayar güncellemesinde `username` ile `email` için ortak kural uygula: tip kontrolü, kenar boşluğunu atma, boşluk kontrolü, uzunluk sınırı (atılmış değerin karakter sayısı), e-posta biçimi; bu sırayla. `password`, `bio` ve `image` değerlerine dokunma
- [ ] 1.2 Girişte `email` kenar boşluğunu biçim kontrolünden önce at
- [ ] 1.3 Teklik kontrolünde ve girişte `username` ile `email` değerlerini iki tarafta da veritabanının `lower()` fonksiyonuyla karşılaştır; değeri yazıldığı harflerle sakla
- [ ] 1.4 Profil, takip ve makale filtrelerindeki username eşleşmesini birebir bırak; teklik sorgusu profil sorgusuyla ortaksa ayır
- [ ] 1.5 `lower(username)` ve `lower(email)` üzerinde unique index ekleyen Alembic migration yaz ve modele yansıt; mevcut veriyi değiştirme
- [ ] 1.6 Aynı anda gelen kayıt ya da güncellemede yeni index'in `IntegrityError`'ı 409'a dönsün (500 değil)
- [ ] 1.7 Unit test ekle: sınır değerleri, kenar boşluğu, harf duyarsız teklik ve giriş, veritabanının harfi farklı ikinci kaydı reddetmesi
