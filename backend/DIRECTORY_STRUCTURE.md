# Lead Engine Backend - Complete File Structure

```
lead-engine-backend/
│
├── app/                                 # Main application package
│   ├── __init__.py                     # Package initialization
│   ├── main.py                         # FastAPI application entry point
│   │
│   ├── api/                            # API routes
│   │   ├── __init__.py
│   │   └── v1/                         # API version 1
│   │       ├── __init__.py
│   │       ├── router.py               # Main API router
│   │       └── endpoints/              # Individual endpoint modules
│   │           ├── __init__.py
│   │           ├── leads.py            # Lead management endpoints
│   │           ├── messages.py         # Email/WhatsApp sending
│   │           ├── analytics.py        # Dashboard statistics
│   │           ├── agent.py            # Agent control
│   │           └── webhooks.py         # Webhook handlers
│   │
│   ├── core/                           # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py                   # App configuration
│   │   ├── logging.py                  # Logging setup
│   │   └── database.py                 # Supabase client
│   │
│   ├── models/                         # Data models
│   │   ├── __init__.py
│   │   └── schemas.py                  # Pydantic models
│   │
│   └── services/                       # Business logic services
│       ├── __init__.py
│       ├── ai_engine.py                # AI analysis & message generation
│       ├── gmail_service.py            # Gmail API integration
│       └── whatsapp_service.py         # WhatsApp API integration
│
├── scraper/                            # Web scraping module
│   ├── __init__.py
│   ├── lead_hunter.py                  # Main scraper class
│   └── main.py                         # CLI tool for scraping
│
├── tests/                              # Test suite
│   ├── __init__.py
│   ├── conftest.py                     # Pytest configuration
│   └── test_api.py                     # API endpoint tests
│
├── scripts/                            # Utility scripts
│   ├── init.sh                         # Setup initialization script
│   └── deploy_railway.sh               # Railway deployment script
│
├── logs/                               # Log files (git-ignored)
│   ├── app.log                         # Application logs
│   └── error.log                       # Error logs
│
├── .env.example                        # Environment variables template
├── .env                                # Actual environment variables (git-ignored)
├── .gitignore                          # Git ignore rules
├── requirements.txt                    # Python dependencies
├── Dockerfile                          # Docker configuration
├── docker-compose.yml                  # Docker Compose setup
├── README.md                           # Project overview
└── SETUP_GUIDE.md                      # Detailed setup instructions
```

---

## File Descriptions

### Application Core (`app/`)

| File | Purpose | Key Functions |
|------|---------|---------------|
| `main.py` | FastAPI app initialization | Application startup, middleware, global handlers |
| `core/config.py` | Configuration management | Settings class, environment variables |
| `core/logging.py` | Logging configuration | Loguru setup, Sentry integration |
| `core/database.py` | Database operations | Supabase CRUD operations, query helpers |

### API Endpoints (`app/api/v1/endpoints/`)

| File | Endpoints | Purpose |
|------|-----------|---------|
| `leads.py` | `/leads/*` | CRUD operations for leads |
| `messages.py` | `/messages/*` | Email/WhatsApp sending |
| `analytics.py` | `/analytics/*` | Dashboard statistics, metrics |
| `agent.py` | `/agent/*` | Scraper control, status monitoring |
| `webhooks.py` | `/webhooks/*` | Gmail/WhatsApp webhooks |

### Services (`app/services/`)

| File | Purpose | Key Methods |
|------|---------|-------------|
| `ai_engine.py` | AI operations | `analyze_lead()`, `generate_message()`, `analyze_sentiment()` |
| `gmail_service.py` | Email sending | `send_email()`, `parse_incoming_message()` |
| `whatsapp_service.py` | WhatsApp messaging | `send_message()`, `verify_webhook()` |

### Data Models (`app/models/`)

| Class | Purpose |
|-------|---------|
| `LeadBase` | Lead data structure |
| `ConversationBase` | Conversation/message data |
| `AIAnalysisRequest` | AI analysis input |
| `AgentStatus` | Scraper status info |

### Scraper (`scraper/`)

| File | Purpose | Key Methods |
|------|---------|-------------|
| `lead_hunter.py` | Web scraping logic | `scrape_google_maps()`, `scrape_website()`, `validate_email()` |
| `main.py` | CLI interface | Argument parsing, execution |

---

## Data Flow

```
┌─────────────────┐
│  User Request   │
└────────┬────────┘
         │
         v
┌─────────────────┐
│   FastAPI App   │
│    (main.py)    │
└────────┬────────┘
         │
         v
┌─────────────────┐
│  API Endpoint   │
│  (endpoints/)   │
└────────┬────────┘
         │
         v
┌─────────────────┐     ┌──────────────┐
│    Service      │────>│  AI Engine   │
│  (services/)    │     └──────────────┘
└────────┬────────┘
         │
         v
┌─────────────────┐     ┌──────────────┐
│   Database      │────>│  Supabase    │
│  (database.py)  │     └──────────────┘
└─────────────────┘
```

---

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables (credentials, config) |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container image definition |
| `docker-compose.yml` | Multi-container orchestration |
| `.gitignore` | Files to exclude from version control |

---

## Running Components

### Start API Server
```bash
uvicorn app.main:app --reload --port 8000
```

### Run Scraper
```bash
python scraper/main.py "query" "location" --max-results 50
```

### Run Tests
```bash
pytest tests/
```

### Docker Deployment
```bash
docker-compose up -d
```

---

## Key Dependencies

**Core Framework:**
- FastAPI: Web framework
- Uvicorn: ASGI server
- Pydantic: Data validation

**Database & Storage:**
- Supabase: PostgreSQL database + auth
- Redis: Caching & task queue

**AI & Scraping:**
- Google Generative AI: Gemini API
- Playwright: Web scraping
- BeautifulSoup: HTML parsing

**Communication:**
- Google API Client: Gmail integration
- HTTPX: HTTP client for WhatsApp API

**Utilities:**
- Loguru: Advanced logging
- Python-dotenv: Environment management
- Celery: Background tasks

---

## Environment Variables Reference

### Required
```env
SUPABASE_URL            # Supabase project URL
SUPABASE_KEY            # Supabase anon key
GEMINI_API_KEY          # Google Gemini API key
GMAIL_CLIENT_ID         # Gmail OAuth client ID
GMAIL_CLIENT_SECRET     # Gmail OAuth secret
```

### Optional
```env
WHATSAPP_ACCESS_TOKEN   # WhatsApp Cloud API token
REDIS_URL               # Redis connection string
SENTRY_DSN              # Sentry error tracking
```

---

## Development Workflow

1. **Setup:** Run `./scripts/init.sh`
2. **Configure:** Edit `.env` with credentials
3. **Develop:** Edit code in `app/`
4. **Test:** Run `pytest tests/`
5. **Run:** Start with `uvicorn app.main:app --reload`
6. **Scrape:** Execute `python scraper/main.py ...`
7. **Deploy:** Push to Railway/Docker

---

## Production Checklist

- [ ] All environment variables configured
- [ ] Database schema deployed to Supabase
- [ ] Gmail OAuth credentials obtained
- [ ] WhatsApp webhook verified (if using)
- [ ] Sentry error tracking enabled
- [ ] Rate limiting configured
- [ ] HTTPS enabled
- [ ] Logs directory writable
- [ ] Backup strategy in place

---

## Maintenance Tasks

**Daily:**
- Monitor error logs
- Check agent status
- Review new leads

**Weekly:**
- Analyze conversion rates
- Update blacklist
- Optimize AI prompts

**Monthly:**
- Rotate API keys
- Database cleanup (archive old leads)
- Performance optimization

---

## Scaling Considerations

**Current Setup (Free Tier):**
- Handles: 500 leads/day
- Cost: $0/month
- Limitations: Single worker, no horizontal scaling

**Scale to 5,000 leads/day:**
- Add Redis caching
- Use Celery workers
- Upgrade Railway to $5/month
- Cost: ~$10/month

**Enterprise (50,000+ leads/day):**
- Kubernetes deployment
- Multiple scraper instances
- Dedicated PostgreSQL
- Cost: $100-500/month

---

This structure provides a solid foundation for building a professional, scalable lead generation engine while staying within free tiers for initial development and testing.
