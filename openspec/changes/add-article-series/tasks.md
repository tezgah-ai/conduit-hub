## conduit-api

- [ ] 1.1 Makaleye boş olabilen seri adı ve karşılaştırma anahtarı kolonlarını, yazar ve anahtar üzerinde index ile birlikte ekleyen migration yaz; var olan makaleler serisiz kalır
- [ ] 1.2 `series` doğrulamasını ekle: kenar boşluğunu at, ardışık boşlukları teke indir, boşsa `null` yap, 100 karakter sınırını ve metin olmayan değeri reddet
- [ ] 1.3 Karşılaştırma anahtarını üret: `İ`, `I` ve `ı` harflerini `i` yap, sonra `casefold` uygula
- [ ] 1.4 Oluşturma ve güncellemede seriyi sakla; bütün Article cevaplarına `series` alanını ekle
- [ ] 1.5 `GET /api/articles/:slug/series` endpoint'ini ekle: aynı yazarın aynı anahtarlı, yayımlanmış ve silinmemiş yazıları `createdAt` (eşitse `id`) sırasıyla; zamanı gelen taslaklar öteki okumalardaki gibi yayımlanmış sayılır; eski `slug` da çalışır
- [ ] 1.6 Dışa aktarmadaki makalelere `series` alanını ekle
- [ ] 1.7 Unit test yaz: doğrulama, anahtar, sıralama, taslak, zamanlanmış ve silinmiş yazılar, migration; `reports/openapi.json` sözleşmesine yeni alan ve endpoint'in girdiğini doğrula

## conduit-web

- [ ] 2.1 Editor'e `Seri adı` yer tutuculu `input[name="series"]` alanını ekle; düzenlemede dolu aç, her kayıtta gönder
- [ ] 2.2 `series` hata mesajlarını Türkçeye çevir (alan adı `Seri`)
- [ ] 2.3 Makale sayfasında `.article-main` içinde gövdenin üstüne `.article-series` bölümünü ekle; seri isteği başarısız olursa bölümü gizle ve sayfanın kalanını göster
- [ ] 2.4 Başka bölüme geçince bölümün yeni yazıya göre yenilenmesini sağla; önceki yazının listesi ekranda kalmasın
- [ ] 2.5 Bölümü açık ve koyu temada, okuma zeminlerinde ve 360 px genişlikte okunur biçimde stille; yazdırma görünümünde görünmediğini doğrula
- [ ] 2.6 Unit test yaz: editor alanı, seri bölümü, serisiz ve taslak makale, başarısız seri isteği
