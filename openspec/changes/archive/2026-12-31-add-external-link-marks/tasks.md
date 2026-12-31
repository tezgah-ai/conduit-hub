## conduit-web

- [ ] 1.1 Dış link ayrımını tek bir yardımcıda yaz: adres sayfanın adresine göre çözülür; `http`/`https` olup alan adı ya da portu farklıysa dıştır. Çözülemeyen adres dış sayılmaz ve sayfa hata vermez. Unit test: göreli, `#`, `//host`, aynı alan adında `http`/`https`, büyük harfli alan adı, alt alan adı, `mailto:`, bozuk adres
- [ ] 1.2 `Markdown` bileşeninde dış linklere `target="_blank"`, `rel="noopener"` ve link içinde `.external-link-mark` işareti ekle; `newTab` davranışı sitenin linkleri için aynı kalsın. Bileşeni kullanan yazı sayfası, paylaşılan taslak, eski sürüm ve önizleme için unit test yaz
- [ ] 1.3 `SourceList` bileşeninde dış kaynak linklerine aynı işareti ve yeni sekme davranışını ekle; var olan `rel` değeri korunur, link olmayan adres işaret almaz
- [ ] 1.4 İşareti metin içermeyen bir SVG olarak çiz; erişilebilir adı `yeni sekmede açılır` olsun. Linkin ve başlığın `textContent` değeri değişmesin; saklanan cümleler, içindekiler ve bölüm linki adları için dış link içeren unit test yaz
- [ ] 1.5 İşaretin stilini ekle: link rengini izler (açık ve koyu tema), metinden küçüktür, tek başına alt satıra düşmez; yazdırmada gizlenir
