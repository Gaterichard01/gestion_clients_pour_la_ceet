# clients/urls.py

from django.urls import path
from . import views

app_name = 'clients'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('liste/', views.liste_clients, name='liste_clients'),
    path('client/<int:pk>/', views.detail_client, name='detail_client'), # Use pk
    path('client/<int:pk>/modifier/', views.modifier_client, name='modifier_client'), # This was already correct
    path('ajouter/', views.ajouter_client, name='ajouter_client'),
    path('client/<int:pk>/supprimer/', views.supprimer_client, name='supprimer_client'), # Use pk and fix the path
    path('export/excel/', views.exporter_clients_excel, name='export_clients_excel'),
]