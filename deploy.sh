#!/bin/bash

# Podna Deployment Script
# Usage: ./deploy.sh [environment]
# Environments: dev, staging, production

set -e

ENVIRONMENT=${1:-dev}
PROJECT_ROOT=$(pwd)

echo "🚀 Deploying Podna to $ENVIRONMENT environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    echo "Checking prerequisites..."
    
    command -v python3 >/dev/null 2>&1 || { print_error "Python 3 is required but not installed."; exit 1; }
    command -v node >/dev/null 2>&1 || { print_error "Node.js is required but not installed."; exit 1; }
    command -v psql >/dev/null 2>&1 || { print_warning "PostgreSQL client not found. Database setup may fail."; }
    
    print_status "Prerequisites check complete"
}

# Setup backend
setup_backend() {
    echo "Setting up backend..."
    
    cd "$PROJECT_ROOT/backend"
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_status "Created virtual environment"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    print_status "Installed backend dependencies"
    
    # Check for .env file
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. Copying from .env.example..."
        cp .env.example .env
        print_warning "Please update .env with your configuration!"
    fi
    
    print_status "Backend setup complete"
}

# Setup frontend
setup_frontend() {
    echo "Setting up frontend..."
    
    cd "$PROJECT_ROOT/frontend"
    
    # Install dependencies
    npm install
    print_status "Installed frontend dependencies"
    
    # Check for .env.local file
    if [ ! -f ".env.local" ]; then
        print_warning ".env.local file not found. Copying from .env.local.example..."
        cp .env.local.example .env.local
        print_warning "Please update .env.local with your configuration!"
    fi
    
    print_status "Frontend setup complete"
}

# Setup database
setup_database() {
    echo "Setting up database..."
    
    if [ "$ENVIRONMENT" == "dev" ]; then
        # Start Docker containers
        cd "$PROJECT_ROOT"
        docker-compose up -d
        print_status "Started Docker containers"
        
        # Wait for PostgreSQL to be ready
        echo "Waiting for PostgreSQL to be ready..."
        sleep 5
        
        # Run migrations
        psql -U podna -h localhost -d podna -f database/schema.sql
        print_status "Database schema applied"
    else
        print_warning "Production database setup should be done manually via Cloud SQL"
    fi
}

# Build frontend
build_frontend() {
    echo "Building frontend..."
    
    cd "$PROJECT_ROOT/frontend"
    npm run build
    print_status "Frontend build complete"
}

# Start services (dev only)
start_services() {
    if [ "$ENVIRONMENT" == "dev" ]; then
        echo "Starting development servers..."
        
        # Start backend in background
        cd "$PROJECT_ROOT/backend"
        source venv/bin/activate
        nohup uvicorn main:app --reload --port 8000 > ../logs/backend.log 2>&1 &
        BACKEND_PID=$!
        print_status "Backend started (PID: $BACKEND_PID)"
        
        # Start Celery worker
        nohup celery -A workers.celery_app worker --loglevel=info > ../logs/celery.log 2>&1 &
        CELERY_PID=$!
        print_status "Celery worker started (PID: $CELERY_PID)"
        
        # Start frontend
        cd "$PROJECT_ROOT/frontend"
        nohup npm run dev > ../logs/frontend.log 2>&1 &
        FRONTEND_PID=$!
        print_status "Frontend started (PID: $FRONTEND_PID)"
        
        echo ""
        print_status "All services started!"
        echo ""
        echo "Access the application at: http://localhost:3000"
        echo "API docs at: http://localhost:8000/docs"
        echo ""
        echo "Logs:"
        echo "  - Backend: logs/backend.log"
        echo "  - Celery: logs/celery.log"
        echo "  - Frontend: logs/frontend.log"
        echo ""
        echo "To stop services: ./deploy.sh stop"
    fi
}

# Stop services
stop_services() {
    echo "Stopping services..."
    
    pkill -f "uvicorn main:app" && print_status "Backend stopped"
    pkill -f "celery -A workers" && print_status "Celery stopped"
    pkill -f "next dev" && print_status "Frontend stopped"
    
    if [ "$ENVIRONMENT" == "dev" ]; then
        docker-compose down && print_status "Docker containers stopped"
    fi
}

# Main deployment flow
main() {
    case $1 in
        stop)
            stop_services
            exit 0
            ;;
        *)
            # Create logs directory
            mkdir -p "$PROJECT_ROOT/logs"
            
            check_prerequisites
            setup_backend
            setup_frontend
            
            if [ "$ENVIRONMENT" == "dev" ]; then
                setup_database
                start_services
            else
                build_frontend
                print_status "Deployment preparation complete"
                echo ""
                print_warning "For production deployment:"
                echo "1. Set up Cloud SQL database"
                echo "2. Deploy backend to Cloud Run"
                echo "3. Deploy frontend to Vercel"
                echo "4. Configure environment variables"
                echo ""
                echo "See docs/SETUP.md for detailed instructions"
            fi
            ;;
    esac
}

main "$@"
