## conduit-api

- [ ] 1.1 Yorum doğrulamasına 5000 code point sınırını ekle; metni kırpmadan say, aşılırsa `is too long (maximum is 5000 characters)` ile 422 döndür. Kontrol boş ve tip kontrolünden sonra, küfür kontrolünden önce olsun; ekleme, cevap ve düzenleme aynı kuralı kullansın.
- [ ] 1.2 Sınır değerleri (5000 ve 5001, emoji, kenar boşluğu), cevap, düzenleme ve uzun metinde küfür kontrolünün çalışmadığı için unit test yaz.
- [ ] 1.3 Veritabanına doğrudan yazılan 5000 karakterden uzun eski yorum için unit test yaz: listede tam metinle döner; gizleme, beğenme, cevap yazma ve silme çalışır; aynı ya da uzun metinle düzenleme 422 alır ve yorum değişmez; 5000 karaktere kısaltılan düzenleme 200 döner.

## conduit-web

- [ ] 2.1 Yorum, cevap ya da düzenleme uzunluk hatasıyla reddedilince `.error-messages` listesini görünüm alanına getir; aynı hata art arda alınsa da getir.
- [ ] 2.2 Yorum, cevap ve düzenleme alanlarına `maxLength` ekleme (yapıştırılan metni sessizce keser); reddedilince metnin alanda kaldığını ve Türkçe mesajı unit test ile doğrula.
