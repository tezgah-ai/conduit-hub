## conduit-api

- [ ] 1.1 `src/conduit/api/version.py` içinde `GET /version` router'ı ekle; sürümü `importlib.metadata.version("conduit-api")` ile oku, `{"version": ...}` döndür
- [ ] 1.2 Router'ı `src/conduit/main.py`'da `/api` önekiyle ekle (health değişmez)
- [ ] 1.3 `tests/test_version.py` unit test'i: 200 ve `{"version": "0.1.0"}`; health testi bozulmaz

## conduit-web

- [ ] 2.1 `src/App.tsx`'e `/api/version`'ı çağıran footer ekle; başarıda `API <sürüm>`, hata/ağ hatasında `API sürümü alınamadı` göster
- [ ] 2.2 Footer'ı router'dan bağımsız, tüm adreslerde render edilecek şekilde yerleştir; hata sayfanın geri kalanını bozmasın
- [ ] 2.3 `tests/App.test.tsx`'e başarı, `/login` adresi ve başarısız istek senaryoları için unit test'ler ekle
