from django.urls import path
from . import views

app_name = 'clients'

urlpatterns = [
    # Le chemin est maintenant vide, car 'clients/' est déjà géré par l'include
    path('dashboard/', views.dashboard, name='dashboard'),
    path('liste/', views.liste_clients, name='liste_clients'),
    path('ajouter/', views.ajouter_client, name='ajouter_client'),
    path('<int:pk>/', views.detail_client, name='detail_client'),
    path('<int:pk>/modifier/', views.modifier_client, name='modifier_client'),
    path('<int:pk>/supprimer/', views.supprimer_client, name='supprimer_client'),
    path('export/excel/', views.exporter_clients_excel, name='export_clients_excel'),
]