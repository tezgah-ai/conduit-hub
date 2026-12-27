# Makale kapaklarını kapatabilme

## Neden

Renkli makale kapakları bazı okuyucuların dikkatini dağıtıyor. İsteyen kapakları kapatıp yalnızca yazıları görebilmek istiyor.

## Ne değişiyor

- Üstteki menüye, `Koyu tema` gibi açılıp kapanan bir `Kapakları gizle` butonu gelir.
- Açıkken listelerde ve makale sayfasında kapaklar görünmez ve yer kaplamaz; yazılar kalır.
- Seçim tarayıcıda saklanır. Seçim yapmayan kişi kapakları görmeye devam eder.

Kapaklar ürüne #246 ile geliyor; bu iş ondan sonra yapılır.

## Kullanıcı

Makaleleri okuyan herkes. Oturum açmak gerekmez.

## Kapsam dışı

- Editördeki kapak önizlemesini gizlemek.
- Seçimi hesaba kaydetmek ve cihazlar arasında taşımak.
- Tek tek makale ya da liste için ayrı kapak seçimi.
- Ana sayfanın manşet, kart ve liste düzenini ya da sırasını değiştirmek.
- Yazar avatarlarını, makale içindeki resimleri ve tema renklerini gizlemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo. API değişmez.

### Mevcut durum

- Bugün makale kartında kapak yoktur: `conduit-web:src/HomePage.tsx:45`
- Bugün makale sayfasının üst bandında kapak yoktur: `conduit-web:src/ArticlePage.tsx:143`
- Menüde herkese açık tek görünüm seçimi `Koyu tema` butonudur: `conduit-web:src/Navbar.tsx:81`
- Tema seçimi tarayıcıda saklanır, tanınmayan değer yok sayılır: `conduit-web:src/theme.ts:9`
- Saklanan tema seçimi sayfa değişse ve oturum kapansa da geçerlidir: AC-theme-007

### Değişecekler ve eklenecekler

- Menüye `Kapakları gizle` butonu eklenir.
- Seçim açıkken makale kapakları bütün sayfalarda gizlenir.
- Seçim yapılmadığı sürece görünüm değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
