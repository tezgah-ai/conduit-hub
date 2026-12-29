## conduit-api

- [ ] 1.1 `services/articles.py` içinde güncellemede yeni `slug` seçilirken şu sırayı uygula: makalenin kendi adresleri arasındaki eksiz metin; yoksa kendi `<metin>-<8 hex>` biçimindeki eski adresi (güncel `slug` aday değildir); yoksa bugünkü üretim. Yeni makale oluşturma değişmez
- [ ] 1.2 Birden fazla ekli eski adres uyuyorsa (bu işten önce birikmiş veri) alfabetik olarak ilkini seç; migration ekleme
- [ ] 1.3 Unit test'ler: ekli adresin, `Feed`/`Drafts` adresinin ve 100 karaktere kısaltılmış metnin ekli adresinin geri gelmesi; birden fazla ekli eski adres; başka makalenin adresinin ve yalnızca aynı önekle başlayan kendi adresinin seçilmemesi; sürüme dönme
