## conduit-api

- [ ] 1.1 Repository'ye tek rastgele yazı seçen sorguyu ekle: yayımlanmış ve silinmemiş yazılar, her aday eşit olasılıkla; oturumlu istekte kendi yazıları, `ArticleRead` kaydı olanlar, engellenen yazarlar ve susturulan etiketliler dışarıda
- [ ] 1.2 Sorgudan önce zamanı gelen yazıları yayımla; yazarı aynı ifadede oku (`find_next` gibi), böylece araya giren silme sunucu hatası üretmesin
- [ ] 1.3 `GET /api/random-article` endpoint'ini ekle: oturum istemez, geçersiz token yok sayılır, cevap `{"article": <liste öğesi>}` ya da `{"article": null}`
- [ ] 1.4 Unit test'leri yaz: aday kuralları, okuma geçmişi kapalıyken okunan yazı, zamanlanmış yazı, boş sonuç
- [ ] 1.5 Rastgele yazı seçiminde token sahibinin sessize aldığı yazarları da dışarıda bırak (listelerdeki `_by_muted_author` koşuluyla) ve unit test'ini ekle

## conduit-web

- [ ] 2.1 `api.ts`'e rastgele yazı isteğini ekle; saklanan token varsa gönder
- [ ] 2.2 Ana sayfada (etiket sayfası hariç) arama kutusunun yanına mevcut düğme stiliyle `Şansıma` düğmesini ekle; 360 px'te taşmasın
- [ ] 2.3 Cevaptaki yazının `/article/<slug>` sayfasına git; `null` cevabında `Açacak yazı kalmadı.`, hatada `İstek tamamlanamadı` göster ve yeni basışta önceki mesajı temizle
- [ ] 2.4 İstek sürerken düğmeyi devre dışı bırak; cevap gelmeden kullanıcı sayfadan ayrılırsa yönlendirme yapma
- [ ] 2.5 Unit test'leri yaz: yönlendirme, boş ve hata mesajları, çift basma, sayfadan ayrılma
