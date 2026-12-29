## conduit-web

- [ ] 1.1 Başlık metninden bölüm adını üreten işlevi yaz: küçük harf, `ı`/`İ` ve aksanlı harfler sade karşılığına, `a-z0-9` dışındaki diziler tek `-`, baştaki ve sondaki `-` atılır, boş kalırsa `bolum`, yinelenen ada kullanılmamış ilk `-2`, `-3`; unit test yaz
- [ ] 1.2 Yayımlanmış makale sayfasında gövdedeki her `h2` yanına link simgeli, en az 44x44 px, `<başlık> bölümünün linkini kopyala` adlı düğme ekle; `h2` öğesinin `textContent` değeri değişmesin (`İçindekiler` bunu okur); taslak, paylaşılan taslak, önizleme ve sürüm sayfaları değişmesin; yazdırma görünümünde düğme gizlensin
- [ ] 1.3 Düğmeye basınca tam bölüm adresini panoya yaz; `Linki Kopyala` ile aynı `Link Kopyalandı` bildirimini göster, panoya yazılamazsa `Bölüm linki` adlı salt okunur alanı göster; sayfa adresi ve kaydırma konumu değişmesin
- [ ] 1.4 Sayfa açılınca ve `#` parçası değişince eşleşen başlığı mevcut 24 px üst boşlukla görünüme getir ve `İçindekiler`deki gibi odakla; çözülemeyen ya da eşleşmeyen parça hata vermeden yok sayılsın
- [ ] 1.5 Başlığın üstündeki içerik (kapak, seri bölümü, resimler) sonradan yüklenince başlığı görünümde tut; okuyan kendisi kaydırmaya başladıysa bir daha kaydırma; unit test yaz
- [ ] 1.6 Eski `slug` yönlendirmesinde `#` parçasını koru
