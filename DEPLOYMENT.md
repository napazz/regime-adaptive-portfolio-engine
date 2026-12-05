# Production Deployment Guide — Smart Portfolio Rebalancer

## 1. Environment Configuration
Copy `.env.example` to `.env` and configure your credentials:

```bash
cp .env.example .env
```

Key environment variables:
- `APP_ENV`: `production` or `development`
- `HOST` / `PORT`: Bind interface and port (defaults to `0.0.0.0:8080` in production)
- `API_AUTH_TOKEN`: Set a strong random token in production to protect `POST /api/alpaca/sync` and `POST /api/alpaca/execute` (clients pass `Authorization: Bearer <token>` or `X-API-Key: <token>`)
- `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY`: Alpaca Paper Trading REST API v2 credentials
- `CORS_ALLOWED_ORIGINS`: Restrict to your frontend domain in production

## 2. Running with Docker (Recommended)
```bash
docker compose up --build -d
```
Verify container health:
```bash
curl http://localhost:8080/api/health
curl http://localhost:8080/api/ready
```

## 3. Running Directly with Python
```bash
pip install -r requirements.txt
python serve_dashboard.py --host 0.0.0.0 --port 8080 --no-browser --env production
```

## 4. Running Automated Tests
```bash
python -m unittest discover -s tests -v
```

## 5. Operational Observability
- **Logs:** Rotating logs are written to `logs/app.log` (5 MB x 5 backups) and stdout.
- **Receipts:** Certified JSON execution receipts are saved atomically to `reports/alpaca_execution_receipt.json` (configurable via `RECEIPT_FILE_PATH`).
- **Probes:** `/api/health` (liveness) and `/api/ready` (readiness verification of dashboard assets and model directory).
