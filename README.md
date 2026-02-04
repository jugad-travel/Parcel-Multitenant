# Parcel - Architecture Multi-Tenant SaaS E-commerce

Architecture complète et solide pour un SaaS e-commerce API-first avec recommandations de produits basées sur LLM et embeddings vectoriels.

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI avec Python 3.11
- **Base de données**: PostgreSQL avec Row-Level Security (RLS)
- **Base vectorielle**: Pinecone avec namespaces par tenant
- **LLM**: OpenAI pour génération de descriptions et scoring
- **Cache**: Redis pour optimiser les performances
- **Authentification**: JWT tenant-aware

### Frontend (Next.js)
- **Framework**: Next.js 14 avec TypeScript
- **State Management**: Zustand + React Query
- **Styling**: Tailwind CSS
- **UI Components**: Composants React modernes

## 🚀 Démarrage Rapide

### Prérequis
- Docker et Docker Compose
- Python 3.11+
- Node.js 18+
- Clés API: OpenAI, Pinecone

### 1. Configuration

```bash
# Cloner le projet
cd parcel-multitenant

# Backend - Configurer les variables d'environnement
cp backend/.env.example backend/.env
# Éditer backend/.env avec vos clés API

# Frontend - Installer les dépendances
cd frontend
npm install
```

### 2. Démarrer avec Docker Compose

```bash
# Depuis la racine du projet
docker-compose up -d

# L'API sera disponible sur http://localhost:8000
# Le frontend sur http://localhost:3000 (si configuré)
```

### 3. Initialiser la base de données

```bash
# Se connecter au conteneur PostgreSQL
docker exec -it parcel_postgres psql -U parcel_user -d parcel_db

# Exécuter le script RLS
\i /path/to/migrations/init_rls.sql
```

### 4. Démarrer le backend en développement

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 5. Démarrer le frontend

```bash
cd frontend
npm run dev
```

## 📁 Structure du Projet

```
parcel-multitenant/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # Endpoints API
│   │   ├── core/             # Configuration et DB
│   │   ├── middleware/      # Middleware multi-tenant et auth
│   │   ├── models/           # Modèles SQLAlchemy
│   │   └── services/        # Services (Vector, LLM, Embedding)
│   ├── migrations/           # Scripts SQL de migration
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/                  # Pages Next.js
│   ├── components/           # Composants React
│   ├── hooks/                # Hooks React
│   └── lib/                  # Utilitaires et API client
└── docker-compose.yml
```

## 🔐 Sécurité Multi-Tenant

### Isolation des Données

1. **Row-Level Security (RLS)**: Isolation au niveau PostgreSQL
2. **Middleware Tenant**: Extraction automatique du tenant_id depuis JWT/headers
3. **Namespaces Pinecone**: Isolation complète des embeddings par tenant
4. **Filtrage systématique**: Toutes les requêtes filtrent par `tenant_id`

### Authentification

- JWT tokens avec claims tenant-aware
- Support pour différents formats (Clerk, custom)
- Vérification des permissions par endpoint

## 📊 Endpoints API

### Produits
- `POST /api/v1/products` - Créer un produit
- `GET /api/v1/products` - Lister les produits
- `GET /api/v1/products/{id}` - Détails d'un produit
- `POST /api/v1/products/batch-sync` - Synchronisation batch

### Recommandations
- `POST /api/v1/recommendations` - Obtenir des recommandations
- `GET /api/v1/recommendations/stats` - Statistiques

### Tenants
- `GET /api/v1/tenants/me` - Informations du tenant actuel

## 🔄 Flux de Recommandation

1. **Produit créé** → Génération d'embedding via OpenAI
2. **Embedding stocké** dans Pinecone (namespace tenant)
3. **Requête recommandation** → Recherche vectorielle dans le namespace
4. **Enrichissement LLM** (optionnel) → Scoring et génération de raisons
5. **Réponse** → Produits recommandés avec scores

## 🎯 Évolutivité

### Phase 1: Démarrage (actuel)
- Modèle Pool (tables partagées)
- Instance unique serverless
- Base mutualisée

### Phase 2: Croissance
- Cache Redis partagé
- Réplicas de lecture
- Sharding par tenant si nécessaire

### Phase 3: Grands comptes
- Migration vers modèle Silo
- Base de données dédiée
- Instance isolée

## 🛠️ Développement

### Tests

```bash
cd backend
pytest
```

### Linting

```bash
cd backend
black app/
flake8 app/
```

### Migrations Alembic

```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## 📝 Documentation API

Une fois le serveur démarré, accédez à:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔗 Intégrations

- **Shopify**: Webhooks pour synchronisation produits
- **PrestaShop**: API REST
- **WooCommerce**: REST API
- **Autres CMS**: Via webhooks ou API REST

## 📚 Ressources

- [Architecture Multi-Tenant SaaS](https://clerk.com/blog/how-to-design-multitenant-saas-architecture)
- [Pinecone Multi-Tenancy](https://www.pinecone.io/learn/series/vector-databases-in-production-for-busy-engineers/vector-database-multi-tenancy/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 📄 Licence

MIT
