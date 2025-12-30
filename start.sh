#!/bin/bash

# Build and start all services
echo "Building and starting Model Orchestrator..."
docker-compose up --build -d

echo ""
echo "Waiting for services to be healthy..."
sleep 10

echo ""
echo "Checking service status..."
docker-compose ps

echo ""
echo "✓ Model Orchestrator is running!"
echo ""
echo "API URL: http://localhost:5000"
echo "Health Check: http://localhost:5000/health"
echo ""
echo "View logs:"
echo "  docker-compose logs -f api       # API logs"
echo "  docker-compose logs -f worker_1  # Worker logs"
echo ""
echo "Stop services:"
echo "  docker-compose down"
