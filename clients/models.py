from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from datetime import date
import random
import string

# les choix pour le statut du client
STATUT_CHOICES = (
    ('proprietaire', 'Propriétaire'),
    ('locataire', 'Locataire'),
)

# les choix pour les pièces d'identité
PIECE_IDENTITE_CHOICES = (
    ('CNI', 'Carte Nationale d\'Identité'),
    ('PASSEPORT', 'Passeport'),
    ('CARTE_EID', 'Carte E-ID'),
    ('CARTE_ELECTEUR', 'Carte d\'Électeur'),
)

# Modèle simple pour l'agence 
class Agence(models.Model):
    nom = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True, null=True, blank=True)

    def __str__(self):
        return self.nom

class Client(models.Model):
    # Champ de référence ajouté pour être généré automatiquement
    reference = models.CharField(max_length=20, unique=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=13, unique=True, help_text="Format du Togo : +228 9XXXXXXX")
    whatsapp = models.CharField(max_length=13, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    adresse_geo = models.TextField(default="")
    photo = models.ImageField(upload_to='clients_photos/', blank=True, null=True)
    
    # Champ pour le statut
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='locataire')
    
    # Champs pour les pièces d'identité
    type_piece_identite = models.CharField(max_length=20, choices=PIECE_IDENTITE_CHOICES, blank=True, null=True)
    numero_piece_identite = models.CharField(max_length=50, blank=True, null=True)
    piece_identite_file = models.FileField(upload_to='pieces_identite/', blank=True, null=True)
    lieu_etablissement = models.CharField(max_length=100, blank=True, null=True, help_text="Lieu où la pièce d'identité a été établie")
    date_etablissement = models.DateField(blank=True, null=True, help_text="Date d'établissement de la pièce d'identité")
    personne_a_contacter = models.CharField(max_length=200, blank=True, null=True, help_text="Nom et contact d'une personne à prévenir")
    
    # Le champ 'agence' est une  clé étrangère vers le modèle Agence
    agence = models.ForeignKey(Agence, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Ce champ qui va  lier un locataire à un propriétaire (qui est aussi un Client)
    proprietaire = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='locataires',
        limit_choices_to={'statut': 'proprietaire'},
        help_text="Sélectionnez le propriétaire pour ce locataire. Laissez vide si c'est un propriétaire."
    )

    # Champs pour l'historique des modifications
    cree_par = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='clients_crees'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    modifie_par = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='clients_modifies'
    )
    date_modification = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Générer la référence si elle n'existe pas
        if not self.reference:
            prefix = 'CEET' # Utilise un préfixe par défaut si l'agence n'est pas renseignée
            if self.agence and self.agence.code:
                prefix = self.agence.code
            
            # Utilise l'ID du client après qu'il a été sauvegardé
            # Sinon, on prend l'ID du dernier client + 1
            last_client = Client.objects.all().order_by('id').last()
            last_id = last_client.id if last_client else 0
            new_id = last_id + 1
            
            self.reference = f"{prefix}-{new_id:04d}"
            
        # Appelle la méthode save() d'origine pour sauvegarder l'objet
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nom} {self.prenom}"
        
# NOUVEAU MODÈLE 'Profil' 
class Profil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return f'Profil de {self.user.username}'