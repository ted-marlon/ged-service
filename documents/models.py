from django.db import models

class Document(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def current_version(self):
        return self.versions.order_by('-uploaded_at').first()


class DocumentVersion(models.Model):
    document = models.ForeignKey(Document, related_name='versions', on_delete=models.CASCADE)
    file_key = models.CharField(max_length=512) # Clé MinIO
    uploaded_at = models.DateTimeField(auto_now_add=True)
    version_number = models.PositiveIntegerField()
    comment = models.TextField(blank=True)

    def __str__(self):
        return f"{self.document.name} v{self.version_number}"
