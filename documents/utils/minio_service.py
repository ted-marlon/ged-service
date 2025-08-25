from minio import Minio
from django.conf import settings
import io
import logging
from typing import Dict, List
from uuid import UUID

logger = logging.getLogger(__name__)

class MinioDocumentService:
    """
    Service étendu pour la gestion des documents avec :
    - Support multi-tenant
    - Intégration avec la structure existante
    - Gestion des ressources matérielles
    """
    
    MAIN_FOLDERS = {
        'marche_commercial': '1-Marche-Commercial',
        'etudes_preparation': '2-Etudes-Preparation',
        'execution': '3-Execution',
        'reception_cloture': '4-Reception-Cloture',
        'transverses': '5-Transverses'
    }
    
    RESOURCE_SUBFOLDERS = ['Manuels', 'Factures', 'Certificats', 'Plans']
    # Sous-dossiers pour les tiers (CRM)
    TIER_SUBFOLDERS = ['Contrats', 'Assurances', 'Kbis']
    # Sous-dossiers pour les chantiers
    CHANTIER_SUBFOLDERS = ['Plans', 'Photos', 'Rapports']
    
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_USE_SSL
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME
        self._ensure_bucket_and_folders()
    def ensure_bucket_exists(self):
        """Méthode publique pour vérifier le bucket"""
        return self._ensure_bucket_and_folders()
    def _ensure_bucket_and_folders(self):
        """Vérifie et initialise la structure de base"""
        if not self.client.bucket_exists(self.bucket_name):
            self.client.make_bucket(self.bucket_name)
            logger.info(f"Bucket créé: {self.bucket_name}")
        
        for folder_path in self.MAIN_FOLDERS.values():
            self._create_folder(folder_path + '/')

    def create_resource_structure(self, tenant_id: str, resource_id: str, main_folder: str = 'execution') -> Dict[str, List[str]]:
        """
        Crée la structure GED pour une ressource matérielle avec :
        - Isolation par tenant
        - Intégration dans la structure existante
        - Sous-dossiers standardisés
        
        Format du chemin :
        {dossier_principal}/Ressources-Materielles/{tenant_id}/{resource_id}/{sous_dossiers}
        """
        self._validate_inputs(tenant_id, resource_id, main_folder)
        
        base_path = (
            f"{self.MAIN_FOLDERS[main_folder]}/"
            f"Ressources-Materielles/"
            f"{tenant_id}/"
            f"{resource_id}/"
        )
        
        created_paths = []
        for subfolder in self.RESOURCE_SUBFOLDERS:
            folder_path = f"{base_path}{subfolder}/"
            self._create_folder(folder_path)
            created_paths.append(folder_path)
        
        logger.info(f"Structure créée pour ressource {resource_id} (tenant: {tenant_id})")
        return {
            'tenant_id': tenant_id,
            'resource_id': resource_id,
            'main_folder': main_folder,
            'paths': created_paths
        }

    def _validate_inputs(self, tenant_id: str, resource_id: str, main_folder: str):
        """Validation des paramètres d'entrée"""
        try:
            UUID(tenant_id)  # Validation du format UUID
            UUID(resource_id)
        except ValueError:
            raise ValueError("tenant_id et resource_id doivent être des UUID valides")
            
        if main_folder not in self.MAIN_FOLDERS:
            raise ValueError(
                f"Dossier principal invalide. Options valides: {list(self.MAIN_FOLDERS.keys())}"
            )

    def _create_folder(self, path: str):
        """Création atomique d'un dossier dans MinIO"""
        try:
            self.client.put_object(
                bucket_name=self.bucket_name,
                object_name=path,
                data=io.BytesIO(b''),
                length=0,
                content_type='application/x-directory'
            )
            logger.debug(f"Dossier MinIO créé: {path}")
        except Exception as e:
            logger.error(f"Erreur création dossier {path}: {str(e)}")
            raise RuntimeError(f"Échec création dossier MinIO: {path}")

    def get_resource_base_path(self, tenant_id: str, resource_id: str, main_folder: str = 'execution') -> str:
        """Retourne le chemin de base pour une ressource"""
        return (
            f"{self.MAIN_FOLDERS[main_folder]}/"
            f"Ressources-Materielles/"
            f"{tenant_id}/"
            f"{resource_id}/"
        )

    # ----------------------------
    #        Tiers (CRM)
    # ----------------------------
    def _validate_tier_inputs(self, tenant_id: str, tier_id: str, main_folder: str):
        """Validation des paramètres d'entrée pour les tiers"""
        try:
            UUID(tenant_id)
            UUID(tier_id)
        except ValueError:
            raise ValueError("tenant_id et tier_id doivent être des UUID valides")

        if main_folder not in self.MAIN_FOLDERS:
            raise ValueError(
                f"Dossier principal invalide. Options valides: {list(self.MAIN_FOLDERS.keys())}"
            )

    def get_tier_base_path(self, tenant_id: str, tier_id: str, main_folder: str = 'marche_commercial') -> str:
        """Retourne le chemin de base pour un tier (CRM)"""
        return (
            f"{self.MAIN_FOLDERS[main_folder]}/"
            f"Tiers/"
            f"{tenant_id}/"
            f"{tier_id}/"
        )

    def create_tier_structure(self, tenant_id: str, tier_id: str, main_folder: str = 'marche_commercial') -> Dict[str, List[str]]:
        """
        Crée la structure GED pour un tier (client, fournisseur, sous-traitant) avec :
        - Isolation par tenant
        - Intégration dans la structure existante
        - Sous-dossiers standardisés (Contrats, Assurances, Kbis)

        Format du chemin :
        {dossier_principal}/Tiers/{tenant_id}/{tier_id}/{sous_dossiers}
        """
        self._validate_tier_inputs(tenant_id, tier_id, main_folder)

        base_path = self.get_tier_base_path(tenant_id=tenant_id, tier_id=tier_id, main_folder=main_folder)

        created_paths = []
        for subfolder in self.TIER_SUBFOLDERS:
            folder_path = f"{base_path}{subfolder}/"
            self._create_folder(folder_path)
            created_paths.append(folder_path)

        logger.info(f"Structure créée pour tier {tier_id} (tenant: {tenant_id})")
        return {
            'tenant_id': tenant_id,
            'tier_id': tier_id,
            'main_folder': main_folder,
            'paths': created_paths,
        }

    # ----------------------------
    #        Chantiers
    # ----------------------------
    def _validate_chantier_inputs(self, tenant_id: str, chantier_id: str, main_folder: str):
        """Validation des paramètres d'entrée pour les chantiers"""
        try:
            UUID(tenant_id)
            UUID(chantier_id)
        except ValueError:
            raise ValueError("tenant_id et chantier_id doivent être des UUID valides")

        if main_folder not in self.MAIN_FOLDERS:
            raise ValueError(
                f"Dossier principal invalide. Options valides: {list(self.MAIN_FOLDERS.keys())}"
            )

    def get_chantier_base_path(self, tenant_id: str, chantier_id: str, main_folder: str = 'execution') -> str:
        """Retourne le chemin de base pour un chantier"""
        return (
            f"{self.MAIN_FOLDERS[main_folder]}/"
            f"Chantiers/"
            f"{tenant_id}/"
            f"{chantier_id}/"
        )

    def create_chantier_structure(self, tenant_id: str, chantier_id: str, main_folder: str = 'execution') -> Dict[str, List[str]]:
        """
        Crée la structure GED pour un chantier avec :
        - Isolation par tenant
        - Intégration dans la structure existante
        - Sous-dossiers standardisés (Plans, Photos, Rapports, etc.)

        Format du chemin :
        {dossier_principal}/Chantiers/{tenant_id}/{chantier_id}/{sous_dossiers}
        """
        self._validate_chantier_inputs(tenant_id, chantier_id, main_folder)

        base_path = self.get_chantier_base_path(tenant_id=tenant_id, chantier_id=chantier_id, main_folder=main_folder)

        created_paths = []
        for subfolder in self.CHANTIER_SUBFOLDERS:
            folder_path = f"{base_path}{subfolder}/"
            self._create_folder(folder_path)
            created_paths.append(folder_path)

        logger.info(f"Structure créée pour chantier {chantier_id} (tenant: {tenant_id})")
        return {
            'tenant_id': tenant_id,
            'chantier_id': chantier_id,
            'main_folder': main_folder,
            'paths': created_paths,
        }
    def initialize_main_folders(self):
        """Initialise les dossiers principaux dans MinIO"""
        try:
            for folder_path in self.MAIN_FOLDERS.values():
                self._create_folder(folder_path + '/')
            logger.info("Dossiers principaux initialisés avec succès")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation des dossiers : {str(e)}")
            return False

# documents/utils/minio_service.py
def init_resource_folders(resource_id, tenant_id):
    """Initialise les dossiers pour une nouvelle ressource"""
    service = MinioDocumentService()
    return service.create_resource_structure(tenant_id, resource_id)


def init_tier_folders(tier_id, tenant_id):
    """Initialise les dossiers pour un nouveau tier (CRM)"""
    service = MinioDocumentService()
    return service.create_tier_structure(tenant_id=tenant_id, tier_id=tier_id)


def init_chantier_folders(chantier_id, tenant_id):
    """Initialise les dossiers pour un nouveau chantier"""
    service = MinioDocumentService()
    return service.create_chantier_structure(tenant_id=tenant_id, chantier_id=chantier_id)
