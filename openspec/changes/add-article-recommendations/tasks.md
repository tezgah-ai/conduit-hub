## conduit-api

- [ ] 1.1 Öneri kaydı için model ve migration ekle: gönderen, alıcı, makale, not, tarih; (gönderen, alıcı, makale) tekil olsun; kullanıcı ya da makale kalıcı silinince kayıt ve bildirimi silinsin
- [ ] 1.2 `recommendation` bildirim türünü ve `notify_recommendation` tercihini ekle (mevcut hesaplarda açık)
- [ ] 1.3 `GET` ve `POST /api/articles/:slug/recommendations` endpoint'lerini ekle; kontrol sırası: oturum, makale, alan doğrulaması, takipçi, bir kez kuralı, günlük sınır
- [ ] 1.4 Aynı anda gelen istekler bir kez kuralını ve 24 saatlik on sınırını aşamasın; takip bırakma, engelleme ya da hesap silme ile yarışta sunucu hatası dönmesin; bunları unit test ile doğrula
- [ ] 1.5 24 saati geçen önerilerin sınıra sayılmadığını unit test ile doğrula
- [ ] 1.6 Bildirim cevabına `recommendation.note` nesnesini ekle
- [ ] 1.7 Veri dışa aktarmaya `recommendations` alanını ve tercihlerde `recommendation` alanını ekle

## conduit-web

- [ ] 2.1 `İşlemler` çubuğuna `Öner` butonunu ve alıcı, not, `Gönder` içeren paneli ekle; öteki çubuk butonları ve panelleriyle aynı biçim ve açılıp kapanma davranışını kullan; alıcı kutusu, not, `Gönder` ve onay ya da hata metni arasında en az 8 px boşluk bırak, not kutusunun yazısı 16 px olsun
- [ ] 2.2 `select[name="recipient"]` boş `Takipçi seçin` seçeneğiyle açılsın; seçim yapılmadan `Gönder` etkin olmasın; önerilmiş kişiler `(önerildi)` ekiyle seçilemez olsun
- [ ] 2.3 Hata kodlarının Türkçe mesajlarını ekle; hata olursa not korunsun
- [ ] 2.4 Bildirimler sayfasına öneri cümlesini ve notu ekle
- [ ] 2.5 Ayarlara `Takip ettiklerimden yazı önerisi` kutusunu ekle
