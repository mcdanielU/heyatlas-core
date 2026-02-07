#!/bin/bash

# HeyAtlas Core Setup Script
# This script will set up your local development environment

set -e  # Exit on any error

echo "🚀 HeyAtlas Core Setup"
echo "======================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker Desktop first:"
    echo "   https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "✅ Docker is installed"

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose:"
    echo "   https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker Compose is installed"
echo ""

# Copy environment files if they don't exist
echo "📝 Setting up environment variables..."

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo "⚠️  IMPORTANT: Edit .env and add your API keys:"
    echo "   - DEEPSEEK_API_KEY"
    echo "   - RETELL_API_KEY"
    echo ""
else
    echo "✅ .env file already exists"
fi

# Copy service environment files
for service in gateway trip-service booking-service; do
    if [ ! -f services/$service/.env ]; then
        cp services/$service/.env.example services/$service/.env
        echo "✅ Created services/$service/.env"
    fi
done

echo ""
echo "🐳 Building and starting Docker containers..."
echo "   This may take a few minutes on first run..."
echo ""

# Build and start services
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service health
echo ""
echo "🏥 Checking service health..."

check_service() {
    SERVICE_NAME=$1
    SERVICE_URL=$2
    
    if curl -s -f "$SERVICE_URL/health" > /dev/null; then
        echo "✅ $SERVICE_NAME is healthy"
        return 0
    else
        echo "❌ $SERVICE_NAME is not responding"
        return 1
    fi
}

ALL_HEALTHY=true

check_service "API Gateway" "http://localhost:8000" || ALL_HEALTHY=false
check_service "Trip Service" "http://localhost:8001" || ALL_HEALTHY=false
check_service "Booking Service" "http://localhost:8002" || ALL_HEALTHY=false

echo ""

if [ "$ALL_HEALTHY" = true ]; then
    echo "🎉 All services are running!"
    echo ""
    echo "📌 Service URLs:"
    echo "   API Gateway:      http://localhost:8000"
    echo "   API Docs:         http://localhost:8000/docs"
    echo "   Trip Service:     http://localhost:8001"
    echo "   Booking Service:  http://localhost:8002"
    echo ""
    echo "📊 Infrastructure:"
    echo "   PostgreSQL:       localhost:5432"
    echo "   Redis:            localhost:6379"
    echo ""
    echo "🔧 Useful Commands:"
    echo "   View logs:        docker-compose logs -f"
    echo "   Stop services:    docker-compose down"
    echo "   Restart:          docker-compose restart"
    echo "   Rebuild:          docker-compose up --build"
    echo ""
    echo "✨ You're ready to build! Next step: Implement DeepSeek integration"
else
    echo "⚠️  Some services are not healthy. Check logs with:"
    echo "   docker-compose logs"
    exit 1
fi
