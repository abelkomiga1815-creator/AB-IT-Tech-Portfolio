# AB IT Tech Solution - Portfolio Management System

A complete, independent full-stack portfolio platform: a public website that showcases projects and an administrator dashboard that manages every piece of content without touching source code.

- **Frontend:** Next.js 15 (App Router), TypeScript, Tailwind CSS, Framer Motion, Lucide React
- **Backend:** Python 3.12, Django 5.1, Django REST Framework, django-filter, Pillow, drf-spectacular, SimpleJWT
- **Database:** PostgreSQL 16
- **Storage:** local media in development; S3-compatible storage via `USE_S3=True`
- **Deployment prep:** Docker, Docker Compose, environment-based configuration, nginx reference config

The public REST API (`/api/v1/`) is designed so the AB IT Tech Corporate Website can integrate with it later. The portfolio does **not** depend on any other AB IT Tech application.

## Folder structure

```text
ab-it-tech-portfolio/
├── backend/            Django project (config, core, accounts, categories, projects, gallery)
├── frontend/           Next.js application (src/app, components, features, hooks, lib, types, utils)
├── docs/               Architecture, database, API, setup, deployment, security, testing, delivery report
├── infrastructure/     nginx reference config, PostgreSQL setup script
├── docker-compose.yml  db + backend + frontend
├── .env.example        Backend / compose configuration template (placeholders only)
└── Makefile            Shortcuts for common commands
```

The "media" app suggested in the brief is named `gallery` (to avoid clashing with Django's `MEDIA_ROOT` folder). `docs/ARCHITECTURE.md` explains the layout.

## Prerequisites (Linux / Kali)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip postgresql postgresql-contrib libpq-dev curl git
# Node.js 20+ (22 recommended). If `node --version` is older, install from https://nodejs.org or use nvm.
node --version && npm --version
```

## 1. Configure environment

```bash
cd ab-it-tech-portfolio
cp .env.example .env
# Edit .env: set DJANGO_SECRET_KEY and POSTGRES_PASSWORD (placeholders only in the template)
python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # handy secret key generator
cp frontend/.env.local.example frontend/.env.local
```

## 2. PostgreSQL setup

```bash
sudo systemctl enable --now postgresql
pg_lsclusters
```

Verify that `18/main` is **online** on port **5432**. If it is down:

```bash
sudo pg_ctlcluster 18 main start
pg_isready -h 127.0.0.1 -p 5432
```

Then create the database role and database:

```bash
sudo -u postgres psql -c "CREATE USER ab_portfolio WITH PASSWORD 'the-same-password-as-POSTGRES_PASSWORD' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE ab_portfolio OWNER ab_portfolio;"
```

Replace `the-same-password-as-POSTGRES_PASSWORD` with the value of `POSTGRES_PASSWORD` from your `.env`.

## 3. Backend (Django API on port 8002)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

python manage.py check_db          # verify PostgreSQL connectivity before migrating
python manage.py migrate
python manage.py createsuperuser   # creates the first administrator (is_staff + superuser)
python manage.py seed_demo_data    # OPTIONAL: clearly-labelled demo content (remove with --clear)
python manage.py runserver 127.0.0.1:8002
```

Or use the convenience script:

```bash
cd backend && ./start.sh
```

- API root: <http://127.0.0.1:8002/api/v1/>
- Swagger UI: <http://127.0.0.1:8002/api/docs/> - ReDoc: <http://127.0.0.1:8002/api/redoc/> - OpenAPI: `/api/schema/`
- Health check: <http://127.0.0.1:8002/api/v1/health/>

There is **no public admin registration**. Administrators are created only with `createsuperuser` or the non-interactive helper:

```bash
ADMIN_USERNAME=admin ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='a-strong-password' python manage.py create_portfolio_admin
```

## 4. Frontend (Next.js on port 3002)

```bash
cd frontend
npm install
npm run dev
```

- Public site: <http://localhost:3002>
- Admin dashboard: <http://localhost:3002/admin> (sign in with the administrator you created)

## 5. Running the tests

```bash
# Backend (needs PostgreSQL running and the role created with CREATEDB)
cd backend && source .venv/bin/activate
python manage.py test --settings=config.test_settings -v 2

# Frontend
cd frontend
npm run typecheck
npm test
npm run lint
```

See `docs/TESTING.md` for the manual end-to-end integration test plan.

## 6. Docker

```bash
cp .env.example .env     # set DJANGO_SECRET_KEY and POSTGRES_PASSWORD
docker compose up --build
# create the first administrator inside the running stack:
docker compose exec backend python manage.py createsuperuser
```

Frontend: <http://localhost:3000> - API: <http://127.0.0.1:8002/api/v1/> - Docs: <http://127.0.0.1:8002/api/docs/>

## Troubleshooting

### "Connection refused on port 5433" or "Connection refused on port 5432"

1. Verify PostgreSQL is running on the correct port:

   ```bash
   pg_lsclusters
   pg_isready -h 127.0.0.1 -p 5432
   ```

2. If the cluster is down, start it:

   ```bash
   sudo pg_ctlcluster 18 main start
   ```

3. Check your `.env` for the correct database settings:

   ```env
   POSTGRES_HOST=127.0.0.1
   POSTGRES_PORT=5432
   ```

4. Verify Django can connect:

   ```bash
   cd backend && source .venv/bin/activate
   python manage.py check_db
   ```

5. Ensure no stale `start.sh` is starting PostgreSQL on port 5433. The `start.sh` script now uses port 5432 and the system cluster.

## Environment variables

Every variable is documented inline in `.env.example` (Django, PostgreSQL, media, S3, JWT lifetimes, rate limits, proxy settings) and `frontend/.env.local.example` (API URL, company name, optional contact details). Contact details are never invented: leave them empty and the site shows nothing in their place.

## Deployment

See `docs/DEPLOYMENT.md` (production settings, HTTPS, nginx, S3 storage, backups) and `docs/SECURITY.md`.

## Branding

The logo is a **temporary text-based mark** (`frontend/src/components/site/Logo.tsx`). Replace that single component when the official logo file is available. The company name is configurable with `NEXT_PUBLIC_COMPANY_NAME`.
