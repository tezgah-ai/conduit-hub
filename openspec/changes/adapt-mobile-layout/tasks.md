## conduit-web

- [ ] 1.1 `@fontsource-variable/schibsted-grotesk` ve `@fontsource-variable/literata` paketlerini ekle; Türkçe harfleri kapsayan dosyalar derlemeye girsin ve siteden servis edilsin. Lisanslarını `THIRD_PARTY_NOTICES.md`'ye yaz
- [ ] 1.2 Başlık ve arayüzde `Schibsted Grotesk`, makale gövdesinde `Literata` kullan
- [ ] 1.3 `public/styles.css`'teki renkleri `conduit-hub` deposundaki `docs/design/kanal.html`'in `:root` değişkenlerine göre açık ve koyu tema için güncelle; sabit yazılmış eski renkleri (navbar linkleri, soluk metinler, zeminler) değişkenlere bağla. Açık ve koyu temada metin kontrastı en az 4.5 kalsın
- [ ] 1.4 Menüyü tek DOM olarak düzenle: 900 px altında sayfa linkleri alta sabit çubukta (safe area dahil), üstünde üstte. Linklere simge ekle, `Ayarlar` ve `Koyu tema`'yı simgeye çevir; link ve buton adları metin ve erişilebilir ad olarak kalsın
- [ ] 1.5 900 px altında `/article/:slug`, `/editor` ve `/editor/:slug` sayfalarında alt çubuğu gösterme ve onun için sayfa altında boşluk bırakma
- [ ] 1.6 Öteki sayfalarda alt çubuğu aşağı kaydırınca ekranın dışına kaydır, yukarı kaydırınca geri getir; sayfa en üstteyken, adres değişince ve çubuktaki bir link odak alınca göster. Birkaç piksellik titremeyi ve iOS'un uçlardaki esnemesini yön değişikliği sayma
- [ ] 1.7 Alt çubuğu olan sayfalarda çubuk yüksekliği kadar sayfa altı boşluğu bırak; kısa sayfada footer çubuğun altında kalmasın
- [ ] 1.8 900 px altında profil linkinde username yerine `Profil` göster (erişilebilir ad da `Profil`), 900 px ve üstünde username'i göster ve uzunsa kısalt. Link DOM'da tek kalsın
- [ ] 1.9 Bütün sayfaları 360 px'e oturt: uzun kelime ve adresleri kır, resimleri kapsayıcıya sığdır, kod bloğunu kendi içinde kaydır, makale düğmelerini satır atlat, kart ve etiket satırlarını sığdır. Taşmayı `overflow-x: hidden` ile gizleyerek çözme
- [ ] 1.10 Unit test'leri ekle: menünün tek kez render edilmesi, link ve buton adlarının korunması, profil linkinin dar ekranda `Profil`, geniş ekranda username olması, sayfaya göre alt çubuğun gizlenmesi, kaydırma yönü mantığı (titreme ve negatif kaydırma dahil), stil dosyasındaki tema renkleri
