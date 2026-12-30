# tag-authors Specification

## Purpose

Bir etikette en çok yazısı olan yazarların API'den okunmasını ve web uygulamasının etiket sayfasında gösterilmesini tanımlar.

## Requirements

### Requirement: Etiketin en çok yazan yazarları
Sistem, `GET /api/tags/:tag/authors` isteğine oturum istemeden 200 ile `authors` dizisinde etiketi taşıyan en çok makaleye sahip en fazla beş yazarı `username`, `image` ve `articlesCount` alanlarıyla döndürmelidir (SHALL). Sıra sayıya göre çoktan aza, eşitlikte username'e göre alfabetik olmalıdır (MUST).

#### Scenario: AC-tag-authors-001 Yazarlar yazı sayısına göre sıralanır
- **GIVEN** yeni `t` etiketiyle `ali` üç, `veli` bir, `ayse` iki makale yayımlamıştır ve yalnızca `ali` profil resmi belirlemiştir
- **WHEN** istemci `Authorization` header'ı olmadan `GET /api/tags/<t>/authors` çağırır
- **THEN** HTTP status 200 döner
- **AND** `authors` dizisindeki `username` değerleri sırasıyla `<ali>`, `<ayse>`, `<veli>` olur
- **AND** `articlesCount` değerleri sırasıyla `3`, `2`, `1` olur
- **AND** `ali` öğesinin `image` alanı belirlediği adres, ötekilerinki `null` olur

#### Scenario: AC-tag-authors-002 En fazla beş yazar, eşitlikte alfabetik
- **GIVEN** yeni `t` etiketiyle username'leri `a-`, `b-`, `c-`, `d-`, `e-`, `f-` ile başlayan altı yazar birer makale, `f-` yazarı ayrıca ikinci bir makale yayımlamıştır
- **WHEN** istemci `GET /api/tags/<t>/authors` çağırır
- **THEN** `authors` dizisinde beş öğe bulunur
- **AND** öğeler sırasıyla `f-`, `a-`, `b-`, `c-`, `d-` yazarlarıdır

### Requirement: Sayılan makaleler
Sistem, yazar listesinde yalnızca yayımlanmış, silinmemiş ve etiketi birebir, büyük/küçük harfe duyarlı taşıyan makaleleri saymalıdır (SHALL). Sayılacak makalesi olmayan yazar listede bulunmamalıdır (MUST NOT). Eşleşen makale yoksa 200 ve boş liste dönmelidir (MUST).

#### Scenario: AC-tag-authors-003 Taslak, zamanlanmış ve silinen makale sayılmaz
- **GIVEN** `ali` yeni `t` etiketiyle bir yayımlanmış, bir taslak, bir ileri tarihe zamanlanmış ve bir silinmiş makaleye, başka etiketli bir yayımlanmış makaleye sahiptir; `veli` kullanıcısının `t` etiketli yalnızca bir taslağı vardır
- **WHEN** istemci `GET /api/tags/<t>/authors` çağırır
- **THEN** `authors` dizisinde yalnızca `ali` bulunur
- **AND** `ali` öğesinin `articlesCount` alanı `1` olur

#### Scenario: AC-tag-authors-004 Eşleşmeyen etiket boş liste döndürür
- **GIVEN** yeni `tag-<benzersiz>` etiketli bir makale vardır
- **WHEN** istemci `TAG-<benzersiz>`, `no-tag-<benzersiz>` ve `%00` etiketlerinin `authors` adresini çağırır
- **THEN** üç istek de HTTP status 200 döner
- **AND** üç cevabın gövdesi `{"authors": []}` olur

#### Scenario: AC-tag-authors-005 Eğik çizgili etiket
- **GIVEN** `ali` yeni `a/<benzersiz>` etiketli bir makale yayımlamıştır
- **WHEN** istemci etiketi URL kodlayarak `authors` adresini çağırır
- **THEN** HTTP status 200 döner
- **AND** `authors` dizisinde yalnızca `ali` bulunur

### Requirement: Engellenen yazarlar listede yoktur
Sistem, geçerli token'lı yazar listesi isteğinde token sahibinin engellediği kullanıcıları listeye almamalı ve boşalan yeri sıradaki yazara vermelidir (SHALL). Token yoksa ya da geçersizse hiçbir yazar engel nedeniyle çıkarılmamalıdır (MUST NOT).

#### Scenario: AC-tag-authors-006 Engellenen yazarın yerini sıradaki alır
- **GIVEN** yeni `t` etiketinde altı yazarın makalesi vardır ve `ali` ilk sıradaki yazarı engellemiştir
- **WHEN** `ali` kendi token'ı ile `GET /api/tags/<t>/authors` çağırır
- **THEN** `authors` dizisinde engellenen yazar bulunmaz
- **AND** `authors` dizisinde öteki beş yazar bulunur

#### Scenario: AC-tag-authors-007 Engel başkasının listesini değiştirmez
- **GIVEN** yeni `t` etiketinde `veli` ve `ali` birer makale yayımlamış, `ali` `veli` kullanıcısını engellemiştir
- **WHEN** `veli` kendi token'ı ile, başka bir istemci token olmadan ve geçersiz token ile listeyi ister
- **THEN** üç istek de HTTP status 200 döner
- **AND** üç cevapta da `ali` ve `veli` bulunur

### Requirement: Etiket sayfasında en çok yazanlar
Web uygulaması, `/tag/:tag` sayfasında makale listesinin üstündeki `.tag-authors` bölümünde `En çok yazanlar` başlığıyla API'nin döndürdüğü yazarları aynı sırada avatar, username ve `<sayı> yazı` metniyle göstermelidir (SHALL). Username o yazarın profilini açan link olmalıdır (MUST).

#### Scenario: AC-tag-authors-008 Etiket sayfası yazarları gösterir
- **GIVEN** yeni `t` etiketiyle `ali` iki, `veli` bir makale yayımlamıştır
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** `.tag-authors` içinde `En çok yazanlar` başlığı görünür
- **AND** yazarlar sırasıyla `<ali>` `2 yazı`, `<veli>` `1 yazı` olarak görünür
- **AND** her yazarın yanında avatar resmi görünür

#### Scenario: AC-tag-authors-009 Yazara tıklayınca profil açılır
- **GIVEN** ziyaretçi `ali` kullanıcısının listelendiği `/tag/<t>` sayfasındadır
- **WHEN** `.tag-authors` içinde `<ali>` linkine tıklar
- **THEN** adres `/profile/<ali>` olur
- **AND** profil sayfasında `<ali>` username'i görünür

#### Scenario: AC-tag-authors-010 Engellenen kişi sayfada görünmez
- **GIVEN** yeni `t` etiketinde `veli` ve `ayse` birer makale yayımlamış, `ali` `veli` kullanıcısını engellemiştir
- **WHEN** `ali` oturumuyla `/tag/<t>` adresini açar
- **THEN** `.tag-authors` içinde `<ayse>` görünür
- **AND** `.tag-authors` içinde `<veli>` görünmez

### Requirement: Yazar bölümünün gösterilmediği durumlar
Web uygulaması, gösterilecek yazar yoksa ya da yazar listesi alınamazsa `.tag-authors` bölümünü göstermemeli, etiket sayfasının geri kalanı çalışmaya devam etmelidir (SHALL). Bölüm etiket sayfası dışında gösterilmemelidir (MUST NOT).

#### Scenario: AC-tag-authors-011 Yazar yoksa ve ana sayfada bölüm yoktur
- **GIVEN** `no-tag-<benzersiz>` etiketli makale yoktur
- **WHEN** ziyaretçi `/tag/no-tag-<benzersiz>` adresini, sonra `/` adresini açar
- **THEN** etiket sayfasında `.empty-feed-message` görünür
- **AND** iki sayfada da `.tag-authors` öğesi bulunmaz

#### Scenario: AC-tag-authors-012 Yazar listesi alınamaz
- **GIVEN** yeni `t` etiketli bir makale vardır ve yazar listesi isteği 500 döner
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** makalenin `.article-preview` kartı görünür
- **AND** `.tag-authors` öğesi bulunmaz

### Requirement: Dar ekranda yazar bölümü
Web uygulaması, 360 piksel genişlikte `.tag-authors` bölümünü sayfayı yana kaydırmadan göstermelidir (SHALL).

#### Scenario: AC-tag-authors-013 Uzun username sayfayı taşırmaz
- **GIVEN** boşluksuz 80 karakterlik username'li bir kullanıcı yeni `t` etiketli makale yayımlamıştır ve ekran genişliği 360 pikseldir
- **WHEN** ziyaretçi `/tag/<t>` adresini açar
- **THEN** `.tag-authors` içinde username görünür
- **AND** sayfanın yatay kaydırma genişliği 360 pikseli aşmaz
