#!/bin/bash

echo "🚀 Starting Podna - Fashion AI Platform"
echo "========================================"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker and try again.${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Docker is running"

# Start PostgreSQL and Redis
echo ""
echo "📦 Starting PostgreSQL and Redis..."
# Resolve project root
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

# Create docker-compose.yml if it doesn't exist
if [ ! -f "docker-compose.yml" ]; then
    cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: podna
      POSTGRES_USER: podna
      POSTGRES_PASSWORD: podna_dev_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
EOF
fi

docker-compose up -d

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5

# Setup Python virtual environment
echo ""
echo "📦 Setting up Python environment..."
cd backend
if [ ! -d "venv" ]; then
    /usr/bin/python3 -m venv venv
fi
source venv/bin/activate
# Upgrade packaging tooling for better wheels
pip install --quiet --upgrade pip setuptools wheel
# Install backend dependencies (this may take a few minutes)
pip install -r requirements.txt

# Download CLIP model (this will be cached)
echo ""
echo "🤖 Downloading CLIP model (first time only)..."
python3 -c "import clip; clip.load('ViT-B/32')" 2>/dev/null || echo "CLIP will be downloaded on first use"

# Start backend
echo ""
echo "🔧 Starting FastAPI backend on http://localhost:8000..."
cd "$ROOT_DIR/backend"
PYTHONPATH="$ROOT_DIR" python3 main.py &
BACKEND_PID=$!

# Install frontend dependencies
echo ""
echo "📦 Installing frontend dependencies..."
cd "$ROOT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    npm install --silent
fi

# Start frontend
echo ""
echo "🎨 Starting Next.js frontend on http://localhost:3000..."
npm run dev &
FRONTEND_PID=$!

# Print status
echo ""
echo -e "${GREEN}✅ Podna is running!${NC}"
echo ""
echo "📍 URLs:"
echo "  • Frontend: http://localhost:3000"
echo "  • Backend API: http://localhost:8000"
echo "  • API Docs: http://localhost:8000/docs"
echo ""
echo "🔑 Credentials configured:"
echo "  • Replicate API (Imagen-4 Ultra + Gemini)"
echo "  • Supabase Storage"
echo ""
echo "💡 Next steps:"
echo "  1. Visit http://localhost:3000"
echo "  2. Upload your fashion portfolio (50+ images)"
echo "  3. Generate AI images"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo ""

# Wait for user to stop
trap "echo ''; echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; cd \"$ROOT_DIR\"; docker-compose down; echo 'Done!'; exit 0" INT

wait
