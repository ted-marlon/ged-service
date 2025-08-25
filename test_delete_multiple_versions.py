#!/usr/bin/env python3
"""
Test de suppression sur un document avec plusieurs versions
"""

import requests

# Configuration
GED_SERVICE_URL = "http://localhost:8007"
TEST_TENANT_ID = "9faf1f3d-a7fd-41fe-abd8-259432d20ffc"

def test_delete_multiple_versions():
    """Test de suppression sur document avec plusieurs versions"""
    print("🧪 Test de suppression sur document multi-versions")
    print("=" * 60)
    
    # Document 7 a 2 versions : ID 5 (v1) et ID 7 (v3)
    document_id = 7
    version_id = 5  # Version 1 du document 7
    
    url = f"{GED_SERVICE_URL}/api/documents/{document_id}/versions/{version_id}/delete/"
    headers = {
        "X-Tenant-ID": TEST_TENANT_ID
    }
    
    print(f"📄 Document: {document_id} (Contrat Fournisseur)")
    print(f"📄 Version à supprimer: {version_id} (Version 1)")
    print(f"🌐 URL: {url}")
    print(f"🔑 Headers: {headers}")
    
    try:
        response = requests.delete(url, headers=headers)
        print(f"📊 Status: {response.status_code}")
        print(f"📝 Response: {response.text}")
        
        if response.status_code == 204:
            print("✅ Suppression réussie!")
            print("💡 La version 3 reste disponible")
        elif response.status_code == 400:
            print("❌ Erreur 400 - Vérifiez les paramètres")
        elif response.status_code == 403:
            print("❌ Erreur 403 - Document n'appartient pas à votre tenant")
        else:
            print(f"❌ Erreur {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

def test_delete_document_entirely():
    """Test de suppression complète d'un document"""
    print("\n🧪 Test de suppression complète d'un document")
    print("=" * 60)
    
    # Document 19 (une seule version)
    document_id = 19
    
    url = f"{GED_SERVICE_URL}/api/documents/{document_id}/"
    headers = {
        "X-Tenant-ID": TEST_TENANT_ID
    }
    
    print(f"📄 Suppression complète du document: {document_id}")
    print(f"🌐 URL: {url}")
    
    try:
        response = requests.delete(url, headers=headers)
        print(f"📊 Status: {response.status_code}")
        print(f"📝 Response: {response.text}")
        
        if response.status_code == 204:
            print("✅ Suppression complète réussie!")
        else:
            print(f"❌ Erreur {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    # Test 1: Supprimer une version d'un document multi-versions
    test_delete_multiple_versions()
    
    # Test 2: Supprimer complètement un document
    test_delete_document_entirely()


