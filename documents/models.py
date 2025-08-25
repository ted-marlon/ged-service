from django.db import models
from django.conf import settings

class Document(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    FOLDER_CHOICES = [
        ('marche_commercial', '1. Dossier Marché/Commercial'),
        ('etudes_preparation', '2. Dossier Études & Préparation'), 
        ('execution', '3. Dossier Exécution'),
        ('reception_cloture', '4. Dossier Réception & Clôture'),
        ('transverses', '5. Documents Transverses'),
    ]
    folder = models.CharField(
        max_length=20,
        choices=FOLDER_CHOICES,
        default='marche_commercial'
    )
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



class ResourceDocumentLink(models.Model):
    """Lien entre un document et une ressource matérielle"""
    DOC_TYPES = [
        ('MANUEL', 'Manuel'),
        ('FACTURE', 'Facture'), 
        ('CERTIFICAT', 'Certificat'),
        ('PLAN', 'Plan'),
        ('AUTRE', 'Autre document'),
    ]
    
    document = models.ForeignKey(
        'Document',  # Votre modèle existant
        on_delete=models.CASCADE,
        related_name='resource_links'
    )
    resource_id = models.UUIDField()  # ID de la ressource dans le service Ressource
    document_type = models.CharField(max_length=20, choices=DOC_TYPES)
    tenant_id = models.UUIDField()    # Doit venir du middleware
    
    class Meta:
        indexes = [
            models.Index(fields=['tenant_id', 'resource_id']),  # Optimisation
        ]


class TierDocumentLink(models.Model):
    """Lien entre un document et un tiers (client, fournisseur, sous-traitant)"""
    DOC_TYPES = [
        ('CONTRAT', 'Contrat'),
        ('ASSURANCE', 'Assurance'), 
        ('KBIS', 'Kbis'),
        ('AUTRE', 'Autre document'),
    ]
    
    document = models.ForeignKey(
        'Document',
        on_delete=models.CASCADE,
        related_name='tier_links'
    )
    tier_id = models.UUIDField()  # ID du tiers dans le service CRM
    document_type = models.CharField(max_length=20, choices=DOC_TYPES)
    tenant_id = models.UUIDField()    # Doit venir du middleware
    
    class Meta:
        indexes = [
            models.Index(fields=['tenant_id', 'tier_id']),  # Optimisation
        ]


class ChantierDocumentLink(models.Model):
    """Lien entre un document et un chantier"""
    DOC_TYPES = [
        ('PLANS', 'Plans'),
        ('PHOTOS', 'Photos'),
        ('RAPPORTS', 'Rapports'),
        ('AUTRE', 'Autre document'),
    ]
    
    document = models.ForeignKey(
        'Document',
        on_delete=models.CASCADE,
        related_name='chantier_links'
    )
    chantier_id = models.UUIDField()  # ID du chantier dans le service Chantier
    document_type = models.CharField(max_length=20, choices=DOC_TYPES)
    tenant_id = models.UUIDField()    # Doit venir du middleware
    
    class Meta:
        indexes = [
            models.Index(fields=['tenant_id', 'chantier_id']),  # Optimisation
        ]