# clients/forms.py

from django import forms
from .models import Client

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            # Informations personnelles
            'nom', 
            'prenom', 
            'telephone', 
            'whatsapp', 
            'email', 
            'adresse_geo',
            'statut', 
            'photo', 
            
            # Informations sur la pièce d'identité et l'établissement
            'type_piece_identite', 
            'numero_piece_identite', 
            'piece_identite_file',
            'lieu_etablissement',
            'date_etablissement',
            
            # Autres informations
            'personne_a_contacter',
            'agence',
            'proprietaire'
        ]
        
        # Ajout d'un widget pour afficher un sélecteur de date
        widgets = {
            'date_etablissement': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # On ne veut pas afficher le champ 'proprietaire' pour les propriétaires
        instance = kwargs.get('instance')
        if instance and instance.statut == 'proprietaire':
            del self.fields['proprietaire']