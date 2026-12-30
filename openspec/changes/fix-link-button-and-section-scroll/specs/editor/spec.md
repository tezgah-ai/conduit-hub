## MODIFIED Requirements

### Requirement: Link düğmesi
`Link` seçili metni `[metin](https://)` yapmalı ve `https://` kısmını seçili bırakmalıdır (SHALL). İmleç ya da seçim var olan bir linkin içindeyse buton linki yalnızca metnine döndürmelidir (MUST). Metninde bir düzey köşeli parantez ya da resim olan link de tek linktir (MUST). Seçim yoksa `link metni` eklenip seçilmelidir (MUST). Birden çok satırlık seçimde gövde değişmemelidir (MUST NOT).

#### Scenario: AC-editor-050 Seçili kelime link olur
- **GIVEN** gövdede `Belgeye bak` yazılıdır ve `Belgeye` seçilidir
- **WHEN** yazar `Link` butonuna basar ve `https://example.com` yazar
- **THEN** gövde `[Belgeye](https://example.com) bak` olur

#### Scenario: AC-editor-051 İkinci basış linki kaldırır
- **GIVEN** yazar `Belgeye bak` gövdesinde `Belgeye` kelimesini seçip `Link` butonuna basmıştır
- **WHEN** `Link` butonuna yeniden basar
- **THEN** gövde `Belgeye bak` olur
- **AND** seçili metin `Belgeye` olur

#### Scenario: AC-editor-052 Seçim yokken link kalıbı eklenir
- **GIVEN** yazar boş gövde alanına tıklamıştır
- **WHEN** `Link` butonuna basar
- **THEN** gövde `[link metni](https://)` olur
- **AND** seçili metin `link metni` olur

#### Scenario: AC-editor-053 Çok satırlı seçim link olmaz
- **GIVEN** gövdede `bir` ve `iki` satırları vardır ve ikisi de seçilidir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde değişmez

#### Scenario: AC-editor-061 Köşeli parantezli link metnine döner
- **GIVEN** gövdede `Bak [[1] kaynak](https://a.com) burada` yazılıdır ve imleç `kaynak` kelimesinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `Bak [1] kaynak burada` olur
- **AND** seçili metin `[1] kaynak` olur

#### Scenario: AC-editor-062 Resimli linkin adresindeyken resim kalır
- **GIVEN** gövdede `[![kedi](r.png)](https://b.com)` yazılıdır ve imleç `https://b.com` adresinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `![kedi](r.png)` olur
- **AND** seçili metin `![kedi](r.png)` olur

#### Scenario: AC-editor-063 Resimli linkin resmindeyken resim kalır
- **GIVEN** gövdede `[![kedi](r.png)](https://b.com)` yazılıdır ve imleç `kedi` kelimesinin içindedir
- **WHEN** yazar `Link` butonuna basar
- **THEN** gövde `![kedi](r.png)` olur
- **AND** seçili metin `![kedi](r.png)` olur
