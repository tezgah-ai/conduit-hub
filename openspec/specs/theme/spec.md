# theme Specification

## Purpose

Web uygulamasının açık ve koyu temasını, cihazın renk tercihine uymasını, kullanıcının tema seçimini ve bu seçimin tarayıcıda saklanmasını tanımlar.

## Requirements

### Requirement: Cihaz tercihine uyan varsayılan tema
Web uygulaması, saklanan tema seçimi `dark` ya da `light` değilse `prefers-color-scheme` tercihine uymalıdır (SHALL): tercih `dark` ise koyu, değilse açık temayı göstermelidir. Tercih sayfa açıkken değişirse tema da değişmelidir (MUST). Tercihe uymak `theme` anahtarına değer yazmamalıdır (MUST NOT).

#### Scenario: AC-theme-001 Açık tercihli cihazda ilk ziyaret açık temadır
- **GIVEN** tarayıcının `prefers-color-scheme` değeri `light` ve `localStorage`'da `theme` anahtarı yoktur
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur
- **AND** navbar'da erişilebilir adı `Koyu tema` olan `.theme-toggle` butonu görünür
- **AND** butonun `aria-pressed` değeri `false` olur

#### Scenario: AC-theme-003 Tanınmayan saklı değer
- **GIVEN** tarayıcının `prefers-color-scheme` değeri `light` ve `localStorage`'daki `theme` değeri `mavi` olarak durmaktadır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `false` olur

#### Scenario: AC-theme-010 Koyu tercihli cihazda ilk ziyaret koyu temadır
- **GIVEN** tarayıcının `prefers-color-scheme` değeri `dark` ve `localStorage`'da `theme` anahtarı yoktur
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `body` zemininin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `true` olur
- **AND** `localStorage`'da `theme` anahtarı bulunmaz

#### Scenario: AC-theme-012 Açık sayfa cihaz tercihindeki değişikliği izler
- **GIVEN** `localStorage`'da `theme` anahtarı yoktur ve ziyaretçi `/` sayfasını `prefers-color-scheme` değeri `light` iken açmıştır
- **WHEN** tarayıcının `prefers-color-scheme` değeri `dark` olur
- **THEN** sayfa yenilenmeden `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `true` olur

### Requirement: Temayı değiştirme ve saklama
Web uygulaması, navbar'daki `Koyu tema` butonuyla açık ve koyu tema arasında geçiş yapmalı (SHALL) ve seçimi `localStorage`'da `theme` anahtarında `dark` ya da `light` olarak saklamalıdır (MUST). Saklanan seçim cihaz tercihinden önce gelmeli; sayfa yenilense, sayfa değişse ya da oturum kapansa da geçerli kalmalıdır (MUST).

#### Scenario: AC-theme-004 Koyu temayı açma
- **GIVEN** ziyaretçi `/` sayfasında açık temadadır
- **WHEN** `Koyu tema` butonuna basar
- **THEN** `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `true` olur
- **AND** `localStorage`'daki `theme` değeri `dark` olur
- **AND** `body` zemininin WCAG göreli parlaklığı `0.2` değerinden küçük olur

#### Scenario: AC-theme-005 Açık temaya dönme
- **GIVEN** ziyaretçi `/` sayfasında koyu temadadır
- **WHEN** `Koyu tema` butonuna basar
- **THEN** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `false` olur
- **AND** `localStorage`'daki `theme` değeri `light` olur
- **AND** `body` öğesinin hesaplanan `background-color` değeri `rgb(255, 255, 255)` olur

#### Scenario: AC-theme-006 Seçim yenilemede ve sayfa değişiminde korunur
- **GIVEN** ziyaretçi koyu temayı açmıştır
- **WHEN** sayfayı yeniler ve ardından navbar'daki `Giriş Yap` linkine tıklar
- **THEN** `/login` sayfasında `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `true` olur

#### Scenario: AC-theme-007 Çıkış yapınca tema korunur
- **GIVEN** giriş yapmış kullanıcı koyu temayı açmıştır ve `/settings` sayfasındadır
- **WHEN** `Çıkış Yap` butonuna basar
- **THEN** `html` öğesinin `data-theme` değeri `dark` olur
- **AND** `localStorage`'daki `theme` değeri `dark` olur

#### Scenario: AC-theme-011 Butonla seçilen açık tema koyu cihaz tercihinden önce gelir
- **GIVEN** tarayıcının `prefers-color-scheme` değeri `dark`, `localStorage`'da `theme` anahtarı yoktur ve ziyaretçi `/` sayfasındadır
- **WHEN** `Koyu tema` butonuna basar ve sayfayı yeniler
- **THEN** `html` öğesinin `data-theme` değeri `light` olur
- **AND** `.theme-toggle` butonunun `aria-pressed` değeri `false` olur
- **AND** `localStorage`'daki `theme` değeri `light` olur

### Requirement: Koyu temada okunabilirlik
Koyu temada web uygulaması, sayfa, kart ve form zeminlerini koyu göstermeli (SHALL; `hideCovers` açık değilse manşet, kapaklar ve makale sayfasının başlık bandı kapak rengini korur); metinlerin kendi zeminine WCAG kontrast oranı en az 4.5 olmalıdır (MUST).

#### Scenario: AC-theme-008 Ana sayfada koyu zeminler
- **GIVEN** koyu tema seçilidir ve ana sayfada sayfalama gösterecek kadar makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.navbar`, seçili feed sekmesi, `.page-link` öğeleri ve `footer` için görünen zeminin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** `.navbar-brand`, navbar linkleri, makale kartı başlığı ve `.sidebar` içindeki etiketlerin görünen zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-theme-009 Makale sayfasında koyu zeminler ve okunur metin
- **GIVEN** koyu tema seçilidir, giriş yapmış kullanıcının açtığı makalede bir yorum vardır
- **WHEN** kullanıcı `/article/<slug>` adresini açar
- **THEN** yorum kartı, yorum kartının `.card-footer` alanı ve yorum `textarea` alanı için görünen zeminin WCAG göreli parlaklığı `0.2` değerinden küçük olur
- **AND** makale başlığı, makale gövdesi paragrafı ve yorum metninin görünen zemine kontrast oranı en az `4.5` olur
