# documents/clients/ressource_client.py
import requests
from django.conf import settings
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class RessourceClient:
    """Client pour communiquer avec le service des ressources matérielles"""
    
    @staticmethod
    def check_tenant(resource_id: str, tenant_id: str) -> bool:
        """
        Vérifie qu'une ressource appartient bien au tenant spécifié
        
        Args:
            resource_id: UUID de la ressource
            tenant_id: UUID du tenant
            
        Returns:
            bool: True si la ressource appartient au tenant, False sinon
        """
        try:
            if not hasattr(settings, 'RESSOURCES_SERVICE_URL'):
                logger.error("Configuration manquante : RESSOURCES_SERVICE_URL")
                return False

            response = requests.get(
                f"{settings.RESSOURCES_SERVICE_URL}/api/v1/materials/api/resources/{resource_id}/check-tenant",
                headers={
                    "X-Tenant-ID": str(tenant_id),
                    "Authorization": f"Bearer {getattr(settings, 'RESSOURCES_SERVICE_TOKEN', '')}"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Vérification tenant réussie pour ressource {resource_id}")
                return True
            else:
                logger.warning(f"Vérification tenant échouée pour ressource {resource_id}: {response.status_code}")
                return False
                
        except requests.exceptions.Timeout:
            logger.error(f"Timeout lors de la vérification tenant pour ressource {resource_id}")
            return False
        except requests.exceptions.ConnectionError:
            logger.error(f"Erreur de connexion au service des ressources")
            return False
        except Exception as e:
            logger.error(f"Erreur de vérification tenant: {str(e)}")
            return False
    
    @staticmethod
    def get_resource_details(resource_id: str, tenant_id: str) -> Optional[Dict[str, Any]]:
        """
        Récupère les détails d'une ressource matérielle
        
        Args:
            resource_id: UUID de la ressource
            tenant_id: UUID du tenant
            
        Returns:
            Dict avec les détails de la ressource ou None si erreur
        """
        try:
            if not hasattr(settings, 'RESSOURCES_SERVICE_URL'):
                logger.error("Configuration manquante : RESSOURCES_SERVICE_URL")
                return None

            response = requests.get(
                f"{settings.RESSOURCES_SERVICE_URL}/api/v1/materials/equipments/{resource_id}/",
                headers={
                    "X-Tenant-ID": str(tenant_id),
                    "Authorization": f"Bearer {getattr(settings, 'RESSOURCES_SERVICE_TOKEN', '')}"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Impossible de récupérer les détails de la ressource {resource_id}: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des détails de la ressource: {str(e)}")
            return None