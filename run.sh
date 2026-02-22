#!/bin/bash

# Setup and run script for Flights App

echo "🚀 Setting up Flights App..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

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
    echo ""
    echo "⚠️  IMPORTANT: Update .env with your API keys before running!"
    exit 1
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  1. Make sure .env has your API keys"
echo "  2. Run this script again or:"
echo "     source venv/bin/activate"
echo "     uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
echo "     (in another terminal) streamlit run app.py"

