#!/bin/bash
# Unified Agent Platform - Quick Start Script
# This script helps you get the UAP running quickly

set -e  # Exit on error

echo "=========================================="
echo "Unified Agent Platform - Quick Start"
echo "=========================================="
echo ""

# Check if running in correct directory
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Please run this script from the unified-agent-platform directory"
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."
echo ""

MISSING_DEPS=0

if ! command_exists python3; then
    echo "❌ Python 3 not found"
    MISSING_DEPS=1
else
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    echo "✅ Python $PYTHON_VERSION found"
fi

if ! command_exists docker; then
    echo "❌ Docker not found"
    MISSING_DEPS=1
else
    echo "✅ Docker found"
fi

if ! command_exists docker-compose; then
    echo "❌ Docker Compose not found"
    MISSING_DEPS=1
else
    echo "✅ Docker Compose found"
fi

if [ $MISSING_DEPS -eq 1 ]; then
    echo ""
    echo "❌ Missing prerequisites. Please install the missing components."
    echo ""
    echo "Installation guides:"
    echo "  Python: https://www.python.org/downloads/"
    echo "  Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

echo ""
echo "✅ All prerequisites found!"
echo ""

# Ask user what they want to do
echo "What would you like to do?"
echo ""
echo "1) Setup development environment (first time setup)"
echo "2) Start the platform (infrastructure + services)"
echo "3) Stop the platform"
echo "4) View logs"
echo "5) Run tests"
echo "6) Clean everything (WARNING: removes all data)"
echo ""
read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Setting up development environment..."
        echo ""

        # Create virtual environment
        if [ ! -d "venv" ]; then
            echo "📦 Creating Python virtual environment..."
            python3 -m venv venv
            echo "✅ Virtual environment created"
        else
            echo "✅ Virtual environment already exists"
        fi

        # Activate virtual environment
        echo ""
        echo "🔧 Activating virtual environment..."
        source venv/bin/activate || source venv/Scripts/activate  # Windows support

        # Install Python dependencies
        echo ""
        echo "📦 Installing Python dependencies..."
        pip install --upgrade pip
        pip install -r requirements.txt
        echo "✅ Python dependencies installed"

        # Create .env file if doesn't exist
        if [ ! -f ".env" ]; then
            echo ""
            echo "📝 Creating .env file..."
            cat > .env << EOF
# Unified Agent Platform - Environment Variables

# Database
DATABASE_URL=postgresql+asyncpg://uap:changeme_in_production@localhost:5432/uap

# Redis
REDIS_URL=redis://localhost:6379

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9093

# Security
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
ENVIRONMENT=development

# API
API_HOST=0.0.0.0
API_PORT=8000

# Dashboard
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
EOF
            echo "✅ .env file created"
        else
            echo "✅ .env file already exists"
        fi

        # Pull Docker images
        echo ""
        echo "🐳 Pulling Docker images..."
        docker-compose pull
        echo "✅ Docker images pulled"

        echo ""
        echo "🎉 Development environment setup complete!"
        echo ""
        echo "Next steps:"
        echo "  1. Run './quickstart.sh' again and choose option 2 to start the platform"
        echo "  2. Or manually activate venv: source venv/bin/activate"
        echo "  3. Then run: docker-compose up -d"
        ;;

    2)
        echo ""
        echo "🚀 Starting Unified Agent Platform..."
        echo ""

        # Start infrastructure
        echo "🐳 Starting infrastructure (PostgreSQL, Redis, Kafka)..."
        docker-compose up -d postgres redis zookeeper kafka
        echo "✅ Infrastructure started"

        echo ""
        echo "⏳ Waiting for services to be healthy (30 seconds)..."
        sleep 30

        # Start application services
        echo ""
        echo "🚀 Starting application services..."
        docker-compose up -d api agents prometheus grafana loki

        echo ""
        echo "✅ Platform started successfully!"
        echo ""
        echo "🌐 Access points:"
        echo "  - API:        http://localhost:8000"
        echo "  - API Docs:   http://localhost:8000/docs"
        echo "  - Dashboard:  http://localhost:3000 (run 'cd web/dashboard && npm run dev')"
        echo "  - Grafana:    http://localhost:3001 (admin/changeme_in_production)"
        echo "  - Prometheus: http://localhost:9090"
        echo ""
        echo "📊 View logs: docker-compose logs -f"
        echo "🛑 Stop platform: docker-compose down"
        ;;

    3)
        echo ""
        echo "🛑 Stopping Unified Agent Platform..."
        docker-compose down
        echo "✅ Platform stopped"
        ;;

    4)
        echo ""
        echo "📊 Viewing logs (Ctrl+C to exit)..."
        echo ""
        docker-compose logs -f
        ;;

    5)
        echo ""
        echo "🧪 Running tests..."
        echo ""

        # Activate virtual environment
        source venv/bin/activate || source venv/Scripts/activate

        # Run tests
        if [ -d "tests" ]; then
            pytest tests/ -v --cov=core --cov=agents --cov=api
        else
            echo "⚠️  No tests directory found. Create tests/ directory and add tests."
        fi
        ;;

    6)
        echo ""
        echo "⚠️  WARNING: This will remove all containers, volumes, and data!"
        read -p "Are you sure? (yes/no): " confirm

        if [ "$confirm" = "yes" ]; then
            echo ""
            echo "🗑️  Cleaning everything..."
            docker-compose down -v
            rm -rf venv
            rm -f .env
            echo "✅ Cleanup complete"
        else
            echo "❌ Cleanup cancelled"
        fi
        ;;

    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "Done! 🎉"
