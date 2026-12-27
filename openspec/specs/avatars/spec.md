# avatars Specification

## Purpose

Web uygulamasında profil fotoğrafı olmayan kullanıcıların avatarının nasıl gösterileceğini tanımlar.

## Requirements

### Requirement: Fotoğrafsız kullanıcının baş harfli avatarı
Web uygulaması, `image` değeri `null` olan kullanıcının avatar gösterilen her yerde `img` öğesine username'in ilk karakterini taşıyan bir SVG data URL vermelidir (SHALL). Harf Türkçe kurallarıyla büyütülmeli (`i` → `İ`), büyütme birden çok karakter verirse yalnızca ilk code point gösterilmeli, harf olmayan karakter olduğu gibi gösterilmelidir (MUST). Fotoğrafı olan kullanıcıda `src`, `image` değeri olmalıdır (MUST).

#### Scenario: AC-avatars-001 Makale sayfasında yazarın baş harfi
- **GIVEN** username'i `j` ile başlayan, `image` değeri `null` olan bir yazarın makalesi vardır
- **WHEN** ziyaretçi `/article/<slug>` adresini açar
- **THEN** `.article-meta img` öğesinin `src` değeri `data:image/svg+xml` ile başlar
- **AND** bu SVG'nin `<text>` öğesinin metni `J` olur
- **AND** resim yüklenir (`naturalWidth` 0'dan büyüktür)

#### Scenario: AC-avatars-002 Oturumlu kullanıcının navbar ve yorum formu avatarı
- **GIVEN** username'i `j` ile başlayan ve `image` değeri `null` olan kullanıcı giriş yapmıştır
- **WHEN** yorumlara açık bir makalenin sayfasını açar
- **THEN** navbar'daki `.user-pic` resminin SVG `<text>` metni `J` olur
- **AND** `.comment-form` içindeki `.comment-author-img` resminin SVG `<text>` metni `J` olur

#### Scenario: AC-avatars-003 Türkçe büyük harf
- **GIVEN** username'i `ilker-<benzersiz>` olan ve `image` değeri `null` olan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/ilker-<benzersiz>` adresini açar
- **THEN** `.user-img` resminin SVG `<text>` metni `İ` olur

#### Scenario: AC-avatars-004 Özel karakterle başlayan username
- **GIVEN** username'i `&-<benzersiz>` olan ve `image` değeri `null` olan bir kullanıcı vardır
- **WHEN** ziyaretçi bu kullanıcının profil sayfasını açar
- **THEN** `.user-img` resminin SVG `<text>` metni `&` olur
- **AND** resim yüklenir (`naturalWidth` 0'dan büyüktür)

#### Scenario: AC-avatars-005 Emoji ile başlayan username
- **GIVEN** username'i `🚀-<benzersiz>` olan ve `image` değeri `null` olan bir kullanıcı vardır
- **WHEN** ziyaretçi bu kullanıcının profil sayfasını açar
- **THEN** `.user-img` resminin SVG `<text>` metni `🚀` olur
- **AND** resim yüklenir (`naturalWidth` 0'dan büyüktür)

#### Scenario: AC-avatars-006 Fotoğrafı olan kullanıcı
- **GIVEN** `image` değeri dolu olan bir kullanıcı vardır
- **WHEN** ziyaretçi bu kullanıcının profil sayfasını açar
- **THEN** `.user-img` öğesinin `src` değeri kullanıcının `image` değeridir

#### Scenario: AC-avatars-007 ß ile başlayan username
- **GIVEN** username'i `ß-<benzersiz>` olan ve `image` değeri `null` olan bir kullanıcı vardır
- **WHEN** ziyaretçi bu kullanıcının profil sayfasını açar
- **THEN** `.user-img` resminin SVG `<text>` metni `S` olur

#### Scenario: AC-avatars-008 Bitişik harfle başlayan username
- **GIVEN** username'i `ﬁ-<benzersiz>` (ilk karakter U+FB01) olan ve `image` değeri `null` olan bir kullanıcı vardır
- **WHEN** ziyaretçi bu kullanıcının profil sayfasını açar
- **THEN** `.user-img` resminin SVG `<text>` metni `F` olur
