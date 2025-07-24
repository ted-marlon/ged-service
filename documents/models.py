from django.db import models

class Document(models.Model):
    name = models.CharField(max_length=255)
    file_key = models.CharField(max_length=512, null=True, blank=True) # Clé MinIO
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name
