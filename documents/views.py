from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import Document
from minio import Minio
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.http import FileResponse, Http404, HttpResponse
import io
import mimetypes

minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=settings.MINIO_USE_SSL
)

class DocumentUploadView(APIView):
    def post(self, request):
        print("=== DÉBUT UPLOAD ===")
        
        file_obj = request.FILES.get('file')
        if not file_obj:
            print("❌ Aucun fichier fourni")
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)
        
        file_key = f"{file_obj.name}"
        
        try:
            print(f"📄 Fichier: {file_obj.name}")
            print(f"📏 Taille: {file_obj.size} bytes")
            print(f"🎯 Content-Type: {file_obj.content_type}")
            
            # Lire le contenu du fichier avant de l'envoyer à MinIO
            file_obj.seek(0)  # S'assurer qu'on est au début du fichier
            file_content = file_obj.read()
            
            print(f"📖 Contenu lu: {len(file_content)} bytes")
            print(f"🔍 Premiers 10 bytes: {file_content[:10]}")
            
            # Créer un nouvel objet BytesIO avec le contenu
            file_stream = io.BytesIO(file_content)
            
            minio_client.put_object(
                settings.MINIO_BUCKET_NAME,
                file_key,
                file_stream,
                length=len(file_content),
                content_type=file_obj.content_type or 'application/octet-stream'
            )
            
            print("✅ Fichier uploadé avec succès dans MinIO")
            
            doc = Document.objects.create(
                name=file_obj.name,
                file_key=file_key,
                description=request.data.get('description', '')
            )
            
            print(f"✅ Document créé en BDD avec ID: {doc.id}")
            print("=== FIN UPLOAD ===")
            
            return Response({'id': doc.id, 'name': doc.name}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            print(f"❌ Erreur lors de l'upload: {str(e)}")
            return Response({'error': 'Upload failed'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DocumentDownloadView(APIView):
    def get(self, request, pk):
        print(f"=== DÉBUT TÉLÉCHARGEMENT ID: {pk} ===")
        
        try:
            doc = Document.objects.get(pk=pk)
            print(f"📄 Document trouvé: {doc.name}")
            print(f"🔑 File key: {doc.file_key}")
        except Document.DoesNotExist:
            print("❌ Document non trouvé en BDD")
            return Response({'error': 'Document not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # Vérification de l'existence du fichier dans MinIO
            try:
                stat = minio_client.stat_object(settings.MINIO_BUCKET_NAME, doc.file_key)
                print(f"📊 Fichier MinIO - Taille: {stat.size}, Type: {stat.content_type}")
            except Exception as stat_error:
                print(f"❌ Fichier non trouvé dans MinIO: {stat_error}")
                return Response({'error': 'File not found in storage'}, status=status.HTTP_404_NOT_FOUND)
            
            # Récupération de l'objet depuis MinIO
            print("📥 Récupération depuis MinIO...")
            minio_obj = minio_client.get_object(settings.MINIO_BUCKET_NAME, doc.file_key)
            
            file_data = minio_obj.read()
            minio_obj.close()
            
            print(f"📖 Données lues: {len(file_data)} bytes")
            print(f"🔍 Premiers 10 bytes: {file_data[:10]}")
            print(f"🔍 Type des données: {type(file_data)}")
            
            # Vérifier que les données ne sont pas vides
            if not file_data:
                print("❌ Fichier vide")
                return Response({'error': 'File is empty'}, status=status.HTTP_404_NOT_FOUND)
            
            # Détermination du type MIME
            content_type, _ = mimetypes.guess_type(doc.name)
            if not content_type:
                content_type = 'application/octet-stream'
            
            print(f"🎯 Content-Type: {content_type}")
            
            # Utiliser HttpResponse
            response = HttpResponse(
                file_data,
                content_type=content_type
            )
            
            response['Content-Disposition'] = f'attachment; filename="{doc.name}"'
            response['Content-Length'] = len(file_data)
            
            print("✅ Réponse HTTP créée")
            print("=== FIN TÉLÉCHARGEMENT ===")
            
            return response
            
        except Exception as e:
            print(f"❌ Erreur lors du téléchargement: {str(e)}")
            print(f"❌ Type d'erreur: {type(e)}")
            return Response(
                {'error': f'Erreur lors du téléchargement: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class DocumentListView(APIView):
    def get(self, request):
        docs = Document.objects.all().values('id', 'name', 'description', 'uploaded_at')
        return Response(list(docs))