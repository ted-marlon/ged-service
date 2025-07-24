from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DocumentViewSet, 
    DocumentVersionDownloadView, 
    DocumentCurrentVersionDownloadView,
    DocumentVersionDeleteView
)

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
]