## MODIFIED Requirements

### Requirement: Kalın ve eğik düğmeleri
`Kalın` seçili metni `**`, `Eğik` ise `*` işaretleri arasına almalı; metin o biçimdeyse aynı buton yalnızca kendi işaretini kaldırmalıdır (SHALL). Seçimin baş ve sonundaki boşluklar işaretlerin dışında kalmalı, işlemden sonra aynı metin seçili olmalıdır (MUST). Yazarın düz yıldızları (iki yanı boşluk, `\*`, satır içi kodda ya da eşi olmayan) silinmemelidir (MUST NOT).

#### Scenario: AC-editor-036 Seçili kelime kalın olur
- **GIVEN** `textarea[name="body"]` içinde `Bu kedi güzel` yazılıdır ve `kedi` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu **kedi** güzel` olur
- **AND** seçili metin `kedi` olur
- **AND** adres `/editor` olarak kalır

#### Scenario: AC-editor-037 İkinci basış geri döndürür
- **GIVEN** yazar `Bu kedi güzel` gövdesinde `kedi` kelimesini seçip `Kalın` butonuna basmıştır
- **WHEN** `Kalın` butonuna yeniden basar
- **THEN** gövde `Bu kedi güzel` olur
- **AND** seçili metin `kedi` olur

#### Scenario: AC-editor-038 İşaretlerle birlikte seçilen metin de geri döner
- **GIVEN** gövdede `Bu **kedi** güzel` yazılıdır ve `**kedi**` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu kedi güzel` olur

#### Scenario: AC-editor-039 Eğik, kalını bozmadan açılıp kapanır
- **GIVEN** gövdede `Bu **kedi** güzel` yazılıdır ve `kedi` seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `Bu ***kedi*** güzel` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `Bu **kedi** güzel` olur

#### Scenario: AC-editor-040 Seçimdeki boşluk işaretin dışında kalır
- **GIVEN** gövdede `Bu kedi güzel` yazılıdır ve sondaki boşlukla birlikte `kedi ` seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `Bu **kedi** güzel` olur

#### Scenario: AC-editor-041 Birden çok paragraf ayrı ayrı işaretlenir
- **GIVEN** gövdede aralarında boş satır olan `bir` ve `iki` satırları vardır ve tüm gövde seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** satırlar `**bir**` ve `**iki**` olur, boş satır boş kalır
- **AND** `Kalın` butonuna yeniden basınca gövde ilk hâline döner

#### Scenario: AC-editor-064 Eğik çarpım işaretini silmez
- **GIVEN** gövdede `5 * 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5 * 3*` olur
- **AND** seçili metin `5 * 3` olur
- **AND** `Önizle` butonuna basınca `.editor-preview .article-content` içindeki `em` öğesinin metni `5 * 3` olur

#### Scenario: AC-editor-065 Çarpım işaretli metinde eğik geri alınır
- **GIVEN** yazar `5 * 3` gövdesinin tamamını seçip `Eğik` butonuna basmıştır
- **WHEN** `Eğik` butonuna yeniden basar
- **THEN** gövde `5 * 3` olur
- **AND** seçili metin `5 * 3` olur

#### Scenario: AC-editor-066 Kaçışlı yıldızlar korunur
- **GIVEN** gövdede `\*yıldız\*` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*\*yıldız\**` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `\*yıldız\*` olur

#### Scenario: AC-editor-067 Biçim işareti birleşir, düz yıldız kalır
- **GIVEN** gövdede `*kedi* ve 5 * 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*kedi ve 5 * 3*` olur

#### Scenario: AC-editor-068 Kalın, boşluklu çift yıldızı silmez
- **GIVEN** gövdede `2 ** 3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Kalın` butonuna basar
- **THEN** gövde `**2 ** 3**` olur
- **AND** `Kalın` butonuna yeniden basınca gövde `2 ** 3` olur

#### Scenario: AC-editor-069 Eşi olmayan bitişik yıldız korunur
- **GIVEN** gövdede `5*3` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5*3*` olur
- **AND** `Eğik` butonuna yeniden basınca gövde `5*3` olur

#### Scenario: AC-editor-070 Seçimin ucundaki düz yıldız işaretin dışında kalır
- **GIVEN** gövdede `5 * 3` yazılıdır ve `5 *` seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `*5* * 3` olur
- **AND** seçili metin `5` olur

#### Scenario: AC-editor-071 Satır içi koddaki yıldızlar korunur
- **GIVEN** gövdede `` `a*b*c` notu `` yazılıdır ve tamamı seçilidir
- **WHEN** yazar `Eğik` butonuna basar
- **THEN** gövde `` *`a*b*c` notu* `` olur
