## conduit-web

- [ ] 1.1 `@fontsource-variable/schibsted-grotesk` ve `@fontsource-variable/literata` paketlerini ekle; Türkçe harfleri kapsayan dosyalar derlemeye girsin ve siteden servis edilsin. Lisanslarını `THIRD_PARTY_NOTICES.md`'ye yaz
- [ ] 1.2 Başlık ve arayüzde `Schibsted Grotesk`, makale gövdesinde `Literata` kullan
- [ ] 1.3 `public/styles.css`'teki renkleri `conduit-hub` deposundaki `docs/design/kanal.html`'in `:root` değişkenlerine göre açık ve koyu tema için güncelle; sabit yazılmış eski renkleri (navbar linkleri, soluk metinler, zeminler) değişkenlere bağla. Açık ve koyu temada metin kontrastı en az 4.5 kalsın
- [ ] 1.4 Menüyü tek DOM olarak düzenle: 900 px altında sayfa linkleri alta sabit çubukta (safe area dahil), üstünde üstte. Linklere simge ekle, `Ayarlar` ve `Koyu tema`'yı simgeye çevir; link ve buton adları metin ve erişilebilir ad olarak kalsın
- [ ] 1.5 Alt çubuk yüksekliği kadar sayfa altı boşluğu bırak; footer ve form butonları çubuğun altında kalmasın
- [ ] 1.6 Uzun username'i menüde kısalt
- [ ] 1.7 Bütün sayfaları 360 px'e oturt: uzun kelime ve adresleri kır, resimleri kapsayıcıya sığdır, kod bloğunu kendi içinde kaydır, makale düğmelerini satır atlat, kart ve etiket satırlarını sığdır. Taşmayı `overflow-x: hidden` ile gizleyerek çözme
- [ ] 1.8 Unit test'leri ekle: menünün tek kez render edilmesi, link ve buton adlarının korunması, stil dosyasındaki tema renkleri
