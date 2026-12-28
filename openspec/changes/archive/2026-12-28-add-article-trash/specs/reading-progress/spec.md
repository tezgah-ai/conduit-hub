## MODIFIED Requirements

### Requirement: İlerlemesi olan makale ve hesap silinebilir
Sistem, ilerleme kaydı bulunan bir makalenin ya da kullanıcı hesabının silinmesini sunucu hatası olmadan tamamlamalıdır (SHALL). Silinen makalenin ilerleme kayıtları geri getirme için saklanmalıdır (MUST). Kayıtlar, makale kalıcı olarak silindiğinde ya da kaydın sahibi hesabını sildiğinde silinmelidir (MUST).

#### Scenario: AC-reading-progress-009 İlerlemesi olan makale silinir
- **GIVEN** bir okuyucunun yazarın makalesinde ilerlemesi vardır
- **WHEN** yazar makaleyi siler
- **THEN** HTTP status 204 döner

#### Scenario: AC-reading-progress-010 İlerlemesi olan hesap silinir
- **GIVEN** bir kullanıcının başka bir yazarın makalesinde ilerlemesi vardır
- **WHEN** kullanıcı hesabını siler
- **THEN** HTTP status 204 döner

#### Scenario: AC-reading-progress-025 Geri gelen makalenin ilerlemesi döner
- **GIVEN** bir okuyucunun ilerlemesi `40` olan makaleyi yazarı silmiştir
- **WHEN** yazar makaleyi geri getirir
- **THEN** okuyucunun `GET /api/articles/<slug>` cevabında `article.readingProgress` alanı `40` olur
- **AND** okuyucunun `GET /api/user/export` cevabındaki `readingProgress` alanında makale `progress` değeri `40` ile bulunur
