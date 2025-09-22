from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import Permission
from .models import Client as ClientModel, Agence
from .forms import ClientForm

class ClientFormTest(TestCase):
    def test_form_valid_data(self):
        """Test si le formulaire est valide avec des données correctes."""
        data = {
            'nom': 'John',
            'prenom': 'Doe',
            'telephone': '123456789',
            'whatsapp': '987654321',
            'email': 'john.doe@example.com',
            'adresse_geo': '123 Rue de la Test, Ville',
            'statut': 'proprietaire',
            'type_piece_identite': 'PASSEPORT',
            'numero_piece_identite': '123456789',
            'lieu_etablissement': 'Test',
            'date_etablissement': '2025-09-19',
            'personne_a_contacter': 'Jane Doe',
            'agence': None,
            'proprietaire': None,
        }
        form = ClientForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_form_invalid_data_numero_piece_identite(self):
        """Test si le formulaire n'est pas valide avec une mauvaise longueur de numéro de pièce."""
        data = {
            'nom': 'John',
            'prenom': 'Doe',
            'telephone': '123456789',
            'whatsapp': '987654321',
            'email': 'john.doe@example.com',
            'adresse_geo': '123 Rue de la Test, Ville',
            'statut': 'proprietaire',
            'type_piece_identite': 'PASSEPORT',
            'numero_piece_identite': '123',
            'lieu_etablissement': 'Test',
            'date_etablissement': '2025-09-19',
            'personne_a_contacter': 'Jane Doe',
            'agence': None,
            'proprietaire': None,
        }
        form = ClientForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('numero_piece_identite', form.errors.keys())

# ---
class AjouterClientViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.agence = Agence.objects.create(nom="Agence Test", code="AGT")
        self.proprietaire_test = ClientModel.objects.create(
            nom="Proprio", prenom="Test", telephone="0000000000", adresse_geo="Test",
            statut='proprietaire', type_piece_identite='CNI',
            numero_piece_identite='11223344556', cree_par=self.user
        )
        self.client = Client()

    def test_ajouter_client_post_valid_data(self):
        """Test si une soumission de formulaire valide redirige correctement et crée un client."""
        self.client.login(username='testuser', password='password123')
        
        photo_file = SimpleUploadedFile("test_photo.jpg", b"file_content", content_type="image/jpeg")
        piece_file = SimpleUploadedFile("test_piece.pdf", b"file_content", content_type="application/pdf")
        
        data = {
            'nom': 'Test',
            'prenom': 'Client',
            'telephone': '123456789',
            'whatsapp': '987654321',
            'email': 'test.client@example.com',
            'adresse_geo': '456 Avenue des Tests, Testville',
            'statut': 'locataire',
            'type_piece_identite': 'CNI',
            'numero_piece_identite': '12345678901',
            'lieu_etablissement': 'TestLieu',
            'date_etablissement': '2025-09-19',
            'personne_a_contacter': 'Contact Test',
            'agence': self.agence.pk,
            'proprietaire': self.proprietaire_test.pk,
        }
        
        files = {
            'photo': photo_file,
            'piece_identite_file': piece_file,
        }
        
        response = self.client.post(reverse('clients:ajouter_client'), data, files=files, follow=True)
        self.assertRedirects(response, reverse('clients:liste_clients'))
        self.assertEqual(ClientModel.objects.count(), 2)
        self.assertContains(response, 'Le client a été ajouté avec succès.')
        
    def test_ajouter_client_post_invalid_data(self):
        """Test si une soumission de formulaire invalide affiche les erreurs sans rediriger."""
        self.client.login(username='testuser', password='password123')
        data = {
            'nom': 'Test',
            'prenom': 'Client',
            'telephone': '123456789',
            'adresse_geo': '123 Rue de la Test, Ville',
            'statut': 'proprietaire',
            'type_piece_identite': 'PASSEPORT',
            'numero_piece_identite': '123',
        }
        response = self.client.post(reverse('clients:ajouter_client'), data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/ajouter_client.html')
        self.assertContains(response, 'Veuillez corriger les erreurs du formulaire.')
        self.assertEqual(ClientModel.objects.count(), 1)


# ---
class SupprimerClientViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = Client()

        # Donne la permission de suppression à l'utilisateur de test
        permission = Permission.objects.get(codename='delete_client')
        self.user.user_permissions.add(permission)
        
        # On crée un client qui sera supprimé
        self.client_a_supprimer = ClientModel.objects.create(
            nom="A_Supprimer", prenom="Test", telephone="1234567890",
            adresse_geo="Test", statut='proprietaire', cree_par=self.user
        )

    def test_supprimer_client_get(self):
        """Teste si la page de confirmation de suppression s'affiche correctement."""
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('clients:supprimer_client', args=[self.client_a_supprimer.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/supprimer_client.html')
        self.assertContains(response, 'Êtes-vous sûr de vouloir supprimer')

    def test_supprimer_client_post(self):
        """Teste si le client est bien supprimé de la base de données."""
        self.client.login(username='testuser', password='password123')
        response = self.client.post(reverse('clients:supprimer_client', args=[self.client_a_supprimer.pk]), follow=True)
        self.assertRedirects(response, reverse('clients:liste_clients'))
        self.assertEqual(ClientModel.objects.count(), 0)
        self.assertContains(response, 'Le client a été supprimé avec succès.')

# ---
class DetailClientViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = Client()
        self.client_detail = ClientModel.objects.create(
            nom="Detail", prenom="Test", telephone="1234567890",
            adresse_geo="Adresse", statut='locataire', cree_par=self.user
        )

    def test_detail_client_get(self):
        """Teste si la page de détail d'un client s'affiche avec les bonnes informations."""
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('clients:detail_client', args=[self.client_detail.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'clients/detail_client.html')
        self.assertContains(response, 'Detail')
        self.assertContains(response, 'Test')