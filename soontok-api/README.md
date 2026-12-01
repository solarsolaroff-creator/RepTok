# SoonTok API

Generated SoonTok backend API.

## Run
```bash
python3 server.py
```

## Docker
```bash
docker build -t soontok-api .
docker run -p 8080:8080 soontok-api
```

## Endpoints
- `GET /health`
- `POST /v1/auth/register`
- `POST /v1/auth/login`
- `GET /v1/auth/me`
- `POST /v1/upload`
- `POST /v1/publish`
- `GET /v1/my/videos`
- `GET /v1/feed`
- `GET /v1/search?q=...`
- `GET/POST /v1/comments`
