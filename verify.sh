#!/bin/bash

echo "🔍 Verifying Podna Installation"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Check files
echo "📁 Checking critical files..."
files=(
    "backend/main.py"
    "backend/.env"
    "backend/requirements.txt"
    "backend/services/replicate_service.py"
    "backend/services/storage_service.py"
    "backend/services/embeddings_service.py"
    "agents/generation.py"
    "agents/style_descriptor.py"
    "agents/feedback_learner.py"
    "frontend/.env.local"
    "frontend/package.json"
    "frontend/app/gallery/page.tsx"
    "docker-compose.yml"
    "start.sh"
    "QUICKSTART.md"
)

all_good=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $file"
    else
        echo -e "${RED}✗${NC} $file MISSING"
        all_good=false
    fi
done

echo ""
echo "🔑 Checking credentials..."

# Check backend .env
if grep -q "REPLICATE_API_TOKEN=" backend/.env && ! grep -q "your_replicate_token_here" backend/.env; then
    echo -e "${GREEN}✓${NC} Replicate API token configured"
else
    echo -e "${RED}✗${NC} Replicate API token missing"
    all_good=false
fi

if grep -q "SUPABASE_KEY=" backend/.env && ! grep -q "your_supabase_key_here" backend/.env; then
    echo -e "${GREEN}✓${NC} Supabase credentials configured"
else
    echo -e "${RED}✗${NC} Supabase credentials missing"
    all_good=false
fi

echo ""
echo "🔧 Checking dependencies..."

# Check Python
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✓${NC} Python 3 installed"
else
    echo -e "${RED}✗${NC} Python 3 not found"
    all_good=false
fi

# Check Node
if command -v node &> /dev/null; then
    echo -e "${GREEN}✓${NC} Node.js installed"
else
    echo -e "${RED}✗${NC} Node.js not found"
    all_good=false
fi

# Check Docker
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓${NC} Docker installed"
else
    echo -e "${RED}✗${NC} Docker not found"
    all_good=false
fi

echo ""
if $all_good; then
    echo -e "${GREEN}✅ All checks passed!${NC}"
    echo ""
    echo "🚀 Ready to start! Run:"
    echo "   ./start.sh"
else
    echo -e "${RED}❌ Some checks failed. Please review above.${NC}"
fi
