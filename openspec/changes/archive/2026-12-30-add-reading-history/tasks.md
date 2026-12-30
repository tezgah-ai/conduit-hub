## conduit-api

- [ ] 1.1 Okuma geçmişi modeli ve migration'ı: kullanıcı ve makale çifti tekil, okunma zamanı; kullanıcı ya da makale kalıcı silinince kayıtlar da silinir. Kullanıcıya geçmiş ayarı ekle (varsayılan açık); eski okumaları aktarma
- [ ] 1.2 `POST /api/articles/:slug/reads` içinde oturumlu, yazar olmayan ve ayarı açık okuyucunun kaydını ekle ya da zamanını güncelle
- [ ] 1.3 `GET /api/user/history` (sayfalama, silinmiş yazıları gizleme, `enabled`) ve `PUT /api/user/history` (`enabled` doğrulaması)
- [ ] 1.4 `DELETE /api/user/history` (silinmiş yazıların kayıtları dahil hepsi) ve `DELETE /api/user/history/:slug` (yazının eski adresi de kabul edilir; kayıt yoksa 204)
- [ ] 1.5 Dışa aktarmaya `readingHistory` ve `keepReadingHistory` ekle
- [ ] 1.6 Unit test: eşzamanlı iki okuma tek kayıt bırakır; okuma sırasında hesap ya da yazı silinirse sunucu hatası oluşmaz; migration

## conduit-web

- [ ] 2.1 `/history` sayfası: liste, sayfalama (20), boş mesaj, oturumsuz yönlendirme, dar ekranda taşmama; sayfayı diğer okuyucu sayfaları gibi ayrı yükle
- [ ] 2.2 `Sil`, onaylı `Tümünü Sil` ve `Okuma geçmişimi tut` kutusu; son kaydı silinen sayfada bir önceki sayfaya dön; başarısız istekte ekranı değiştirme ve `İstek tamamlanamadı` göster
- [ ] 2.3 `Okuma Listesi` sayfasına `Okuma Geçmişi` linkini ekle
- [ ] 2.4 Unit test: sayfa, silme, ayar ve hata durumları
