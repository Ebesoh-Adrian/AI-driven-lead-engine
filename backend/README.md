# Lead Engine Backend

FastAPI-based backend for the AI-Driven Lead Generation Engine.

## Architecture Overview

```
backend/
├── app/
│   ├── api/              # API endpoints
│   ├── core/             # Core functionality
│   ├── services/         # Business logic
│   ├── models/           # Data models
│   └── utils/            # Helper functions
├── scraper/              # Lead scraping module
├── tests/                # Test suite
└── scripts/              # Utility scripts
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Set up environment variables
cp .env.example .env
# Edit .env with your credentials

# Run database migrations (if using Alembic)
# alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000

# Start scraper (separate process)
python scraper/main.py
```

## API Endpoints

### Lead Management
- `GET /api/leads` - List all leads
- `GET /api/leads/{id}` - Get specific lead
- `POST /api/leads/analyze` - Analyze lead with AI
- `PATCH /api/leads/{id}` - Update lead status

### Messaging
- `POST /api/messages/send-email` - Send email to lead
- `POST /api/messages/send-whatsapp` - Send WhatsApp message
- `POST /api/messages/webhook/gmail` - Gmail reply webhook
- `POST /api/messages/webhook/whatsapp` - WhatsApp reply webhook

### Analytics
- `GET /api/analytics/stats` - Get dashboard statistics
- `GET /api/analytics/conversion-funnel` - Conversion metrics

### Agent Control
- `POST /api/agent/start` - Start scraper
- `POST /api/agent/stop` - Stop scraper
- `GET /api/agent/status` - Get agent status
- `GET /api/agent/logs` - Get recent activity logs

## Environment Variables

See `.env.example` for required configuration.

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_ai_engine.py
```

## Deployment

### Railway
```bash
railway login
railway init
railway up
```

### Docker
```bash
docker build -t lead-engine-backend .
docker run -p 8000:8000 lead-engine-backend
```

## License

Proprietary - All Rights Reserved
