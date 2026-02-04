# 🚀 Guide de Déploiement GitHub et Production

## Étape 1: Créer le Repository GitHub

### Option A: Via l'interface GitHub (Recommandé)

1. Allez sur https://github.com/new
2. Nom du repository: `parcel-multitenant` (ou votre choix)
3. Description: "SaaS e-commerce API-first avec architecture multi-tenant pour recommandations de produits"
4. Visibilité: **Private** (recommandé) ou Public
5. Ne cochez **PAS** "Initialize with README" (on a déjà un README)
6. Cliquez sur **"Create repository"**

### Option B: Via GitHub CLI (si installé)

```bash
gh repo create parcel-multitenant \
  --description "SaaS e-commerce API-first avec architecture multi-tenant" \
  --private \
  --source=. \
  --remote=origin \
  --push
```

## Étape 2: Connecter le Repository Local

```bash
cd /Users/vianney/parcel-multitenant

# Ajouter le remote (remplacez USERNAME par votre username GitHub)
git remote add origin https://github.com/USERNAME/parcel-multitenant.git

# Ou avec SSH:
# git remote add origin git@github.com:USERNAME/parcel-multitenant.git

# Vérifier
git remote -v
```

## Étape 3: Pousser le Code

```bash
# Pousser vers GitHub
git branch -M main
git push -u origin main
```

## Étape 4: Configurer les Secrets GitHub

Pour le déploiement automatique, configurez ces secrets dans GitHub:

### Secrets pour Cloud Run (GCP)

1. Allez sur: `https://github.com/USERNAME/parcel-multitenant/settings/secrets/actions`
2. Cliquez sur **"New repository secret"**
3. Ajoutez ces secrets:

```
GCP_SA_KEY          # Clé JSON du service account GCP
GCP_PROJECT_ID      # ID du projet GCP (ex: parcel-saas-123456)
DATABASE_URL        # URL de connexion PostgreSQL
OPENAI_API_KEY      # Clé API OpenAI
PINECONE_API_KEY    # Clé API Pinecone
JWT_SECRET_KEY      # Secret JWT (générer avec: openssl rand -hex 32)
REDIS_URL           # URL Redis (ex: redis://localhost:6379/0)
```

### Secrets pour Vercel (Frontend)

```
VERCEL_TOKEN        # Token Vercel (depuis vercel.com/account/tokens)
```

### Secrets pour Fly.io (Alternative)

```
FLY_API_TOKEN      # Token Fly.io (depuis fly.io/user/personal_access_tokens)
```

## Étape 5: Déploiement en Production

### Option A: Cloud Run (GCP) - Recommandé

#### 5.1 Créer le projet GCP

```bash
# Installer gcloud CLI si pas déjà fait
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Créer le projet
gcloud projects create parcel-saas --name="Parcel SaaS"
gcloud config set project parcel-saas

# Activer la facturation (nécessaire)
# https://console.cloud.google.com/billing
```

#### 5.2 Activer les APIs

```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

#### 5.3 Créer le Service Account

```bash
# Créer le service account
gcloud iam service-accounts create github-actions \
  --display-name="GitHub Actions Deployer"

# Donner les permissions nécessaires
gcloud projects add-iam-policy-binding parcel-saas \
  --member="serviceAccount:github-actions@parcel-saas.iam.gserviceaccount.com" \
  --role="roles/run.admin"

gcloud projects add-iam-policy-binding parcel-saas \
  --member="serviceAccount:github-actions@parcel-saas.iam.gserviceaccount.com" \
  --role="roles/storage.admin"

gcloud projects add-iam-policy-binding parcel-saas \
  --member="serviceAccount:github-actions@parcel-saas.iam.gserviceaccount.com" \
  --role="roles/iam.serviceAccountUser"

# Créer et télécharger la clé
gcloud iam service-accounts keys create github-actions-key.json \
  --iam-account=github-actions@parcel-saas.iam.gserviceaccount.com

# Copier le contenu de github-actions-key.json dans le secret GitHub GCP_SA_KEY
cat github-actions-key.json
```

#### 5.4 Créer la Base de Données

```bash
# Créer l'instance Cloud SQL
gcloud sql instances create parcel-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=europe-west1 \
  --root-password=CHANGE_THIS_PASSWORD

# Créer la base de données
gcloud sql databases create parcel_db --instance=parcel-db

# Créer l'utilisateur
gcloud sql users create parcel_user \
  --instance=parcel-db \
  --password=CHANGE_THIS_PASSWORD
```

#### 5.5 Configurer les Secrets GCP

```bash
# Créer les secrets dans Secret Manager
echo -n "your-openai-key" | gcloud secrets create openai-api-key --data-file=-
echo -n "your-pinecone-key" | gcloud secrets create pinecone-api-key --data-file=-
echo -n "$(openssl rand -hex 32)" | gcloud secrets create jwt-secret-key --data-file=-
```

#### 5.6 Déployer Manuellement (Premier Déploiement)

```bash
cd backend

# Build l'image
gcloud builds submit --tag gcr.io/parcel-saas/parcel-api

# Déployer
gcloud run deploy parcel-api \
  --image gcr.io/parcel-saas/parcel-api \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --set-env-vars "DATABASE_URL=postgresql://parcel_user:PASSWORD@/parcel_db?host=/cloudsql/parcel-saas:europe-west1:parcel-db" \
  --add-cloudsql-instances parcel-saas:europe-west1:parcel-db \
  --memory 2Gi \
  --cpu 2 \
  --min-instances 0 \
  --max-instances 10
```

### Option B: Fly.io - Plus Simple

#### 5.1 Installer Fly CLI

```bash
curl -L https://fly.io/install.sh | sh
```

#### 5.2 Login et Créer l'App

```bash
flyctl auth login

cd backend
flyctl launch
# Suivre les instructions interactives
```

#### 5.3 Configurer PostgreSQL

```bash
flyctl postgres create --name parcel-db
flyctl postgres attach parcel-db
```

#### 5.4 Configurer les Secrets

```bash
flyctl secrets set OPENAI_API_KEY=your-key
flyctl secrets set PINECONE_API_KEY=your-key
flyctl secrets set JWT_SECRET_KEY=$(openssl rand -hex 32)
```

#### 5.5 Déployer

```bash
flyctl deploy
```

### Option C: Vercel (Frontend)

```bash
cd frontend
npm install -g vercel
vercel login
vercel --prod
```

## Étape 6: Activer CI/CD

Une fois les secrets configurés, chaque push sur `main` déclenchera automatiquement le déploiement.

Vérifiez les workflows sur: `https://github.com/USERNAME/parcel-multitenant/actions`

## Étape 7: Vérifier le Déploiement

### Backend
- URL Cloud Run: `https://parcel-api-XXXXX.run.app`
- Health check: `https://parcel-api-XXXXX.run.app/health`
- Docs API: `https://parcel-api-XXXXX.run.app/docs`

### Frontend
- URL Vercel: `https://parcel-multitenant.vercel.app`

## 🔐 Sécurité

1. **Ne jamais commiter les `.env`** - Déjà dans `.gitignore`
2. **Utiliser les secrets GitHub** pour les clés API
3. **Rotater les secrets régulièrement**
4. **Activer 2FA sur GitHub**
5. **Configurer les alertes de sécurité**

## 📊 Monitoring

- **Cloud Run**: Console GCP > Cloud Run > Metrics
- **Fly.io**: `flyctl metrics`
- **Vercel**: Dashboard Vercel > Analytics

## 🆘 Dépannage

### Erreur de déploiement GitHub Actions
- Vérifier que tous les secrets sont configurés
- Vérifier les logs dans l'onglet "Actions"

### Erreur de connexion DB
- Vérifier que Cloud SQL est accessible depuis Cloud Run
- Vérifier les permissions du service account

### Erreur d'authentification
- Vérifier que le JWT_SECRET_KEY est le même partout
- Vérifier le format du token JWT

## 📝 Notes

- Le premier déploiement peut prendre 5-10 minutes
- Les déploiements suivants via CI/CD sont plus rapides (~2-3 min)
- Surveillez les coûts GCP/Fly.io/Vercel
