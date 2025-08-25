#!/usr/bin/env python3
"""
Script pour démarrer le service GED de manière sécurisée
"""

import os
import sys
import subprocess
import time
import requests

def check_ged_service():
    """Vérifie si le service GED est déjà démarré"""
    try:
        response = requests.get("http://localhost:8007/api/documents/", timeout=2)
        return response.status_code < 500
    except:
        return False

def start_ged_service():
    """Démarre le service GED"""
    print("🚀 Démarrage du service GED...")
    
    # Vérifier si le service est déjà démarré
    if check_ged_service():
        print("✅ Service GED déjà démarré sur le port 8007")
        return True
    
    # Changer vers le répertoire du service GED
    ged_dir = os.path.join(os.path.dirname(__file__))
    os.chdir(ged_dir)
    
    try:
        # Démarrer le service
        print("📁 Répertoire:", ged_dir)
        print("🔧 Démarrage du service GED sur le port 8007...")
        
        # Utiliser subprocess pour démarrer le service dans un nouveau processus
        process = subprocess.Popen([
            sys.executable, "manage.py", "runserver", "8007"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Attendre un peu pour que le service démarre
        time.sleep(5)
        
        # Vérifier si le service est maintenant accessible
        if check_ged_service():
            print("✅ Service GED démarré avec succès!")
            print("🌐 URL: http://localhost:8007")
            return True
        else:
            print("❌ Échec du démarrage du service GED")
            print("💡 Vérifiez les logs pour plus de détails")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors du démarrage: {str(e)}")
        return False

def main():
    """Fonction principale"""
    print("🎯 Démarrage du service GED")
    print("=" * 40)
    
    success = start_ged_service()
    
    if success:
        print("\n✅ Service GED prêt!")
        print("💡 Vous pouvez maintenant lancer les tests:")
        print("   cd Services/crm-service")
        print("   python test_tier_ged_bypass.py")
    else:
        print("\n❌ Impossible de démarrer le service GED")
        print("💡 Vérifiez que:")
        print("   1. Vous êtes dans l'environnement virtuel correct")
        print("   2. Les dépendances sont installées")
        print("   3. La base de données est configurée")
        print("   4. Aucun autre processus n'utilise le port 8007")

if __name__ == "__main__":
    main()




