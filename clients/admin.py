# clients/admin.py

from django.contrib import admin
from .models import Client  # Importe seulement Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    # Les champs que tu veux voir s'afficher dans la liste
    list_display = ('nom', 'prenom', 'telephone', 'statut', 'proprietaire')
    
    # Les champs sur lesquels on peut faire une recherche
    search_fields = ('nom', 'prenom', 'telephone')
    
    # Les filtres de la liste
    list_filter = ('statut',)