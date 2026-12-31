## conduit-web

- [ ] 1.1 Makale sayfasında boş olmayan (yalnızca boşluktan oluşmayan) her kod bloğuna `Kopyala` düğmesi ekle. Düğme `pre` öğesinin dışında dursun ki kodla birlikte kaymasın; `pre code` metni, kod zemini ve kaydırma davranışı değişmesin. Editör önizlemesi, paylaşılan taslak ve sürüm sayfasına ekleme.
- [ ] 1.2 Basılan bloğun kodunu, `markdown-it`'in eklediği son satır sonu olmadan `navigator.clipboard.writeText` ile panoya yaz. Clipboard API yoksa ya da reddederse kodu seçili yap ve `Kopyalanamadı` göster.
- [ ] 1.3 `Kopyalandı` geri bildirimini yalnızca basılan düğmede 2 saniye göster; yeniden basınca süre baştan başlasın. Ekran okuyucuya `role="status"` bölgesiyle duyur. Gövde HTML'i yeniden yazılmasın: odak, saklanan cümle işaretleri ve bölüm linkleri korunsun.
- [ ] 1.4 Düğmeyi kod kutusunun sağ üst köşesine, koda ayrı yer bırakarak yerleştir; açık, koyu ve kâğıt zeminde okunur olsun, 360 px'te taşmasın.
- [ ] 1.5 Düğme ve geri bildirim yazılarını saklanan cümle metninin dışında tut; yazdırmada gizle.
- [ ] 1.6 Unit test'ler: kopyalanan metin (girinti, boş satır, liste ve alıntı içindeki blok), boş blok, sürenin yeniden başlaması, pano hatası, cümle saklama.
