from django.urls import path

from . import views

app_name = 'fund'

urlpatterns = [
    path('', views.home, name='home'),
    path('functions/', views.functions_page, name='functions'),
    path('archive/', views.archive_page, name='archive'),
    path('tables/', views.tables_overview, name='tables'),
    path('workload/', views.workload_page, name='workload'),
]
