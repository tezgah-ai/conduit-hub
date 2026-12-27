## conduit-api

- [ ] 1.1 Reset token tablosunu (kullanıcı, token'ın hash'i, son geçerlilik anı) güncel migration head'ine bağlı yeni bir migration ile ekle; hesap silinince kayıtları da silinsin
- [ ] 1.2 Mail gönderimini tek bir arayüzün arkasına koy. `MAIL_TEST_MAILBOX=1` iken mailleri test posta kutusunda sakla; tanımlı değilken mail gönderme, token ve bağlantıyı log'a yazmadan bir uyarı yaz
- [ ] 1.3 `GET /api/test/mails` endpoint'ini ekle; `MAIL_TEST_MAILBOX=1` değilken 404 dönsün
- [ ] 1.4 `POST /api/users/password-reset` endpoint'ini ekle: tahmin edilemeyen rastgele token üret, yalnızca hash'ini sakla, hesabın önceki token'larını sil. Bağlantıyı `WEB_URL` ayarından kur; request header'larından kurma
- [ ] 1.5 `PUT /api/users/password-reset` endpoint'ini ekle: alan doğrulaması token kontrolünden önce gelsin; token'ı şifre değişikliğiyle aynı transaction'da tüket, aynı token'la aynı anda gelen iki istekten yalnızca biri başarılı olsun
- [ ] 1.6 `PUT /api/user` ile şifre ya da e-posta değişince hesabın reset token'larını sil
- [ ] 1.7 Unit test yaz: 1 saati geçen token `is invalid` alır; test posta kutusu kapalıyken `GET /api/test/mails` 404 döner; silinen hesabın token'ı geçersizdir; aynı token iki kez kullanılamaz

## conduit-web

- [ ] 2.1 `/login` sayfasına `Forgot password?` linkini ekle
- [ ] 2.2 `/forgot-password` sayfasını ekle: e-posta formu, başarı metni, `.error-messages`; tarayıcı doğrulaması gönderimi engellemesin
- [ ] 2.3 `/reset-password` sayfasını ekle: `token` parametresini okuyan yeni şifre formu, `.error-messages`, başarıda `/login` sayfasına yönlendirme ve başarı metni
- [ ] 2.4 İki sayfa ve link için unit test yaz

## conduit-hub

- [ ] 3.1 `deploy/adapter.py` içinde API process'ine `MAIL_TEST_MAILBOX=1` ve `WEB_URL` (preview'ın web adresi) ver
