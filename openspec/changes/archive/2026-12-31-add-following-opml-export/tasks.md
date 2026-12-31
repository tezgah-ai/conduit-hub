## conduit-api

- [ ] 1.1 Oturumdaki kullanıcının takip ettiği yazarların username'lerini username sırasıyla okuyan sorguyu kullan
- [ ] 1.2 Oturum isteyen `GET /api/user/following/opml` endpoint'ini ekle; OPML 2.0 belgesini `text/x-opml; charset=utf-8` olarak döndür (`head/title`: `Conduit: takip ettiklerim`)
- [ ] 1.3 `xmlUrl` ve `htmlUrl` adreslerini RSS'teki web adresi ve URL kodlamasıyla kur; XML'de yasak karakterleri RSS'teki gibi temizle
- [ ] 1.4 Unit test'leri yaz: içerik ve sıra, boş liste, özel karakterli username, 401, hesabı silinen yazarın listede olmaması, engellenen yazarın listede olmaması
- [ ] 1.5 Sessize alınan ama takibi süren yazarın OPML'de kaldığını unit test'le doğrula; sorguya sessize alma süzgeci ekleme

## conduit-web

- [ ] 2.1 OPML'i oturum token'ıyla isteyen API fonksiyonunu ekle
- [ ] 2.2 `Verileriniz` bölümüne `Takip Listesini İndir (OPML)` butonunu ve altına dosyanın ne olduğunu söyleyen `Takip ettiğiniz yazarların RSS adresleri, okuyucunuza yüklemek için.` cümlesini ekle; istek sürerken buton devre dışı olsun
- [ ] 2.3 Cevapta `outline` varsa dosyayı `conduit-takip-ettiklerim.opml` adıyla indir; yoksa `Henüz kimseyi takip etmiyorsunuz.` mesajını göster; hata olursa `İstek tamamlanamadı` göster; yeni denemede eski mesajı temizle
- [ ] 2.4 Butonun `Verilerimi İndir` ile arasında boşluk bırak ve 360 px genişlikte ekrana sığdır
- [ ] 2.5 Unit test'leri yaz: indirme, boş liste, hata
