#!/usr/bin/env python3
"""
Script pour vérifier les documents existants dans la base de données
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from documents.models import Document, DocumentVersion, ResourceDocumentLink, TierDocumentLink

def check_documents():
    """Vérifier les documents existants"""
    print("📋 Vérification des documents dans la base de données")
    print("=" * 60)
    
    # Lister tous les documents
    documents = Document.objects.all().order_by('id')
    print(f"📄 Total documents: {documents.count()}")
    
    for doc in documents:
        print(f"\n📄 Document ID: {doc.id}")
        print(f"   Nom: {doc.name}")
        print(f"   Dossier: {doc.folder}")
        print(f"   Créé le: {doc.created_at}")
        
        # Versions du document
        versions = doc.versions.all().order_by('version_number')
        print(f"   Versions ({versions.count()}):")
        for version in versions:
            print(f"     - Version {version.version_number} (ID: {version.id}) - {version.file_key}")
        
        # Liens avec les ressources
        resource_links = doc.resource_links.all()
        if resource_links.exists():
            print(f"   Liens ressources ({resource_links.count()}):")
            for link in resource_links:
                print(f"     - Resource ID: {link.resource_id}, Type: {link.document_type}, Tenant: {link.tenant_id}")
        
        # Liens avec les tiers
        tier_links = doc.tier_links.all()
        if tier_links.exists():
            print(f"   Liens tiers ({tier_links.count()}):")
            for link in tier_links:
                print(f"     - Tier ID: {link.tier_id}, Type: {link.document_type}, Tenant: {link.tenant_id}")

def check_tenant_documents(tenant_id):
    """Vérifier les documents d'un tenant spécifique"""
    print(f"\n🔍 Documents pour le tenant: {tenant_id}")
    print("=" * 60)
    
    # Documents liés aux ressources
    resource_links = ResourceDocumentLink.objects.filter(tenant_id=tenant_id)
    print(f"📋 Liens ressources pour ce tenant: {resource_links.count()}")
    
    for link in resource_links:
        doc = link.document
        print(f"   - Document {doc.id}: {doc.name} (Resource: {link.resource_id}, Type: {link.document_type})")
    
    # Documents liés aux tiers
    tier_links = TierDocumentLink.objects.filter(tenant_id=tenant_id)
    print(f"📋 Liens tiers pour ce tenant: {tier_links.count()}")
    
    for link in tier_links:
        doc = link.document
        print(f"   - Document {doc.id}: {doc.name} (Tier: {link.tier_id}, Type: {link.document_type})")

if __name__ == "__main__":
    check_documents()
    
    # Vérifier pour le tenant de test
    test_tenant_id = "9faf1f3d-a7fd-41fe-abd8-259432d20ffc"
    check_tenant_documents(test_tenant_id)


