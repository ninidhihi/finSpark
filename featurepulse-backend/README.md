# FeaturePulse Backend

1. cp .env.example .env
2. docker-compose up --build
3. API runs at http://localhost:8000
4. Docs at http://localhost:8000/docs

## Test login

POST /api/auth/login

```json
{
  "email": "admin@banka.com",
  "password": "password123",
  "tenant_id": "T001"
}
```

## Frontend connection

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in the frontend `.env.local`.
