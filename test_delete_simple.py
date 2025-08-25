#!/usr/bin/env python3
"""
Test simple de suppression de document
"""

import requests

# Configuration
GED_SERVICE_URL = "http://localhost:8007"
TEST_TENANT_ID = "9faf1f3d-a7fd-41fe-abd8-259432d20ffc"

def test_delete():
    """Test de suppression"""
    document_id = 19
    version_id = 18  # Version ID correct pour le document 19
    
    url = f"{GED_SERVICE_URL}/api/documents/{document_id}/versions/{version_id}/delete/"
    headers = {
        "X-Tenant-ID": TEST_TENANT_ID
    }
    
    print(f"🌐 URL: {url}")
    print(f"🔑 Headers: {headers}")
    print(f"📄 Suppression du document {document_id}, version ID {version_id}")
    
    try:
        response = requests.delete(url, headers=headers)
        print(f"📊 Status: {response.status_code}")
        print(f"📝 Response: {response.text}")
        
        if response.status_code == 204:
            print("✅ Suppression réussie!")
        else:
            print(f"❌ Erreur {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    test_delete()
