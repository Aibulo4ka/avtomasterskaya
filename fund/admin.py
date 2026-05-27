from django.contrib import admin

from .models import (
    Avtomekhanik, Avtomobil, VidRabot, Zakaz, ZakazArchive, WorkloadReport,
)


@admin.register(VidRabot)
class VidRabotAdmin(admin.ModelAdmin):
    list_display = ('id', 'nazvanie')
    search_fields = ('nazvanie',)
    list_per_page = 30


@admin.register(Avtomobil)
class AvtomobilAdmin(admin.ModelAdmin):
    list_display = ('id', 'nomer', 'god_vypuska', 'marka', 'fio_vladeltsa')
    list_filter = ('marka',)
    search_fields = ('nomer', 'fio_vladeltsa')
    list_per_page = 30


@admin.register(Avtomekhanik)
class AvtomekhanikAdmin(admin.ModelAdmin):
    list_display = ('tabelnyy_nomer', 'fio', 'stazh', 'razryad')
    list_filter = ('razryad',)
    search_fields = ('fio',)
    list_per_page = 30


@admin.register(Zakaz)
class ZakazAdmin(admin.ModelAdmin):
    list_display = ('id', 'avtomobil', 'avtomekhanik', 'vid_rabot',
                    'stoimost', 'data_vydachi', 'planovaya_data', 'realnaya_data')
    list_filter = ('vid_rabot',)
    search_fields = ('avtomobil__nomer', 'avtomekhanik__fio')
    autocomplete_fields = ('avtomobil', 'avtomekhanik', 'vid_rabot')
    list_per_page = 30


@admin.register(ZakazArchive)
class ZakazArchiveAdmin(admin.ModelAdmin):
    list_display = ('id', 'operation', 'zakaz_id', 'stoimost', 'changed_at', 'changed_by')
    list_filter = ('operation', 'changed_by')
    readonly_fields = [f.name for f in ZakazArchive._meta.fields]
    list_per_page = 30

    def has_add_permission(self, request):
        return False


@admin.register(WorkloadReport)
class WorkloadReportAdmin(admin.ModelAdmin):
    list_display = ('tabelnyy_nomer', 'fio', 'open_orders',
                    'completed_orders', 'overdue_orders', 'total_revenue')
    list_per_page = 30

    def has_add_permission(self, request):
        return False


admin.site.site_header = 'АИС «Автомастерская» — Вариант 6'
admin.site.site_title = 'Автомастерская'
admin.site.index_title = 'Управление данными'
