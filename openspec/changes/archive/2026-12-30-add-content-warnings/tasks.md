## conduit-api

- [ ] 1.1 Makaleye boş olabilen uyarı kolonu ekle (model ve Alembic migration); var olan makaleler uyarısız kalır
- [ ] 1.2 `article.contentWarning` doğrulaması: `series` gibi boşlukları tekle, boşsa `None`, en çok 200 karakter, metin değilse `is invalid`; oluşturma ve güncellemede kaydet; yalnızca uyarı değişince sürüm saklanmaz, sürüme dönmek uyarıyı değiştirmez
- [ ] 1.3 `contentWarning` alanını tek makale, liste ve paylaşılan taslak cevaplarına ekle
- [ ] 1.4 RSS `description` ve JSON Feed `content_text` değerlerini uyarılı yazıda `İçerik uyarısı: <uyarı> — <açıklama>` yap; XML temizliği ve HTML escape uyarıya da uygulanır
- [ ] 1.5 Dışa aktarmadaki makalelere `contentWarning` ekle
- [ ] 1.6 `GET /api/user/history` kayıtlarındaki `article` nesnesine `contentWarning` ekle
- [ ] 1.7 Unit test'ler: doğrulama sınırları, NUL karakteri, satır sonları, sürüm davranışı, migration

## conduit-web

- [ ] 2.1 Editöre `İçerik uyarısı (isteğe bağlı)` alanını ekle; düzenlemede doldur, boşaltılınca kaldır, otomatik saklanan kopyaya dahil et (uyarı alanı olmayan eski kopya da açılmalı)
- [ ] 2.2 `ArticleCard` ve `Sıradaki yazı` alanında `.content-warning-label` göster; 200 karakterlik boşluksuz uyarı 360 px'te sayfayı yana kaydırmamalı
- [ ] 2.3 Yazı sayfasına `.content-warning-gate` ekle; butona basılmadan okuma bildirimi (okuyucu sayısı ve okuma geçmişi), ilerleme kaydı ve sıradaki yazı isteği yapılmaz; bölüm linkiyle gelinmişse onaydan sonra o bölüme gidilir
- [ ] 2.4 Oturum yüklenirken yazara uyarı ekranı bir an bile gösterme
- [ ] 2.5 Onayı `localStorage`'da yazının `createdAt` değeri ve uyarı metniyle sakla (`slug` başlıkla değişir); `localStorage` kullanılamıyorsa buton yine yazıyı açar
- [ ] 2.6 Açılan yazıda gövdenin üstüne `.content-warning-note` satırını ekle; yazdırma görünümünde gizle
- [ ] 2.7 Paylaşılan taslak sayfasında aynı uyarı ekranını kullan; yazara sorma
- [ ] 2.8 `/history` satırlarında uyarılı yazıda `.content-warning-label` göster; 200 karakterlik boşluksuz uyarı 360 px'te sayfayı yana kaydırmamalı
- [ ] 2.9 Unit test'ler: `localStorage` hatası, oturum yüklenirken görünüm, onay öncesi istek yapılmaması, otomatik saklama, yazdırma, dar ekranda geçmiş satırı
