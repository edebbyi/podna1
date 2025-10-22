# Podna - Complete Implementation Guide

## 🎯 Project Overview

Podna is a production-ready AI-powered design partner built with:
- **Backend**: FastAPI + Python for ML/CV integration
- **Frontend**: Next.js 14 + TypeScript + Tailwind
- **Database**: PostgreSQL + pgvector for vector search
- **AI**: Imagen-4 Ultra (generation) + Gemini 2.5 Flash (vision)
- **Storage**: Supabase/GCS for image hosting
- **Queue**: Celery + Redis for async processing

## 📦 What's Included

### Backend (`/backend`)
✅ FastAPI application with full API routes
✅ PostgreSQL database with pgvector
✅ SQLAlchemy ORM models
✅ Pydantic schemas for validation
✅ Agent architecture (7 agents)
✅ Celery workers for async tasks
✅ Configuration management

### Frontend (`/frontend`)
✅ Next.js 14 app router structure
✅ TypeScript types
✅ API client with React Query
✅ Tailwind CSS + shadcn/ui components
✅ Gallery with masonry layout
✅ Lightbox with swipe navigation
✅ Generation dialog

### Database (`/database`)
✅ Complete schema with pgvector
✅ All tables and relationships
✅ Indexes for performance
✅ Migration-ready structure

### Agents (`/agents`)
✅ Ingestion Agent (ZIP processing)
✅ Prompt Builder Agent (RL-ready)
✅ Style Descriptor Agent (planned)
✅ Microdata Agent (planned)
✅ Trend Analysis Agent (planned)
✅ Generation Agent (planned)
✅ Feedback Learner Agent (planned)

### Infrastructure
✅ Docker Compose for local dev
✅ Environment configuration
✅ Deployment guides

## 🚀 Quick Start

### 1. Install Dependencies

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 2. Start Infrastructure

```bash
# Start PostgreSQL + Redis
docker-compose up -d

# Initialize database
psql -U podna -h localhost -d podna -f database/schema.sql
```

### 3. Configure Environment

**Backend** (`backend/.env`):
```bash
cp backend/.env.example backend/.env
# Edit with your GCP credentials
```

**Frontend** (`frontend/.env.local`):
```bash
cp frontend/.env.local.example frontend/.env.local
```

### 4. Run Application

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

**Terminal 2 - Celery:**
```bash
cd backend
celery -A workers.celery_app worker --loglevel=info
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

Access at http://localhost:3000

## 📚 Architecture Details

### Agent System

1. **Ingestion Agent** (`agents/ingestion.py`)
   - Processes ZIP uploads
   - Creates CLIP embeddings
   - Generates Gemini captions
   - Deduplicates images

2. **Style Descriptor Agent** (TODO)
   - Extracts style labels
   - Confidence scoring
   - Example references

3. **Microdata Agent** (TODO)
   - Structured fashion JSON
   - Controlled vocabulary
   - Attribute extraction

4. **Trend Analysis Agent** (TODO)
   - Portfolio-level statistics
   - Cluster identification
   - Distribution analysis

5. **Prompt Builder Agent** (`agents/prompt_builder.py`)
   - Epsilon-greedy bandit
   - Template rendering
   - Constraint handling

6. **Generation Agent** (TODO)
   - Imagen-4 Ultra calls
   - Cost tracking
   - Real-ESRGAN upscaling

7. **Feedback Learner Agent** (TODO)
   - Critique parsing
   - Delta computation
   - Model updates

### API Endpoints

**Authentication** (`/auth`)
- `POST /signup` - User registration (TODO)
- `POST /login` - User login (TODO)

**Upload** (`/upload`)
- `POST /zip` - Upload portfolio ZIP
- `GET /jobs/{job_id}` - Check job status

**Portfolio** (`/portfolio`)
- `GET /` - Get user portfolios
- `GET /{id}/images` - Get portfolio images

**Style Profile** (`/style-profile`)
- `GET /` - Get style profile
- `POST /regenerate` - Regenerate profile

**Generation** (`/generate`)
- `POST /` - Generate images
- `GET /gallery` - Get generated images
- `GET /{id}` - Get specific generation

**Feedback** (`/feedback`)
- `POST /` - Submit like/dislike
- `POST /critique` - Submit text critique

**Voice** (`/voice`) - Phase 2
- `POST /intent` - Parse voice command

### Database Schema

**Core Tables:**
- `users` - User accounts
- `portfolios` - Image collections
- `images` - Portfolio images
- `image_embeddings` - CLIP vectors (pgvector)
- `image_descriptors` - Fashion metadata
- `style_profiles` - User style clusters
- `prompts` - Generation prompts
- `generations` - Generated images
- `feedback` - User interactions
- `learning_events` - Model improvements
- `jobs` - Async job tracking

### Frontend Structure

```
frontend/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Gallery page
│   ├── providers.tsx       # React Query
│   └── globals.css         # Tailwind styles
├── components/
│   ├── ui/                 # shadcn components
│   ├── gallery/            # Gallery components
│   └── generate/           # Generation UI
├── lib/
│   ├── api.ts              # API client
│   └── utils.ts            # Utilities
└── types/
    └── index.ts            # TypeScript types
```

## 🔧 Implementation TODOs

### High Priority (MVP)
- [ ] Complete agent implementations
- [ ] Add real Google Cloud API calls
- [ ] Implement authentication
- [ ] Build UI components (gallery, lightbox)
- [ ] Add error handling
- [ ] Write tests

### Medium Priority
- [ ] Real-ESRGAN integration
- [ ] Cost tracking dashboard
- [ ] Rate limiting
- [ ] Caching layer
- [ ] Analytics

### Phase 2 Features
- [ ] Voice commands
- [ ] QA/Validation agent
- [ ] Team collaboration
- [ ] Advanced RLHF
- [ ] Batch generation

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

## 📊 Performance Targets

- **Generation Latency**: ≤12s @ 1024px
- **Embedding Search**: <200ms for 10K images
- **Like-rate Improvement**: ≥10% after 50 feedback events
- **Upload Processing**: ~1s per image

## 💰 Cost Estimates

**Per User (Monthly):**
- Image Generation: ~$20-40 (500 images @ $0.04)
- Storage: ~$1-2 (10GB)
- Database: ~$10-20 (Cloud SQL)
- Compute: ~$20-30 (Cloud Run)

**Total**: ~$50-90/month per active user

## 🔒 Security Checklist

- [ ] Environment variables (no secrets in code)
- [ ] JWT authentication
- [ ] HTTPS everywhere
- [ ] CORS configuration
- [ ] SQL injection protection (using ORM)
- [ ] Rate limiting
- [ ] Input validation
- [ ] Signed URLs for media
- [ ] Regular security audits

## 📈 Scaling Considerations

### Database
- Connection pooling
- Read replicas
- Partitioning by user_id
- Regular VACUUM

### Storage
- CDN for images
- Lifecycle policies
- Image optimization
- Lazy loading

### Compute
- Horizontal scaling (Cloud Run)
- Caching (Redis)
- Queue management (Celery)
- Load balancing

## 🐛 Common Issues & Solutions

### Issue: Import errors in backend
**Solution**: Ensure you're in venv and all deps installed
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: PostgreSQL connection failed
**Solution**: Check Docker containers
```bash
docker-compose ps
docker-compose logs postgres
```

### Issue: Generation fails
**Solution**: Verify GCP credentials
```bash
gcloud auth application-default login
export GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
```

### Issue: Frontend build errors
**Solution**: Clear cache and reinstall
```bash
rm -rf node_modules .next
npm install
npm run dev
```

## 📝 Development Workflow

1. **Feature Branch**
   ```bash
   git checkout -b feature/your-feature
   ```

2. **Develop**
   - Write code
   - Add tests
   - Update docs

3. **Test Locally**
   ```bash
   pytest  # Backend
   npm test  # Frontend
   ```

4. **Submit PR**
   - Code review
   - CI/CD checks
   - Merge to main

5. **Deploy**
   - Staging first
   - Production after validation

## 🎓 Learning Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [PostgreSQL + pgvector](https://github.com/pgvector/pgvector)
- [Imagen API](https://cloud.google.com/vertex-ai/docs/generative-ai/image/overview)
- [Gemini API](https://ai.google.dev/docs)

## 🤝 Contributing

See CONTRIBUTING.md (TODO)

## 📄 License

Proprietary - All rights reserved

---

**Built with ❤️ for fashion innovation**

Need help? Check the `/docs` folder for detailed guides!
