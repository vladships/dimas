#!/bin/bash
# Development startup script

set -e

echo "ETL Platform - Development Startup"
echo "==================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your credentials before running pipelines"
fi

# Start services with docker-compose
echo "Starting services..."
docker-compose up -d

echo ""
echo "✓ Services started!"
echo ""
echo "Available endpoints:"
echo "  - API:       http://localhost:8000"
echo "  - Dashboard: http://localhost:8000/dashboard"
echo "  - API Docs:  http://localhost:8000/docs"
echo ""
echo "View logs:"
echo "  docker-compose logs -f api"
echo "  docker-compose logs -f worker"
echo ""
echo "Stop services:"
echo "  docker-compose down"
