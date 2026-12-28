## ADDED Requirements

### Requirement: Beğenilmemiş düğme dolu görünmez
Web uygulaması, beğenilmemiş `.comment-like` düğmesini fare üstündeyken ve odaktayken dolu zeminle göstermemelidir (MUST NOT): görünen zeminin yorum kartının alt bandına kontrast oranı 1.5'i geçmemelidir. Sayı okunur kalmalı (kontrast en az 4.5) ve klavye odağı görünür bir çerçeveyle belli olmalıdır (SHALL).

#### Scenario: AC-comment-likes-022 Geri alınan beğeni fare üstündeyken dolu kalmaz
- **GIVEN** oturumlu kullanıcı, yalnızca kendisinin beğendiği yorumun olduğu makale sayfasındadır
- **WHEN** `Yorum beğenisini geri al (1)` düğmesine fareyle basar ve imleci düğmenin üstünde bırakır
- **THEN** `Yorumu beğen (0)` düğmesinin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
- **AND** imleç düğmeden çekildikten sonra da bu oran `1.5` değerini geçmez

#### Scenario: AC-comment-likes-023 Koyu temada fare üstünde
- **GIVEN** koyu tema seçilidir ve oturumlu kullanıcı başkasının beğenmediği yorumunun olduğu makale sayfasındadır
- **WHEN** imleci `Yorumu beğen (0)` düğmesinin üstüne getirir
- **THEN** düğmenin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
- **AND** düğmedeki sayının zemine kontrast oranı en az `4.5` olur

#### Scenario: AC-comment-likes-024 Klavye odağı görünür
- **GIVEN** oturumlu kullanıcı başkasının beğenmediği yorumunun olduğu makale sayfasındadır
- **WHEN** `Tab` tuşuyla `Yorumu beğen (0)` düğmesine gelir
- **THEN** düğmenin çevresinde görünür bir odak çerçevesi (`outline`) vardır
- **AND** düğmenin zemininin kart alt bandına kontrast oranı `1.5` değerini geçmez
