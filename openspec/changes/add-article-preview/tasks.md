## conduit-web

- [ ] 1.1 `EditorPage`'in alt buton çubuğuna `Makaleyi Zamanla`dan sonra `type="button"` bir `Önizle` butonu ekle (dolu değil); kopya seçim beklerken ve kayıt sürerken devre dışı olsun. Düzenlenen yayımlanmış makalede de görünsün.
- [ ] 1.2 `.editor-preview` görünümünü ekle: `.article-page` stillerini kullansın; `.banner` içinde başlık, açıklama, yazar avatarı ve adı (link değil), okuma süresi ve kapak (`Cover` varsayılan ölçüsü, ilk etiketin rengi, `hideCovers`'tan bağımsız); altında `Markdown` ile gövde ve etiket listesi. Tarih, işlem butonları ve yorumlar olmasın.
- [ ] 1.3 Önizlemedeki gövde linkleri yeni sekmede (`rel="noopener"`) açılsın; makale sayfasındaki linklerin davranışı değişmesin.
- [ ] 1.4 Önizleme açıkken form kaldırılmadan gizlensin (yazılanlar, etiket alanındaki metin ve imleç korunsun); açılınca sayfa en üste, `Yazmaya dön` ile önceki kaydırma konumuna gelsin. `Yazmaya dön` ekranın altında yapışık ve en az 44 px yüksek olsun.
- [ ] 1.5 Önizlemenin açık ve koyu temada, 360 px genişlikte yana kaydırma olmadan göründüğünü ve dört butonlu çubuğun dar ekranda yerleşimini sağla.
- [ ] 1.6 Unit test'leri ekle; editör buton sayısına ve sırasına bakan mevcut testleri güncelle.
