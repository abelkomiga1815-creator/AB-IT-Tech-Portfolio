from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Verify Django can connect to the configured PostgreSQL database."

    def handle(self, *args, **options):
        db = connection.settings_dict
        host = db.get("HOST", "?")
        port = db.get("PORT", "?")
        name = db.get("NAME", "?")
        user = db.get("USER", "?")

        self.stdout.write(
            f"Configured database: host={host} port={port} "
            f"name={name} user={user}"
        )

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT current_user, current_database()")
                row = cursor.fetchone()
        except Exception as exc:
            self.stderr.write(
                self.style.ERROR(
                    f"Database connection FAILED on {host}:{port}: {exc}"
                )
            )
            raise SystemExit(1)

        self.stdout.write(
            self.style.SUCCESS(
                f"Database connection OK on {host}:{port} "
                f"(user={row[0]}, database={row[1]})"
            )
        )