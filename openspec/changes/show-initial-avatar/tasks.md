## conduit-web

- [ ] 1.1 `image` ve `username` alan ortak bir avatar kaynağı fonksiyonu yaz: `image` doluysa onu, değilse gri (`#999`) zeminli, ortasında beyaz harf olan bir SVG data URL döndür (`width`, `height` ve `viewBox` ile)
- [ ] 1.2 Harf olarak username'in ilk code point'ini al ve `toLocaleUpperCase('tr-TR')` ile büyüt; SVG içine XML escape edip URL encode ederek yaz. XML'de geçersiz bir karakter resmi bozmamalı
- [ ] 1.3 Makale kartı, makale sayfası, yorum listesi, yorum formu, profil sayfası ve navbar avatarlarında bu fonksiyonu kullan
- [ ] 1.4 Fonksiyon için unit test yaz (`i`, `ç`, rakam, `&`, `<`, emoji, dolu `image`) ve `default-avatar.svg` bekleyen mevcut unit testleri güncelle
