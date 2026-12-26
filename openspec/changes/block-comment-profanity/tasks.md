## conduit-api

- [ ] 1.1 `AC-comment-profanity-003`'teki kelimeleri API'de sabit bir küfür listesi olarak tanımla
- [ ] 1.2 Kelime eşleştirmesini yaz: metni NFC'ye getir, `İ` ve `I` harflerini `i` yap, casefold uygula, harf ve rakam olmayan karakterlerden (`_` dahil) böl, kelimenin tamamını listeyle karşılaştır; kaydedilen metni değiştirme
- [ ] 1.3 Kontrolü yorum ekleme ve düzenlemenin ortak `body` doğrulamasına ekle; hata `422` ve `body: contains profanity` olsun, kontrol sırası değişmesin
- [ ] 1.4 Ekleme, düzenleme, büyük harf, noktalama ve yanlış pozitif durumları için unit test yaz
