# clients/admin.py

from django.contrib import admin
from .models import Client  # Importe seulement Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    # Les champs a afficher dans la liste
    list_display = ('nom', 'prenom', 'telephone', 'statut', 'proprietaire')
    
    # Les champs pour recherche
    search_fields = ('nom', 'prenom', 'telephone')
    
    # Les filtres de la liste
    list_filter = ('statut',)