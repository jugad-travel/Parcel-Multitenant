# Guide de Déploiement - Parcel Multi-Tenant

## 🚀 Déploiement sur Cloud Run (GCP)

### Prérequis
- Compte GCP avec facturation activée
- `gcloud` CLI installé et configuré
- Docker installé

### Étapes

1. **Créer un projet GCP**
```bash
gcloud projects create parcel-saas --name="Parcel SaaS"
gcloud config set project parcel-saas
```

2. **Activer les APIs nécessaires**
```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable sqladmin.googleapis.com
```

3. **Créer une instance Cloud SQL (PostgreSQL)**
```bash
gcloud sql instances create parcel-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=europe-west1

gcloud sql databases create parcel_db --instance=parcel-db
gcloud sql users create parcel_user --instance=parcel-db --password=YOUR_SECURE_PASSWORD
```

4. **Créer un bucket Cloud Storage pour les migrations**
```bash
gsutil mb gs://parcel-migrations
```

5. **Build et push de l'image Docker**
```bash
cd backend
gcloud builds submit --tag gcr.io/parcel-saas/parcel-api
```

6. **Déployer sur Cloud Run**
```bash
gcloud run deploy parcel-api \
  --image gcr.io/parcel-saas/parcel-api \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL="postgresql://parcel_user:PASSWORD@/parcel_db?host=/cloudsql/PROJECT_ID:REGION:parcel-db" \
  --add-cloudsql-instances PROJECT_ID:REGION:parcel-db \
  --memory 2Gi \
  --cpu 2 \
  --min-instances 0 \
  --max-instances 10
```

7. **Configurer les secrets (API keys)**
```bash
echo -n "your-openai-key" | gcloud secrets create openai-api-key --data-file=-
echo -n "your-pinecone-key" | gcloud secrets create pinecone-api-key --data-file=-
```

## 🚀 Déploiement sur Fly.io

### Prérequis
- Compte Fly.io
- `flyctl` CLI installé

### Étapes

1. **Login**
```bash
flyctl auth login
```

2. **Créer l'app**
```bash
cd backend
flyctl launch
```

3. **Configurer PostgreSQL**
```bash
flyctl postgres create --name parcel-db
flyctl postgres attach parcel-db
```

4. **Configurer les secrets**
```bash
flyctl secrets set OPENAI_API_KEY=your-key
flyctl secrets set PINECONE_API_KEY=your-key
flyctl secrets set JWT_SECRET_KEY=your-secret
```

5. **Déployer**
```bash
flyctl deploy
```

## 🚀 Déploiement sur Vercel (Frontend)

### Étapes

1. **Installer Vercel CLI**
```bash
npm i -g vercel
```

2. **Déployer**
```bash
cd frontend
vercel
```

3. **Configurer les variables d'environnement**
```bash
vercel env add NEXT_PUBLIC_API_URL
# Entrer: https://your-api-url.run.app
```

## 📊 Monitoring et Logs

### Cloud Run
```bash
# Voir les logs
gcloud run services logs read parcel-api --region europe-west1

# Monitoring
# Accéder à Cloud Console > Cloud Run > parcel-api > Metrics
```

### Fly.io
```bash
# Logs
flyctl logs

# Monitoring
flyctl metrics
```

## 🔄 CI/CD avec GitHub Actions

Créer `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Cloud Run

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - id: 'auth'
        uses: 'google-github-actions/auth@v1'
        with:
          credentials_json: '${{ secrets.GCP_SA_KEY }}'
      
      - name: 'Set up Cloud SDK'
        uses: 'google-github-actions/setup-gcloud@v1'
      
      - name: 'Build and Deploy'
        run: |
          gcloud builds submit --tag gcr.io/$PROJECT_ID/parcel-api
          gcloud run deploy parcel-api \
            --image gcr.io/$PROJECT_ID/parcel-api \
            --region europe-west1
```

## 🔐 Sécurité en Production

1. **Rotate les secrets régulièrement**
2. **Activer HTTPS uniquement**
3. **Configurer CORS strictement**
4. **Activer les logs d'audit**
5. **Mettre en place un rate limiting**
6. **Configurer des alertes sur les erreurs**

## 📈 Scaling

### Auto-scaling Cloud Run
- Min instances: 0 (pour économiser)
- Max instances: 10+ selon besoins
- CPU: 2 vCPU
- Memory: 2Gi

### Database Scaling
- Commencer avec db-f1-micro
- Passer à db-n1-standard-1 pour la croissance
- Activer les réplicas de lecture si nécessaire

## 💰 Estimation des Coûts

### Cloud Run (GCP)
- Compute: ~$0.10 par million de requêtes
- CPU/Memory: ~$0.00002400 par vCPU-seconde

### Cloud SQL
- db-f1-micro: ~$7.67/mois
- db-n1-standard-1: ~$50/mois

### Pinecone
- Starter: Gratuit jusqu'à 100K vecteurs
- Standard: ~$70/mois pour 1M vecteurs

### OpenAI
- Embeddings: ~$0.02 par 1M tokens
- GPT-4o-mini: ~$0.15/$0.60 par 1M tokens
