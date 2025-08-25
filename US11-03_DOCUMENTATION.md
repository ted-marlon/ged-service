# User Story US11-03 : Création d'espace GED pour ressources matérielles

## 📋 Description

**En tant que système, je dois créer un espace GED pour une ressource matérielle (module 7) avec des sous-dossiers (Manuels, Factures, Certificats).**

## 🏗️ Architecture

### Services impliqués
- **Service GED** : Gestion de la documentation électronique
- **Service Ressources** : Gestion des ressources matérielles (non modifiable)
- **MinIO** : Stockage des fichiers
- **MinIO** : Service des métadonnées

### Communication inter-services
```
Service GED ←→ Service Ressources (vérification tenant)
Service GED ←→ MinIO (stockage fichiers)
```

## 🗂️ Structure des dossiers

### Organisation dans MinIO
```
3-Execution/
└── Ressources-Materielles/
    └── {tenant_id}/
        └── {resource_id}/
            ├── Manuels/
            ├── Factures/
            ├── Certificats/
            └── Plans/
```

### Types de documents supportés
- **MANUEL** : Manuels d'utilisation et de maintenance
- **FACTURE** : Factures d'achat et de maintenance
- **CERTIFICAT** : Certificats de conformité et de garantie
- **PLAN** : Plans techniques et schémas
- **AUTRE** : Autres documents

## 🔧 Implémentation

### 1. Modèle de données

```python
class ResourceDocumentLink(models.Model):
    """Lien entre un document et une ressource matérielle"""
    DOC_TYPES = [
        ('MANUEL', 'Manuel'),
        ('FACTURE', 'Facture'), 
        ('CERTIFICAT', 'Certificat'),
        ('PLAN', 'Plan'),
        ('AUTRE', 'Autre document'),
    ]
    
    document = models.ForeignKey('Document', on_delete=models.CASCADE)
    resource_id = models.UUIDField()  # ID de la ressource dans le service Ressource
    document_type = models.CharField(max_length=20, choices=DOC_TYPES)
    tenant_id = models.UUIDField()    # Isolation multi-tenant
```

### 2. Service MinIO

```python
class MinioDocumentService:
    """Service pour la gestion des documents avec MinIO"""
    
    RESOURCE_SUBFOLDERS = ['Manuels', 'Factures', 'Certificats', 'Plans']
    
    def create_resource_structure(self, tenant_id: str, resource_id: str) -> Dict:
        """Crée la structure GED pour une ressource matérielle"""
        # Validation des paramètres
        # Création des dossiers dans MinIO
        # Retour des chemins créés
```

### 3. Client API Ressources

```python
class RessourceClient:
    """Client pour communiquer avec le service des ressources"""
    
    @staticmethod
    def check_tenant(resource_id: str, tenant_id: str) -> bool:
        """Vérifie qu'une ressource appartient au tenant"""
    
    @staticmethod
    def get_resource_details(resource_id: str, tenant_id: str) -> Optional[Dict]:
        """Récupère les détails d'une ressource"""
```

### 4. API Endpoints

#### Création d'espace GED
```http
POST /api/documents/resources/spaces/
Content-Type: application/json
X-Tenant-ID: {tenant_id}

{
    "resource_id": "uuid-de-la-ressource"
}
```

**Réponse succès (201):**
```json
{
    "status": "success",
    "message": "Espace GED créé avec succès",
    "resource_id": "uuid-de-la-ressource",
    "tenant_id": "uuid-du-tenant",
    "folders_created": [
        "3-Execution/Ressources-Materielles/{tenant_id}/{resource_id}/Manuels/",
        "3-Execution/Ressources-Materielles/{tenant_id}/{resource_id}/Factures/",
        "3-Execution/Ressources-Materielles/{tenant_id}/{resource_id}/Certificats/",
        "3-Execution/Ressources-Materielles/{tenant_id}/{resource_id}/Plans/"
    ]
}
```

#### Liaison de documents
```http
POST /api/documents/resources/links/
Content-Type: application/json
X-Tenant-ID: {tenant_id}

{
    "document_id": 123,
    "resource_id": "uuid-de-la-ressource",
    "document_type": "MANUEL"
}
```

## 🔒 Sécurité et validation

### Multi-tenant
- Isolation complète par `tenant_id`
- Vérification de propriété des ressources
- Validation des UUID

### Validation des données
- Format UUID pour `resource_id` et `tenant_id`
- Types de documents prédéfinis
- Vérification d'existence des ressources

### Gestion d'erreurs
- Timeout sur les appels API
- Logging détaillé
- Messages d'erreur explicites
- Fallback en cas d'échec

## 🧪 Tests

### Script de test
```bash
cd Services/service_GED
python test_resource_ged.py
```

### Tests inclus
1. ✅ Service MinIO (création de dossiers)
2. ✅ Client API Ressources (communication)
3. ✅ Modèle ResourceDocumentLink (persistance)
4. ✅ Structure des dossiers (organisation)
5. ✅ Endpoints API (fonctionnalité)

## 📝 Configuration requise

### Variables d'environnement
```python
# settings.py
MINIO_ENDPOINT = "localhost:9000"
MINIO_ACCESS_KEY = "your-access-key"
MINIO_SECRET_KEY = "your-secret-key"
MINIO_BUCKET_NAME = "ged-bucket"
MINIO_USE_SSL = False

RESSOURCES_SERVICE_URL = "http://localhost:8001"
RESSOURCES_SERVICE_TOKEN = "your-service-token"
```

### Dépendances
```txt
django>=3.2
djangorestframework>=3.12
minio>=7.0
requests>=2.25
```

## 🚀 Utilisation

### 1. Créer un espace GED
```python
from documents.utils import init_resource_folders

# Création automatique des dossiers
result = init_resource_folders(
    resource_id="uuid-ressource",
    tenant_id="uuid-tenant"
)
```

### 2. Lier un document
```python
from documents.models import ResourceDocumentLink

# Création du lien
link = ResourceDocumentLink.objects.create(
    document=document,
    resource_id="uuid-ressource",
    document_type="MANUEL",
    tenant_id="uuid-tenant"
)
```

### 3. Lister les documents d'une ressource
```python
# Récupération des liens
links = ResourceDocumentLink.objects.filter(
    resource_id="uuid-ressource",
    tenant_id="uuid-tenant"
)
```

## 🔄 Intégration avec le service Ressources

### Événements déclencheurs
- Création d'une nouvelle ressource matérielle
- Modification d'une ressource existante
- Suppression d'une ressource

### Webhooks (à implémenter)
```http
POST /api/documents/resources/webhooks/resource-created
{
    "resource_id": "uuid",
    "tenant_id": "uuid",
    "event": "resource.created"
}
```

## 📊 Monitoring

### Métriques à surveiller
- Nombre d'espaces GED créés
- Taux de succès des créations
- Temps de réponse des API
- Erreurs de communication inter-services

### Logs importants
```python
logger.info(f"Espace GED créé pour ressource {resource_id}")
logger.error(f"Erreur lors de la création: {str(e)}")
logger.warning(f"Ressource non trouvée: {resource_id}")
```

## 🎯 Critères d'acceptation

- [x] Création automatique des sous-dossiers (Manuels, Factures, Certificats)
- [x] Isolation multi-tenant
- [x] Validation de propriété des ressources
- [x] Gestion d'erreurs robuste
- [x] API RESTful
- [x] Documentation complète
- [x] Tests automatisés
- [x] Intégration avec MinIO
- [x] Communication avec service Ressources

## 🔮 Évolutions futures

### Fonctionnalités à ajouter
- [ ] Webhooks pour synchronisation automatique
- [ ] Versioning des documents par ressource
- [ ] Recherche full-text dans les documents
- [ ] Notifications de nouveaux documents
- [ ] Interface utilisateur dédiée
- [ ] Export/import de structures GED
- [ ] Gestion des permissions granulaires
- [ ] Audit trail des modifications

---

**Auteur** : Équipe GED  
**Date** : 2024  
**Version** : 1.0  
**Statut** : ✅ Implémenté et testé 