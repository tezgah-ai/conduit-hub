## conduit-web

- [ ] 1.1 `/tags` route'unu ve öteki sayfalar gibi kodu açılınca indirilen etiket sayfasını ekle: `Etiketler` başlığı, `.tag-directory` içinde `<etiket> (<sayı>)` linkleri, linkler `/tag/<URL kodlamalı etiket>` adresine gitsin
- [ ] 1.2 Etiketleri `Intl.Collator('tr')` ile ada göre sırala; API'nin sayı sırasını bu sayfada kullanma
- [ ] 1.3 `Etiketlerde ara` kutusunu ekle: kenar boşluğu atılmış metni etiket adında ara; hem `toLocaleLowerCase('tr-TR')` hem `toLowerCase()` karşılaştırmasını dene, biri tutarsa eşleşsin; eşleşme yoksa `Eşleşen etiket yok` göster
- [ ] 1.4 Yüklenme durumunu, `Henüz etiket yok` boş durumunu ve istek başarısızsa `İstek tamamlanamadı` mesajını ekle; kenar çubuğunun bugünkü sessiz hata davranışı değişmesin
- [ ] 1.5 Ana sayfa ve etiket sayfasının `.sidebar` bölümüne, `.tag-list` dışında `Tüm etiketler` linkini ekle
- [ ] 1.6 Sayfanın stillerini ekle: 360 px genişlikte uzun etiket yana kaydırma yaratmasın, açık ve koyu temada okunsun
- [ ] 1.7 Unit test yaz: Türkçe sıralama, süzme eşleşmesi, boş liste ve istek hatası durumları
