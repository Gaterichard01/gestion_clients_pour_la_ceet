from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # URLS pour le panneau d'administration de Django
    path('admin/', admin.site.urls),

    # URL pour rediriger la page d'accueil vers la page de connexion
    path('', RedirectView.as_view(url='/accounts/login/', permanent=True)),

    # URLS pour ton application "clients" avec un préfixe "clients/"
    path('clients/', include('clients.urls')),

    # URLS pour l'authentification (connexion, déconnexion, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
]

# Gère le chemin vers les fichiers média (photos, documents) en mode développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)