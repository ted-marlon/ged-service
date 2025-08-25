from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view
from rest_framework.views import APIView
from django.conf import settings
from django.http import HttpResponse
from .models import Document, DocumentVersion
from .serializers import DocumentSerializer, DocumentVersionSerializer
from minio import Minio
import io
import mimetypes
from datetime import datetime

minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=settings.MINIO_USE_SSL
)

FOLDER_MAP = {
        'marche_commercial': '1-Marche-Commercial',
        'etudes_preparation': '2-Etudes-Preparation',
        'execution': '3-Execution',
        'reception_cloture': '4-Reception-Cloture',
        'transverses': '5-Transverses'
    }
 

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    def get_queryset(self):
        queryset = super().get_queryset()
        folder = self.request.query_params.get('folder')
        
        if folder:
            # Validate folder choice
            valid_folders = dict(Document.FOLDER_CHOICES).keys()
            if folder not in valid_folders:
                raise ValidationError(f"Invalid folder. Choices are: {list(valid_folders)}")
            
            queryset = queryset.filter(folder=folder)
            
        return queryset.prefetch_related('versions')





    @action(detail=True, methods=['post'])
    def add_version(self, request, pk=None):
        """Ajouter une nouvelle version d'un document"""
        print(f"=== AJOUT NOUVELLE VERSION - Document ID: {pk} ===")

        document = self.get_object()
        file_obj = request.FILES.get('file')

        if not file_obj:
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:

            
            last_version = document.versions.order_by('-version_number').first()
            next_version = (last_version.version_number + 1) if last_version else 1

            print(f"📊 Version précédente: {last_version.version_number if last_version else 'Aucune'}")
            print(f"📊 Nouvelle version: {next_version}")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{FOLDER_MAP[document.folder]}/doc_{document.id}_v{next_version}_{timestamp}.{file_extension}"
            

            print(f"🔑 Clé MinIO: {file_key}")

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

    @action(detail=False, methods=['post'], url_path='create-with-initial-version')
    def create_with_initial_version(self, request):
        """Créer un document avec sa première version"""
        print("=== CRÉATION DOCUMENT AVEC VERSION INITIALE ===")
        


        FOLDER_MAP = {
        'marche_commercial': '1-Marche-Commercial',
        'etudes_preparation': '2-Etudes-Preparation',
        'execution': '3-Execution',
        'reception_cloture': '4-Reception-Cloture',
        'transverses': '5-Transverses'
    }
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            folder = request.data.get('folder', 'marche_commercial')
            valid_folders = dict(Document.FOLDER_CHOICES).keys()

            if folder not in valid_folders:
                return Response(
                    {'error': f'Invalid folder. Choices are: {list(valid_folders)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            document = Document.objects.create(
                name=request.data.get('name', file_obj.name),
                description=request.data.get('description', ''),
                folder=folder
            )

            print(f"📄 Document créé: {document.name} (ID: {document.id})")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{FOLDER_MAP[document.folder]}/{document.name}_v1_{timestamp}.{file_extension}"
            print(f"Upload path: {file_key}") 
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
    def get(self, request, document_id, version_id):
        print(f"=== TÉLÉCHARGEMENT VERSION - Doc: {document_id}, Version: {version_id} ===")

        try:
            version = DocumentVersion.objects.get(id=version_id, document_id=document_id)
            print(f"📄 Version trouvée: {version.document.name} v{version.version_number}")
        except DocumentVersion.DoesNotExist:
            return Response({'error': 'Version not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            minio_obj = minio_client.get_object(settings.MINIO_BUCKET_NAME, version.file_key)
            file_data = minio_obj.read()
            minio_obj.close()

            file_extension = version.file_key.split('.')[-1] if '.' in version.file_key else ''
            filename = f"{version.document.name}_v{version.version_number}.{file_extension}"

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
    def get(self, request, document_id):
        print(f"=== TÉLÉCHARGEMENT VERSION ACTUELLE - Doc: {document_id} ===")

        try:
            document = Document.objects.get(id=document_id)
            current_version = document.current_version()

            if not current_version:
                return Response({'error': 'No version available.'}, status=status.HTTP_404_NOT_FOUND)

            print(f"📄 Version actuelle: {document.name} v{current_version.version_number}")

            minio_obj = minio_client.get_object(settings.MINIO_BUCKET_NAME, current_version.file_key)
            file_data = minio_obj.read()
            minio_obj.close()

            file_extension = current_version.file_key.split('.')[-1] if '.' in current_version.file_key else ''
            filename = f"{document.name}.{file_extension}"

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
    def delete(self, request, document_id, version_id):
        print(f"=== SUPPRESSION VERSION - Doc: {document_id}, Version: {version_id} ===")
        
        # Validation du tenant (ajouté)
        tenant_id = getattr(request, 'tenant_id', None)
        if not tenant_id:
            return Response(
                {'error': 'Header X-Tenant-ID manquant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            version = DocumentVersion.objects.get(id=version_id, document_id=document_id)
            document = version.document
            
            # Vérification que le document appartient au tenant via les liens
            resource_links = document.resource_links.filter(tenant_id=tenant_id)
            tier_links = document.tier_links.filter(tenant_id=tenant_id)
            
            if not resource_links.exists() and not tier_links.exists():
                return Response(
                    {'error': 'Document does not belong to your tenant'}, 
                    status=status.HTTP_403_FORBIDDEN
                )

            if document.versions.count() <= 1:
                return Response(
                    {'error': 'Cannot delete the only version of a document.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            print(f"📄 Suppression version: {document.name} v{version.version_number}")

            try:
                minio_client.remove_object(settings.MINIO_BUCKET_NAME, version.file_key)
                print("✅ Fichier supprimé de MinIO")
            except Exception as minio_error:
                print(f"⚠️ Erreur MinIO (non bloquante): {minio_error}")

            version.delete()
            print("✅ Version supprimée de la base")

            return Response({'message': 'Version deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)

        except DocumentVersion.DoesNotExist:
            return Response({'error': 'Version not found.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            print(f"❌ Erreur suppression: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def list_folder_contents(request, folder_id):
    """Lister les documents d'un dossier spécifique"""
    valid_folders = dict(Document.FOLDER_CHOICES)

    if folder_id not in valid_folders:
        return Response({"error": "Invalid folder"}, status=400)

    documents = Document.objects.filter(folder=folder_id)
    serializer = DocumentSerializer(documents, many=True)

    return Response({
        "folder_name": valid_folders[folder_id],
        "documents": serializer.data
    })

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import ResourceDocumentLink
from documents.utils import init_resource_folders
from documents.clients.ressource_client import RessourceClient
import logging

logger = logging.getLogger(__name__)

class ResourceSpaceAPI(APIView):
    """API pour gérer les espaces GED des ressources"""
    
    def post(self, request):
        """
        Crée un espace GED pour une ressource matérielle avec les sous-dossiers :
        - Manuels
        - Factures  
        - Certificats
        - Plans
        """
        # 1. Validation des paramètres
        resource_id = request.data.get('resource_id')
        if not resource_id:
            return Response(
                {"error": "Le paramètre 'resource_id' est requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 2. Validation du format UUID
        try:
            import uuid
            uuid.UUID(resource_id)
        except ValueError:
            return Response(
                {"error": "Le 'resource_id' doit être un UUID valide"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 3. Vérification que la ressource appartient au tenant
        if not RessourceClient.check_tenant(resource_id, request.tenant_id):
            return Response(
                {"error": "La ressource spécifiée n'appartient pas à votre tenant"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # 4. Vérification si l'espace existe déjà
        existing_links = ResourceDocumentLink.objects.filter(
            resource_id=resource_id,
            tenant_id=request.tenant_id
        ).exists()
        
        if existing_links:
            return Response(
                {"warning": "Un espace GED existe déjà pour cette ressource"}, 
                status=status.HTTP_200_OK
            )
        
        # 5. Créer la structure MinIO
        try:
            result = init_resource_folders(
                resource_id=resource_id,
                tenant_id=request.tenant_id
            )
            
            logger.info(f"Espace GED créé pour ressource {resource_id} (tenant: {request.tenant_id})")
            
            return Response({
                "status": "success",
                "message": "Espace GED créé avec succès",
                "resource_id": resource_id,
                "tenant_id": request.tenant_id,
                "folders_created": result.get('paths', [])
            }, status=status.HTTP_201_CREATED)
            
        except ValueError as e:
            logger.error(f"Erreur de validation: {str(e)}")
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Erreur lors de la création de l'espace GED: {str(e)}")
            return Response(
                {"error": "Erreur interne lors de la création de l'espace GED"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class DocumentLinkAPI(APIView):
    """API pour lier un document existant à une ressource"""
    
    def post(self, request):
        # 1. Valider le document existant
        document_id = request.data.get('document_id')
        try:
            document = Document.objects.get(id=document_id)
        except Document.DoesNotExist:
            return Response({"error": "Document introuvable"}, status=404)
        
        # 2. Créer le lien
        ResourceDocumentLink.objects.create(
            document=document,
            resource_id=request.data['resource_id'],
            document_type=request.data['document_type'],  # 'MANUEL', 'FACTURE', etc.
            tenant_id=request.tenant_id
        )
        
        return Response({"status": "Document lié"}, status=201)

# documents/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import ResourceDocumentLink
from .serializers import ResourceDocumentLinkSerializer
from documents.clients.ressource_client import RessourceClient  # Client API pour le service Ressources

class ResourceDocumentLinkListCreate(generics.ListCreateAPIView):
    serializer_class = ResourceDocumentLinkSerializer
    
    def get_queryset(self):
        """Filtre par tenant_id + possibilité de filtrer par ressource"""
        queryset = ResourceDocumentLink.objects.filter(tenant_id=self.request.tenant_id)
        
        # Filtre supplémentaire par ressource_id si présent dans les query params
        resource_id = self.request.query_params.get('resource_id')
        if resource_id:
            queryset = queryset.filter(resource_id=resource_id)
        return queryset
    
    def perform_create(self, serializer):
        """Validation supplémentaire avant création"""
        tenant_id = self.request.tenant_id
        resource_id = serializer.validated_data.get('resource_id')
        
        # 1. Vérification que la ressource appartient bien au tenant
        if not RessourceClient.check_tenant(resource_id, tenant_id):
            raise PermissionDenied("La ressource spécifiée n'appartient pas à votre tenant")
        
        # 2. Vérification que le document appartient bien au tenant
        document = serializer.validated_data.get('document')
        if document.tenant_id != tenant_id:
            raise PermissionDenied("Le document spécifié n'appartient pas à votre tenant")
        
        # 3. Création du lien
        serializer.save(tenant_id=tenant_id)

class ResourceDocumentLinkDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ResourceDocumentLinkSerializer
    
    def get_queryset(self):
        """Garantit qu'on ne peut accéder qu'aux liens de son tenant"""
        return ResourceDocumentLink.objects.filter(tenant_id=self.request.tenant_id)
    
    def perform_update(self, serializer):
        """Validation lors des mises à jour"""
        tenant_id = self.request.tenant_id
        resource_id = serializer.validated_data.get('resource_id', self.get_object().resource_id)
        
        if not RessourceClient.check_tenant(resource_id, tenant_id):
            raise PermissionDenied("La ressource n'appartient pas à votre tenant")
        
        serializer.save(tenant_id=tenant_id)

class ResourceDocumentUploadAPI(APIView):
    """API pour uploader des documents dans l'espace GED d'une ressource"""
    
    def post(self, request):
        """
        Upload un document dans l'espace GED d'une ressource matérielle
        """
        # 1. Validation des paramètres
        resource_id = request.data.get('resource_id')
        document_type = request.data.get('document_type')  # 'Manuels', 'Factures', 'Certificats', 'Plans'
        file_obj = request.FILES.get('file')
        
        if not all([resource_id, document_type, file_obj]):
            return Response(
                {"error": "Les paramètres 'resource_id', 'document_type' et 'file' sont requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 2. Validation du type de document
        valid_types = ['Manuels', 'Factures', 'Certificats', 'Plans']
        if document_type not in valid_types:
            return Response(
                {"error": f"Type de document invalide. Options: {valid_types}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 3. Validation du format UUID
        try:
            import uuid
            uuid.UUID(resource_id)
        except ValueError:
            return Response(
                {"error": "Le 'resource_id' doit être un UUID valide"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 4. Vérification que la ressource appartient au tenant (optionnel pour le test)
        # if not RessourceClient.check_tenant(resource_id, request.tenant_id):
        #     return Response(
        #         {"error": "La ressource spécifiée n'appartient pas à votre tenant"}, 
        #         status=status.HTTP_403_FORBIDDEN
        #     )
        
        try:
            # 5. Créer la structure MinIO si elle n'existe pas
            from .utils import MinioDocumentService
            minio_service = MinioDocumentService()
            
            # Créer la structure pour cette ressource
            structure_result = minio_service.create_resource_structure(
                tenant_id=request.tenant_id,
                resource_id=resource_id,
                main_folder='execution'
            )
            
            # 6. Construire le chemin de destination
            base_path = minio_service.get_resource_base_path(
                tenant_id=request.tenant_id,
                resource_id=resource_id,
                main_folder='execution'
            )
            
            # 7. Upload du fichier dans le bon dossier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{base_path}{document_type}/{file_obj.name}_v1_{timestamp}.{file_extension}"
            
            # Upload vers MinIO
            file_obj.seek(0)
            file_content = file_obj.read()
            file_stream = io.BytesIO(file_content)
            
            minio_service.client.put_object(
                minio_service.bucket_name,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            # 8. Créer l'enregistrement en base
            document = Document.objects.create(
                name=file_obj.name,
                description=request.data.get('description', f'Document {document_type} pour ressource {resource_id}'),
                folder='execution'
            )
            
            # Créer la version
            version = DocumentVersion.objects.create(
                document=document,
                file_key=file_key,
                version_number=1,
                comment=f'Version initiale - {document_type}'
            )
            
            # Créer le lien ressource-document
            from .models import ResourceDocumentLink
            link = ResourceDocumentLink.objects.create(
                document=document,
                resource_id=resource_id,
                document_type=document_type,
                tenant_id=request.tenant_id
            )
            
            logger.info(f"Document uploadé pour ressource {resource_id} dans {document_type}")
            
            return Response({
                "status": "success",
                "message": f"Document uploadé avec succès dans {document_type}",
                "document_id": document.id,
                "version_id": version.id,
                "file_key": file_key,
                "resource_id": resource_id,
                "document_type": document_type
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'upload de document: {str(e)}")
            return Response(
                {"error": f"Erreur interne lors de l'upload: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TierSpaceAPI(APIView):
    """API pour créer un espace GED pour un tier"""
    
    def post(self, request):
        tier_id = request.data.get('tier_id')
        tenant_id = request.data.get('tenant_id')
        
        if not tier_id or not tenant_id:
            return Response(
                {"error": "Les paramètres 'tier_id' et 'tenant_id' sont requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation du format UUID
        try:
            import uuid
            uuid.UUID(tier_id)
            uuid.UUID(tenant_id)
        except ValueError:
            return Response(
                {"error": "Les paramètres 'tier_id' et 'tenant_id' doivent être des UUID valides"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from .utils import init_tier_folders
            result = init_tier_folders(tier_id, tenant_id)

            # Considérer la création réussie si aucun exception n'a été levée
            logger.info(f"Espace GED créé pour tier {tier_id}")
            return Response({
                "status": "success",
                "message": f"Espace GED créé avec succès pour le tier {tier_id}",
                "tier_id": tier_id,
                "tenant_id": tenant_id,
                "paths": result.get('paths', [])
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(f"Erreur lors de la création de l'espace GED pour tier {tier_id}: {str(e)}")
            return Response(
                {"error": f"Erreur interne: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TierDocumentUploadAPI(APIView):
    """API pour uploader des documents dans l'espace GED d'un tier"""
    
    def post(self, request):
        tier_id = request.data.get('tier_id')
        document_type = request.data.get('document_type')
        file_obj = request.FILES.get('file')
        
        if not all([tier_id, document_type, file_obj]):
            return Response(
                {"error": "Les paramètres 'tier_id', 'document_type' et 'file' sont requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation du type de document
        valid_types = ['Contrats', 'Assurances', 'Kbis']
        if document_type not in valid_types:
            return Response(
                {"error": f"Type de document invalide. Options: {valid_types}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation du format UUID
        try:
            import uuid
            uuid.UUID(tier_id)
        except ValueError:
            return Response(
                {"error": "Le 'tier_id' doit être un UUID valide"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Créer la structure MinIO si elle n'existe pas
            from .utils import MinioDocumentService
            minio_service = MinioDocumentService()
            
            # Créer la structure pour ce tier
            structure_result = minio_service.create_tier_structure(
                tenant_id=request.tenant_id,
                tier_id=tier_id,
                main_folder='marche_commercial'
            )
            
            # Construire le chemin de destination
            base_path = minio_service.get_tier_base_path(
                tenant_id=request.tenant_id,
                tier_id=tier_id,
                main_folder='marche_commercial'
            )
            
            # Upload du fichier dans le bon dossier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{base_path}{document_type}/{file_obj.name}_v1_{timestamp}.{file_extension}"
            
            # Upload vers MinIO
            file_obj.seek(0)
            file_content = file_obj.read()
            file_stream = io.BytesIO(file_content)
            
            minio_service.client.put_object(
                minio_service.bucket_name,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            # Créer l'enregistrement en base
            document = Document.objects.create(
                name=file_obj.name,
                description=request.data.get('description', f'Document {document_type} pour tier {tier_id}'),
                folder='marche_commercial'
            )
            
            # Créer la version
            version = DocumentVersion.objects.create(
                document=document,
                file_key=file_key,
                version_number=1,
                comment=f'Version initiale - {document_type}'
            )
            
            # Créer le lien tier-document
            from .models import TierDocumentLink
            link = TierDocumentLink.objects.create(
                document=document,
                tier_id=tier_id,
                document_type=document_type,
                tenant_id=request.tenant_id
            )
            
            logger.info(f"Document uploadé pour tier {tier_id} dans {document_type}")
            
            return Response({
                "status": "success",
                "message": f"Document uploadé avec succès dans {document_type}",
                "document_id": document.id,
                "version_id": version.id,
                "file_key": file_key,
                "tier_id": tier_id,
                "document_type": document_type
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'upload de document: {str(e)}")
            return Response(
                {"error": f"Erreur interne lors de l'upload: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChantierSpaceAPI(APIView):
    """API pour gérer les espaces GED des chantiers"""
    
    def post(self, request):
        """
        Crée un espace GED pour un chantier avec les sous-dossiers :
        - Plans
        - Photos
        - Rapports
        
        """
        # 1. Validation des paramètres
        chantier_id = request.data.get('chantier_id')
        if not chantier_id:
            return Response(
                {"error": "Le paramètre 'chantier_id' est requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 2. Validation du format UUID
        try:
            import uuid
            uuid.UUID(chantier_id)
        except ValueError:
            return Response(
                {"error": "Le 'chantier_id' doit être un UUID valide"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 3. Vérification si l'espace existe déjà
        from .models import ChantierDocumentLink
        existing_links = ChantierDocumentLink.objects.filter(
            chantier_id=chantier_id,
            tenant_id=request.tenant_id
        ).exists()
        
        if existing_links:
            return Response(
                {"warning": "Un espace GED existe déjà pour ce chantier"}, 
                status=status.HTTP_200_OK
            )
        
        # 4. Créer la structure MinIO
        try:
            from .utils import init_chantier_folders
            result = init_chantier_folders(
                chantier_id=chantier_id,
                tenant_id=request.tenant_id
            )
            
            logger.info(f"Espace GED créé pour chantier {chantier_id} (tenant: {request.tenant_id})")
            
            return Response({
                "status": "success",
                "message": f"Espace GED créé avec succès pour le chantier {chantier_id}",
                "chantier_id": chantier_id,
                "tenant_id": request.tenant_id,
                "paths": result['paths']
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Erreur lors de la création de l'espace GED: {str(e)}")
            return Response(
                {"error": f"Erreur lors de la création de l'espace GED: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChantierDocumentUploadAPI(APIView):
    """API pour uploader des documents dans l'espace GED d'un chantier"""
    
    def post(self, request):
        """
        Upload un document dans l'espace GED d'un chantier
        """
        # Validation des paramètres
        chantier_id = request.data.get('chantier_id')
        document_type = request.data.get('document_type')
        file_obj = request.FILES.get('file')
        
        if not all([chantier_id, document_type, file_obj]):
            return Response(
                {"error": "Les paramètres 'chantier_id', 'document_type' et 'file' sont requis"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation du type de document
        valid_types = ['Plans', 'Photos', 'Rapports']
        if document_type not in valid_types:
            return Response(
                {"error": f"Type de document invalide. Options: {valid_types}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation du format UUID
        try:
            import uuid
            uuid.UUID(chantier_id)
        except ValueError:
            return Response(
                {"error": "Le 'chantier_id' doit être un UUID valide"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Créer la structure MinIO si elle n'existe pas
            from .utils import MinioDocumentService
            minio_service = MinioDocumentService()
            
            # Créer la structure pour ce chantier
            structure_result = minio_service.create_chantier_structure(
                tenant_id=request.tenant_id,
                chantier_id=chantier_id,
                main_folder='execution'
            )
            
            # Construire le chemin de destination
            base_path = minio_service.get_chantier_base_path(
                tenant_id=request.tenant_id,
                chantier_id=chantier_id,
                main_folder='execution'
            )
            
            # Upload du fichier dans le bon dossier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = file_obj.name.split('.')[-1] if '.' in file_obj.name else ''
            file_key = f"{base_path}{document_type}/{file_obj.name}_v1_{timestamp}.{file_extension}"
            
            # Upload vers MinIO
            file_obj.seek(0)
            file_content = file_obj.read()
            file_stream = io.BytesIO(file_content)
            
            minio_service.client.put_object(
                minio_service.bucket_name,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            # Créer l'enregistrement en base
            document = Document.objects.create(
                name=file_obj.name,
                description=request.data.get('description', f'Document {document_type} pour chantier {chantier_id}'),
                folder='execution'
            )
            
            # Créer la version
            version = DocumentVersion.objects.create(
                document=document,
                file_key=file_key,
                version_number=1,
                comment=f'Version initiale - {document_type}'
            )
            
            # Créer le lien chantier-document
            from .models import ChantierDocumentLink
            link = ChantierDocumentLink.objects.create(
                document=document,
                chantier_id=chantier_id,
                document_type=document_type,
                tenant_id=request.tenant_id
            )
            
            logger.info(f"Document uploadé pour chantier {chantier_id} dans {document_type}")
            
            return Response({
                "status": "success",
                "message": f"Document uploadé avec succès dans {document_type}",
                "document_id": document.id,
                "version_id": version.id,
                "file_key": file_key,
                "chantier_id": chantier_id,
                "document_type": document_type
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'upload de document: {str(e)}")
            return Response(
                {"error": f"Erreur interne lors de l'upload: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )