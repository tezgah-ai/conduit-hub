## conduit-web

- [ ] 1.1 `markdown-it` paketini dependency, `@types/markdown-it` paketini dev dependency olarak ekle.
- [ ] 1.2 `src/Markdown.tsx` içindeki elle yazılmış ayrıştırıcıyı kaldır; bileşeni `markdown-it` ile yeniden yaz: ham HTML kapalı, tablo ve otomatik link tanıma kapalı, üstü çizili metin `del` öğesiyle gösterilir.
- [ ] 1.3 Bugünkü adres kuralını koru: yalnızca `http`, `https`, `mailto` ve göreli adresler; güvenli olmayan link yalnızca metni, güvenli olmayan resim yalnızca alt metni olarak görünür.
- [ ] 1.4 400 KB'lık `**a ` ve `[a](b`, 200 KB'lık `> ` gövdelerinin hızlı işlendiğini ve desteklenen öğelerin görünümünü unit test'lerle doğrula.
- [ ] 1.5 `THIRD_PARTY_NOTICES.md` dosyasını yeni paket için güncelle.
