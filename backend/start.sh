#!/usr/bin/env bash
#
# start.sh - Start PostgreSQL and the Django development server for the
# AB IT Tech Portfolio backend.
#
# Safe to run repeatedly: it only starts PostgreSQL if it is stopped,
# applies unapplied migrations (no-op if none), and never drops data.
set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BACKEND_DIR"

PROJECT_ROOT="$(cd "${BACKEND_DIR}/.." && pwd)"

PG_HOST="127.0.0.1"
PG_PORT="5432"
PG_VERSION="18"
PG_CLUSTER="main"
PG_ISREADY="/usr/lib/postgresql/${PG_VERSION}/bin/pg_isready"
VENV="${BACKEND_DIR}/.venv/bin/activate"

echo "==> Checking PostgreSQL cluster ${PG_VERSION}/${PG_CLUSTER} on ${PG_HOST}:${PG_PORT}..."
if ! pg_lsclusters | awk -v v="${PG_VERSION}" -v c="${PG_CLUSTER}" '$1==v && $2==c {found=1} END{exit !found}' | grep -q 1; then
    echo "ERROR: PostgreSQL cluster ${PG_VERSION}/${PG_CLUSTER} not found. Install PostgreSQL first." >&2
    exit 1
fi

if ! "${PG_ISREADY}" -h "${PG_HOST}" -p "${PG_PORT}" >/dev/null 2>&1; then
    echo "==> PostgreSQL cluster is stopped. Starting ${PG_VERSION}/${PG_CLUSTER}..."
    sudo pg_ctlcluster "${PG_VERSION}" "${PG_CLUSTER}" start
    echo "==> Waiting for PostgreSQL readiness..."
    for _ in $(seq 1 30); do
        if "${PG_ISREADY}" -h "${PG_HOST}" -p "${PG_PORT}" >/dev/null 2>&1; then
            echo "==> PostgreSQL is ready."
            break
        fi
        sleep 1
    done
    if ! "${PG_ISREADY}" -h "${PG_HOST}" -p "${PG_PORT}" >/dev/null 2>&1; then
        echo "ERROR: PostgreSQL did not become ready." >&2
        exit 1
    fi
else
    echo "==> PostgreSQL already running."
fi

echo "==> Activating virtual environment..."
# shellcheck source=/dev/null
. "${VENV}"

echo "==> Verifying database connection via Django settings..."
python - <<'PY'
import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg

# settings.py loads .env from the project root; replicate that here.
load_dotenv(Path.cwd().parent / ".env")

host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
port = os.environ.get("POSTGRES_PORT", "5432")
print(f"==> Connecting to PostgreSQL at {host}:{port}...")
conn = psycopg.connect(
    dbname=os.environ["POSTGRES_DB"],
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=host,
    port=port,
)
cur = conn.cursor()
cur.execute("SELECT current_user, current_database()")
print("DB OK:", cur.fetchone())
cur.close()
conn.close()
PY

echo "==> Running Django system checks..."
python manage.py check

echo "==> Applying unapplied migrations (no-op if none)..."
python manage.py migrate

DJANGO_PORT="${DJANGO_PORT:-$(grep -m1 '^DJANGO_PORT=' "${PROJECT_ROOT}/.env" 2>/dev/null | cut -d= -f2-)}"
DJANGO_PORT="${DJANGO_PORT:-8002}"
echo "==> Starting Django development server on 127.0.0.1:${DJANGO_PORT}..."
python manage.py runserver "127.0.0.1:${DJANGO_PORT}"
