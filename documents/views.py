from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from django.conf import settings
from django.http import HttpResponse
from .models import Document, DocumentVersion
from .serializers import DocumentSerializer, DocumentVersionSerializer
from minio import Minio
import io
import mimetypes
import uuid
from datetime import datetime

minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=settings.MINIO_USE_SSL
)


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

    @action(detail=True, methods=['post'])
    def add_version(self, request, pk=None):
        """Ajouter une nouvelle version d'un document"""
        print(f"=== AJOUT NOUVELLE VERSION - Document ID: {pk} ===")
        
        document = self.get_object()
        file_obj = request.FILES.get('file')
        
        if not file_obj:
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Calcul du numéro de version
            last_version = document.versions.order_by('-version_number').first()
            next_version = (last_version.version_number + 1) if last_version else 1
            
            print(f"📊 Version précédente: {last_version.version_number if last_version else 'Aucune'}")
            print(f"📊 Nouvelle version: {next_version}")
            
            # Générer une clé unique pour MinIO (éviter les conflits)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{document.name}_v{next_version}_{timestamp}.{file_extension}"
            
            print(f"🔑 Clé MinIO: {file_key}")
            
            # Upload vers MinIO
            file_obj.seek(0)
            file_content = file_obj.read()
            file_stream = io.BytesIO(file_content)
            
            minio_client.put_object(
                settings.MINIO_BUCKET_NAME,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            print("✅ Fichier uploadé dans MinIO")
            
            # Créer la version en base
            version = DocumentVersion.objects.create(
                document=document,
                file_key=file_key,
                version_number=next_version,
                comment=request.data.get('comment', '')
            )
            
            print(f"✅ Version créée avec ID: {version.id}")
            
            serializer = DocumentVersionSerializer(version)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ Erreur: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def versions(self, request, pk=None):
        """Lister toutes les versions d'un document"""
        document = self.get_object()
        versions = document.versions.order_by('-version_number')
        serializer = DocumentVersionSerializer(versions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def current_version(self, request, pk=None):
        """Récupérer la version actuelle d'un document"""
        document = self.get_object()
        version = document.current_version()
        if version:
            serializer = DocumentVersionSerializer(version)
            return Response(serializer.data)
        return Response({'detail': 'No version found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'],url_path='create-with-initial-version')
    def create_with_initial_version(self, request):
        """Créer un document avec sa première version"""
        print("=== CRÉATION DOCUMENT AVEC VERSION INITIALE ===")
        
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Créer le document
            document = Document.objects.create(
                name=request.data.get('name', file_obj.name),
                description=request.data.get('description', '')
            )
            
            print(f"📄 Document créé: {document.name} (ID: {document.id})")
            
            # Créer la première version
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{document.name}_v1_{timestamp}.{file_extension}"
            
            # Upload vers MinIO
            file_obj.seek(0)
            file_content = file_obj.read()
            file_stream = io.BytesIO(file_content)
            
            minio_client.put_object(
                settings.MINIO_BUCKET_NAME,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            # Créer la version 1
            version = DocumentVersion.objects.create(
                document=document,
                file_key=file_key,
                version_number=1,
                comment=request.data.get('comment', 'Version initiale')
            )
            
            print(f"✅ Version 1 créée avec ID: {version.id}")
            
            serializer = DocumentSerializer(document, context={'request': request})
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ Erreur: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DocumentVersionDownloadView(APIView):
    """Vue pour télécharger une version spécifique d'un document"""
    
    def get(self, request, document_id, version_id):
        print(f"=== TÉLÉCHARGEMENT VERSION - Doc: {document_id}, Version: {version_id} ===")
        
        try:
            version = DocumentVersion.objects.get(
                id=version_id, 
                document_id=document_id
            )
            print(f"📄 Version trouvée: {version.document.name} v{version.version_number}")
            
        except DocumentVersion.DoesNotExist:
            return Response({'error': 'Version not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # Récupération depuis MinIO
            minio_obj = minio_client.get_object(settings.MINIO_BUCKET_NAME, version.file_key)
            file_data = minio_obj.read()
            minio_obj.close()
            
            print(f"📖 Données lues: {len(file_data)} bytes")
            
            # Détermination du nom de fichier
            original_name = version.document.name
            file_extension = version.file_key.split('.')[-1] if '.' in version.file_key else ''
            filename = f"{original_name}_v{version.version_number}.{file_extension}"
            
            # Détermination du type MIME
            content_type, _ = mimetypes.guess_type(filename)
            if not content_type:
                content_type = 'application/octet-stream'
            
            response = HttpResponse(file_data, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            response['Content-Length'] = len(file_data)
            
            print("✅ Téléchargement version préparé")
            return response
            
        except Exception as e:
            print(f"❌ Erreur téléchargement: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DocumentCurrentVersionDownloadView(APIView):
    """Vue pour télécharger la version actuelle d'un document"""
    
    def get(self, request, document_id):
        print(f"=== TÉLÉCHARGEMENT VERSION ACTUELLE - Doc: {document_id} ===")
        
        try:
            document = Document.objects.get(id=document_id)
            current_version = document.current_version()
            
            if not current_version:
                return Response({'error': 'No version available.'}, status=status.HTTP_404_NOT_FOUND)
                
            print(f"📄 Version actuelle: {document.name} v{current_version.version_number}")
            
            # Récupération depuis MinIO
            minio_obj = minio_client.get_object(settings.MINIO_BUCKET_NAME, current_version.file_key)
            file_data = minio_obj.read()
            minio_obj.close()
            
            # Détermination du nom de fichier
            file_extension = current_version.file_key.split('.')[-1] if '.' in current_version.file_key else ''
            filename = f"{document.name}.{file_extension}"
            
            # Détermination du type MIME
            content_type, _ = mimetypes.guess_type(filename)
            if not content_type:
                content_type = 'application/octet-stream'
            
            response = HttpResponse(file_data, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            response['Content-Length'] = len(file_data)
            
            print("✅ Téléchargement version actuelle préparé")
            return response
            
        except Document.DoesNotExist:
            return Response({'error': 'Document not found.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            print(f"❌ Erreur téléchargement: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DocumentVersionDeleteView(APIView):
    """Vue pour supprimer une version spécifique (sauf si c'est la seule)"""
    
    def delete(self, request, document_id, version_id):
        print(f"=== SUPPRESSION VERSION - Doc: {document_id}, Version: {version_id} ===")
        
        try:
            version = DocumentVersion.objects.get(id=version_id, document_id=document_id)
            document = version.document
            
            # Vérifier qu'il reste au moins une version
            if document.versions.count() <= 1:
                return Response({
                    'error': 'Cannot delete the only version of a document.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            print(f"📄 Suppression version: {document.name} v{version.version_number}")
            
            # Supprimer de MinIO
            try:
                minio_client.remove_object(settings.MINIO_BUCKET_NAME, version.file_key)
                print("✅ Fichier supprimé de MinIO")
            except Exception as minio_error:
                print(f"⚠️ Erreur MinIO (non bloquante): {minio_error}")
            
            # Supprimer de la base
            version.delete()
            print("✅ Version supprimée de la base")
            
            return Response({'message': 'Version deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
            
        except DocumentVersion.DoesNotExist:
            return Response({'error': 'Version not found.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            print(f"❌ Erreur suppression: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)