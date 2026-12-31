## conduit-api

- [ ] 1.1 Kabul edilen her öneri için yalnızca gönderen ve gönderim zamanı tutan yeni bir sayım tablosu ve model ekle; gönderen hesabını silince kayıtları silinsin, alıcıya ve makaleye bağlı olmasın
- [ ] 1.2 Migration'da son 24 saatte oluşturulmuş duran önerileri yeni tabloya aktar
- [ ] 1.3 Sayım kaydını öneriyle aynı transaction'da yaz ve günlük sınırı bu tablodan say; reddedilen istek kayıt yazmasın
- [ ] 1.4 Unit test: makale kalıcı silinince, yazarı hesabını silince ve alıcı hesabını silince sayım korunur; 24 saatten eski kayıt sayılmaz; migration duran önerileri aktarır
- [ ] 1.5 Alıcı listesi sorgusunda gönderenin kendisini dışarıda bırak
- [ ] 1.6 Unit test: veritabanına doğrudan "kendini takip" kaydı eklendiğinde kullanıcı alıcı listesinde bulunmaz, öteki takipçiler bulunur
