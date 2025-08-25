from rest_framework import serializers
from .models import Document, DocumentVersion

class DocumentVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentVersion
        fields = ['id', 'file_key', 'uploaded_at', 'version_number', 'comment']

class DocumentSerializer(serializers.ModelSerializer):
    versions = DocumentVersionSerializer(many=True, read_only=True)
    current_version = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = ['id', 'name', 'description', 'created_at', 'versions', 'current_version']

    def get_current_version(self, obj):
        version = obj.current_version()
        if version:
            return DocumentVersionSerializer(version).data
        return None


from .models import ResourceDocumentLink

class ResourceDocumentLinkSerializer(serializers.ModelSerializer):
    document_name = serializers.CharField(source='document.name', read_only=True)
    
    class Meta:
        model = ResourceDocumentLink
        fields = '__all__'
        read_only_fields = ('tenant_id',)    