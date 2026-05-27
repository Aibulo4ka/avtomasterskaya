from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import connection


SQL_FILES = ['functions.sql', 'procedures.sql', 'triggers.sql', 'roles.sql']


class Command(BaseCommand):
    help = 'Применить SQL-скрипты: функции, процедуры, триггеры, роли.'

    def handle(self, *args, **options):
        sql_dir = Path(__file__).resolve().parent.parent.parent / 'sql'
        with connection.cursor() as cur:
            for name in SQL_FILES:
                path = sql_dir / name
                if not path.exists():
                    self.stdout.write(self.style.WARNING(f'  SKIP: {name} (не найден)'))
                    continue
                self.stdout.write(self.style.MIGRATE_HEADING(f'→ {name}'))
                cur.execute(path.read_text(encoding='utf-8'))
                self.stdout.write(self.style.SUCCESS(f'  OK: {name}'))
        self.stdout.write(self.style.SUCCESS('Все SQL-скрипты применены.'))
