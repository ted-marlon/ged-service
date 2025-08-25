# ged/middleware.py
from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin
import logging
import uuid

logger = logging.getLogger(__name__)

class GEDTenantMiddleware(MiddlewareMixin):
    """Middleware simplifié pour le service GED basé sur les headers"""
    
    def process_request(self, request):
        # Routes exemptées
        if request.path in ['/health/', '/admin/', '/api/schema/']:
            return None
            
        # Récupération du tenant_id depuis les headers
        tenant_id = request.META.get('HTTP_X_TENANT_ID')
        
        if not tenant_id:
            logger.error("Header X-Tenant-ID manquant")
            return HttpResponse(
                "Tenant ID requis dans les headers",
                status=400,
                content_type="application/json"
            )
        
        # Validation du format UUID
        try:
            request.tenant_id = str(uuid.UUID(tenant_id))
        except ValueError:
            logger.error(f"Format de Tenant ID invalide: {tenant_id}")
            return HttpResponse(
                "Format UUID invalide pour Tenant ID",
                status=400,
                content_type="application/json"
            )
        
        return None