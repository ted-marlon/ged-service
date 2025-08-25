#!/usr/bin/env python3
"""
Exemple d'utilisation de l'API GED pour les ressources matérielles
User Story US11-03
"""

import requests
import uuid
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000/api/documents"
TENANT_ID = str(uuid.uuid4())  # En production, ceci viendrait de l'authentification

def create_resource_ged_space(resource_id):
    """
    Crée un espace GED pour une ressource matérielle
    """
    print(f"🏗️  Création d'espace GED pour ressource: {resource_id}")
    
    url = f"{BASE_URL}/resources/spaces/"
    headers = {
        "Content-Type": "application/json",
        "X-Tenant-ID": TENANT_ID
    }
    data = {
        "resource_id": resource_id
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 201:
            result = response.json()
            print("✅ Espace GED créé avec succès!")
            print(f"📁 Dossiers créés: {len(result['folders_created'])}")
            for folder in result['folders_created']:
                print(f"   - {folder}")
            return True
        elif response.status_code == 200:
            print("⚠️  Un espace GED existe déjà pour cette ressource")
            return True
        else:
            print(f"❌ Erreur: {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter au serveur")
        return False
    except Exception as e:
        print(f"❌ Erreur inattendue: {str(e)}")
        return False

def upload_document_to_resource(resource_id, document_type, file_path, document_name):
    """
    Upload un document et le lie à une ressource
    """
    print(f"📄 Upload du document: {document_name}")
    
    # 1. Créer le document
    url = f"{BASE_URL}/documents/create-with-initial-version/"
    headers = {
        "X-Tenant-ID": TENANT_ID
    }
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {
            'name': document_name,
            'description': f'Document {document_type} pour ressource {resource_id}',
            'folder': 'execution'
        }
        
        try:
            response = requests.post(url, data=data, files=files, headers=headers)
            
            if response.status_code == 201:
                document_data = response.json()
                document_id = document_data['id']
                print(f"✅ Document créé avec ID: {document_id}")
                
                # 2. Lier le document à la ressource
                return link_document_to_resource(document_id, resource_id, document_type)
            else:
                print(f"❌ Erreur création document: {response.status_code}")
                print(f"   {response.text}")
                return False
                
        except FileNotFoundError:
            print(f"❌ Fichier non trouvé: {file_path}")
            return False
        except Exception as e:
            print(f"❌ Erreur upload: {str(e)}")
            return False

def link_document_to_resource(document_id, resource_id, document_type):
    """
    Lie un document existant à une ressource
    """
    print(f"🔗 Liaison document {document_id} à ressource {resource_id}")
    
    url = f"{BASE_URL}/resources/links/"
    headers = {
        "Content-Type": "application/json",
        "X-Tenant-ID": TENANT_ID
    }
    data = {
        "document_id": document_id,
        "resource_id": resource_id,
        "document_type": document_type
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 201:
            print("✅ Document lié avec succès!")
            return True
        else:
            print(f"❌ Erreur liaison: {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur liaison: {str(e)}")
        return False

def list_resource_documents(resource_id):
    """
    Liste tous les documents liés à une ressource
    """
    print(f"📋 Documents liés à la ressource: {resource_id}")
    
    url = f"{BASE_URL}/resources/links/"
    headers = {
        "X-Tenant-ID": TENANT_ID
    }
    params = {
        "resource_id": resource_id
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            links = response.json()
            print(f"📄 {len(links)} document(s) trouvé(s):")
            
            for link in links:
                print(f"   - {link['document_name']} ({link['document_type']})")
                print(f"     ID: {link['document']}")
            
            return links
        else:
            print(f"❌ Erreur récupération: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ Erreur récupération: {str(e)}")
        return []

def create_sample_files():
    """
    Crée des fichiers d'exemple pour les tests
    """
    import os
    
    sample_files = {
        "manuel_exemple.pdf": "Manuel d'utilisation de la pelle mécanique",
        "facture_achat.pdf": "Facture d'achat - Pelle mécanique CAT 320",
        "certificat_conformite.pdf": "Certificat de conformité CE",
        "plan_technique.pdf": "Plan technique et schémas électriques"
    }
    
    os.makedirs("temp_files", exist_ok=True)
    
    for filename, content in sample_files.items():
        filepath = f"temp_files/{filename}"
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"📄 Fichier créé: {filepath}")
    
    return "temp_files"

def cleanup_sample_files():
    """
    Nettoie les fichiers d'exemple
    """
    import shutil
    import os
    
    if os.path.exists("temp_files"):
        shutil.rmtree("temp_files")
        print("🧹 Fichiers d'exemple supprimés")

def main():
    """
    Exemple complet d'utilisation
    """
    print("🚀 Exemple d'utilisation US11-03 - GED pour ressources matérielles")
    print("=" * 70)
    print(f"📋 Tenant ID: {TENANT_ID}")
    
    # ID de ressource d'exemple
    resource_id = str(uuid.uuid4())
    print(f"🔧 Resource ID: {resource_id}")
    
    # 1. Créer l'espace GED
    print("\n" + "="*50)
    if not create_resource_ged_space(resource_id):
        print("❌ Impossible de créer l'espace GED. Arrêt.")
        return
    
    # 2. Créer des fichiers d'exemple
    print("\n" + "="*50)
    print("📄 Création de fichiers d'exemple...")
    temp_dir = create_sample_files()
    
    # 3. Upload et liaison de documents
    print("\n" + "="*50)
    documents_to_upload = [
        ("temp_files/manuel_exemple.pdf", "MANUEL", "Manuel d'utilisation"),
        ("temp_files/facture_achat.pdf", "FACTURE", "Facture d'achat"),
        ("temp_files/certificat_conformite.pdf", "CERTIFICAT", "Certificat de conformité"),
        ("temp_files/plan_technique.pdf", "PLAN", "Plan technique")
    ]
    
    for file_path, doc_type, doc_name in documents_to_upload:
        upload_document_to_resource(resource_id, doc_type, file_path, doc_name)
        print()
    
    # 4. Lister les documents
    print("\n" + "="*50)
    list_resource_documents(resource_id)
    
    # 5. Nettoyage
    print("\n" + "="*50)
    cleanup_sample_files()
    
    print("\n🎉 Exemple terminé avec succès!")
    print("\n📝 Résumé:")
    print(f"   • Espace GED créé pour ressource: {resource_id}")
    print(f"   • 4 documents uploadés et liés")
    print(f"   • Structure MinIO: 3-Execution/Ressources-Materielles/{TENANT_ID}/{resource_id}/")
    print(f"   • Sous-dossiers: Manuels/, Factures/, Certificats/, Plans/")

if __name__ == "__main__":
    main() 