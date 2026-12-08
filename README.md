# Software-Engineering-Project


## Running

```bash
cp .env.example .env   # then set real passwords
docker compose up --build
```

- Frontend (React + Vite): http://localhost:3000
- API (FastAPI): http://localhost:8000 (`API_PORT`) — health check at `/health`

The frontend's nginx proxies `/api/*` and `/health` to the API container, so the browser talks to a single origin.

### Frontend development

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000, proxies API calls to localhost:$API_PORT
```

## Loading the dataset

Put the recording template workbook and the photo folder in `seed_data/` (gitignored, except `overrides.json`):

```
seed_data/
  Trauma_UK_English.xlsx
  Foto/            # T001.png, T002.png, ... or a folder per Photo ID (Foto/T010/T010A.png)
  overrides.json   # publication year/title/journal, image licence/usable, per-photo annotations and view
```

Then, with the stack running:

```bash
docker compose exec api python -m seed /seed-data/Trauma_UK_English.xlsx /seed-data/Foto --dry-run
docker compose exec api python -m seed /seed-data/Trauma_UK_English.xlsx /seed-data/Foto
```

`--dry-run` maps and validates every row without writing. The report lists loaded and invalid rows (with the reason), values that could not be mapped to a vocabulary and were kept as text, and photos that have no record. Running it again replaces records with the same Trauma ID, so nothing is duplicated.

Unit tests for the value parsers: `cd API && uv run pytest`.
