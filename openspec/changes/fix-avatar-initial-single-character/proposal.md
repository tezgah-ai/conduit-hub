# Düzeltme: baş harfli avatarda tek karakter

## Neden

Fotoğrafı olmayan kullanıcının avatarında username'in baş harfi gösterilir. Büyütülünce birden çok harfe açılan karakterlerde (`ß` → `SS`, `ﬁ` → `FI`) avatarda iki harf görünüyor (`#168/2` bulgusu).

## Ne değişiyor

Büyütme sonucu birden çok karakter veriyorsa avatarda yalnızca ilk code point gösterilir: `ß` için `S`, `ﬁ` için `F`.

## Kullanıcı

Username'i bu tür bir karakterle başlayan, profil fotoğrafı olmayan kullanıcılar ve onların avatarını görenler.

## Kapsam dışı

- Avatarın görünümü (renk, boyut, yazı tipi) ve gösterildiği yerler.
- Türkçe büyütme kuralı (`i` → `İ`, `ı` → `I`), emoji ve özel karakterlerin gösterimi.
- Username doğrulaması ve saklanan username.
- `input/findings.md` içindeki öteki bulgular.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek değişen repo.

### Mevcut durum

- Baş harf, username'in ilk code point'inin `toLocaleUpperCase('tr-TR')` sonucunun tamamıdır; `ß` ile başlayan username'de `SS`, `ﬁ` ile başlayanda `FI` yazılır: `conduit-web:src/avatar.ts:11`
- XML'in kabul etmediği ilk karakter için `?` gösterilir: `conduit-web:src/avatar.ts:11`
- Avatar gösteren sayfalar aynı `avatarSrc` fonksiyonunu kullanır: `conduit-web:src/avatar.ts:14`
- Spec harfin Türkçe kurallarıyla büyütülmesini ister, büyütme sonucunun uzunluğunu söylemez: `openspec/specs/avatars/spec.md:10`

### Değişecekler ve eklenecekler

- Baş harf, büyütülmüş sonucun yalnızca ilk code point'i olacak; `ß` ve `ﬁ` gibi karakterlerde bugünkü iki harfli gösterim değişecek.
- `avatars` spec'ine `ß` ve `ﬁ` için iki acceptance example eklenecek.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Fotoğrafsız kullanıcının baş harfli avatarı: bugün büyütülünce birden çok harfe açılan ilk karakter avatarda iki harf olarak görünür (`ß` → `SS`) → bu işten sonra yalnızca ilki görünür (`ß` → `S`).
