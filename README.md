# Podna - Your AI Design Partner

<div align="center">

**AI-powered personal style Pinterest that learns from your portfolio and generates infinite on-brand fashion images**

[![Built with Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.3-blue)](https://typescriptlang.org/)

</div>

---

## 🎯 What is Podna?

Podna is your intelligent design partner - an AI system that:
- **Learns** your unique fashion style from portfolio images
- **Generates** infinite on-brand images using Imagen-4 Ultra
- **Improves** through reinforcement learning from your feedback
- **Delights** with a beautiful, intuitive interface

### Key Features

✨ **Auto-Learn Style** - Upload 50+ images, get instant style profile  
🎨 **Generate Infinite** - Create unlimited on-brand fashion images  
❤️ **Like/Dislike** - Train the AI with simple feedback  
💬 **Natural Critiques** - "Make this blue" → AI learns instantly  
🔄 **3D Flip Cards** - See prompts with beautiful animations  
📱 **Responsive** - Works on mobile, tablet, desktop, 4K  

---

## 🏗️ Architecture

```
User uploads portfolio (50+ images)
         ↓
7 Specialized AI Agents process:
  1. Ingestion → CLIP embeddings + Gemini captions
  2. Style Descriptor → Extract style labels  
  3. Microdata → Structured JSON attributes
  4. Trend Analysis → Portfolio statistics
  5. Prompt Builder → RL-optimized prompts
  6. Image Generation → Imagen-4 Ultra
  7. Feedback Learner → Continuous improvement
         ↓
Pinterest-style gallery with lightbox
         ↓
User feedback loop → Better results
```

---

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- PostgreSQL 15+ with pgvector
- Redis
- Google Cloud account (Imagen-4, Gemini APIs)
- Supabase account (or alternative storage)

### Installation

```bash
# Clone and setup
git clone <your-repo>
cd podna

# Run automated setup
chmod +x scripts/dev-setup.sh
./scripts/dev-setup.sh

# Edit environment files with your API keys
# backend/.env
# frontend/.env.local
```

### Running Locally

```bash
# Terminal 1: Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2: Frontend  
cd frontend
npm run dev

# Terminal 3: Worker
cd backend
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info

# Open: http://localhost:3000
```

---

## 📦 Project Structure

```
podna/
├── backend/               # FastAPI + Python
│   └── app/
│       ├── agents/       # 7 AI agents
│       ├── api/          # Route handlers
│       ├── core/         # Config, auth
│       ├── models/       # Database models
│       └── services/     # External integrations
├── frontend/             # Next.js + TypeScript
│   ├── app/             # Pages (App Router)
│   ├── components/      # React components
│   └── lib/             # Utils, types
├── shared/              # Shared types, schema
├── docs/                # Documentation
└── scripts/             # Setup scripts
```

---

## 🔑 Environment Variables

### Backend (`backend/.env`)

```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/podna
REDIS_URL=redis://localhost:6379
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your-key
GOOGLE_CLOUD_PROJECT=your-project
GEMINI_API_KEY=your-key
SECRET_KEY=your-secret-256-bits
```

### Frontend (`frontend/.env.local`)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-key
```

---

## 📚 Documentation

- **[Implementation Guide](docs/IMPLEMENTATION_GUIDE.md)** - Complete technical guide
- **[Project Summary](PROJECT_SUMMARY.md)** - Overview and roadmap
- **API Docs** - Visit `/docs` when backend running

---

## 🧪 Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 14, TypeScript, Tailwind, Framer Motion, shadcn/ui |
| **Backend** | FastAPI, SQLAlchemy, Celery, Pydantic |
| **AI/ML** | Imagen-4 Ultra, Gemini 2.5 Flash, CLIP, Transformers |
| **Data** | PostgreSQL + pgvector, Redis, Supabase Storage |

---

## 🎓 Learning System

Podna uses **Epsilon-Greedy Bandit Learning**:
- 90% exploitation (use best-known patterns)
- 10% exploration (try new variants)
- Upgradeable to PPO/RLHF in Phase 2

The system learns from:
- ❤️ Likes → Boost these attributes
- ❌ Dislikes → Avoid these patterns  
- 💬 Critiques → Parse intent, adjust prompts
- 📊 Analytics → Track like-rate improvement

---

## 📊 Current Status

**Overall Progress: 45%**

✅ **Complete:**
- 5/7 AI agents
- Database schema
- UI components (Gallery, Lightbox)
- Type system
- Configuration

❌ **In Progress:**
- API endpoints
- Database models
- Storage integration
- Auth system

---

## 🗺️ Roadmap

### Phase 1: MVP (Weeks 1-8) - **Current**
- Core agents and UI
- Basic learning loop
- 50+ image generation

### Phase 2: Enhancement (Weeks 9-12)
- Voice commands
- Advanced RLHF
- Analytics dashboard

### Phase 3: Scale (Weeks 13-16)
- Team collaboration
- Multi-brand support
- Mobile app

---

## 🤝 Contributing

1. Read `docs/IMPLEMENTATION_GUIDE.md`
2. Pick a task from PROJECT_SUMMARY.md
3. Follow code style (Black for Python, Prettier for TS)
4. Submit PR with tests

---

## 📄 License

MIT License - see LICENSE file

---

## 🙏 Acknowledgments

Built with:
- [Imagen-4](https://cloud.google.com/vertex-ai/docs/generative-ai/image/overview) - Google's image generation AI
- [Gemini 2.5](https://ai.google.dev/gemini-api/docs) - Vision understanding
- [CLIP](https://github.com/openai/CLIP) - Image embeddings
- [Next.js](https://nextjs.org/) - React framework
- [FastAPI](https://fastapi.tiangolo.com/) - Python API framework

---

<div align="center">

**Built with ❤️ for the future of fashion + technology**

*This is your design partner. Let's create something beautiful together.*

[Documentation](docs/) • [Issues](issues/) • [Discussions](discussions/)

</div>
