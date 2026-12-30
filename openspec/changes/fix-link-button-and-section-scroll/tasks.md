## conduit-web

- [ ] 1.1 `src/bodyFormat.ts` içindeki link tanımayı genişlet: link metninde bir düzey iç içe `[...]` ve resim (`![..](..)`) kabul edilsin; resimli linkte imleç resimde ya da dış adreste olsun, yalnızca dış link kaldırılıp metni seçili bırakılsın.
- [ ] 1.2 Link için unit test ekle: köşeli parantezli metin, resimli linkte üç imleç yeri (resim, dış adres, tamamının seçilmesi), linksiz tek resimde gövdenin değişmemesi, aynı satırda iki link (yalnızca imlecin olduğu kalkar) ve linkten önce duran `[1]` gibi düz parantezin linke katılmaması.
- [ ] 1.3 `src/useSectionTarget.ts`: okuyanın girdi olayı olmadan yaptığı kaydırmayı `scroll` olayından anla ve hizalamayı durdur. Uygulamanın kendi hizalaması ve yerleşim değişiminin yol açtığı kayma (scroll anchoring, sayfa kısalınca konumun kırpılması) okuyanın kaydırması sayılmasın.
- [ ] 1.4 Unit test ekle: girdi olayı göndermeden yalnızca kaydırınca sonraki boy değişiminde yeniden hizalama olmaması; okuyan kaydırmadıysa uygulamanın kendi hizalamasından doğan `scroll` olayının ve yerleşim kaynaklı kaymanın hizalamayı durdurmaması.
