## conduit-web

- [ ] 1.1 `SettingsPage` içinde `Ayarları Kaydet` kaydı başarısız olunca profil formunun `.error-messages` listesini, makale sayfasındaki gibi `scrollIntoView` ile görünüm alanına getir; aynı hata art arda gelince de kaydır
- [ ] 1.2 Başarılı kayıtta ve sayfa ilk açıldığında kaydırma yapılmadığını, reddedilen kayıtta form değerlerinin korunduğunu koru
- [ ] 1.3 Unit test ekle: reddedilen kayıtta, ikinci aynı hatada ve sunucu hatasında `scrollIntoView` çağrılır, başarılı kayıtta çağrılmaz
