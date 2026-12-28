## conduit-api

- [ ] 1.1 Paylaşım linki modeli ve migration'ı ekle: makale başına en çok bir kayıt (unique), unique token, makale kalıcı silinince (hesap silme dahil) cascade ile silinir
- [ ] 1.2 Token'ı `secrets` ile en az 128 bit rastgele üret
- [ ] 1.3 `GET`, `POST`, `DELETE /api/articles/{slug}/share-link` endpoint'lerini ekle; sıra: kimlik, varlık (başkasının taslağı 404), yazarlık (403), `POST` için taslak kontrolü (422 `draft: is invalid`)
- [ ] 1.4 Aynı anda gelen iki `POST` aynı token'ı döndürsün; makale o sırada siliniyor ya da yayımlanıyorsa sunucu hatası dönmesin; unit test yaz
- [ ] 1.5 `GET /api/draft-links/{token}` endpoint'ini ekle: `Authorization` yok sayılır, zamanı gelen taslaklar önce yayımlanır, silinmiş makale, bilinmeyen ve NUL karakterli token 404 `shareLink: not found`
- [ ] 1.6 Linkle okuma cevabına `X-Robots-Tag: noindex` ve `Cache-Control: no-store` header'larını ekle; linkle okuma okuma sayısı ve ilerleme yazmasın; unit test yaz

## conduit-web

- [ ] 2.1 `api.ts`'ye paylaşım linki isteklerini ekle
- [ ] 2.2 Yazarın taslak sayfasında, gövdenin üstünde paylaşım linki bölümünü ekle; istek hatasını `.error-messages` listesinde göster; bölümü yazdırmada gizle
- [ ] 2.3 Kopyalama başarılıysa kısa bir `Link Kopyalandı` bildirimi göster; pano kullanılamıyorsa alan elle seçilebilir kalsın
- [ ] 2.4 `/draft/:token` sayfasını kodu o sayfa açılırken indirilen ayrı bir sayfa olarak ekle; gövdeyi makale sayfasıyla aynı `Markdown` bileşeni ve stillerle göster, kapak gösterme
- [ ] 2.5 Sayfaya `noindex, nofollow` robots etiketi ekle ve sayfadan ayrılınca kaldır
- [ ] 2.6 Yayımlanmış makalede `/article/<slug>` adresine geçmişe kayıt eklemeden yönlendir; 404'te `NotFound` göster, öteki hatalarda hata mesajı göster
- [ ] 2.7 Yeni bölüm ve sayfa koyu temada okunur olsun ve 360 piksel genişlikte taşmasın
