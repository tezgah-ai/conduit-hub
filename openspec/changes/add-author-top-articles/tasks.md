## conduit-web

- [ ] 1.1 Profil için ayrı bir `.top-articles` bileşeni yaz: `fetchArticles` ile `author`, `sort: 'favorites'`, `limit: 3`, `offset: 0` iste; `articlesCount` üçten küçükse ya da istek alınamazsa hiçbir şey çizme. Başka profile geçildiğinde önceki yazarın yazıları görünmesin.
- [ ] 1.2 Alanda `En Sevilen Yazıları` alt başlığını, her yazı için başlık linkini, `N favori` metnini ve uyarılı yazıda mevcut uyarı etiketini göster; `.article-preview` class'ını kullanma.
- [ ] 1.3 Bileşeni `ProfilePage` içinde sekmelerin altına, listenin üstüne yalnızca `Makaleler` sekmesinin yıl seçilmemiş ilk sayfasında koy. Alttaki listenin davranışı değişmesin.
- [ ] 1.4 Stilini iki temada okunur ve 360 px'te uzun başlık satır kıracak biçimde ekle.
- [ ] 1.5 Unit test yaz: listedeki favori butonuna basmak alanı sayfa yenilenmeden değiştirmez; profil değişince eski yazarın alanı görünmez.
