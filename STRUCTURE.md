# Podna Project Structure

```
podna/
├── README.md                      # Main project overview
├── IMPLEMENTATION.md              # Complete implementation guide
├── docker-compose.yml             # Local development infrastructure
├── deploy.sh                      # Deployment script
│
├── backend/                       # FastAPI Backend
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variables template
│   │
│   ├── api/                      # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py              # Authentication endpoints
│   │   ├── upload.py            # ZIP upload & job tracking
│   │   ├── portfolio.py         # Portfolio management
│   │   ├── profile.py           # Style profile endpoints
│   │   ├── generation.py        # Image generation
│   │   ├── feedback.py          # User feedback & critiques
│   │   └── voice.py             # Voice commands (Phase 2)
│   │
│   ├── core/                     # Core infrastructure
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration management
│   │   └── database.py          # Database connection
│   │
│   ├── models/                   # Data models
│   │   ├── __init__.py
│   │   ├── database.py          # SQLAlchemy ORM models
│   │   └── schemas.py           # Pydantic validation schemas
│   │
│   ├── services/                 # Business logic services
│   │   ├── __init__.py
│   │   ├── storage.py           # Image storage (Supabase/GCS)
│   │   ├── embeddings.py        # CLIP embeddings
│   │   └── vision.py            # Gemini vision API
│   │
│   └── workers/                  # Celery async workers
│       ├── __init__.py
│       ├── celery_app.py        # Celery configuration
│       └── ingestion_task.py    # Background ingestion tasks
│
├── frontend/                     # Next.js Frontend
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── .env.local.example
│   │
│   ├── app/                      # Next.js app router
│   │   ├── layout.tsx           # Root layout
│   │   ├── page.tsx             # Gallery page
│   │   ├── providers.tsx        # React Query provider
│   │   └── globals.css          # Global styles
│   │
│   ├── components/               # React components
│   │   ├── ui/                  # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── dialog.tsx
│   │   │   └── toaster.tsx
│   │   │
│   │   ├── gallery/             # Gallery components
│   │   │   ├── masonry-gallery.tsx
│   │   │   ├── lightbox.tsx
│   │   │   └── filter-bar.tsx
│   │   │
│   │   └── generate/            # Generation UI
│   │       └── generate-dialog.tsx
│   │
│   ├── lib/                      # Utilities
│   │   ├── api.ts               # API client
│   │   └── utils.ts             # Helper functions
│   │
│   └── types/                    # TypeScript definitions
│       └── index.ts             # All type definitions
│
├── agents/                       # AI Agent System
│   ├── __init__.py
│   ├── ingestion.py             # ZIP processing & embeddings
│   ├── style_descriptor.py      # Style label extraction
│   ├── microdata.py             # Fashion attribute extraction
│   ├── trend_analysis.py        # Portfolio analysis
│   ├── prompt_builder.py        # RL-based prompt generation
│   ├── generation.py            # Imagen-4 Ultra integration
│   └── feedback_learner.py      # Continuous improvement
│
├── database/                     # Database schemas
│   └── schema.sql               # PostgreSQL + pgvector schema
│
├── config/                       # Configuration files
│   ├── logging.conf
│   └── celery.conf
│
└── docs/                         # Documentation
    ├── SETUP.md                 # Setup & deployment guide
    ├── API.md                   # API documentation
    ├── AGENTS.md                # Agent system details
    └── ARCHITECTURE.md          # Architecture overview
```

## File Descriptions

### Backend Core Files

- **main.py**: FastAPI application initialization, middleware, route registration
- **core/config.py**: Environment variables, settings, constants
- **core/database.py**: SQLAlchemy engine, session management
- **models/database.py**: ORM models for all database tables
- **models/schemas.py**: Pydantic models for request/response validation

### API Routes

Each API module handles a specific domain:
- **auth.py**: User registration, login (placeholder for MVP)
- **upload.py**: ZIP file upload, job tracking
- **portfolio.py**: View portfolios and images
- **profile.py**: Style profile CRUD operations
- **generation.py**: Image generation, gallery retrieval
- **feedback.py**: Like/dislike, critique submission
- **voice.py**: Voice command parsing (Phase 2)

### Agent System

7 specialized agents for AI operations:
1. **ingestion.py**: Process uploads, create embeddings, generate captions
2. **style_descriptor.py**: Extract high-level style labels
3. **microdata.py**: Structured fashion attribute extraction
4. **trend_analysis.py**: Portfolio-level statistics and clustering
5. **prompt_builder.py**: RL-based prompt generation with bandit strategy
6. **generation.py**: Call Imagen-4 Ultra, handle upscaling
7. **feedback_learner.py**: Process feedback, update models

### Frontend Structure

- **app/**: Next.js 14 app router pages
- **components/ui/**: Reusable shadcn/ui components
- **components/gallery/**: Gallery-specific components (masonry, lightbox)
- **components/generate/**: Generation UI components
- **lib/api.ts**: Axios-based API client
- **types/index.ts**: TypeScript type definitions matching backend schemas

### Infrastructure

- **docker-compose.yml**: PostgreSQL + pgvector + Redis
- **deploy.sh**: Automated deployment script
- **database/schema.sql**: Complete database schema with pgvector

## Key Technologies

### Backend
- FastAPI: Modern Python web framework
- SQLAlchemy: ORM for PostgreSQL
- Celery: Async task queue
- Redis: Cache and message broker
- Pydantic: Data validation
- Loguru: Structured logging

### Frontend
- Next.js 14: React framework with app router
- TypeScript: Type-safe JavaScript
- Tailwind CSS: Utility-first CSS
- shadcn/ui: Accessible component library
- React Query: Server state management
- Axios: HTTP client

### AI/ML
- Google Cloud Vertex AI: Imagen-4 Ultra
- Google Generative AI: Gemini 2.5 Flash
- CLIP: Image embeddings
- Real-ESRGAN: Image upscaling
- pgvector: Vector similarity search

### Storage
- Supabase Storage: Image hosting
- Google Cloud Storage: Alternative storage
- PostgreSQL: Relational database
- Redis: Cache layer

## Development Workflow

1. **Start Infrastructure**: `docker-compose up -d`
2. **Run Backend**: `uvicorn main:app --reload`
3. **Run Celery**: `celery -A workers.celery_app worker`
4. **Run Frontend**: `npm run dev`
5. **Access App**: http://localhost:3000

## Deployment

- **Backend**: Google Cloud Run or App Engine
- **Frontend**: Vercel or Netlify
- **Database**: Google Cloud SQL (PostgreSQL)
- **Storage**: Google Cloud Storage
- **Queue**: Cloud Tasks or external Redis

See `docs/SETUP.md` for detailed deployment instructions.
