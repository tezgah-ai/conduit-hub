## conduit-web

- [ ] 1.1 `src/articlePageLoader.tsx`: arkadan indirme başarısız olduktan sonra baştan yüklemeden önce makale adresine `fetch` ile erişilebildiğini kontrol et; istek hata verirse ya da cevap başarılı değilse kod indirme hatasını fırlat ve `PageErrorBoundary`'nin "Sayfa yüklenemedi" ekranını göstermesine bırak
- [ ] 1.2 Baştan yüklemeden hemen önce (bütün beklemeler bittikten sonra) açık adresin hâlâ bir makale sayfası (`/article/<slug>`) olduğunu kontrol et; değilse yükleme yapma, hatayı fırlat
- [ ] 1.3 Reddedilen yükleme `lazy` içinde saklanıp kalmasın: makale sayfasına sonraki gezinme kodu yeniden denesin; hata ekranı görünürken kendiliğinden tekrar deneme ya da yükleme döngüsü oluşmasın
- [ ] 1.4 Unit test'ler: erişilemeyen adreste ve başarısız status'te (ör. 503) hata ekranı görünür ve `loadFromServer` çağrılmaz; erişilebilen adreste baştan yükleme bugünkü gibi yapılır; başka sayfaya (ör. editör) geçildiyse `loadFromServer` çağrılmaz; sonraki gezinme yeniden dener; mevcut page-loading test'leri geçer
