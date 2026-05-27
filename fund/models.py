from django.db import models


class VidRabot(models.Model):
    nazvanie = models.CharField('Название', max_length=150, unique=True)

    class Meta:
        db_table = 'vid_rabot'
        verbose_name = 'Вид работ'
        verbose_name_plural = 'Виды работ'
        ordering = ['nazvanie']

    def __str__(self):
        return self.nazvanie


class Avtomobil(models.Model):
    nomer = models.CharField('Гос. номер', max_length=20, unique=True)
    god_vypuska = models.SmallIntegerField('Год выпуска')
    marka = models.CharField('Марка', max_length=80)
    fio_vladeltsa = models.CharField('ФИО владельца', max_length=200)

    class Meta:
        db_table = 'avtomobil'
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'
        ordering = ['marka', 'nomer']

    def __str__(self):
        return f'{self.nomer} — {self.marka}'


class Avtomekhanik(models.Model):
    tabelnyy_nomer = models.IntegerField('Табельный номер', primary_key=True)
    fio = models.CharField('ФИО', max_length=200)
    stazh = models.SmallIntegerField('Стаж (лет)')
    razryad = models.SmallIntegerField('Разряд')

    class Meta:
        db_table = 'avtomekhanik'
        verbose_name = 'Автомеханик'
        verbose_name_plural = 'Автомеханики'
        ordering = ['fio']

    def __str__(self):
        return f'{self.fio} (р.{self.razryad})'


class Zakaz(models.Model):
    avtomobil = models.ForeignKey(
        Avtomobil, on_delete=models.PROTECT, verbose_name='Автомобиль',
    )
    avtomekhanik = models.ForeignKey(
        Avtomekhanik, on_delete=models.PROTECT, verbose_name='Механик',
        db_column='avtomekhanik_id',
    )
    vid_rabot = models.ForeignKey(
        VidRabot, on_delete=models.PROTECT, verbose_name='Вид работ',
    )
    stoimost = models.DecimalField('Стоимость', max_digits=12, decimal_places=2)
    data_vydachi = models.DateField('Дата приёма')
    planovaya_data = models.DateField('Плановая дата')
    realnaya_data = models.DateField('Фактическая дата', null=True, blank=True)

    class Meta:
        db_table = 'zakaz'
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-data_vydachi']

    def __str__(self):
        return f'Заказ #{self.id}'


class ZakazArchive(models.Model):
    zakaz_id = models.IntegerField('ID заказа')
    avtomobil_id = models.IntegerField('ID автомобиля')
    avtomekhanik_id = models.IntegerField('ID механика')
    vid_rabot_id = models.IntegerField('ID вида работ')
    stoimost = models.DecimalField('Стоимость', max_digits=12, decimal_places=2)
    data_vydachi = models.DateField('Дата приёма')
    planovaya_data = models.DateField('Плановая дата')
    realnaya_data = models.DateField('Фактическая дата', null=True, blank=True)
    operation = models.CharField('Операция', max_length=10)
    changed_at = models.DateTimeField('Когда изменено')
    changed_by = models.CharField('Кем изменено', max_length=100)

    class Meta:
        db_table = 'zakaz_archive'
        verbose_name = 'Запись архива заказа'
        verbose_name_plural = 'Архив заказов'
        ordering = ['-changed_at']

    def __str__(self):
        return f'{self.operation} #{self.zakaz_id} @ {self.changed_at:%Y-%m-%d %H:%M}'


class WorkloadReport(models.Model):
    tabelnyy_nomer = models.IntegerField('Табельный номер')
    fio = models.CharField('ФИО', max_length=200)
    open_orders = models.IntegerField('Открытых заказов')
    completed_orders = models.IntegerField('Завершённых заказов')
    overdue_orders = models.IntegerField('Просроченных заказов')
    total_revenue = models.DecimalField('Общая выручка', max_digits=14, decimal_places=2)

    class Meta:
        db_table = 'workload_report'
        verbose_name = 'Запись отчёта загрузки'
        verbose_name_plural = 'Отчёт загрузки механиков'

    def __str__(self):
        return f'{self.fio} — открытых: {self.open_orders}'
