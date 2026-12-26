## conduit-web

- [ ] 1.1 Makale sayfasında, taslak olmayan makale için `.article-meta` içine herkese görünen `Copy Link` butonu ekle
- [ ] 1.2 Butona basılınca sitenin origin'i ile güncel `slug` değerinden kurulan `/article/<slug>` adresini tarayıcının Clipboard API'siyle panoya yaz
- [ ] 1.3 Başarılı kopyalamada buton metnini `Link Copied` yap, yaklaşık 2 saniye sonra `Copy Link` metnine döndür; tekrar basılınca yeniden kopyala ve süreyi baştan başlat
- [ ] 1.4 Clipboard API yoksa ya da yazma reddedilirse `Link Copied` gösterme; linki seçilebilir, salt okunur bir metin alanında göster
- [ ] 1.5 Unit test yaz: kopyalanan adres, buton metninin geri dönmesi, taslakta butonun olmaması ve panoya yazılamayınca linkin metin alanında görünmesi
