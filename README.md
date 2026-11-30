# Software-Engineering-Project


## Running

```bash
cp .env.example .env   # then set real passwords
docker compose up --build
```

- Frontend (React + Vite): http://localhost:3000
- API (FastAPI): http://localhost:5000 — health check at `/health`

The frontend's nginx proxies `/api/*` and `/health` to the API container, so the browser talks to a single origin.

### Frontend development

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000, proxies API calls to localhost:5000
```
