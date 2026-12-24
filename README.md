# conduit-hub

Conduit projesinin hub reposu. Conduit, [RealWorld](https://github.com/realworld-apps/realworld) projesinin tanımladığı Medium benzeri blog platformudur. Bu uygulamayı [tezgah-ai fabrikası](https://github.com/tezgah-ai/factory-policy) geliştirir.

| Repo | İçerik |
| :-- | :-- |
| `conduit-hub` | Intent issue'ları, spec'ler, acceptance test'ler, proje manifest'i, birleşik preview |
| [`conduit-api`](https://github.com/tezgah-ai/conduit-api) | Backend: FastAPI ve PostgreSQL |
| [`conduit-web`](https://github.com/tezgah-ai/conduit-web) | Önyüz: React |

Ürün tanımı [`docs/product/`](docs/product/README.md) altındadır.

## Bu repodaki yollar

| Yol | Sahibi |
| :-- | :-- |
| `openspec/changes/<id>/` | intent agent (spec) |
| `openspec/specs/`, `openspec/changes/archive/` | archive job |
| `acceptance/<capability>/` | test writer |
| geri kalan her şey (`factory.yaml`, `.github/`, `deploy/`, `smoke/`, `conftest.py`) | insanlar |

## Birleşik preview

`deploy/adapter.py` PostgreSQL'i, API'yi ve web'i tek makinede ayağa kaldırır. CI, servis repolarında PR ile aynı adı taşıyan branch'i arar; bulamazsa main'i alır.

Yerelde Docker, Node 22 ve yan yana clone'lanmış üç repo gerekir:

```bash
python -m pip install -r requirements-dev.txt && python -m playwright install chromium
for step in build deploy health url; do python deploy/adapter.py $step --env preview-local; done
PREVIEW_URL=http://127.0.0.1:8110 python -m pytest smoke
python deploy/adapter.py destroy --env preview-local
```
