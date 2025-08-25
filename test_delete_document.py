#!/usr/bin/env python3
"""
Script de test pour la suppression de documents
"""

import requests
import json
import uuid

# Configuration
GED_SERVICE_URL = "http://localhost:8007"
TEST_TENANT_ID = "b4d05e47-5f58-42df-9908-992d167a20ea"  # Utilisez un tenant valide

def test_delete_document_version():
    """Test de suppression d'une version de document"""
    print("🧪 Test de suppression de document")
    print("=" * 50)
    
    # Document ID et Version ID à supprimer (à adapter selon vos données)
    document_id = 19
    version_id = 1
    
    print(f"📄 Tentative de suppression du document {document_id}, version {version_id}")
    
    # URL de suppression
    delete_url = f"{GED_SERVICE_URL}/api/documents/{document_id}/versions/{version_id}/delete/"
    
    # Headers avec X-Tenant-ID
    headers = {
        "X-Tenant-ID": TEST_TENANT_ID,
        "Content-Type": "application/json"
    }
    
    print(f"🌐 URL: {delete_url}")
    print(f"🔑 Headers: {headers}")
    
    try:
        # Requête DELETE
        response = requests.delete(delete_url, headers=headers, timeout=10)
        
        print(f"📊 Statut: {response.status_code}")
        print(f"📝 Réponse: {response.text}")
        
        if response.status_code == 204:
            print("✅ Suppression réussie!")
        elif response.status_code == 400:
            print("❌ Erreur 400 - Vérifiez les paramètres")
        elif response.status_code == 404:
            print("❌ Erreur 404 - Document ou version non trouvé")
        else:
            print(f"❌ Erreur {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter au service GED")
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")

def list_documents():
    """Lister les documents disponibles"""
    print("\n📋 Liste des documents disponibles")
    print("=" * 50)
    
    headers = {
        "X-Tenant-ID": TEST_TENANT_ID,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{GED_SERVICE_URL}/api/documents/", headers=headers, timeout=10)
        
        if response.status_code == 200:
            documents = response.json()
            print(f"✅ {len(documents)} document(s) trouvé(s):")
            for doc in documents:
                print(f"   - ID: {doc['id']}, Nom: {doc['name']}, Versions: {doc.get('versions_count', 'N/A')}")
        else:
            print(f"❌ Erreur {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")

def main():
    """Fonction principale"""
    print("🎯 Test de suppression de document GED")
    print("=" * 50)
    
    # Vérifier que le service GED est accessible
    try:
        response = requests.get(f"{GED_SERVICE_URL}/api/documents/", timeout=5)
        if response.status_code != 400:  # 400 est normal car pas de X-Tenant-ID
            print("❌ Service GED non accessible")
            return
    except:
        print("❌ Service GED non accessible")
        return
    
    print("✅ Service GED accessible")
    
    # Lister les documents
    list_documents()
    
    # Tester la suppression
    test_delete_document_version()

if __name__ == "__main__":
    main()


