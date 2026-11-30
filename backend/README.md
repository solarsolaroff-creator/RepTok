# SoonTok Backend

Мини-бэкенд на Python stdlib (без зависимостей).

## Запуск

```bash
export REPTOK_ADMIN_TOKEN="your-admin-token"
export PORT=8080
python3 server.py
```

## API

Все `/v1/*` (кроме создания ключа и `/health`) требуют `X-API-Key`.

### Ключи

- `POST /v1/keys/create` (header `X-Admin-Token`)
  ```json
  {"label":"test","ttl_days":7}
  ```
  `ttl_days`: `7`, `10`, `90`, `0`/`null` = без лимита.
- `GET /v1/keys` (header `X-Admin-Token`)

### Данные

- `GET /v1/feed?region=US&count=10`
- `GET /v1/search?q=cat&cursor=0&count=10`
- `GET /v1/video?url=https://www.tiktok.com/...`
- `GET /v1/comments?url=https://www.tiktok.com/...&cursor=0&count=20`

### Публикация

- `POST /v1/publish`
  ```json
  {"title":"...","description":"...","video_url":"https://..."}
  ```
- `GET /v1/publish/jobs`
