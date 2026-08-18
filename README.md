# 🧞 FinGenie — Smart Money for Kids

FinGenie is a gamified financial literacy platform for kids, tweens, and teens (ages 8–18). Users complete age-appropriate lessons and quizzes, track a virtual wallet, earn XP/badges/GenieCoins, and compete on a leaderboard.

## ✨ Features

- **Age-banded learning** — lessons and quizzes automatically match the user's age group (Kids 8–10, Tweens 11–14, Teens 14–18)
- **Gamification** — XP, GenieCoins, and unlockable badges (Bronze → Diamond Saver)
- **Wallet tracker** — log income, expenses, and virtual transactions with category tags
- **Leaderboard** — ranked by XP within your age group
- **Monthly quests** — automatic winner calculation and badge award via a background scheduler
- **JWT authentication** — secure login/register flow

## 🛠 Tech Stack

**Backend:** FastAPI, SQLAlchemy, PostgreSQL, JWT (python-jose), bcrypt (passlib), APScheduler
**Frontend:** Vanilla HTML/CSS/JS (no build step required)
**Infra:** Docker & Docker Compose

## 📁 Project Structure

```
fingenie/
├── fingenie_backend/
│   ├── routers/
│   │   ├── users.py         # auth: register, login, me
│   │   ├── lessons.py
│   │   ├── quizzes.py
│   │   ├── progress.py
│   │   ├── wallet.py
│   │   ├── leaderboard.py
│   │   ├── quests.py
│   │   ├── tips.py
│   │   ├── groups.py
│   │   └── media.py
│   ├── main.py               # FastAPI app + router registration
│   ├── models.py             # SQLAlchemy models
│   ├── schemas.py            # Pydantic schemas
│   ├── auth.py                # password hashing + JWT
│   ├── deps.py                # auth dependency (get_current_user)
│   ├── db.py                  # DB engine/session
│   ├── gamification.py        # XP/coin/badge logic
│   ├── tasks.py                # APScheduler monthly quest job
│   ├── seed_data.py           # populates starter lessons/quizzes/tips
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/
    ├── index.html         # login / register
    ├── dashboard.html
    ├── lessons.html
    ├── wallet.html
    ├── leaderboard.html
    ├── shared.css
    └── api.js              # fetch wrapper, auth helpers
```

## 🚀 Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose)
- Python 3.9+ (only needed to serve the static frontend — no other frontend dependencies)

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/fingenie.git
cd fingenie
```

### 2. Start the backend

```bash
cd fingenie_backend
docker compose up --build
```

This builds the API image, starts PostgreSQL, waits for its healthcheck, then starts FastAPI at `http://localhost:8000`. Leave this terminal running.

### 3. Seed the database (first time only)

In a **new** terminal:

```bash
cd fingenie_backend
docker compose exec api python seed_data.py
```

This populates starter lessons, quizzes, tips, media, and the monthly quest.

### 4. Verify the backend

Visit **http://localhost:8000/docs** — you should see the interactive Swagger UI listing all routes.

### 5. Serve the frontend

In another terminal:

```bash
cd frontend
python -m http.server 3000
```

> ⚠️ Open the app at **http://localhost:3000/index.html** — not `http://0.0.0.0:3000`. The `0.0.0.0` address is just a bind address, not a real page origin, and using it will cause every API request to fail with CORS errors.

### 6. Use the app

Open **http://localhost:3000/index.html**, register a new account (username, email, password, age 8–18), then log in with your **username** (not your email) and start exploring.

## 🔐 Environment Variables

Set in `fingenie_backend/docker-compose.yml` (or override with a `.env` file — see note below):

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | Postgres connection string | `postgresql+psycopg://fingenie:fingenie@db:5432/fingenie` |
| `SECRET_KEY` | JWT signing secret | `change-me-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiry | `1440` (24h) |
| `CORS_ORIGINS` | Allowed frontend origin(s), comma-separated | `http://localhost:3000` |

> ⚠️ **Before deploying anywhere public**, replace `SECRET_KEY` with a real random secret (e.g. `openssl rand -hex 32`) and never commit it to the repo. Consider moving secrets into a `.env` file that's excluded via `.gitignore`.

## 🧪 API Docs

Once the backend is running, full interactive API documentation is available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🩹 Troubleshooting

- **"Failed to fetch" on register/login** → make sure you opened the frontend via `http://localhost:3000`, not `http://0.0.0.0:3000`.
- **"Invalid credentials" on login** → log in with your **username**, not your email address.
- **Docker build hangs or fails** → make sure Docker Desktop is actually running before `docker compose up`.

## 📄 License

MIT — feel free to use this for learning purposes.
