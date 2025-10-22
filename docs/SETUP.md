# Podna Setup & Deployment Guide

## Prerequisites

Before starting, ensure you have:

- **Node.js 18+** - [Download](https://nodejs.org/)
- **Python 3.11+** - [Download](https://www.python.org/)
- **PostgreSQL 15+** - [Download](https://www.postgresql.org/)
- **Redis** - [Download](https://redis.io/)
- **Google Cloud Account** - For Imagen-4 Ultra & Gemini APIs
- **Supabase Account** (optional) - For storage & auth

## Step 1: Clone & Install

```bash
cd podna

# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install
```

## Step 2: Database Setup

### Using Docker (Recommended)

```bash
# Start PostgreSQL + Redis
docker-compose up -d

# Wait for services to be ready
docker-compose ps

# Run migrations
psql -U podna -h localhost -d podna -f database/schema.sql
```

### Manual Setup

```bash
# Create database
createdb podna

# Install pgvector extension
psql podna -c "CREATE EXTENSION vector;"

# Run schema
psql podna < database/schema.sql
```

## Step 3: Google Cloud Setup

### Enable APIs

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable these APIs:
   - **Vertex AI API** (for Imagen-4 Ultra)
   - **Generative AI API** (for Gemini 2.5 Flash)
   - **Cloud Storage API** (for image storage)

### Create Service Account

```bash
# Create service account
gcloud iam service-accounts create podna-service \
    --display-name="Podna Service Account"

# Grant permissions
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:podna-service@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:podna-service@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

# Download key
gcloud iam service-accounts keys create service-account.json \
    --iam-account=podna-service@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Move to backend directory
mv service-account.json backend/
```

### Create Storage Bucket

```bash
gsutil mb -p YOUR_PROJECT_ID -l us-central1 gs://podna-images
gsutil iam ch allUsers:objectViewer gs://podna-images
```

## Step 4: Configure Environment

### Backend Configuration

```bash
cd backend
cp .env.example .env
```

Edit `.env` and update:

```bash
GOOGLE_CLOUD_PROJECT=your-actual-project-id
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
STORAGE_BUCKET=podna-images
SECRET_KEY=generate-a-secure-random-key-here
```

### Frontend Configuration

```bash
cd frontend
cp .env.local.example .env.local
```

Edit `.env.local`:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Step 5: Start Development Servers

### Terminal 1 - Backend API

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

### Terminal 2 - Celery Worker

```bash
cd backend
source venv/bin/activate
celery -A workers.celery_app worker --loglevel=info
```

### Terminal 3 - Frontend

```bash
cd frontend
npm run dev
```

### Access Application

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

## Step 6: Test Upload

1. Open http://localhost:3000
2. Click "Upload Portfolio"
3. Select a ZIP file with 50+ fashion images
4. Wait for processing (check job status)
5. View your style profile
6. Generate images!

## Production Deployment

### Backend (Cloud Run / App Engine)

```bash
# Build Docker image
cd backend
docker build -t gcr.io/YOUR_PROJECT_ID/podna-backend .

# Push to GCR
docker push gcr.io/YOUR_PROJECT_ID/podna-backend

# Deploy to Cloud Run
gcloud run deploy podna-backend \
    --image gcr.io/YOUR_PROJECT_ID/podna-backend \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars="DATABASE_URL=..." \
    --memory 2Gi
```

### Frontend (Vercel)

```bash
cd frontend

# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

### Database (Cloud SQL)

```bash
# Create Cloud SQL instance
gcloud sql instances create podna-db \
    --database-version=POSTGRES_15 \
    --tier=db-g1-small \
    --region=us-central1

# Create database
gcloud sql databases create podna --instance=podna-db

# Update DATABASE_URL in backend
```

## Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn main:app --port 8001
```

### PostgreSQL Connection Error

```bash
# Check if PostgreSQL is running
pg_isready -h localhost -p 5432

# Check docker containers
docker-compose ps
```

### Celery Worker Not Starting

```bash
# Check Redis connection
redis-cli ping

# Check Celery broker
celery -A workers.celery_app inspect ping
```

### Image Generation Fails

```bash
# Check GCP credentials
gcloud auth application-default login

# Verify API is enabled
gcloud services list --enabled | grep aiplatform
```

## Monitoring & Logs

### Backend Logs

```bash
# Development
tail -f backend/logs/app.log

# Production (Cloud Run)
gcloud logging read "resource.type=cloud_run_revision"
```

### Celery Tasks

```bash
# Monitor tasks
celery -A workers.celery_app inspect active

# View results
celery -A workers.celery_app result TASK_ID
```

## Cost Optimization

### Imagen-4 Ultra Pricing

- ~$0.02-0.04 per image generation
- Cache embeddings to avoid reprocessing
- Use Real-ESRGAN only on favorites

### Database

- Use connection pooling
- Regular VACUUM on PostgreSQL
- Archive old generations

### Storage

- Set lifecycle rules to delete old previews
- Compress images before upload
- Use CDN for frequently accessed images

## Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Enable HTTPS
- [ ] Set up proper authentication
- [ ] Configure CORS properly
- [ ] Use environment variables (never commit secrets)
- [ ] Enable Cloud SQL SSL
- [ ] Set up rate limiting
- [ ] Enable audit logging

## Next Steps

1. Implement full authentication (OAuth/JWT)
2. Add user management
3. Set up monitoring (Sentry, PostHog)
4. Configure CI/CD pipeline
5. Add analytics dashboard
6. Implement voice commands (Phase 2)

## Support

For issues or questions:
- Check logs: `backend/logs/` and browser console
- Review API docs: http://localhost:8000/docs
- Check database: `psql podna`

---

**Happy Building! 🎨**
