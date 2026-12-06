# Development setup

Follow `README.md` sections 1-4 for the standard flow. Extra notes:

- **No PostgreSQL yet?** For a quick look only, set `USE_SQLITE=True` in `.env` (a convenience, not a supported production path).
- **Resetting the database:** `sudo -u postgres dropdb ab_portfolio && DB_PASSWORD=... ./infrastructure/scripts/setup-postgres.sh && python manage.py migrate`.
- **Demo data:** `python manage.py seed_demo_data` creates projects with slugs starting `demo-` and client name "DEMO DATA". Remove with `python manage.py seed_demo_data --clear`.
- **CORS errors in the browser:** add the frontend origin to `CORS_ALLOWED_ORIGINS` and restart Django.
- **Local frontend port:** the portfolio frontend uses port `3002` so it does not take over another local site on port `3000`.
- **Backend port:** Django listens on `127.0.0.1:8002` by default. Change `DJANGO_PORT` in `.env` to override the local launch scripts.
- **Images not loading:** `MEDIA_BASE_URL` must match where Django serves `/media/` (default `http://127.0.0.1:8002/media/`) and `SERVE_MEDIA=True`.
- **Frontend API URL:** `frontend/.env.local` should set `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8002/api/v1`. The frontend API client uses this one base URL for public, login, refresh, logout, and admin requests.
- **API smoke checks:** `curl http://127.0.0.1:8002/api/v1/health/` and `curl http://127.0.0.1:8002/api/v1/public/projects/`.
- **CORS / CSRF:** the default local frontend origin `http://localhost:3002` is listed in `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS`; add any alternate frontend origin explicitly (do not use `*`).
- **Frontend env changes** (`NEXT_PUBLIC_*`) require restarting `npm run dev`.
- **Fonts:** Next.js downloads Google Fonts (Sora, Manrope, JetBrains Mono) at build/dev time, so the first run needs internet access.
