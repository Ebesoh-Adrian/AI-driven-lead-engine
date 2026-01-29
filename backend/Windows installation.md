# Complete Installation Guide - Lead Engine Backend (Windows)

## Prerequisites Installation

### 1. Install Python 3.11+

**Download Python:**
- Go to https://www.python.org/downloads/
- Download Python 3.11 or newer (3.12 recommended)
- **IMPORTANT:** Check "Add Python to PATH" during installation

**Verify Installation:**
```powershell
python --version
# Should show: Python 3.11.x or 3.12.x

pip --version
# Should show: pip 23.x.x
```

If `python` doesn't work, try:
```powershell
python3 --version
py --version
```

### 2. Install Git (Optional but recommended)

**Download Git:**
- Go to https://git-scm.com/download/win
- Download and install
- Use default settings

**Verify:**
```powershell
git --version
```

---

## Project Setup

### Step 1: Extract the Project

```powershell
# Navigate to your extracted folder
cd C:\path\to\lead-engine-backend
```

### Step 2: Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate it (PowerShell)
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again
.\venv\Scripts\Activate.ps1

# You should see (venv) at the start of your prompt
```

**Alternative activation methods:**
```powershell
# CMD (Command Prompt)
venv\Scripts\activate.bat

# Git Bash
source venv/Scripts/activate
```

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install All Dependencies

```powershell
# Install from requirements.txt
pip install -r requirements.txt
```

This will install **ALL** of these packages:

#### Core Framework (Required)
```
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0
```

#### Database (Required)
```
supabase==2.3.4
asyncpg==0.29.0
```

#### AI & NLP (Required)
```
google-generativeai==0.3.2
langchain==0.1.4
langchain-google-genai==0.0.6
```

#### Web Scraping (Required)
```
playwright==1.41.0
beautifulsoup4==4.12.3
lxml==5.1.0
selenium==4.17.2
```

#### HTTP & Requests (Required)
```
httpx==0.26.0
requests==2.31.0
aiohttp==3.9.1
```

#### Email (Required for Gmail)
```
google-auth==2.27.0
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
google-api-python-client==2.115.0
```

#### WhatsApp (Optional)
```
twilio==8.11.1
```

#### Utilities (Required)
```
python-dotenv==1.0.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
email-validator==2.1.0.post1
loguru==0.7.2
```

#### Testing (Optional - for development)
```
pytest==7.4.4
pytest-asyncio==0.23.3
pytest-cov==4.1.0
pytest-mock==3.12.0
```

#### Data Processing (Required)
```
pandas==2.2.0
numpy==1.26.3
python-dateutil==2.8.2
pytz==2023.3
```

### Step 5: Install Playwright Browsers

```powershell
# This downloads Chromium browser for scraping
playwright install chromium
```

**If this fails:**
```powershell
# Try with python -m
python -m playwright install chromium

# Or install all browsers
python -m playwright install
```

---

## Installation Troubleshooting

### Issue 1: "pip not recognized"

```powershell
# Use python -m pip instead
python -m pip install -r requirements.txt
```

### Issue 2: "Cannot activate virtual environment"

```powershell
# Change execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use CMD instead of PowerShell
cmd
cd C:\path\to\lead-engine-backend
venv\Scripts\activate.bat
```

### Issue 3: "Microsoft Visual C++ required"

Some packages need C++ compiler. Download:
- https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Install "Desktop development with C++"

### Issue 4: Installation fails for specific package

```powershell
# Install packages one by one to identify the issue
pip install fastapi
pip install uvicorn[standard]
pip install supabase
# etc...
```

### Issue 5: "playwright install" fails

```powershell
# Update pip and try again
python -m pip install --upgrade pip
python -m pip install --upgrade playwright
python -m playwright install chromium
```

---

## Configuration

### Step 6: Create .env File

```powershell
# Copy the example
copy .env.example .env

# Edit with Notepad
notepad .env
```

**Minimum configuration needed:**

```env
# Application Settings
APP_NAME=Lead Engine API
APP_ENV=development
DEBUG=True
API_VERSION=v1
PORT=8000

# Security
SECRET_KEY=your-secret-key-change-this
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Supabase (REQUIRED)
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_KEY=your-supabase-service-key

# Google Gemini AI (REQUIRED for AI features)
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-1.5-flash

# Gmail API (REQUIRED for email)
GMAIL_CLIENT_ID=your-client-id.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=your-client-secret
GMAIL_REDIRECT_URI=http://localhost:8000/auth/gmail/callback
GMAIL_REFRESH_TOKEN=your-refresh-token
GMAIL_FROM_EMAIL=your-email@gmail.com

# WhatsApp (Optional)
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_BUSINESS_ACCOUNT_ID=
WHATSAPP_VERIFY_TOKEN=

# Redis (Optional - for production)
REDIS_URL=redis://localhost:6379/0

# Celery (Optional - for background tasks)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Scraping Configuration
SCRAPER_MAX_RESULTS=50
SCRAPER_DELAY_MS=2000
SCRAPER_HEADLESS=True
SCRAPER_USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36

# Rate Limiting
RATE_LIMIT_EMAILS_PER_HOUR=50
RATE_LIMIT_WHATSAPP_PER_HOUR=20
RATE_LIMIT_SCRAPER_PER_DAY=500

# AI Configuration
AI_LEAD_SCORE_THRESHOLD=60
AI_MAX_TOKENS=500
AI_TEMPERATURE=0.7

# Monitoring
SENTRY_DSN=
LOG_LEVEL=INFO

# Feature Flags
ENABLE_AUTO_SEND=False
ENABLE_SENTIMENT_ANALYSIS=True
ENABLE_BLACKLIST_CHECK=True
```

---

## Getting API Keys

### 1. Supabase (Free)

**Steps:**
1. Go to https://supabase.com
2. Sign up / Log in
3. Click "New Project"
4. Fill in details and create
5. Go to "Settings" → "API"
6. Copy:
   - Project URL → `SUPABASE_URL`
   - `anon` `public` key → `SUPABASE_KEY`
   - `service_role` `secret` key → `SUPABASE_SERVICE_KEY`

### 2. Google Gemini API (Free)

**Steps:**
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Copy the key → `GEMINI_API_KEY`

**Free Tier:** 15 requests per minute

### 3. Gmail API (Free)

**Steps:**
1. Go to https://console.cloud.google.com
2. Create new project or select existing
3. Enable "Gmail API"
4. Create "OAuth 2.0 Client ID" credentials
5. Set redirect URI: `http://localhost:8000/auth/gmail/callback`
6. Download credentials
7. Copy:
   - Client ID → `GMAIL_CLIENT_ID`
   - Client Secret → `GMAIL_CLIENT_SECRET`

**Getting Refresh Token:**
```powershell
# We'll need to create an auth script
# See next section
```

### 4. WhatsApp Cloud API (Optional - Free 1000 msgs/month)

**Steps:**
1. Go to https://developers.facebook.com
2. Create app → Business → WhatsApp
3. Get:
   - Access Token
   - Phone Number ID
   - Business Account ID

---

## Database Setup

### Step 7: Set Up Supabase Database

1. Go to your Supabase project
2. Click "SQL Editor"
3. Copy and paste this schema:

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

-- Indexes for performance
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_conversations_lead ON conversations(lead_id);
CREATE INDEX idx_logs_timestamp ON agent_logs(timestamp DESC);
```

4. Click "Run"
5. Verify tables were created under "Table Editor"

---

## Running the Application

### Step 8: Start the API Server

```powershell
# Make sure virtual environment is activated
# You should see (venv) in your prompt

# If not activated:
.\venv\Scripts\Activate.ps1

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 9: Test the API

**Open a new PowerShell window:**

```powershell
# Test health check
curl http://localhost:8000/health

# Or open in browser:
# http://localhost:8000/docs
```

**Browser Access:**
- API Documentation: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Step 10: Run the Scraper

**In a NEW PowerShell window:**

```powershell
# Navigate to project
cd C:\path\to\lead-engine-backend

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run scraper
python scraper/main.py "marketing agencies" "Lagos, Nigeria" --max-results 20
```

---

## Quick Command Reference

### Daily Commands

```powershell
# Start the API
cd C:\path\to\lead-engine-backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# Run scraper (in new terminal)
.\venv\Scripts\Activate.ps1
python scraper/main.py "your query" "location" --max-results 50

# Run tests
pytest tests/

# Check logs
type logs\app.log
type logs\error.log
```

### Package Management

```powershell
# Install new package
pip install package-name

# Update requirements.txt
pip freeze > requirements.txt

# Install from requirements
pip install -r requirements.txt

# Update all packages
pip list --outdated
pip install --upgrade package-name
```

---

## Complete Dependency List

Here's every package that will be installed:

### Production Dependencies (27 packages)
1. fastapi - Web framework
2. uvicorn - ASGI server
3. pydantic - Data validation
4. pydantic-settings - Settings management
5. supabase - Database client
6. asyncpg - PostgreSQL driver
7. google-generativeai - Gemini AI
8. langchain - AI framework
9. langchain-google-genai - Langchain + Gemini
10. playwright - Web scraping
11. beautifulsoup4 - HTML parsing
12. lxml - XML/HTML parser
13. selenium - Browser automation
14. httpx - HTTP client
15. requests - HTTP library
16. aiohttp - Async HTTP
17. google-auth - Google authentication
18. google-auth-oauthlib - OAuth flow
19. google-auth-httplib2 - HTTP transport
20. google-api-python-client - Gmail API
21. twilio - WhatsApp API
22. python-dotenv - Environment variables
23. python-multipart - File uploads
24. python-jose - JWT tokens
25. passlib - Password hashing
26. email-validator - Email validation
27. loguru - Logging

### Data Processing (3 packages)
28. pandas - Data manipulation
29. numpy - Numerical computing
30. python-dateutil - Date utilities
31. pytz - Timezone support

### Testing (4 packages - Optional)
32. pytest - Testing framework
33. pytest-asyncio - Async tests
34. pytest-cov - Coverage reporting
35. pytest-mock - Mocking

### Additional Dependencies (5 packages)
36. orjson - Fast JSON
37. slowapi - Rate limiting
38. openpyxl - Excel files
39. PyPDF2 - PDF processing
40. sentry-sdk - Error tracking

**Total: 40+ packages** (including sub-dependencies)

---

## Verification Checklist

After installation, verify everything works:

```powershell
# ✅ Check Python
python --version

# ✅ Check pip
pip --version

# ✅ Check virtual environment
# Should show (venv) in prompt

# ✅ Check uvicorn
uvicorn --version

# ✅ Check playwright
playwright --version

# ✅ Test Supabase connection
python -c "from supabase import create_client; print('✓ Supabase OK')"

# ✅ Test imports
python -c "import fastapi, uvicorn, google.generativeai; print('✓ All imports OK')"

# ✅ Start server
uvicorn app.main:app --reload
# Then Ctrl+C to stop

# ✅ Run scraper test
python scraper/main.py "test" "test location" --max-results 1
```

---

## Common Windows-Specific Issues

### Issue: Long Path Names

```powershell
# Enable long paths in Windows
# Run as Administrator:
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
```

### Issue: Antivirus Blocking

- Add project folder to antivirus exclusions
- Especially important for Playwright browser downloads

### Issue: Port 8000 Already in Use

```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill the process
taskkill /PID <process_id> /F

# Or use different port
uvicorn app.main:app --reload --port 8001
```

---

## Next Steps

1. ✅ **All dependencies installed**
2. ✅ **Virtual environment created**
3. ✅ **Configuration file (.env) created**
4. ✅ **Database schema deployed**
5. ✅ **API server running**
6. 🎯 **Start building!**

---

## Getting Help

If you encounter issues:

1. Check the error message carefully
2. Review SETUP_GUIDE.md
3. Search error on Google/StackOverflow
4. Check package documentation
5. Ensure all API keys are correct in .env

---

## Summary

You've installed:
- ✅ Python 3.11+
- ✅ 40+ Python packages
- ✅ Playwright browsers
- ✅ Project configured
- ✅ Database set up
- ✅ Ready to run!

**Your project is now ready to use! 🚀**