# 🚀 Quick Start - Lead Engine Backend

Get up and running in 5 minutes!

## Prerequisites

- Python 3.11+
- Git
- Terminal/Command Line

## Step-by-Step Setup

### 1. Clone & Navigate
```bash
cd lead-engine-backend
```

### 2. Run Auto-Setup
```bash
chmod +x scripts/init.sh
./scripts/init.sh
```

### 3. Configure Environment
```bash
# Edit .env file with your credentials
nano .env  # or use any text editor
```

**Minimum required:**
```env
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your-key-here
GEMINI_API_KEY=your-gemini-key
GMAIL_FROM_EMAIL=your-email@gmail.com
```

### 4. Set Up Database
1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Go to SQL Editor
4. Copy schema from `SETUP_GUIDE.md` section 3
5. Run the SQL

### 5. Start the Server
```bash
source venv/bin/activate  # Activate virtual environment
uvicorn app.main:app --reload
```

🎉 Server running at: http://localhost:8000

### 6. Test the API
```bash
# In a new terminal
curl http://localhost:8000/health
```

### 7. Run Your First Scrape
```bash
python scraper/main.py "digital marketing agencies" "New York" --max-results 10
```

## Next Steps

1. **View API Docs:** http://localhost:8000/docs
2. **Read Full Setup:** See `SETUP_GUIDE.md`
3. **Connect Frontend:** Deploy Next.js dashboard
4. **Configure Gmail:** Follow Gmail OAuth setup in `SETUP_GUIDE.md`

## Common Commands

```bash
# Start server
uvicorn app.main:app --reload

# Run scraper
python scraper/main.py "query" "location" --max-results 50

# Run tests
pytest tests/

# Check logs
tail -f logs/app.log
```

## Getting Help

- 📖 **Full Documentation:** `SETUP_GUIDE.md`
- 🗂️ **File Structure:** `DIRECTORY_STRUCTURE.md`
- 📋 **Project Overview:** `README.md`

## What's Included

✅ FastAPI backend with 20+ endpoints
✅ AI-powered lead analysis (Google Gemini)
✅ Google Maps scraper
✅ Gmail integration for emails
✅ WhatsApp Cloud API support
✅ Real-time activity logging
✅ Analytics dashboard endpoints
✅ Complete test suite
✅ Docker deployment ready

## Architecture

```
Scraper → Supabase → FastAPI → AI Analysis → Email/WhatsApp
                        ↓
                   Dashboard
```

## Free Tier Limits

- **Supabase:** 500MB database, 2GB bandwidth
- **Gemini:** 15 requests/min
- **Gmail:** 2,000 emails/day
- **Railway:** 500 hours/month
- **Total Cost:** $0/month

## Production Deployment

**Option 1: Railway (Recommended)**
```bash
railway login
railway init
railway up
```

**Option 2: Docker**
```bash
docker-compose up -d
```

**Option 3: VPS**
See `SETUP_GUIDE.md` section on VPS deployment

---

**Ready to build? Let's go! 🚀**
