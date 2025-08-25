from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DocumentViewSet, 
    DocumentVersionDownloadView, 
    DocumentCurrentVersionDownloadView,
    DocumentVersionDeleteView
)
from .views import ResourceSpaceAPI, DocumentLinkAPI
from .views import ResourceDocumentLinkListCreate, ResourceDocumentLinkDetail, ResourceDocumentUploadAPI
from .views import TierSpaceAPI, TierDocumentUploadAPI, ChantierSpaceAPI, ChantierDocumentUploadAPI
router = DefaultRouter()
router.register(r'documents', DocumentViewSet, basename='document')

# Ajoutez cette ligne pour l'action personnalisée


urlpatterns = [
    path('', include(router.urls)),
    
    # Téléchargement de versions spécifiques
  path('documents/<int:document_id>/versions/<int:version_id>/download/', 
         DocumentVersionDownloadView.as_view(), 
         name='document-version-download'),
    
    # Téléchargement de la version actuelle
    path('documents/<int:document_id>/download/', 
         DocumentCurrentVersionDownloadView.as_view(), 
         name='document-current-download'),
    
    # Suppression d'une version
    path('documents/<int:document_id>/versions/<int:version_id>/delete/', 
         DocumentVersionDeleteView.as_view(), 
         name='document-version-delete'),
    # Créer un espace GED pour une ressource (US11-03)
    path('resources/spaces/', ResourceSpaceAPI.as_view(), name='resource-spaces'),

    # Lier un document existant à une ressource (POST)
    path('documents/links/', DocumentLinkAPI.as_view(), name='link-document'),

    # Lister/créer des liens ressource-document (GET/POST)
    path('resources/links/', ResourceDocumentLinkListCreate.as_view(), name='resource-links-list'),

    # Gérer un lien spécifique (GET/PUT/DELETE)
    path('resources/links/<uuid:pk>/', ResourceDocumentLinkDetail.as_view(), name='resource-link-detail'),
    
    # Upload de documents dans l'espace GED d'une ressource (US11-03)
    path('resources/upload/', ResourceDocumentUploadAPI.as_view(), name='resource-document-upload'),
    
    # Créer un espace GED pour un tier (US-CRM-01)
    path('tiers/spaces/', TierSpaceAPI.as_view(), name='tier-spaces'),
    
    # Upload de documents dans l'espace GED d'un tier (US-CRM-01)
    path('tiers/upload/', TierDocumentUploadAPI.as_view(), name='tier-document-upload'),
    
    # Créer un espace GED pour un chantier (US11-01)
    path('chantiers/spaces/', ChantierSpaceAPI.as_view(), name='chantier-spaces'),
    
    # Upload de documents dans l'espace GED d'un chantier (US11-01)
    path('chantiers/upload/', ChantierDocumentUploadAPI.as_view(), name='chantier-document-upload'),
]
