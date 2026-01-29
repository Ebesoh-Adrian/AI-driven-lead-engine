# 📦 Complete Dependency List - Lead Engine Backend

## System Requirements

| Item | Version | Download Link |
|------|---------|--------------|
| **Python** | 3.11+ | https://www.python.org/downloads/ |
| **pip** | 23.0+ | (Included with Python) |
| **Git** | Latest | https://git-scm.com/downloads |

---

## All Python Packages (40+ packages)

### Installation Command
```bash
pip install -r requirements.txt
```

---

## Core Framework (5 packages)

```
fastapi==0.109.0              # Web framework
uvicorn[standard]==0.27.0     # ASGI server  
pydantic==2.5.3               # Data validation
pydantic-settings==2.1.0      # Settings management
python-dotenv==1.0.0          # Environment variables
```

**Purpose:** Run the FastAPI web server

---

## Database & Storage (2 packages)

```
supabase==2.3.4               # Supabase client
asyncpg==0.29.0               # PostgreSQL async driver
```

**Purpose:** Connect to Supabase database

---

## AI & Machine Learning (3 packages)

```
google-generativeai==0.3.2    # Google Gemini API
langchain==0.1.4              # AI framework
langchain-google-genai==0.0.6 # Langchain + Gemini
```

**Purpose:** AI lead analysis, message generation, sentiment analysis

---

## Web Scraping (4 packages)

```
playwright==1.41.0            # Browser automation
beautifulsoup4==4.12.3        # HTML parsing
lxml==5.1.0                   # XML/HTML parser
selenium==4.17.2              # Browser control
```

**Purpose:** Scrape leads from Google Maps and websites

**Extra Step:** After installing, run:
```bash
playwright install chromium
```

---

## HTTP Clients (3 packages)

```
httpx==0.26.0                 # Modern HTTP client
requests==2.31.0              # Traditional HTTP library
aiohttp==3.9.1                # Async HTTP client
```

**Purpose:** Make API calls to WhatsApp, webhooks, etc.

---

## Gmail Integration (4 packages)

```
google-auth==2.27.0           # Google authentication
google-auth-oauthlib==1.2.0   # OAuth 2.0 flow
google-auth-httplib2==0.2.0   # HTTP transport
google-api-python-client==2.115.0  # Gmail API client
```

**Purpose:** Send emails via Gmail API

---

## WhatsApp Integration (1 package)

```
twilio==8.11.1                # WhatsApp Cloud API
```

**Purpose:** Send WhatsApp messages (optional)

---

## Security & Auth (3 packages)

```
python-jose[cryptography]==3.3.0   # JWT tokens
passlib[bcrypt]==1.7.4             # Password hashing
email-validator==2.1.0.post1       # Email validation
```

**Purpose:** API authentication and validation

---

## Utilities (5 packages)

```
loguru==0.7.2                 # Advanced logging
python-multipart==0.0.6       # File uploads
python-dateutil==2.8.2        # Date utilities
pytz==2023.3                  # Timezone support
sentry-sdk==1.40.0            # Error monitoring (optional)
```

**Purpose:** Logging, file handling, timezones

---

## Data Processing (3 packages)

```
pandas==2.2.0                 # Data manipulation
numpy==1.26.3                 # Numerical computing
orjson==3.9.12                # Fast JSON parsing
```

**Purpose:** Process scraped data

---

## Background Tasks (2 packages - Optional)

```
celery==5.3.6                 # Task queue
redis==5.0.1                  # Cache & broker
```

**Purpose:** Background job processing

**Note:** Requires Redis server running

---

## Testing (4 packages - Optional)

```
pytest==7.4.4                 # Testing framework
pytest-asyncio==0.23.3        # Async test support
pytest-cov==4.1.0             # Coverage reporting
pytest-mock==3.12.0           # Mocking utilities
```

**Purpose:** Run automated tests

---

## File Processing (2 packages - Optional)

```
openpyxl==3.1.2               # Excel files
PyPDF2==3.0.1                 # PDF processing
```

**Purpose:** Handle Excel and PDF files

---

## Rate Limiting (1 package)

```
slowapi==0.1.9                # API rate limiting
```

**Purpose:** Prevent API abuse

---

## Development Tools (3 packages - Optional)

```
black==23.12.1                # Code formatter
flake8==7.0.0                 # Code linter
mypy==1.8.0                   # Type checker
```

**Purpose:** Code quality and formatting

---

## Installation Size

- **Total packages:** 40+ (with dependencies: 100+)
- **Disk space:** ~500 MB
- **Installation time:** 5-10 minutes
- **Internet required:** Yes (for download)

---

## Quick Install Guide

### Step 1: Install Python
```bash
# Download from https://www.python.org/downloads/
# Version 3.11 or 3.12
# ✅ Check "Add Python to PATH"
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat

# Mac/Linux
source venv/bin/activate
```

### Step 3: Install All Packages
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install everything
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Step 4: Verify Installation
```bash
# Check Python
python --version

# Check uvicorn
uvicorn --version

# Check playwright
playwright --version

# Test imports
python -c "import fastapi, supabase, google.generativeai; print('✓ Success')"
```

---

## Troubleshooting

### Package won't install?
```bash
# Try upgrading pip
python -m pip install --upgrade pip

# Install one by one to find the issue
pip install fastapi
pip install uvicorn[standard]
# etc...
```

### Missing Visual C++ compiler?
- Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Install "Desktop development with C++"

### Playwright fails?
```bash
# Try with python -m
python -m playwright install chromium

# Or install all browsers
python -m playwright install
```

### Permission errors?
```bash
# Run as administrator (Windows)
# Or use --user flag
pip install --user -r requirements.txt
```

---

## Package Purpose Summary

| Package | What It Does |
|---------|-------------|
| **FastAPI** | Creates REST API endpoints |
| **Uvicorn** | Runs the web server |
| **Supabase** | Connects to database |
| **Gemini AI** | Analyzes leads with AI |
| **Playwright** | Scrapes websites |
| **Gmail API** | Sends emails |
| **Twilio** | Sends WhatsApp messages |
| **Loguru** | Logs everything |
| **Pydantic** | Validates data |
| **Pytest** | Runs tests |

---

## Free Tier Limits

| Service | Free Limit | Paid Starts At |
|---------|-----------|----------------|
| Supabase | 500MB DB, 2GB bandwidth | $25/month |
| Gemini AI | 15 requests/min | Free! |
| Gmail API | 2,000 emails/day | Free! |
| WhatsApp | 1,000 messages/month | $0.005/msg |
| Railway | 500 hours/month | $5/month |

---

## Optional Components

You can skip these if not needed:

❌ **Celery + Redis** - Only for background jobs
❌ **Twilio** - Only if using WhatsApp
❌ **Pytest** - Only for testing
❌ **Sentry** - Only for error monitoring
❌ **Black/Flake8** - Only for development

**Minimum installation:**
- FastAPI
- Uvicorn
- Supabase
- Gemini AI
- Playwright
- Gmail API

This is enough to get started!

---

## After Installation

✅ All packages installed
✅ Virtual environment created
✅ Playwright browsers downloaded

**Next steps:**
1. Configure .env file
2. Set up Supabase database
3. Get API keys
4. Run: `uvicorn app.main:app --reload`

---

## Memory & Performance

**RAM Required:**
- Minimum: 4GB
- Recommended: 8GB
- Optimal: 16GB

**CPU:**
- Minimum: Dual-core
- Recommended: Quad-core

**Disk:**
- Python + packages: ~500MB
- Playwright browsers: ~300MB
- Logs & data: Variable
- **Total:** ~1GB minimum

---

## Version Compatibility

✅ **Python 3.11** - Recommended
✅ **Python 3.12** - Fully compatible
⚠️ **Python 3.10** - May work, not tested
❌ **Python 3.9 or older** - Not compatible

**Windows:** 10, 11
**macOS:** 10.15+
**Linux:** Ubuntu 20.04+, Debian 10+

---

## Package Update Strategy

```bash
# Check outdated packages
pip list --outdated

# Update specific package
pip install --upgrade package-name

# Update all packages (risky!)
pip install --upgrade -r requirements.txt

# Freeze new versions
pip freeze > requirements.txt
```

⚠️ **Warning:** Updating all packages may break compatibility

---

## Support

If installation fails:
1. Read error message carefully
2. Check WINDOWS_INSTALLATION.md
3. Search error on Google
4. Ensure Python is in PATH
5. Run as administrator (Windows)

**Common fix:** Restart terminal after Python installation

---

This covers ALL dependencies needed for the project! 🚀