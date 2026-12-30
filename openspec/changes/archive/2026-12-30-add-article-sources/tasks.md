## conduit-api

- [ ] 1.1 Makaleye sıralı kaynak listesini (`name`, `url`) saklayan alanı ve migration'ını ekle; var olan makaleler boş liste alsın
- [ ] 1.2 `article.sources` doğrulamasını ekle: liste ve öğe tipi ile en çok 10 öğe (`sources`), `name` (`sourceName`, en çok 200) ve `url` (`sourceUrl`, en çok 2000, `http`/`https`, host'lu, boşluk ve kontrol karakteri yok); kenar boşluğunu at, NUL ve eşleşmemiş surrogate'i geçersiz say, bilinmeyen anahtarları yok say
- [ ] 1.3 Oluşturma ve güncellemede alanı yaz; tek makale ve paylaşılan taslak cevaplarında `sources` döndür (liste cevaplarına ekleme); kaynakları sürümlenen alanlara ekleme
- [ ] 1.4 Veri indirmede her makaleye `sources` ekle
- [ ] 1.5 Doğrulama, sıra, migration, sürüm ve dışa aktarma için unit test yaz

## conduit-web

- [ ] 2.1 Editöre kaynak satırlarını ekle: ekleme, silme, yukarı ve aşağı taşıma (ilk satırda yukarı, son satırda aşağı devre dışı), 10 satır sınırı; iki alanı da boş satırı gönderme
- [ ] 2.2 `sources`, `sourceName`, `sourceUrl` hata alanlarının Türkçe adlarını ve 10 kaynak sınırı mesajının cümlesini ekle
- [ ] 2.3 Kaynak satırlarını editörün tarayıcı kopyasına ekle; `sources` alanı olmayan eski kopya okunabilsin ve geri getirilince makalenin kayıtlı kaynakları korunsun (unit test ile)
- [ ] 2.4 Makale sayfasında gövdenin altında, anketten ve etiketlerden önce `Kaynaklar` listesini göster; uzun ad ve adres satıra sarılsın; liste yazdırma görünümünde gizli kalsın
- [ ] 2.5 Aynı listeyi önizlemede ve paylaşılan taslak sayfasında göster
- [ ] 2.6 Editör butonları ve kaynak listesi 360 px genişlikte, koyu temada ve kâğıt zeminde okunur olsun; unit test yaz
