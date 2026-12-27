## conduit-web

- [ ] 1.1 `docs/design/kanal.html`'deki `hash`, `PAL` ve `art` fonksiyonlarını ayrı bir modüle taşı. Unit test ile aynı girdiye prototiple aynı çıktıyı verdiğini doğrula (Türkçe ve BMP dışı karakterler dahil).
- [ ] 1.2 Editöre `.cover` önizlemesini ekle: `art(başlık, 18, 5)`, renkler eklenmiş ilk etiketten, etiket yoksa `PAL`'ın ilk girdisi, `aria-hidden="true"`, yükseklik `clamp(130px, 20vw, 220px)`. `/editor` ve `/editor/:slug` için aynı olsun.
- [ ] 1.3 Editör butonlarını `pull-xs-right` yerine alta yapışık, opak zeminli (açık ve koyu tema) bir çubuğa al: en az 44 px yükseklik, aralarında 10 px boşluk, 600 px altında `Makaleyi Yayımla` tam satır. Çubuk son form alanını örtmesin. Yayımlanmış makalede tek buton kalır.
- [ ] 1.4 Ayarlar sayfasını dört bölüme ayır (`h2` ve açıklama; 900 px ve üstünde 240 px başlık kolonu, altında tek kolon). `Ayarları Kaydet` float'unu kaldır; butonlar en az 44 px olsun. Hata listeleri kendi bölümünde kalsın; alan adları, placeholder'lar ve metinler değişmesin.
- [ ] 1.5 Editör ve ayarlar için unit test'leri güncelle.
