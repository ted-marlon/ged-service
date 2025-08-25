#!/usr/bin/env python3
"""
Script pour créer une ressource matérielle de test via l'API du service des ressources
"""

import requests
import uuid
import json
from datetime import datetime

# Configuration
RESSOURCE_SERVICE_URL = "http://localhost:8005"  # Ajustez selon votre configuration
TENANT_ID = str(uuid.uuid4())

def create_test_resource():
    """Crée une ressource matérielle de test"""
    
    print("🏗️ Création d'une ressource matérielle de test")
    print("=" * 50)
    
    # 1. D'abord, créer une catégorie d'équipement
    print("1️⃣ Création d'une catégorie d'équipement...")
    
    category_data = {
        "name": "Équipement de Test",
        "description": "Catégorie pour les tests de l'user story US11-03"
    }
    
    try:
        response = requests.post(
            f"{RESSOURCE_SERVICE_URL}/api/v1/materials/categories/",
            json=category_data,
            headers={
                "Content-Type": "application/json",
                "X-Tenant-ID": TENANT_ID
            },
            timeout=10
        )
        
        if response.status_code == 201:
            category = response.json()
            category_id = category['id']
            print(f"✅ Catégorie créée: {category['name']} (ID: {category_id})")
        else:
            print(f"❌ Erreur création catégorie: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return None
    
    # 2. Créer l'équipement (ressource matérielle)
    print("2️⃣ Création de l'équipement...")
    
    equipment_data = {
        "name": "Excavatrice Test US11-03",
        "category": category_id,
        "serial_number": f"SN-{uuid.uuid4().hex[:8].upper()}",
        "description": "Équipement de test pour l'user story US11-03 - Création d'espace GED",
        "is_available": True
    }
    
    try:
        response = requests.post(
            f"{RESSOURCE_SERVICE_URL}/api/v1/materials/equipments/",
            json=equipment_data,
            headers={
                "Content-Type": "application/json",
                "X-Tenant-ID": TENANT_ID
            },
            timeout=10
        )
        
        if response.status_code == 201:
            equipment = response.json()
            equipment_id = equipment['id']
            print(f"✅ Équipement créé: {equipment['name']}")
            print(f"   - ID: {equipment_id}")
            print(f"   - Numéro de série: {equipment['serial_number']}")
            print(f"   - Catégorie: {equipment['category_name']}")
            
            return equipment_id
            
        else:
            print(f"❌ Erreur création équipement: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return None

def test_tenant_check(resource_id):
    """Test de vérification du tenant pour la ressource créée"""
    
    print("3️⃣ Test de vérification du tenant...")
    
    try:
        response = requests.get(
            f"{RESSOURCE_SERVICE_URL}/api/v1/materials/api/resources/{resource_id}/check-tenant",
            headers={"X-Tenant-ID": TENANT_ID},
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Vérification tenant: Succès")
            return True
        else:
            print(f"❌ Vérification tenant échouée: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def main():
    """Fonction principale"""
    
    print("🚀 Script de création de ressource matérielle de test")
    print("=" * 60)
    
    # Créer la ressource
    resource_id = create_test_resource()
    
    if resource_id:
        print(f"\n📋 Résumé:")
        print(f"   - ID de la ressource: {resource_id}")
        print(f"   - Tenant ID: {TENANT_ID}")
        
        # Tester la vérification du tenant
        test_tenant_check(resource_id)
        
        print(f"\n💡 Utilisez cet ID pour vos tests:")
        print(f"   RESOURCE_ID = '{resource_id}'")
        print(f"   TENANT_ID = '{TENANT_ID}'")
        
        # Sauvegarder dans un fichier pour réutilisation
        with open('test_resource_data.json', 'w') as f:
            json.dump({
                'resource_id': resource_id,
                'tenant_id': TENANT_ID,
                'created_at': datetime.now().isoformat()
            }, f, indent=2)
        
        print(f"\n💾 Données sauvegardées dans 'test_resource_data.json'")
        
    else:
        print("❌ Échec de la création de la ressource")

if __name__ == "__main__":
    main() 