from django import forms
from django.contrib.auth.models import User
from .models import Client, Profil

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            'nom', 'prenom', 'telephone', 'whatsapp', 'email', 'adresse_geo',
            'statut', 'photo', 'type_piece_identite', 'numero_piece_identite', 
            'piece_identite_file', 'lieu_etablissement', 'date_etablissement',
            'personne_a_contacter', 'agence', 'proprietaire'
        ]
        
        widgets = {
            'date_etablissement': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Liste des champs que tu veux rendre obligatoires avec une étoile
        required_fields = [
            'type_piece_identite', 'numero_piece_identite', 'lieu_etablissement',
            'date_etablissement', 'agence', 'nom', 'prenom', 'telephone',
            'adresse_geo', 'personne_a_contacter', 'statut'
        ]

        # On ajoute un astérisque (*) aux labels des champs obligatoires
        for field_name, field in self.fields.items():
            if field_name in required_fields:
                field.required = True
                field.label += ' *'
        
        # On gère le cas de la modification
        instance = kwargs.get('instance')
        if instance and instance.statut == 'proprietaire':
            del self.fields['proprietaire']

    def clean(self):
        cleaned_data = super().clean()
        statut = cleaned_data.get('statut')
        proprietaire = cleaned_data.get('proprietaire')

        if statut == 'locataire' and not proprietaire:
            self.add_error('proprietaire', "Si le statut est 'Locataire', vous devez renseigner un propriétaire.")
        
        if statut == 'proprietaire' and proprietaire:
            self.add_error('proprietaire', "Un client 'Propriétaire' ne peut pas avoir de propriétaire.")
            
        return cleaned_data
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if not telephone.isdigit() or len(telephone) != 8:
            raise forms.ValidationError("Le numéro de téléphone doit contenir exactement 8 chiffres.")
        
        # On ajoute le préfixe +228 avant de sauvegarder le numéro
        return f"+228{telephone}"

    # ✅ Validation stricte du numéro de pièce
    def clean_numero_piece_identite(self):
        numero = self.cleaned_data.get("numero_piece_identite")
        type_piece = self.cleaned_data.get("type_piece_identite")

        # ✅ Les clés du dictionnaire doivent correspondre aux valeurs exactes de ton models.py
        formats = {
            "PASSEPORT": 9,
            "CNI": 11,
            "CARTE_EID": 12,
            "CARTE_ELECTEUR": 11,
        }

        # On vérifie si un type de pièce a été sélectionné avant de valider la longueur
        if type_piece and type_piece in formats:
            longueur_attendue = formats[type_piece]
            if numero and len(numero) != longueur_attendue:
                raise forms.ValidationError(
                    f"Le numéro de {self.fields['type_piece_identite'].choices[1][1]} doit contenir exactement {longueur_attendue} caractères."
                )

        return numero


# --- FORMULAIRES POUR LE PROFIL ET L'EXPORT ---
class ExportForm(forms.Form):
    pass

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']