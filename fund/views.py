from django.db import DatabaseError, connection
from django.shortcuts import redirect, render

from .forms import CloseOrderForm, MechanicRevenueForm, OrderStatusForm
from .models import (
    Avtomekhanik, Avtomobil, VidRabot, WorkloadReport, Zakaz, ZakazArchive,
)


def home(request):
    counts = {
        'vid_rabot': VidRabot.objects.count(),
        'avtomobil': Avtomobil.objects.count(),
        'avtomekhanik': Avtomekhanik.objects.count(),
        'zakaz': Zakaz.objects.count(),
        'archive': ZakazArchive.objects.count(),
    }
    return render(request, 'fund/home.html', {'counts': counts})


def tables_overview(request):
    samples = {
        'Виды работ': list(VidRabot.objects.values()[:10]),
        'Автомобили': list(Avtomobil.objects.values()[:10]),
        'Механики': list(Avtomekhanik.objects.values()[:10]),
        'Заказы': list(Zakaz.objects.values()[:10]),
        'Архив заказов': list(ZakazArchive.objects.values()[:10]),
        'Отчёт загрузки': list(WorkloadReport.objects.values()[:10]),
    }
    return render(request, 'fund/tables.html', {'samples': samples})


def functions_page(request):
    status_form = OrderStatusForm(prefix='status')
    revenue_form = MechanicRevenueForm(prefix='revenue')
    close_form = CloseOrderForm(prefix='close')

    status_result = None
    revenue_result = None
    close_result = None
    error = None

    which = request.POST.get('which') if request.method == 'POST' else None

    if which == 'status':
        status_form = OrderStatusForm(request.POST, prefix='status')
        if status_form.is_valid():
            with connection.cursor() as cur:
                cur.execute('SELECT order_status(%s)', [status_form.cleaned_data['zakaz_id']])
                status_result = cur.fetchone()[0]

    elif which == 'revenue':
        revenue_form = MechanicRevenueForm(request.POST, prefix='revenue')
        if revenue_form.is_valid():
            with connection.cursor() as cur:
                cur.execute(
                    'SELECT revenue, closed_count, avg_check FROM mechanic_revenue(%s, %s, %s)',
                    [revenue_form.cleaned_data['mekh_id'],
                     revenue_form.cleaned_data['start_date'],
                     revenue_form.cleaned_data['end_date']],
                )
                row = cur.fetchone()
                revenue_result = {
                    'revenue': row[0],
                    'closed_count': row[1],
                    'avg_check': row[2],
                }

    elif which == 'close':
        close_form = CloseOrderForm(request.POST, prefix='close')
        if close_form.is_valid():
            try:
                with connection.cursor() as cur:
                    cur.execute(
                        'CALL close_order(%s, %s)',
                        [close_form.cleaned_data['zakaz_id'],
                         close_form.cleaned_data['close_date']],
                    )
                close_result = f"Заказ #{close_form.cleaned_data['zakaz_id']} закрыт."
            except DatabaseError as exc:
                error = str(exc)

    return render(request, 'fund/functions.html', {
        'status_form': status_form,
        'revenue_form': revenue_form,
        'close_form': close_form,
        'status_result': status_result,
        'revenue_result': revenue_result,
        'close_result': close_result,
        'error': error,
    })


def archive_page(request):
    rows = ZakazArchive.objects.all()[:200]
    return render(request, 'fund/archive.html', {'rows': rows})


def workload_page(request):
    if request.method == 'POST' and request.POST.get('action') == 'generate':
        with connection.cursor() as cur:
            cur.execute('CALL generate_workload_report()')
        return redirect('fund:workload')

    qs = WorkloadReport.objects.all().order_by('-open_orders')

    search = request.GET.get('q', '').strip()
    if search:
        qs = qs.filter(fio__icontains=search)

    min_open = request.GET.get('min_open', '')
    if min_open:
        try:
            qs = qs.filter(open_orders__gte=int(min_open))
        except ValueError:
            pass

    sort = request.GET.get('sort', '-open_orders')
    allowed = {'open_orders', '-open_orders', 'fio', '-fio', 'total_revenue', '-total_revenue', 'overdue_orders', '-overdue_orders', 'completed_orders', '-completed_orders'}
    if sort in allowed:
        qs = qs.order_by(sort)

    per_page = 30
    try:
        page = max(1, int(request.GET.get('page', 1)))
    except (ValueError, TypeError):
        page = 1

    total = qs.count()
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    rows = qs[(page - 1) * per_page: page * per_page]

    return render(request, 'fund/workload.html', {
        'rows': rows,
        'search': search,
        'min_open': min_open,
        'sort': sort,
        'page': page,
        'total_pages': total_pages,
        'total': total,
    })
