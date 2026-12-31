## conduit-api

- [ ] 1.1 Soru tablosunu ve migration'ını ekle; `users` tablosuna varsayılanı `true` olan `accepts_questions` sütununu, `notifications` tablosuna soru silinince bildirimi de silen soru bağlantısını ekle
- [ ] 1.2 `acceptsQuestions` alanını User ve Profile cevaplarına ve `PUT /api/user` doğrulamasına ekle
- [ ] 1.3 `POST /api/questions`, `GET /api/questions/pending`, `GET /api/questions`, `PUT` ve `DELETE /api/questions/:id` adreslerini ekle. Kontrol sırası: oturum, `author` alanı, kullanıcı, kendine soru, engel, soru kapalı, `body`, bekleyen soru. Listelerde `limit` ve `offset` mevcut listelerin doğrulamasını kullansın; iki liste de `questions` ve `questionsCount` döndürsün
- [ ] 1.4 `question` ve `answer` bildirimlerini oluştur
- [ ] 1.5 Aynı anda gelen istekleri sunucu hatasız ele al ve unit test yaz: iki soru gönderiminden yalnızca biri kaydedilsin, iki cevaptan yalnızca biri yazılsın, silinen soruya cevap 404 alsın, hesap silme sürerken gelen soru ya da cevap 500 üretmesin
- [ ] 1.6 Soruları hesap silmeye ve veri dışa aktarmasına (`askedQuestions`, `receivedQuestions`) ekle

## conduit-web

- [ ] 2.1 Başkasının profiline `Soru sor` butonunu, soru formunu ve Türkçe hata mesajlarını ekle
- [ ] 2.2 Kendi profiline `Bekleyen sorular` bölümünü cevaplama ve silme işlemleriyle ekle; 20'den fazla bekleyen soru için kalanları yükleyen bir buton koy
- [ ] 2.3 `Makaleler` sekmesine `Sorular ve cevaplar` bölümünü ekle; metinler düz metin olsun, satır sonları korunsun, koyu temada okunsun ve dar ekranda sayfayı kaydırmasın
- [ ] 2.4 Ayarlardaki `Profil` formuna `Okurlardan soru al` kutusunu ekle; değer yalnızca değiştirildiyse gönderilsin
- [ ] 2.5 Bildirimler sayfasına `question` ve `answer` metinlerini ve linklerini ekle
