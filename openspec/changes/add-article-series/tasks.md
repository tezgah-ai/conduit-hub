## conduit-api

- [ ] 1.1 Makaleye boş olabilen seri adı ve karşılaştırma anahtarı kolonlarını, yazar ve anahtar üzerinde index ile birlikte ekleyen migration yaz; var olan makaleler serisiz kalır
- [ ] 1.2 `series` doğrulamasını ekle: kenar boşluğunu at, ardışık boşlukları teke indir, boşsa `null` yap, 100 karakter sınırını ve metin olmayan değeri reddet
- [ ] 1.3 Karşılaştırma anahtarını üret: `İ`, `I` ve `ı` harflerini `i` yap, sonra `casefold` uygula
- [ ] 1.4 Oluşturma ve güncellemede seriyi sakla; bütün Article cevaplarına `series` alanını ekle
- [ ] 1.5 `GET /api/articles/:slug/series` endpoint'ini ekle: aynı yazarın aynı anahtarlı, yayımlanmış ve silinmemiş yazıları `createdAt` (eşitse `id`) sırasıyla; zamanı gelen taslaklar öteki okumalardaki gibi yayımlanmış sayılır; eski `slug` da çalışır
- [ ] 1.6 `GET /api/user/series` endpoint'ini ekle: yalnızca isteği yapanın silinmemiş yazıları (taslak ve zamanlanmış dahil), anahtar başına bir ad, en yeni yazının yazımı ve `createdAt` (eşitse `id`) sırasıyla yeniden eskiye
- [ ] 1.7 Dışa aktarmadaki makalelere `series` alanını ekle
- [ ] 1.8 Unit test yaz: doğrulama, anahtar, sıralama, taslak, zamanlanmış ve silinmiş yazılar, seri adı listesi, migration; `reports/openapi.json` sözleşmesine yeni alan ve endpoint'lerin girdiğini doğrula

## conduit-web

- [ ] 2.1 Editor'e `Seri adı` yer tutuculu `input[name="series"]` alanını (`form-control`) etiket alanından sonra, yayın zamanı alanından önce ekle; düzenlemede dolu aç, her kayıtta gönder
- [ ] 2.2 Alanın altına `.series-suggestions` öneri listesini (`role="listbox"`, `role="option"`) ekle: adları `GET /api/user/series` ile al, API'deki anahtar kuralıyla süz, fare, dokunma ve klavyeyle seçtir; uzun listeyi kendi içinde kaydır; öneriler yapışık yayım çubuğunun (`.publish-bar`) altında kalıp tıklanamaz olmasın; istek başarısız olursa listeyi gösterme ve alanı normal çalıştır
- [ ] 2.3 `series` hata mesajlarını Türkçeye çevir (alan adı `Seri`)
- [ ] 2.4 Makale sayfasında `.article-main` içinde gövdenin üstüne `.article-series` bölümünü ekle; seri isteği başarısız olursa bölümü gizle ve sayfanın kalanını göster
- [ ] 2.5 Başka bölüme geçince bölümün yeni yazıya göre yenilenmesini sağla; önceki yazının listesi ekranda kalmasın
- [ ] 2.6 Seri bölümünü ve öneri listesini açık ve koyu temada, okuma zeminlerinde ve 360 px genişlikte okunur biçimde stille; yazdırma görünümünde seri bölümünün görünmediğini doğrula
- [ ] 2.7 Unit test yaz: editor alanı, öneri listesi (süzme, seçme, klavye, başarısız istek), seri bölümü, serisiz ve taslak makale, başarısız seri isteği
