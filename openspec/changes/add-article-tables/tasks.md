## conduit-web

- [ ] 1.1 `src/Markdown.tsx` içinde kurulu `markdown-it` paketinin tablo kuralını aç; her tabloyu `.table-scroll` öğesiyle sar. Ham HTML ve güvensiz adres kuralları hücrelerde de geçerli kalsın
- [ ] 1.2 Tablo yazımının düz metin kaldığını bekleyen unit test'i güncelle; hücrede link, ham HTML ve hizalama yazımı (`:---:`) için unit test ekle
- [ ] 1.3 `public/styles.css` içinde tabloda yalnızca satırların arasına açık ve koyu temada görünen 1 px yatay çizgi koy (hücre çerçevesi, dikey çizgi ve dış çerçeve yok); başlık satırı kalın, altındaki çizgi 2 px olsun; hücre dolgusu ekle; sayfa yerine `.table-scroll` yana kaysın, hücrelerde sözcükler ortasından bölünmesin
- [ ] 1.4 Liste, tablo ve alıntı yazısını paragrafla aynı boya ve okuma kademesine bağla (900 px altı dahil, iç içe listede fark birikmesin); `Düz` yazı tipi tabloya da uygulansın
- [ ] 1.5 Yazdırma görünümünde tablo sayfa genişliğine sığsın, hücre metni sarılsın
- [ ] 1.6 Çok büyük tablo yazımının sayfayı kilitlemediğini doğrula; `markdown-it` sınırı yetmiyorsa gösterilen hücre sayısını sınırla
