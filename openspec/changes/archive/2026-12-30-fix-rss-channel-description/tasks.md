## conduit-api

- [ ] 1.1 `src/conduit/api/rss.py` içinde yalnızca RSS `channel` `description` değerini `html.escape(..., quote=False)` ile escape et; `title` alanlarını ve ortak `_Source.description` metnini değiştirme (JSON Feed düz metin vermeye devam eder)
- [ ] 1.2 Unit test ekle: HTML, entity ve tırnak içeren kullanıcı adı ve etiket için RSS kanal `description` ve `title` değerleri, JSON Feed `description` değeri
