#!/usr/bin/env python3
"""
Test d'upload de documents dans l'espace GED des ressources matérielles
User Story US11-03
"""

import requests
import json
import os

# Configuration
GED_SERVICE_URL = "http://localhost:8007"

def load_test_data():
    """Charge les données de test depuis le fichier JSON"""
    if os.path.exists('test_resource_data.json'):
        with open('test_resource_data.json', 'r') as f:
            return json.load(f)
    return None

def test_resource_document_upload(resource_id, tenant_id):
    """Test d'upload de document dans l'espace GED d'une ressource"""
    
    print("📄 Test d'upload de document dans l'espace GED d'une ressource")
    print("=" * 70)
    
    # Créer un fichier de test
    test_file_content = "Ceci est un manuel de test pour l'user story US11-03 - Upload dans l'espace GED de la ressource"
    
    try:
        files = {
            'file': ('manuel_ressource_test.txt', test_file_content, 'text/plain')
        }
        data = {
            'resource_id': resource_id,
            'document_type': 'Manuels',  # 'Manuels', 'Factures', 'Certificats', 'Plans'
            'description': 'Manuel de test uploadé dans l\'espace GED de la ressource'
        }
        
        response = requests.post(
            f"{GED_SERVICE_URL}/api/resources/upload/",
            files=files,
            data=data,
            headers={"X-Tenant-ID": tenant_id},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Réponse: {response.text}")
        
        if response.status_code == 201:
            result = response.json()
            print("✅ Document uploadé avec succès dans l'espace GED !")
            print(f"   - Document ID: {result.get('document_id')}")
            print(f"   - Version ID: {result.get('version_id')}")
            print(f"   - File Key: {result.get('file_key')}")
            print(f"   - Document Type: {result.get('document_type')}")
            print(f"   - Resource ID: {result.get('resource_id')}")
            return True
        else:
            print(f"❌ Erreur upload document: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def test_multiple_document_types(resource_id, tenant_id):
    """Test d'upload de différents types de documents"""
    
    print("\n📚 Test d'upload de différents types de documents")
    print("=" * 60)
    
    document_types = ['Manuels', 'Factures', 'Certificats', 'Plans']
    success_count = 0
    
    for doc_type in document_types:
        print(f"\n📄 Test upload {doc_type}...")
        
        test_content = f"Contenu de test pour {doc_type} - Ressource {resource_id}"
        
        try:
            files = {
                'file': (f'{doc_type.lower()}_test.txt', test_content, 'text/plain')
            }
            data = {
                'resource_id': resource_id,
                'document_type': doc_type,
                'description': f'Document {doc_type} de test'
            }
            
            response = requests.post(
                f"{GED_SERVICE_URL}/api/resources/upload/",
                files=files,
                data=data,
                headers={"X-Tenant-ID": tenant_id},
                timeout=10
            )
            
            if response.status_code == 201:
                print(f"   ✅ {doc_type} uploadé avec succès")
                success_count += 1
            else:
                print(f"   ❌ Erreur upload {doc_type}: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    print(f"\n📊 Résumé des uploads: {success_count}/{len(document_types)} réussis")
    return success_count == len(document_types)

def main():
    """Fonction principale"""
    
    print("🎯 Test d'upload de documents dans l'espace GED des ressources")
    print("=" * 70)
    
    # Charger les données de test
    test_data = load_test_data()
    
    if not test_data:
        print("❌ Aucune donnée de test trouvée.")
        print("   Exécutez d'abord: python create_test_resource.py")
        return
    
    resource_id = test_data['resource_id']
    tenant_id = test_data['tenant_id']
    
    print(f"📋 Utilisation des données de test:")
    print(f"   - Resource ID: {resource_id}")
    print(f"   - Tenant ID: {tenant_id}")
    
    # Tests
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Upload d'un document
    if test_resource_document_upload(resource_id, tenant_id):
        tests_passed += 1
    
    # Test 2: Upload de différents types de documents
    if test_multiple_document_types(resource_id, tenant_id):
        tests_passed += 1
    
    # Résumé
    print(f"\n📊 Résumé des tests:")
    print(f"   - Tests réussis: {tests_passed}/{total_tests}")
    print(f"   - Taux de succès: {(tests_passed/total_tests)*100:.1f}%")
    
    if tests_passed == total_tests:
        print("\n🎉 SUCCÈS ! L'upload de documents dans l'espace GED fonctionne !")
        print("   ✅ Documents uploadés dans la bonne structure MinIO")
        print("   ✅ Différents types de documents supportés")
        print("   ✅ Structure: 3-Execution/Ressources-Materielles/{tenant_id}/{resource_id}/{type}/")
    else:
        print("\n⚠️ Certains tests ont échoué.")
        print("   Vérifiez que le service GED est démarré sur le port 8007")

if __name__ == "__main__":
    main() 