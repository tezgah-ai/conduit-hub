## conduit-api

- [ ] 1.1 Service katmanına güncelleme doğrulamasını ekle: yalnızca gönderilen alanlar denetlenir; `bio` ve `image` için boş string ve `null` değeri `null` olur.
- [ ] 1.2 Teklik kontrolünü isteği yapan kullanıcıyı hariç tutacak şekilde genişlet; eşzamanlı çakışmada da 409 dön ve reddedilen istekte hiçbir alanı değiştirme.
- [ ] 1.3 `PUT /api/user` endpoint'ini ekle: önce kimlik, sonra alan doğrulaması, sonra teklik; `password` gönderildiyse hash'le, güncel User dön.

## conduit-web

- [ ] 2.1 API client'a `PUT /api/user` çağrısını, session'a kullanıcıyı güncelleme ve oturumu kapatma işlevlerini ekle.
- [ ] 2.2 `/settings` sayfasını ekle: form mevcut bilgilerle dolu açılır, boş şifre gönderilmez, API hataları `.error-messages` listesinde görünür.
- [ ] 2.3 `Or click here to logout` butonunu ekle: token silinir ve ana sayfa açılır.
- [ ] 2.4 `/settings` erişim kuralını ekle: oturumsuz ziyaretçi `/login` sayfasına yönlenir; `loading` ve `unavailable` durumlarında yönlendirme olmaz ve form gösterilmez.
- [ ] 2.5 Oturumlu navbar'a `Settings` linkini ekle.
