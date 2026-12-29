## conduit-api

- [ ] 1.1 Takip repository'sine, token sahibinin takip ettikleri içinden profildeki kullanıcıyı takip edenlerin toplam sayısını ve küçük harfe göre alfabetik ilk üç username'ini döndüren sorguyu ekle; sayı ile adlar tutarlı olsun (aynı sorgudan), kişi başına ek sorgu yapılmasın
- [ ] 1.2 Sorguda token sahibiyle ya da profildeki kullanıcıyla arasında herhangi bir yönde engel olanları dışarıda bırak; token sahibi ile profildeki kullanıcı arasında engel varsa, token yoksa, geçersizse ya da kendi profiliyse boş sonuç döndür
- [ ] 1.3 Profil cevabına (okuma, takip, takibi bırakma, engelleme, engeli kaldırma) `commonFollowers: {count, usernames}` alanını ekle; `author` nesnelerine ekleme
- [ ] 1.4 Unit test'leri yaz: sayı, sıralama ve üç ad sınırı, oturumsuz ve kendi profili, engelin her yönü (engel kaydı varken takip kaydı da duruyorsa kişinin yine sayılmaması dahil)

## conduit-web

- [ ] 2.1 `Profile` tipine `commonFollowers` alanını ekle; alan cevapta yoksa satır gösterilmesin
- [ ] 2.2 Profil sayfasında takipçi sayısının altına `.common-followers` satırını ekle: toplam sayı ve profile link olan adlar (adres `encodeURIComponent` ile); kendi profilinde ve oturumsuzken gösterme
- [ ] 2.3 Takip ve engelleme cevaplarından sonra `commonFollowers` alanını da güncelle
- [ ] 2.4 Linkler profil bandının metin rengiyle, altı çizili ve okunur olsun; uzun adlar 360 px'te satır kırsın, sayfa yana kaymasın
- [ ] 2.5 Unit test'leri yaz
