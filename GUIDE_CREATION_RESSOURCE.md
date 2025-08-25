# Guide de création de ressources matérielles pour les tests

## 🎯 Objectif
Créer des ressources matérielles de test pour valider l'user story US11-03 (création d'espace GED).

## 🚀 Étapes rapides

### Option 1 : Créer une nouvelle ressource de test
```bash
cd Services/service_GED
python create_test_resource.py
```

### Option 2 : Utiliser une ressource existante
```bash
cd Services/service_GED
python use_existing_resource.py
```

## 📋 Ce que font ces scripts

### `create_test_resource.py`
1. ✅ Crée une catégorie d'équipement "Équipement de Test"
2. ✅ Crée un équipement "Excavatrice Test US11-03"
3. ✅ Teste la vérification du tenant
4. ✅ Sauvegarde les données dans `test_resource_data.json`

### `use_existing_resource.py`
1. ✅ Vérifie s'il y a des données de test sauvegardées
2. ✅ Liste les ressources existantes
3. ✅ Met à jour automatiquement le script de test

## 🔧 Configuration

### URL du service des ressources
Modifiez la variable `RESSOURCE_SERVICE_URL` dans les scripts selon votre configuration :

```python
# Si le service tourne sur le port 8000
RESSOURCE_SERVICE_URL = "http://localhost:8000"

# Si le service tourne sur un autre port
RESSOURCE_SERVICE_URL = "http://localhost:8001"
```

## 📊 Structure des données créées

### Catégorie d'équipement
```json
{
  "name": "Équipement de Test",
  "description": "Catégorie pour les tests de l'user story US11-03"
}
```

### Équipement (ressource matérielle)
```json
{
  "name": "Excavatrice Test US11-03",
  "category": "ID_DE_LA_CATEGORIE",
  "serial_number": "SN-XXXXXXXX",
  "description": "Équipement de test pour l'user story US11-03",
  "is_available": true
}
```

## 🧪 Utilisation pour les tests

Une fois la ressource créée, vous pouvez l'utiliser dans vos tests :

```python
# Dans vos scripts de test
RESOURCE_ID = "ID_DE_LA_RESSOURCE_CREE"
TENANT_ID = "ID_DU_TENANT_GENERE"

# Test de création d'espace GED
response = requests.post(
    "http://localhost:8007/api/documents/resources/spaces/",
    json={"resource_id": RESOURCE_ID},
    headers={"X-Tenant-ID": TENANT_ID}
)
```

## 🔍 Vérification

### Vérifier que la ressource existe
```bash
curl http://localhost:8005/api/v1/materials/equipments/ID_DE_LA_RESSOURCE/
```

### Vérifier la vérification du tenant
```bash
curl http://localhost:8005/api/v1/materials/api/resources/ID_DE_LA_RESSOURCE/check-tenant \
  -H "X-Tenant-ID: ID_DU_TENANT"
```

## 🛠️ Dépannage

### Erreur de connexion
- Vérifiez que le service des ressources est démarré
- Vérifiez l'URL dans la configuration
- Vérifiez que le port est correct

### Erreur 404
- La ressource n'existe pas
- Utilisez `use_existing_resource.py` pour voir les ressources disponibles

### Erreur de création
- Vérifiez que la base de données est accessible
- Vérifiez les permissions du service

## 📁 Fichiers générés

- `test_resource_data.json` : Données de la ressource créée
- `available_resources.json` : Liste des ressources existantes
- `test_standalone.py` : Script de test mis à jour automatiquement 