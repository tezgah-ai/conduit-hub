## conduit-api

- [ ] 1.1 Son yedi günde (istek anından geriye 7×24 saat, yorumun `created_at` değeri) yazılmış gizli olmayan yorumları yazı başına sayan sorguyu ekle; taslak ve silinmiş yazıları ele, sayısı sıfır olanı alma, sayı, `created_at` ve `id` azalan sırayla en fazla beş yazı döndür
- [ ] 1.2 Geçerli token varsa engellenen ve sessize alınan yazarları ve susturulan etiketleri taşıyan başkasına ait yazıları ele; geçersiz token'ı ziyaretçi say
- [ ] 1.3 `GET /api/discussed-articles` endpoint'ini ekle: liste öğesi biçimi ve `commentsCount`; yazar aynı anda silinirse 500 dönmemesini sağla
- [ ] 1.4 Unit test yaz: yedi günlük sınır (hemen içinde ve hemen dışında kalan yorum, eski yazıya yeni yorum), yorum yokken boş dizi, düzenlenen eski yorumun yeniden sayılmaması

## conduit-web

- [ ] 2.1 `GET /api/discussed-articles` isteğini token ile yapan API fonksiyonunu ekle; hata ya da bozuk cevapta boş liste say
- [ ] 2.2 `.discussed-articles` bölümünü ekle: başlık, başlık linkleri, `N yorum`, içerik uyarısı etiketi; liste boşsa hiçbir şey çizme. Bölümde `.article-preview` class'ını kullanma
- [ ] 2.3 Bölümü ana sayfanın kenar çubuğunda etiketlerin altına yerleştir; etiket sayfasında gösterme
- [ ] 2.4 Stil ver: açık ve koyu temada okunur olsun, 360 px'te uzun başlık sayfayı yana kaydırmasın
- [ ] 2.5 Unit test yaz: sıra ve metinler, boş liste, hata cevabı, etiket sayfasında istek ve bölüm olmaması
