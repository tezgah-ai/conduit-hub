## MODIFIED Requirements

### Requirement: Geri alınan eylemin bildirimi
Sistem, takip bırakıldığında, favori çıkarıldığında ya da yorum silindiğinde ilgili bildirimi silmeli, silinen makalenin bildirimlerini göstermemeli ve saymamalı, öteki bildirimleri korumalıdır (SHALL). Geri alınan takip ya da favori yeniden yapılırsa yeni bir okunmamış bildirim oluşmalıdır (MUST). Yorumun gizlenmesi bildirimi silmemelidir (MUST NOT).

#### Scenario: AC-notifications-018 Takibi bırakma
- **GIVEN** yeni bir kullanıcıyı `ali` ve `ayse` takip etmektedir
- **WHEN** `ali` `DELETE /api/profiles/<username>/follow` çağırır
- **THEN** kullanıcının `GET /api/notifications` cevabındaki tek bildirimin `actor.username` alanı `ayse` olur
- **AND** aynı cevapta `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-019 Favoriden çıkarma
- **GIVEN** yeni bir yazarın makalesini `ali` ve `ayse` favorilemiştir
- **WHEN** `ali` `DELETE /api/articles/<slug>/favorite` çağırır
- **THEN** yazarın `GET /api/notifications` cevabındaki tek bildirimin `actor.username` alanı `ayse` olur

#### Scenario: AC-notifications-020 Yorum silme
- **GIVEN** yeni bir yazarın makalesine aynı kullanıcı `ilk` ve `ikinci` yorumlarını yazmıştır
- **WHEN** kullanıcı `ilk` yorumunu siler
- **THEN** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** aynı cevapta `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-021 Makale silme
- **GIVEN** yeni bir yazarı bir kullanıcı takip etmekte, yazarın makalesinde aynı kullanıcının yorumu ve favorisi vardır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır
- **THEN** HTTP status 204 döner
- **AND** yazarın `GET /api/notifications` cevabındaki tek bildirimin `type` alanı `follow` olur

#### Scenario: AC-notifications-022 Geri alınan eylemi yeniden yapma
- **GIVEN** bir kullanıcı yazarı takip etmiş, yazar bildirimi okunmuş yapmış ve kullanıcı takibi bırakmıştır
- **WHEN** kullanıcı yazarı yeniden takip eder ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-023 Gizlenen yorumun bildirimi kalır
- **GIVEN** yeni bir yazarın makalesine başka bir kullanıcı yorum yazmıştır
- **WHEN** yazar yorumu `POST /api/articles/<slug>/comments/<id>/hide` ile gizler
- **THEN** yazarın `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Yeni makale bildiriminin kalıcılığı
Sistem, yayımlanmış makale güncellendiğinde yeni bildirim oluşturmamalı ve mevcut olanı okunmamış yapmamalıdır (MUST NOT). Yayımdan sonra takip edene geçmiş makaleler bildirilmemelidir (MUST NOT). Takibi bırakma `article` bildirimlerini silmemelidir (MUST NOT). Makalenin silinmesi bu bildirimleri listeden ve sayılardan çıkarmalıdır (SHALL).

#### Scenario: AC-notifications-065 Güncelleme yeniden bildirmez
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini okunmuş yapmıştır
- **WHEN** yazar `PUT /api/articles/<slug>` ile başlığı değiştirip `draft: false` gönderir ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-066 Sonradan takip eden bildirim almaz
- **GIVEN** yeni bir yazar bir makale yayımlamıştır
- **WHEN** yeni bir kullanıcı yazarı takip eder ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-067 Takibi bırakınca
- **GIVEN** takipçi, yazarın bir makalesinin bildirimini almış, sonra yazarı takip etmeyi bırakmıştır
- **WHEN** yazar ikinci bir makale yayımlar ve eski takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].article.title` alanı ilk makalenin başlığıdır

#### Scenario: AC-notifications-068 Makale silinince bildirim silinir
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini almıştır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur
