# clients/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponse
import openpyxl
from datetime import datetime, timedelta
from django.db.models import Count

from .models import Client
from .forms import ClientForm

@login_required
def dashboard(request):
    # --- Calcul des totaux actuels ---
    total_clients = Client.objects.count()
    proprietaire_count = Client.objects.filter(statut='Propriétaire').count()
    locataire_count = Client.objects.filter(statut='Locataire').count()

    # --- Calcul pour le mois précédent ---
    aujourdhui = datetime.now()
    mois_precedent = aujourdhui - timedelta(days=30)

    # Clients créés ce mois-ci
    clients_ce_mois = Client.objects.filter(date_creation__month=aujourdhui.month, date_creation__year=aujourdhui.year).count()
    # Clients créés le mois précédent
    clients_mois_precedent = Client.objects.filter(date_creation__month=mois_precedent.month, date_creation__year=mois_precedent.year).count()

    # Propriétaires créés ce mois-ci
    proprietaires_ce_mois = Client.objects.filter(statut='Propriétaire', date_creation__month=aujourdhui.month, date_creation__year=aujourdhui.year).count()
    # Propriétaires créés le mois précédent
    proprietaires_mois_precedent = Client.objects.filter(statut='Propriétaire', date_creation__month=mois_precedent.month, date_creation__year=mois_precedent.year).count()

    # Locataires créés ce mois-ci
    locataires_ce_mois = Client.objects.filter(statut='Locataire', date_creation__month=aujourdhui.month, date_creation__year=aujourdhui.year).count()
    # Locataires créés le mois précédent
    locataires_mois_precedent = Client.objects.filter(statut='Locataire', date_creation__month=mois_precedent.month, date_creation__year=mois_precedent.year).count()

    # --- Calcul des pourcentages de variation (avec gestion de la division par zéro) ---
    def calculer_pourcentage(actuel, precedent):
        if precedent > 0:
            return round(((actuel - precedent) / precedent) * 100, 2)
        elif actuel > 0:
            return 100  # Augmentation de 100% si le mois précédent était à zéro
        return 0

    pourcentage_total = calculer_pourcentage(clients_ce_mois, clients_mois_precedent)
    pourcentage_proprietaire = calculer_pourcentage(proprietaires_ce_mois, proprietaires_mois_precedent)
    pourcentage_locataire = calculer_pourcentage(locataires_ce_mois, locataires_mois_precedent)
    
    # Pour le graphique
    clients_par_statut = Client.objects.values('statut').annotate(count=Count('statut'))

    context = {
        'total_clients': total_clients,
        'proprietaire_count': proprietaire_count,
        'locataire_count': locataire_count,
        'pourcentage_total': pourcentage_total,
        'pourcentage_proprietaire': pourcentage_proprietaire,
        'pourcentage_locataire': pourcentage_locataire,
        'clients_par_statut': list(clients_par_statut),
    }

    return render(request, 'clients/dashboard.html', context)
    
# ... (le reste de ton code, comme liste_clients, etc.) ...

@login_required
def liste_clients(request):
    """
    Récupère et affiche la liste de tous les clients, avec une option de recherche, de filtrage et de pagination.
    """
    clients = Client.objects.all().order_by('nom')
    
    # Gère la recherche
    recherche = request.GET.get('recherche')
    if recherche:
        clients = clients.filter(
            Q(nom__icontains=recherche) | 
            Q(prenom__icontains=recherche) | 
            Q(telephone__icontains=recherche)
        ).distinct()
    
    # Gère le filtrage par statut
    statut = request.GET.get('statut')
    if statut and statut != 'tous':
        clients = clients.filter(statut=statut)
    
    # Ajoute la pagination
    paginator = Paginator(clients, 10)  # Affiche 10 clients par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'clients': page_obj,  # On envoie l'objet de pagination au template
        'recherche': recherche,
        'statut_selectionne': statut,
    }
    
    return render(request, 'clients/liste_clients.html', context)

@login_required
def detail_client(request, pk):
    """
    Vue pour les détails d'un client.
    """
    client = get_object_or_404(Client, pk=pk)
    
    context = {
        'client': client
    }
    return render(request, 'clients/detail_client.html', context)

@login_required
def ajouter_client(request):
    """
    Vue pour l'ajout d'un nouveau client.
    """
    if request.method == 'POST':
        form = ClientForm(request.POST, request.FILES)
        if form.is_valid():
            client = form.save(commit=False)
            if client.statut == 'proprietaire':
                client.proprietaire = None
            
            # Ajout des informations sur l'utilisateur qui a créé le client
            client.cree_par = request.user
            client.save()
            messages.success(request, 'Le client a été ajouté avec succès.')
            return redirect('clients:liste_clients')
        else:
            # Cette ligne va afficher les erreurs dans le terminal
            print(form.errors) 
            messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        form = ClientForm()
    
    context = {
        'form': form
    }
    return render(request, 'clients/ajouter_client.html', context)


@login_required
def modifier_client(request, pk):
    """
    Vue pour la modification d'un client.
    """
    client = get_object_or_404(Client, pk=pk)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, request.FILES, instance=client) 
        if form.is_valid():
            client = form.save(commit=False)
            
            # Ajout de l'utilisateur qui a modifié le client
            client.modifie_par = request.user
            client.save()
            messages.success(request, 'Les informations du client ont été mises à jour avec succès.')
            return redirect('clients:detail_client', pk=client.pk)
    else:
        form = ClientForm(instance=client)
    
    context = {
        'form': form,
        'client': client
    }
    return render(request, 'clients/modifier_client.html', context)

@permission_required('clients.delete_client', raise_exception=True)
def supprimer_client(request, pk):
    """
    Cette vue permet de supprimer un client si l'utilisateur a la permission nécessaire.
    """
    client = get_object_or_404(Client, pk=pk)
    
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Le client a été supprimé avec succès.')
        return redirect('clients:liste_clients')
    
    context = {
        'client': client
    }
    return render(request, 'clients/supprimer_client.html', context)

def exporter_clients_excel(request):
    """
    Vue pour exporter la liste des clients en fichier Excel.
    """
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=clients.xlsx'

    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = 'Clients'

    # Définir les en-têtes de colonne
    columns = [
        'Référence',
        'Nom', 
        'Prénom', 
        'Téléphone',
        'WhatsApp',
        'Email',
        'Adresse Géographique',
        'Statut',
        'Type Pièce Identité',
        'Numéro Pièce Identité',
        'Lieu Etablissement',
        'Date Etablissement',
        'Personne à Contacter',
        'Agence',
        'Créé par',
        'Date de création',
    ]
    
    # Écrire les en-têtes dans la première ligne
    for col_num, column_title in enumerate(columns, 1):
        cell = worksheet.cell(row=1, column=col_num)
        cell.value = column_title

    clients = Client.objects.all().order_by('nom')

    # Remplir les lignes avec les données des clients
    row_num = 2
    for client in clients:
        # --- CORRECTION : SEULEMENT DATE DE CRÉATION A UN FUSEAU HORAIRE ---
        # On utilise .replace(tzinfo=None) uniquement sur les champs de type DateTimeField
        date_creation = client.date_creation.replace(tzinfo=None) if client.date_creation else None
        # ------------------------------------------------------------------
        
        row = [
            client.reference,
            client.nom,
            client.prenom,
            client.telephone,
            client.whatsapp,
            client.email,
            client.adresse_geo,
            client.get_statut_display(),
            client.get_type_piece_identite_display(),
            client.numero_piece_identite,
            client.lieu_etablissement,
            client.date_etablissement, # Ce champ est de type DateField, il n'a pas besoin de correction
            client.personne_a_contacter,
            client.agence.nom if client.agence else '',
            client.cree_par.get_full_name() if client.cree_par else '',
            date_creation,  # Utilise la date corrigée
        ]
        
        for col_num, cell_value in enumerate(row, 1):
            cell = worksheet.cell(row=row_num, column=col_num)
            cell.value = cell_value
        
        row_num += 1

    workbook.save(response)
    return response