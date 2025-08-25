# documents/apps.py
from django.apps import AppConfig
import sys
import logging

logger = logging.getLogger(__name__)


class DocumentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'documents'
    verbose_name = "Gestion des documents"

    def ready(self):
        """Initialisation légère au démarrage de l'application.
        Évite toute opération réseau/IO pendant les commandes de management.
        """
        # Ne rien faire pendant les commandes de management sensibles
        management_cmds_to_skip = {
            'makemigrations', 'migrate', 'collectstatic', 'shell',
            'test', 'loaddata', 'dumpdata', 'createsuperuser'
        }
        if any(cmd in sys.argv for cmd in management_cmds_to_skip):
            logger.debug("DocumentsConfig.ready: skipping MinIO init during management command")
            return

        try:
            # Import paresseux pour éviter les importations circulaires au chargement
            from .utils.minio_service import MinioDocumentService

            service = MinioDocumentService()
            # Vérifications explicites, sans side-effects dans __init__
            service.ensure_bucket_exists()
            service.initialize_main_folders()
            logger.info("DocumentsConfig.ready: MinIO bucket and main folders ensured")
        except Exception as exc:
            # Ne jamais bloquer le démarrage si MinIO n'est pas disponible
            logger.warning(f"DocumentsConfig.ready: MinIO init skipped due to error: {exc}")