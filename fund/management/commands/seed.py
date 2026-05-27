import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from fund.models import (
    Avtomekhanik, Avtomobil, VidRabot, Zakaz,
)

MIN_ROWS = 500

VID_RABOT_OPS = [
    'Замена', 'Ремонт', 'Диагностика', 'Регулировка', 'Промывка',
    'Чистка', 'Проверка', 'Установка', 'Снятие', 'Восстановление',
    'Балансировка', 'Калибровка', 'Покраска', 'Полировка', 'Сварка',
    'Прокачка', 'Зарядка', 'Прошивка', 'Техобслуживание', 'Дефектовка',
]
VID_RABOT_UZLY = [
    'двигателя', 'КПП', 'тормозной системы', 'подвески',
    'рулевого управления', 'системы охлаждения', 'топливной системы',
    'выхлопной системы', 'электропроводки', 'аккумулятора',
    'генератора', 'стартера', 'ремня ГРМ', 'масляного фильтра',
    'воздушного фильтра', 'топливного фильтра', 'свечей зажигания',
    'форсунок', 'насоса ГУР', 'амортизаторов',
    'пружин подвески', 'ступичного подшипника', 'шаровых опор',
    'сайлентблоков', 'приводного вала',
]
MARKS = [
    'Toyota Camry', 'Toyota Corolla', 'Honda Civic', 'Honda Accord',
    'Lada Vesta', 'Lada Granta', 'Kia Rio', 'Kia Sportage',
    'Hyundai Solaris', 'Hyundai Creta', 'Nissan Almera', 'Nissan X-Trail',
    'Ford Focus', 'Ford Kuga', 'BMW 3 Series', 'BMW 5 Series',
    'Mercedes C-Class', 'Mercedes E-Class', 'Volkswagen Polo', 'Volkswagen Tiguan',
    'Renault Logan', 'Renault Duster', 'Skoda Octavia', 'Mazda 6', 'Audi A4',
]
LAST_NAMES = [
    'Иванов', 'Петров', 'Сидоров', 'Кузнецов', 'Попов',
    'Новиков', 'Морозов', 'Волков', 'Козлов', 'Лебедев',
    'Соколов', 'Ефимов', 'Никитин', 'Зайцев', 'Павлов',
    'Семёнов', 'Голубев', 'Виноградов', 'Богданов', 'Воробьёв',
]
FIRST_NAMES = [
    'Александр', 'Дмитрий', 'Сергей', 'Андрей', 'Алексей',
    'Максим', 'Николай', 'Артём', 'Михаил', 'Роман',
    'Иван', 'Денис', 'Евгений', 'Антон', 'Владимир',
    'Игорь', 'Олег', 'Павел', 'Виктор', 'Константин',
]
MIDDLE_NAMES = [
    'Иванович', 'Петрович', 'Сергеевич', 'Андреевич', 'Алексеевич',
    'Максимович', 'Николаевич', 'Михайлович', 'Романович', 'Денисович',
    'Евгеньевич', 'Антонович', 'Владимирович', 'Игоревич', 'Павлович',
]
PLATES = list('АВЕКМНОРСТУХ')


class Command(BaseCommand):
    help = f'Заполнить таблицы тестовыми данными (минимум {MIN_ROWS} в каждой).'

    def add_arguments(self, parser):
        parser.add_argument('--rows', type=int, default=MIN_ROWS)
        parser.add_argument('--wipe', action='store_true')

    def handle(self, *args, **opts):
        rows = max(opts['rows'], MIN_ROWS)
        random.seed(42)

        if opts['wipe']:
            self._wipe()

        from django.db import connection
        with connection.cursor() as cur:
            cur.execute("SET session_replication_role = 'replica';")
        try:
            with transaction.atomic():
                self._seed_vid_rabot(rows)
                self._seed_avtomobil(rows)
                self._seed_avtomekhanik(rows)
                self._seed_zakaz(rows * 4)
        finally:
            with connection.cursor() as cur:
                cur.execute("SET session_replication_role = 'origin';")

        self.stdout.write(self.style.SUCCESS('Сидер успешно отработал.'))
        self._print_counts()

    def _wipe(self):
        self.stdout.write('Очищаю таблицы…')
        from django.db import connection
        with connection.cursor() as cur:
            cur.execute("SET session_replication_role = 'replica';")
        Zakaz.objects.all().delete()
        Avtomekhanik.objects.all().delete()
        Avtomobil.objects.all().delete()
        VidRabot.objects.all().delete()
        from fund.models import ZakazArchive, WorkloadReport
        ZakazArchive.objects.all().delete()
        WorkloadReport.objects.all().delete()
        with connection.cursor() as cur:
            cur.execute("SET session_replication_role = 'origin';")

    def _seed_vid_rabot(self, rows):
        self.stdout.write(f'→ vid_rabot: {rows}')
        bulk = []
        for i, op in enumerate(VID_RABOT_OPS):
            for uzel in VID_RABOT_UZLY:
                bulk.append(VidRabot(nazvanie=f'{op} — {uzel}'))
                if len(bulk) >= rows:
                    break
            if len(bulk) >= rows:
                break
        VidRabot.objects.bulk_create(bulk[:rows], batch_size=500)

    def _seed_avtomobil(self, rows):
        self.stdout.write(f'→ avtomobil: {rows}')
        bulk = []
        for i in range(rows):
            c1 = PLATES[i % 12]
            c2 = PLATES[(i * 5) % 12]
            c3 = PLATES[(i * 9) % 12]
            nomer = f'{c1}{i + 1:03d}{c2}{c3}'
            bulk.append(Avtomobil(
                nomer=nomer,
                god_vypuska=2000 + (i % 25),
                marka=MARKS[i % len(MARKS)],
                fio_vladeltsa=(
                    f'{LAST_NAMES[i % len(LAST_NAMES)]} '
                    f'{FIRST_NAMES[(i * 3) % len(FIRST_NAMES)]} '
                    f'{MIDDLE_NAMES[(i * 7) % len(MIDDLE_NAMES)]}'
                ),
            ))
        Avtomobil.objects.bulk_create(bulk, batch_size=500)

    def _seed_avtomekhanik(self, rows):
        self.stdout.write(f'→ avtomekhanik: {rows}')
        bulk = []
        for i in range(rows):
            bulk.append(Avtomekhanik(
                tabelnyy_nomer=i + 1,
                fio=(
                    f'{LAST_NAMES[i % len(LAST_NAMES)]} '
                    f'{FIRST_NAMES[(i * 3) % len(FIRST_NAMES)]} '
                    f'{MIDDLE_NAMES[(i * 7) % len(MIDDLE_NAMES)]}'
                ),
                stazh=1 + (i % 35),
                razryad=1 + (i % 6),
            ))
        Avtomekhanik.objects.bulk_create(bulk, batch_size=500)

    def _seed_zakaz(self, rows):
        self.stdout.write(f'→ zakaz: {rows}')
        auto_ids = list(Avtomobil.objects.values_list('id', flat=True))
        mekh_ids = list(Avtomekhanik.objects.values_list('tabelnyy_nomer', flat=True))
        vid_ids = list(VidRabot.objects.values_list('id', flat=True))

        bulk = []
        today = date.today()
        for i in range(rows):
            avto_id = auto_ids[i % len(auto_ids)]
            mekh_id = mekh_ids[i % len(mekh_ids)]
            vid_id = vid_ids[i % len(vid_ids)]

            data_vyd = today - timedelta(days=i % 730)
            plan = data_vyd + timedelta(days=1 + i % 14)
            real = data_vyd + timedelta(days=1 + i % 17) if i % 20 < 17 else None

            bulk.append(Zakaz(
                avtomobil_id=avto_id,
                avtomekhanik_id=mekh_id,
                vid_rabot_id=vid_id,
                stoimost=Decimal(500 + (i * 173 % 74501)),
                data_vydachi=data_vyd,
                planovaya_data=plan,
                realnaya_data=real,
            ))
        Zakaz.objects.bulk_create(bulk, batch_size=500)

    def _print_counts(self):
        from fund.models import ZakazArchive, WorkloadReport
        self.stdout.write('--- итого записей ---')
        for model in (VidRabot, Avtomobil, Avtomekhanik, Zakaz, ZakazArchive, WorkloadReport):
            self.stdout.write(f'  {model._meta.db_table:25s} {model.objects.count()}')
