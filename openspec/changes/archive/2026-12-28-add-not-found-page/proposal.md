# Olmayan sayfada "Sayfa bulunamadı" ekranı

## Neden

Yanlış bir adres yazan kişi üst menü ile footer arasında boş bir alan görüyor; adresin yanlış olduğu belli olmuyor ve geri dönüş yolu gösterilmiyor.

## Ne değişiyor

- Uygulamanın tanımadığı her adres `Sayfa bulunamadı` başlığını ve `Ana sayfaya dön` butonunu gösterir.
- Silinmiş ya da hiç olmamış bir yazının `/article/<slug>` adresi de aynı ekranı gösterir.

## Kullanıcı

Oturumlu ya da oturumsuz, yanlış ya da eski bir adres açan herkes.

## Kapsam dışı

- Olmayan profil (`Profil bulunamadı`) ve olmayan yazının düzenleme adresi (`/editor/<slug>`, `Makale bulunamadı`) bugünkü gibi kalır.
- Açık bir sayfada yapılan işlemlerin hata listesindeki `Makale bulunamadı` satırı değişmez.
- Sunucunun bilinmeyen adrese döndürdüğü HTTP status'ü değişmez.
- Yazı yüklenirken oluşan öteki hatalar (sunucu ya da ağ hatası) "Sayfa bulunamadı" sayılmaz.
- Arama kutusu, öneri yazılar ya da görsel eklenmez.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Tanınmayan adres bugün hiçbir içerik çizmiyor; yalnızca menü ve footer kalıyor: `conduit-web:src/App.tsx:197`
- Olmayan yazının sayfası bugün yalnızca `Makale bulunamadı` metnini gösteriyor, buton yok: `conduit-web:src/ArticlePage.tsx:137`
- API'nin 404 cevabı web'de "bulunamadı" durumuna çevriliyor, öteki hatalar ayrı bir mesaj taşıyor: `conduit-web:src/api.ts:267`
- Olmayan yazının sayfasını bugün AC-articles-040, başkasının taslağının sayfasını AC-drafts-041 tarif ediyor.
- Olmayan yazının düzenleme sayfası ayrı bir ekrandır: `conduit-web:src/EditorPage.tsx:58`

### Değişecekler ve eklenecekler

- Eklenecek: "bulunamadı" ekranı; tanınmayan adreslerde boş alanın yerine gösterilir.
- Değişecek: `/article/<slug>` adresinde yazı bulunamadığında `Makale bulunamadı` metninin yerine aynı ekran gösterilir.

### Etkilenen mevcut acceptance example'ler

- AC-articles-040
- AC-drafts-041

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-articles-040`: bugün olmayan yazının adresinde `Makale bulunamadı` yazıyor → bu işten sonra `Sayfa bulunamadı` ve `Ana sayfaya dön` butonu görünür.
- `AC-drafts-041`: bugün başkasının taslağının adresinde `Makale bulunamadı` yazıyor → bu işten sonra `Sayfa bulunamadı` ve `Ana sayfaya dön` butonu görünür.
