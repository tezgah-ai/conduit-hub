## conduit-api

- [ ] 1.1 Token isteyen `GET /api/user/reading-summary` ekle: var olan `reading_history` kayıtlarından, silinmiş yazıları dışarıda bırakarak `weeks` alanını, kullanıcının `keep_reading_history` ayarından `enabled` alanını döndür
- [ ] 1.2 Haftaları Türkiye saatine (`TURKEY_OFFSET`) göre Pazartesi 00:00 sınırlarıyla hesapla; her hafta için yazı sayısını, ilk üç etiketi ve ilk üç yazarı `count` azalan, ad artan sırayla üret
- [ ] 1.3 Şimdiki zamanı testte verilebilir yap ve unit test yaz: geçmiş haftalara düşen kayıtlar, Pazar 23:59 / Pazartesi 00:00 Türkiye saati sınırı, sekiz haftadan eski kaydın dışarıda kalması, yıl dönümündeki hafta, sonraki haftada yeniden okunan yazının yalnızca yeni haftada sayılması
- [ ] 1.4 Okuma sırasında yazı ya da yazar silinirse cevabın sunucu hatası vermemesini sağla (yazı, etiket ve yazar bilgisini tek sorguda oku) ve unit test yaz

## conduit-web

- [ ] 2.1 `/reading-summary` sayfasını ekle: sekiz `.reading-week` bölümü, ilkinde `Bu hafta`, her birinde `tr-TR` tarih aralığı, `<n> yazı`, `etiket (n)` ve profile giden `yazar (n)`; boş haftada `Okuduğunuz yazı yok.`
- [ ] 2.2 Geçmiş kapalıyken notu göster, oturumsuz ziyaretçiyi `/login` sayfasına yönlendir, uzun etiket ve yazar adlarını dar ekranda satıra kır; sayfa `/history` gibi kendi kodunu açılırken indirsin, oturum alınamazsa `İstek tamamlanamadı` göstersin ve başlığı ile sütunu aynı düzeni kullansın
- [ ] 2.3 `/history` sayfasına `Okuma Özeti` linkini ekle
- [ ] 2.4 Sayfa, boş hafta, kapalı geçmiş notu, yönlendirme ve link için unit test yaz
