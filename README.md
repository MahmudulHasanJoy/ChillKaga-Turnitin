# ChillKaga

AI and plagiarism detection platform — one app with frontend + backend on **http://localhost:3000**.

## Quick start (Windows)

```powershell
.\setup.ps1          # first time only
.\start.ps1          # builds web UI + starts everything on port 3000
```

Open **http://localhost:3000** — that's the whole product.

- Website: `/` `/tools` `/dashboard` `/submit`
- API docs: **http://localhost:3000/docs**

## Architecture

```
http://localhost:3000
├── /                    → ChillKaga web (Next.js static)
├── /tools/...           → Humanizer & PDF detection
├── /dashboard           → Instructor portal
├── /auth/...            → Login & registration API
├── /humanize            → Humanizer API
├── /tools/pdf/analyze   → PDF detection API
└── /docs                → Swagger UI
```

Everything runs from **`server.py`** — one Python process, one port.

## Legacy split mode (optional dev)

If you need hot-reload on the Next.js UI during development:

```powershell
# Terminal 1 — API only
.\venv\Scripts\python.exe -m uvicorn api.main:app --port 8000 --reload

# Terminal 2 — Next.js dev (set API URL)
cd web
$env:NEXT_PUBLIC_API_URL="http://127.0.0.1:8000"
npm run dev
```

For normal use, just run **`.\start.ps1`**.

## Environment variables

```env
CHILLKAGA_SECRET=your-jwt-secret
CHILLKAGA_DB=chillkaga.db
```

## License

MIT — see [LICENSE](LICENSE).
