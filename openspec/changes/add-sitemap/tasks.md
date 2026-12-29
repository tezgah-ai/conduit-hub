## conduit-api

- [ ] 1.1 Yayımlanmış, silinmemiş bütün yazıların güncel `slug` ve `updated_at` değerlerini yeni yayımlanan önce veren bir sorgu ekle; sorgudan önce zamanı gelen taslakları yayımla (`publish_due`)
- [ ] 1.2 Oturum istemeyen, `Authorization` header'ını okumayan `GET /api/sitemap.xml` adresini ekle: `application/xml`, sitemaps.org 0.9 `urlset`, `loc` olarak `WEB_URL` ile kurulan ve `slug`'ı URL kodlanmış `/article/<slug>` adresi, `lastmod` olarak `updated_at`'in UTC tarihi
- [ ] 1.3 Site haritasını en yeni 50 000 yazıyla sınırla; yazı yokken 200 ve boş `urlset` döndür; unit test yaz (sınır testte küçültülebilir olsun)
- [ ] 1.4 Oturum istemeyen `GET /api/robots.txt` adresini ekle: `text/plain`, `User-agent: *`, boş `Disallow:` ve `WEB_URL` ile kurulan `Sitemap:` satırı
- [ ] 1.5 Taslak, zamanlanmış, silinmiş, geri alınmış yazı ve `lastmod` tarihi (UTC gün sınırı dahil) için unit test yaz

## conduit-web

- [ ] 2.1 `vite.config.ts` içinde `server` ve `preview` proxy'sine, tam `/sitemap.xml` yolunu `/api/sitemap.xml` adresine ve tam `/robots.txt` yolunu `/api/robots.txt` adresine yönlendiren kuralları ekle
- [ ] 2.2 Yönlendirme kurallarını (yalnızca bu iki yol, öteki adresler değişmez) doğrulayan unit test yaz
