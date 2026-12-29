# Eski başlığa dönünce eski adres geri gelsin

## Neden

Yazar başlığı değiştirip sonra ilk başlığa döndüğünde, ilk adres ek almışsa (örnek: aynı başlıklı başka bir makale vardı) adres geri gelmiyor; sonuna yeni harfler ekleniyor.

## Ne değişiyor

- Başlık yeniden eski bir başlığa dönünce makalenin o başlığa ait kendi eski adresi, ekli olsa da, yeniden kullanılır.
- Aynı kural eski bir sürüme dönerken de geçerlidir.
- Başka makalenin adresi alınmaz; bütün eski linkler çalışmayı sürdürür.

## Kullanıcı

Makalesinin başlığını değiştirip geri alan yazar ve eski linke tıklayan okuyucular.

## Kapsam dışı

- Daha önce yeni ek almış makalelerin adresini kendiliğinden düzeltmek. Adres ancak başlık bir sonraki kez değiştiğinde bu kurala göre seçilir.
- Yazarın adresi elle seçmesi ya da eski adresleri görmesi ve silmesi.
- Yeni makalelerin adres üretme biçimi.
- Web uygulamasında değişiklik.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: yenilenen adresin seçimi.

### Mevcut durum

- Yeni adres seçilirken başlıktan üretilen ek almamış metin denenir; ayrılmışsa ya da başka makaleninse rastgele 8 karakterlik ek üretilir. Makalenin kendi ekli eski adresi aday değildir. `conduit-api:src/conduit/services/articles.py:45`
- Bu yüzden ilk adresi ekli olan makale ilk başlığına dönünce bugün 200 ile yeni bir ekli `slug` döndürüyor. `conduit-api:src/conduit/services/articles.py:48`
- Ek almamış adres başka makaleye ait değilse (kendisinin ya da boşta) bugün o seçiliyor; makalenin ekli eski adresi olsa bile. `conduit-api:src/conduit/services/articles.py:42`
- Adres yalnızca başlıktan üretilen metin değişince yenileniyor; güncelleme ve sürüme dönme aynı yoldan geçiyor. `conduit-api:src/conduit/services/articles.py:272`
- Makalenin bütün eski adresleri saklanıyor; sıraları ya da tarihleri tutulmuyor. `conduit-api:src/conduit/models/article.py:18`
- Mevcut senaryolar ilk adresin geri gelmesini bekliyor: AC-articles-062 ve AC-article-versions-009.

### Değişecekler ve eklenecekler

- Adres yenilenirken önce makalenin yeni başlığa ait kendi eski adresi aranır; varsa yeni ek üretilmez. Bugün yeni ek üretiliyor.
- Ek almamış adres artık boşta olsa da makalenin ekli eski adresi öncelikli olur. Bugün ek almamış adres veriliyor.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Makale alanlarını güncelleme`: bugün ilk adresi ekli olan makale ilk başlığına dönünce yeni bir ek alıyor → bu işten sonra ilk adresi geri geliyor.
- `Makale alanlarını güncelleme`: bugün ek almamış adres sonradan boşa çıkmışsa makale eski başlığına dönünce o adresi alıyor → bu işten sonra kendi ekli eski adresini alıyor.
- `Eski bir sürüme dönme`: bugün başlığı geri getiren sürüme dönüş yeni bir ek üretebiliyor → bu işten sonra makalenin o başlığa ait eski adresi kullanılıyor.
