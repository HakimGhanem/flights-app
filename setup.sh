#!/bin/bash

# Setup script for Flights App

echo "🚀 Setting up Flights App..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating template..."
    cat > .env << EOF
# FlightAPI.io API Key
FLIGHTAPI_KEY=your_flightapi_key_here

# OpenRouter API Key for LLM
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Backend URL (optional, defaults to http://localhost:8000)
BACKEND_URL=http://localhost:8000
EOF
    echo "✅ Created .env file. Please update it with your API keys!"
else
    echo "✅ .env file exists"
fi

# Check Python version
echo "📦 Checking Python version..."
python3 --version

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  1. Update .env with your API keys"
echo "  2. Start backend: uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
echo "  3. Start frontend: streamlit run app.py"
echo ""
echo "Or use Docker:"
echo "  docker-compose up --build"

