#!/bin/bash

# Initialization script for local development

echo "🚀 Initializing Lead Engine Backend..."
echo ""

# Check Python version
echo "📦 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.11"

if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo "❌ Python 3.11+ is required. Current version: $python_version"
    exit 1
fi
echo "✅ Python version: $python_version"
echo ""

# Create virtual environment
echo "🔧 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium
echo "✅ Playwright browsers installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created - Please configure it with your credentials"
else
    echo "ℹ️  .env file already exists"
fi
echo ""

# Create logs directory
if [ ! -d "logs" ]; then
    mkdir -p logs
    echo "✅ Logs directory created"
fi
echo ""

# Test database connection
echo "🔍 Testing Supabase connection..."
python3 -c "
from dotenv import load_dotenv
import os
load_dotenv()
if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
    print('⚠️  Warning: Supabase credentials not configured in .env')
else:
    print('✅ Supabase credentials found')
"
echo ""

# Success message
echo "="*60
echo "✅ Initialization complete!"
echo "="*60
echo ""
echo "Next steps:"
echo "1. Configure your .env file with API credentials"
echo "2. Run 'source venv/bin/activate' to activate the virtual environment"
echo "3. Run 'uvicorn app.main:app --reload' to start the development server"
echo "4. Visit http://localhost:8000/docs to see the API documentation"
echo ""
echo "To run the scraper:"
echo "python scraper/main.py \"marketing agencies\" \"Lagos, Nigeria\" --max-results 20"
echo ""
