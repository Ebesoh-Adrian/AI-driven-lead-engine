#!/bin/bash

# Railway deployment script

echo "🚀 Deploying Lead Engine Backend to Railway..."

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null
then
    echo "❌ Railway CLI not found. Installing..."
    npm install -g @railway/cli
fi

# Login to Railway
echo "📝 Logging in to Railway..."
railway login

# Link to project (or create new)
if [ ! -f "railway.json" ]; then
    echo "🆕 Creating new Railway project..."
    railway init
else
    echo "🔗 Linking to existing project..."
    railway link
fi

# Set environment variables
echo "⚙️  Setting environment variables..."
echo "Please make sure your .env file is configured with production values"

# Deploy
echo "📦 Deploying application..."
railway up

echo "✅ Deployment complete!"
echo "Visit your Railway dashboard to see the deployed app"
