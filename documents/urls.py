from django.urls import path
from .views import DocumentUploadView, DocumentDownloadView, DocumentListView

urlpatterns = [
    path('upload/', DocumentUploadView.as_view(), name='document-upload'),
    path('download/<int:pk>/', DocumentDownloadView.as_view(), name='document-download'),
    path('list/', DocumentListView.as_view(), name='document-list'),
]
