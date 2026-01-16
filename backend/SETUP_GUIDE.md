# Lead Engine Backend - Complete Setup Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [Detailed Setup](#detailed-setup)
3. [Configuration](#configuration)
4. [Running Locally](#running-locally)
5. [Deployment](#deployment)
6. [API Documentation](#api-documentation)
7. [Troubleshooting](#troubleshooting)

---

## Quick Start

```bash
# Clone repository
git clone <your-repo-url>
cd lead-engine-backend

# Run initialization script
chmod +x scripts/init.sh
./scripts/init.sh

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Start the server
uvicorn app.main:app --reload

# In another terminal, run the scraper
python scraper/main.py "marketing agencies" "Lagos" --max-results 20
```

---

## Detailed Setup

### 1. Prerequisites

**Required:**
- Python 3.11 or higher
- pip (Python package manager)
- Git

**Optional:**
- Docker (for containerized deployment)
- Redis (for Celery task queue)

### 2. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 3. Set Up Supabase Database

**Create Supabase Project:**
1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Go to SQL Editor
4. Copy and run this schema:

```sql
-- Leads Table
CREATE TABLE leads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name TEXT NOT NULL,
    website_url TEXT UNIQUE,
    contact_email TEXT,
    contact_phone TEXT,
    industry TEXT,
    location TEXT,
    scrape_source TEXT,
    website_content TEXT,
    ai_score INTEGER CHECK (ai_score BETWEEN 0 AND 100),
    status TEXT DEFAULT 'discovered',
    tags TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_contact_at TIMESTAMPTZ
);

-- Conversations Table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lead_id UUID REFERENCES leads(id) ON DELETE CASCADE,
    message_body TEXT NOT NULL,
    direction TEXT CHECK (direction IN ('outbound', 'inbound')),
    channel TEXT CHECK (channel IN ('email', 'whatsapp')),
    sentiment TEXT,
    ai_generated BOOLEAN DEFAULT false,
    human_reviewed BOOLEAN DEFAULT false,
    sent_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent Activity Log
CREATE TABLE agent_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    action_type TEXT,
    lead_id UUID REFERENCES leads(id),
    details JSONB,
    timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Blacklist Table
CREATE TABLE blacklist (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE,
    reason TEXT,
    added_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_conversations_lead ON conversations(lead_id);
CREATE INDEX idx_logs_timestamp ON agent_logs(timestamp DESC);
```

**Get API Keys:**
1. Go to Settings > API
2. Copy `Project URL` and `anon public` key
3. Add to `.env` file

---

## Configuration

### Environment Variables

Create `.env` file in the root directory:

```bash
# Copy example
cp .env.example .env

# Edit with your values
nano .env  # or use your preferred editor
```

**Essential Configuration:**

```env
# Supabase (Required)
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your-anon-key-here
SUPABASE_SERVICE_KEY=your-service-key-here

# Google Gemini (Required for AI features)
GEMINI_API_KEY=your-gemini-key-here

# Gmail (Required for email sending)
GMAIL_CLIENT_ID=your-client-id.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=your-client-secret
GMAIL_FROM_EMAIL=your-email@gmail.com
```

### Getting API Keys

**1. Google Gemini API:**
- Visit [aistudio.google.com](https://aistudio.google.com)
- Click "Get API Key"
- Free tier: 15 requests/minute

**2. Gmail API:**
```bash
# Step 1: Enable Gmail API
- Go to console.cloud.google.com
- Create new project
- Enable Gmail API
- Create OAuth 2.0 credentials

# Step 2: Get refresh token
# Run this helper script:
python scripts/gmail_auth.py
# Follow browser prompts
# Copy refresh_token to .env
```

**3. WhatsApp (Optional):**
- Go to [developers.facebook.com](https://developers.facebook.com)
- Create Business App
- Add WhatsApp product
- Get access token and phone number ID

---

## Running Locally

### Start the API Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Run the Scraper

```bash
# Basic usage
python scraper/main.py "your search query" "location"

# Examples
python scraper/main.py "digital marketing agencies" "New York, USA" --max-results 50
python scraper/main.py "SaaS companies" "San Francisco" --max-results 100

# With options
python scraper/main.py "tech startups" "London" \
  --max-results 100 \
  --headless  # Run browser without GUI
```

### Access the API

- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **API Base:** http://localhost:8000/api/v1

---

## Deployment

### Option 1: Railway (Recommended for Backend)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Deploy
railway up

# Set environment variables in Railway dashboard
```

**Railway Configuration:**
1. Add all environment variables from `.env`
2. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Enable automatic deployments

### Option 2: Docker

```bash
# Build image
docker build -t lead-engine-backend .

# Run container
docker run -p 8000:8000 --env-file .env lead-engine-backend

# Or use docker-compose
docker-compose up -d
```

### Option 3: VPS (DigitalOcean, AWS EC2, etc.)

```bash
# SSH into server
ssh user@your-server-ip

# Clone repo
git clone <your-repo-url>
cd lead-engine-backend

# Run setup script
./scripts/init.sh

# Install supervisor for process management
sudo apt install supervisor

# Create supervisor config
sudo nano /etc/supervisor/conf.d/lead-engine.conf
```

**Supervisor Config:**
```ini
[program:lead-engine-api]
command=/home/user/lead-engine-backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
directory=/home/user/lead-engine-backend
user=user
autostart=true
autorestart=true
stderr_logfile=/var/log/lead-engine-api.err.log
stdout_logfile=/var/log/lead-engine-api.out.log
```

```bash
# Start the service
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start lead-engine-api
```

---

## API Documentation

### Key Endpoints

#### Leads
- `GET /api/v1/leads` - List all leads
- `GET /api/v1/leads/{id}` - Get specific lead
- `POST /api/v1/leads` - Create new lead
- `PATCH /api/v1/leads/{id}` - Update lead
- `POST /api/v1/leads/{id}/analyze` - Analyze lead with AI

#### Messages
- `POST /api/v1/messages/send-email` - Send email
- `POST /api/v1/messages/send-whatsapp` - Send WhatsApp
- `POST /api/v1/messages/bulk-send-email` - Bulk email send

#### Analytics
- `GET /api/v1/analytics/stats` - Dashboard statistics
- `GET /api/v1/analytics/conversion-funnel` - Conversion metrics
- `GET /api/v1/analytics/response-rates` - Response rate analysis

#### Agent
- `GET /api/v1/agent/status` - Agent status
- `POST /api/v1/agent/start` - Start scraper
- `POST /api/v1/agent/stop` - Stop scraper
- `GET /api/v1/agent/logs` - Activity logs

### Example API Usage

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get all leads
response = requests.get(f"{BASE_URL}/leads")
leads = response.json()

# Analyze a lead
response = requests.post(f"{BASE_URL}/leads/{lead_id}/analyze")
analysis = response.json()

# Send email
payload = {
    "lead_id": "lead-uuid",
    "subject": "Great to connect!",
    "body": "Hi there, I saw your work and...",
}
response = requests.post(f"{BASE_URL}/messages/send-email", json=payload)
```

---

## Troubleshooting

### Common Issues

**1. Playwright browsers not installed**
```bash
playwright install chromium
```

**2. Supabase connection error**
```bash
# Check credentials
python -c "
from supabase import create_client
import os
from dotenv import load_dotenv
load_dotenv()
client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
print('✓ Connected')
"
```

**3. Gmail API not working**
- Ensure OAuth consent screen is configured
- Refresh token must be valid
- Gmail API must be enabled in Google Cloud Console

**4. Scraper fails on headless mode**
```bash
# Run with visible browser for debugging
python scraper/main.py "query" "location"  # No --headless flag
```

**5. Rate limit errors**
- Add delays between requests
- Reduce max_results
- Check API quotas

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
export DEBUG=True

# Run with verbose output
uvicorn app.main:app --reload --log-level debug
```

### Check Logs

```bash
# View API logs
tail -f logs/app.log

# View error logs
tail -f logs/error.log

# In production (supervisor)
sudo tail -f /var/log/lead-engine-api.out.log
```

---

## Performance Optimization

### 1. Database Indexing
Already included in schema. Verify with:
```sql
SELECT * FROM pg_indexes WHERE tablename IN ('leads', 'conversations', 'agent_logs');
```

### 2. Caching (Redis)
```bash
# Install Redis
docker run -d -p 6379:6379 redis:alpine

# Update .env
REDIS_URL=redis://localhost:6379/0
```

### 3. Rate Limiting
Built-in rate limiting prevents API abuse:
- Email: 50/hour
- WhatsApp: 20/hour
- Scraper: 500/day

---

## Security Best Practices

1. **Never commit `.env` file**
2. **Use service role key only on backend**
3. **Enable Supabase RLS policies**
4. **Rotate API keys regularly**
5. **Use HTTPS in production**
6. **Enable CORS only for your frontend domain**

---

## Next Steps

1. **Connect Frontend:** Deploy Next.js dashboard
2. **Set Up Webhooks:** Configure Gmail/WhatsApp webhooks
3. **Enable Monitoring:** Add Sentry for error tracking
4. **Schedule Scraping:** Use cron jobs or Celery
5. **Add More Sources:** LinkedIn, Yelp, Yellow Pages

---

## Support

- GitHub Issues: [your-repo]/issues
- Email: your-email@domain.com
- Documentation: Link to full docs

---

## License

Proprietary - All Rights Reserved
