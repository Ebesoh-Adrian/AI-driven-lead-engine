# AI-Driven Lead Engine: Complete Project Blueprint

## Executive Summary

**Project Name:** Transparent Agent Engine  
**Timeline:** February 1 - February 28, 2026 (4 weeks)  
**Budget:** $0 (Free tier architecture)  
**Goal:** Launch a functional autonomous lead generation system with real-time monitoring

---

## 1. PROBLEM ANALYSIS

### The Growth Paradox
Small businesses face three conflicting pressures:

1. **Volume Requirement:** Need 100+ outreach messages/week to maintain pipeline
2. **Personalization Demand:** Generic messages have <2% response rates
3. **Time Constraint:** Manual research takes 15-30 minutes per lead

**Current Market Failures:**
- **HubSpot/Salesforce:** $50-1200/month, designed for enterprises
- **Apollo.io:** $49+/month, basic scraping with no AI personalization
- **Cold email tools:** Black-box systems that risk sender reputation
- **Freelancers:** $500-2000/month for manual outreach with inconsistent quality

### The Core Problem
There is no transparent, affordable system that shows you what the AI is doing in real-time while handling the grunt work of lead generation.

---

## 2. SOLUTION ARCHITECTURE

### The Three-Layer System

```
┌─────────────────────────────────────────┐
│  LAYER 1: Next.js Dashboard (The Face) │
│  - Live activity feed                   │
│  - Lead management CRM                  │
│  - Manual override controls             │
└─────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────┐
│  LAYER 2: FastAPI Backend (The Brain)  │
│  - AI decision engine                   │
│  - Message queue manager                │
│  - Sentiment analysis                   │
└─────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────┐
│  LAYER 3: Python Scraper (The Eye)     │
│  - Targeted web crawling                │
│  - Email validation                     │
│  - Data enrichment                      │
└─────────────────────────────────────────┘
```

### Tech Stack (100% Free Tier)

| Component | Tool | Free Limit | Why This Choice |
|-----------|------|------------|-----------------|
| Frontend | Next.js 14 + Vercel | Unlimited hosting | Best DX, instant deploys |
| Backend | FastAPI + Railway | 500 hours/month | Python-native, async support |
| Database | Supabase Postgres | 500MB + 2GB bandwidth | Real-time subscriptions, free auth |
| Scraping | Playwright + Local | Unlimited | Headless browser, anti-detection |
| AI Logic | Google Gemini Flash | 15 RPM free | Best free tier, context window |
| Email | Gmail API | 2000/day | Lands in inbox, not spam |
| WhatsApp | WhatsApp Cloud API | 1000/month free | Official API, business verified |
| Monitoring | Better Stack | 10k events/month | Logs + uptime alerts |

---

## 3. COMPLETE PROJECT TIMELINE

### **Week 1: Foundation (Feb 1-7)**

#### Days 1-2: Data Layer Setup
**Goal:** Create the central nervous system

**Supabase Database Schema:**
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
    scrape_source TEXT, -- 'linkedin', 'yelp', 'google'
    website_content TEXT, -- First 1000 chars
    ai_score INTEGER CHECK (ai_score BETWEEN 0 AND 100),
    status TEXT DEFAULT 'discovered', -- discovered, qualified, contacted, replied, converted, rejected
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
    sentiment TEXT, -- 'positive', 'neutral', 'negative', 'hostile'
    ai_generated BOOLEAN DEFAULT false,
    human_reviewed BOOLEAN DEFAULT false,
    sent_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent Activity Log
CREATE TABLE agent_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    action_type TEXT, -- 'scrape_started', 'email_sent', 'reply_received'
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

**Deliverables:**
- Supabase project created
- Database schema deployed
- Row Level Security (RLS) policies configured
- API keys stored in `.env`

**Time:** 8 hours

---

#### Days 3-4: The Eye (Python Scraper)
**Goal:** Build intelligent web crawler

**File: `scraper/lead_hunter.py`**
```python
import asyncio
from playwright.async_api import async_playwright
from supabase import create_client, Client
import os
from dotenv import load_dotenv
import re
from urllib.parse import urlparse

load_dotenv()

class LeadHunter:
    def __init__(self):
        self.supabase: Client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY")
        )
    
    async def scrape_google_maps(self, query: str, location: str, max_results: int = 50):
        """Scrape businesses from Google Maps"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)  # Show browser for debugging
            page = await browser.new_page()
            
            # Navigate to Google Maps
            search_url = f"https://www.google.com/maps/search/{query}+in+{location}"
            await page.goto(search_url)
            await page.wait_for_timeout(3000)
            
            leads = []
            seen_names = set()
            
            # Scroll to load more results
            for _ in range(max_results // 10):
                await page.mouse.wheel(0, 10000)
                await page.wait_for_timeout(2000)
            
            # Extract business cards
            cards = await page.locator('div[role="article"]').all()
            
            for card in cards[:max_results]:
                try:
                    name = await card.locator('div.fontHeadlineSmall').inner_text()
                    if name in seen_names:
                        continue
                    seen_names.add(name)
                    
                    # Click to get details
                    await card.click()
                    await page.wait_for_timeout(1500)
                    
                    # Extract website
                    website = None
                    try:
                        website_elem = page.locator('a[data-item-id="authority"]')
                        website = await website_elem.get_attribute('href')
                    except:
                        pass
                    
                    # Extract phone
                    phone = None
                    try:
                        phone_elem = page.locator('button[data-item-id^="phone"]')
                        phone = await phone_elem.get_attribute('data-item-id')
                        phone = phone.replace('phone:tel:', '')
                    except:
                        pass
                    
                    lead_data = {
                        'company_name': name,
                        'website_url': website,
                        'contact_phone': phone,
                        'location': location,
                        'scrape_source': 'google_maps'
                    }
                    
                    # If website exists, scrape it for email
                    if website:
                        email = await self.extract_email_from_website(website)
                        lead_data['contact_email'] = email
                    
                    leads.append(lead_data)
                    
                    # Log to Supabase
                    self.supabase.table('leads').upsert(lead_data, on_conflict='website_url').execute()
                    
                    await self.log_activity('scrape_completed', lead_data['company_name'])
                    
                except Exception as e:
                    print(f"Error extracting card: {e}")
                    continue
            
            await browser.close()
            return leads
    
    async def extract_email_from_website(self, url: str) -> str:
        """Visit website and find email"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto(url, timeout=10000)
                content = await page.content()
                
                # Regex to find emails
                emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
                
                # Filter out common non-personal emails
                valid_emails = [e for e in emails if not any(x in e.lower() for x in ['noreply', 'support', 'info'])]
                
                await browser.close()
                return valid_emails[0] if valid_emails else None
            except:
                await browser.close()
                return None
    
    async def log_activity(self, action: str, details: str):
        """Log to agent_logs table"""
        self.supabase.table('agent_logs').insert({
            'action_type': action,
            'details': {'message': details}
        }).execute()

# Run example
async def main():
    hunter = LeadHunter()
    await hunter.scrape_google_maps("marketing agencies", "Lagos", max_results=20)

if __name__ == "__main__":
    asyncio.run(main())
```

**Deliverables:**
- Working scraper for Google Maps
- Email extraction from websites
- Data stored in Supabase
- Activity logging functional

**Time:** 12 hours

---

#### Days 5-7: The Brain (FastAPI Backend)
**Goal:** Build AI decision engine

**File: `backend/main.py`**
```python
from fastapi import FastAPI, BackgroundTasks
from supabase import create_client
import google.generativeai as genai
import os
from pydantic import BaseModel

app = FastAPI()

# Initialize
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

class Lead(BaseModel):
    id: str
    company_name: str
    website_url: str
    website_content: str

@app.post("/analyze-lead")
async def analyze_lead(lead: Lead, background_tasks: BackgroundTasks):
    """AI scores lead quality and generates message"""
    
    # Step 1: Score the lead
    prompt = f"""
    Analyze this business for B2B outreach potential:
    Company: {lead.company_name}
    Website: {lead.website_url}
    Content: {lead.website_content[:500]}
    
    Respond in JSON format:
    {{
        "score": 0-100,
        "reason": "brief explanation",
        "is_qualified": true/false
    }}
    """
    
    response = model.generate_content(prompt)
    analysis = response.text  # Parse JSON in production
    
    # Step 2: Generate personalized message if qualified
    if "true" in analysis.lower():
        message_prompt = f"""
        Write a professional cold email to {lead.company_name}.
        Context: They offer services visible on {lead.website_url}
        Tone: Friendly, specific, under 100 words
        Hook: Mention something specific from their website
        CTA: Book a 15-min call
        """
        
        message = model.generate_content(message_prompt)
        
        # Save to conversations table
        supabase.table('conversations').insert({
            'lead_id': lead.id,
            'message_body': message.text,
            'direction': 'outbound',
            'channel': 'email',
            'ai_generated': True
        }).execute()
        
        return {"status": "qualified", "message": message.text}
    
    return {"status": "rejected", "reason": analysis}

@app.get("/leads/pending")
async def get_pending_leads():
    """Get leads awaiting human review"""
    result = supabase.table('leads').select('*').eq('status', 'qualified').execute()
    return result.data

@app.post("/send-email/{lead_id}")
async def send_email(lead_id: str):
    """Send via Gmail API (implement OAuth separately)"""
    # Gmail API integration here
    pass
```

**Deliverables:**
- FastAPI server deployed on Railway
- AI lead scoring working
- Message generation functional
- Endpoints tested with Postman

**Time:** 16 hours

---

### **Week 2: The Face (Feb 8-14)**

#### Full Next.js Dashboard
**Goal:** Professional UI for monitoring and control

**Key Features:**
1. **Live Activity Feed** (WebSocket from Supabase)
2. **Lead Management Table** (Filter by status)
3. **Message Approval Interface** (Edit AI drafts)
4. **Analytics Dashboard** (Conversion rates)

**File: `frontend/app/dashboard/page.tsx`**
```typescript
'use client'

import { useEffect, useState } from 'react'
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
)

export default function Dashboard() {
  const [leads, setLeads] = useState([])
  const [logs, setLogs] = useState([])

  useEffect(() => {
    // Initial fetch
    fetchLeads()
    fetchLogs()

    // Real-time subscription
    const channel = supabase
      .channel('agent-activity')
      .on('postgres_changes', 
        { event: 'INSERT', schema: 'public', table: 'agent_logs' },
        (payload) => {
          setLogs(prev => [payload.new, ...prev].slice(0, 50))
        }
      )
      .subscribe()

    return () => { supabase.removeChannel(channel) }
  }, [])

  async function fetchLeads() {
    const { data } = await supabase
      .from('leads')
      .select('*')
      .order('created_at', { ascending: false })
      .limit(100)
    setLeads(data || [])
  }

  async function fetchLogs() {
    const { data } = await supabase
      .from('agent_logs')
      .select('*')
      .order('timestamp', { ascending: false })
      .limit(50)
    setLogs(data || [])
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">Agent Command Center</h1>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <StatCard title="Total Leads" value={leads.length} />
          <StatCard title="Qualified" value={leads.filter(l => l.status === 'qualified').length} />
          <StatCard title="Contacted" value={leads.filter(l => l.status === 'contacted').length} />
          <StatCard title="Replies" value={leads.filter(l => l.status === 'replied').length} />
        </div>

        {/* Live Activity Feed */}
        <div className="bg-black text-green-400 p-4 rounded-lg mb-8 h-64 overflow-y-auto font-mono text-sm">
          {logs.map((log, i) => (
            <div key={i} className="mb-1">
              [{new Date(log.timestamp).toLocaleTimeString()}] {log.action_type}: {log.details?.message}
            </div>
          ))}
        </div>

        {/* Leads Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <table className="min-w-full">
            <thead className="bg-gray-100">
              <tr>
                <th className="px-6 py-3 text-left">Company</th>
                <th className="px-6 py-3 text-left">Status</th>
                <th className="px-6 py-3 text-left">Source</th>
                <th className="px-6 py-3 text-left">Score</th>
                <th className="px-6 py-3 text-left">Actions</th>
              </tr>
            </thead>
            <tbody>
              {leads.map((lead) => (
                <tr key={lead.id} className="border-t">
                  <td className="px-6 py-4">{lead.company_name}</td>
                  <td className="px-6 py-4">
                    <StatusBadge status={lead.status} />
                  </td>
                  <td className="px-6 py-4">{lead.scrape_source}</td>
                  <td className="px-6 py-4">{lead.ai_score || '-'}</td>
                  <td className="px-6 py-4">
                    <button className="text-blue-600 hover:underline">View</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value }) {
  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <p className="text-gray-600 text-sm">{title}</p>
      <p className="text-3xl font-bold mt-2">{value}</p>
    </div>
  )
}

function StatusBadge({ status }) {
  const colors = {
    discovered: 'bg-gray-200 text-gray-800',
    qualified: 'bg-blue-200 text-blue-800',
    contacted: 'bg-yellow-200 text-yellow-800',
    replied: 'bg-green-200 text-green-800'
  }
  return (
    <span className={`px-3 py-1 rounded-full text-xs font-medium ${colors[status]}`}>
      {status}
    </span>
  )
}
```

**Deliverables:**
- Dashboard deployed on Vercel
- Real-time updates working
- Responsive design
- Authentication with Supabase Auth

**Time:** 20 hours

---

### **Week 3: The Voice (Feb 15-21)**

#### Gmail API Integration
**Goal:** Professional email sending

**Steps:**
1. Enable Gmail API in Google Cloud Console
2. Create OAuth 2.0 credentials
3. Implement token refresh flow
4. Build email sender with rate limiting

**File: `backend/email_sender.py`**
```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from email.mime.text import MIMEText
import base64

class EmailSender:
    def __init__(self, credentials_path: str):
        self.creds = Credentials.from_authorized_user_file(credentials_path)
        self.service = build('gmail', 'v1', credentials=self.creds)
    
    def send_email(self, to: str, subject: str, body: str):
        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        result = self.service.users().messages().send(
            userId='me',
            body={'raw': raw}
        ).execute()
        
        return result['id']
```

#### WhatsApp Cloud API Setup
**Goal:** Alternative messaging channel

**Configuration:**
1. Create Meta Business Account
2. Register app and get token
3. Verify business phone number
4. Implement webhook for replies

**Time:** 16 hours

---

### **Week 4: Integration & Testing (Feb 22-28)**

#### Days 22-24: End-to-End Flow
**Goal:** Connect all components

**Integration Checklist:**
- [ ] Scraper → Supabase → Dashboard (Real-time)
- [ ] Dashboard → FastAPI → AI Analysis
- [ ] AI Message → Human Approval → Gmail/WhatsApp
- [ ] Reply Webhook → Sentiment Analysis → Notification

**Time:** 12 hours

---

#### Days 25-27: Safety & Polish

**Safety Features:**
1. **Rate Limiting:** Max 50 emails/hour
2. **Blacklist Checker:** Before every send
3. **Sentiment Guard:** Auto-pause on negative replies
4. **Manual Override:** Emergency stop button

**Polish:**
- Error handling on all API calls
- Loading states in UI
- Email validation before scraping
- Duplicate detection

**Time:** 12 hours

---

#### Day 28: Documentation & Launch

**Deliverables:**
1. **User Guide:** How to configure and run
2. **Video Demo:** 5-minute walkthrough
3. **GitHub README:** Setup instructions
4. **Environment Template:** `.env.example`

**Time:** 8 hours

---

## 4. TECHNICAL DEEP DIVE

### Database Schema Relationships
```
leads (1) ←→ (many) conversations
leads (1) ←→ (many) agent_logs
blacklist (standalone)
```

### API Flow Architecture
```
1. Scraper discovers lead → POST to Supabase
2. Supabase trigger → Webhook to FastAPI
3. FastAPI analyzes lead → Stores score
4. Dashboard polls /leads/qualified
5. User clicks "Approve" → POST /send-email
6. Backend sends via Gmail → Updates status
7. Gmail webhook receives reply → POST /reply
8. AI analyzes sentiment → Notifies dashboard
```

### Security Considerations

**Environment Variables:**
```bash
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJxxx
GEMINI_API_KEY=AIzxxx
GMAIL_CLIENT_ID=xxx.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=GOCSPxxx
WHATSAPP_TOKEN=EAABxx
```

**Supabase RLS Policies:**
```sql
-- Only authenticated users can read their own leads
CREATE POLICY "Users read own leads"
ON leads FOR SELECT
USING (auth.uid() = user_id);

-- Prevent deleting contacted leads
CREATE POLICY "Cannot delete contacted"
ON leads FOR DELETE
USING (status NOT IN ('contacted', 'replied'));
```

---

## 5. COST ANALYSIS

### Free Tier Limits (Monthly)
| Service | Free Limit | Overage Cost | Safety Margin |
|---------|------------|--------------|---------------|
| Vercel | Unlimited | $20/100GB bandwidth | 90% under limit |
| Supabase | 500MB DB | $25/project | Use 300MB max |
| Railway | 500 hrs | $5/month | Deploy only when needed |
| Gemini | 1500 requests/day | $0.075/1k tokens | Use Flash model |
| Gmail API | 2000/day | Free forever | Batch sends |
| WhatsApp | 1000/month | $0.005/message | Use sparingly |

**Projected Usage (Month 1):**
- 500 leads scraped = 500 Gemini requests = $0
- 100 emails sent/day = 3000/month = $0
- 50 WhatsApp messages = $0
- Vercel bandwidth: ~5GB = $0
- **Total Cost: $0**

### When to Upgrade
- **Supabase:** When DB exceeds 400MB (migrate old leads to cold storage)
- **Railway:** When scraper needs 24/7 uptime (move to $5 plan)
- **Gemini:** When hitting 1400 requests/day (add caching layer)

---

## 6. SUCCESS METRICS

### Week 1 Goals
- ✅ 100 leads scraped
- ✅ 80% have valid emails
- ✅ Database schema stable

### Week 2 Goals
- ✅ AI scores 100 leads
- ✅ 70% marked as "qualified"
- ✅ Dashboard loads in <2 seconds

### Week 3 Goals
- ✅ 50 emails sent
- ✅ 0 bounces
- ✅ 5+ replies received

### Week 4 Goals
- ✅ Full automation working
- ✅ Manual override tested
- ✅ Documentation complete

### Month 1 Business Metrics
- **Target:** 1000 leads scraped
- **Target:** 100 emails sent
- **Target:** 10 qualified replies (10% response rate)
- **Target:** 2 booked calls (2% conversion)

---

## 7. RISK MITIGATION

### Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Scraper blocked by Google | High | High | Rotate user agents, add delays, use proxies if needed |
| Gmail marked as spam | Medium | Critical | Warm up account, use official API, personalize heavily |
| Supabase storage full | Low | Medium | Implement auto-archiving after 90 days |
| API rate limits hit | Medium | Medium | Add Redis caching, queue management |

### Business Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Low response rates | Medium | High | A/B test messages, improve targeting |
| Recipient complaints | Low | Critical | Immediate blacklist, sentiment monitoring |
| Time investment too high | Medium | High | Follow timeline strictly, cut scope if needed |

---

## 8. POST-LAUNCH ROADMAP

### Month 2: Optimization
- Add A/B testing for message templates
- Implement reply classification (booking vs question)
- Build analytics dashboard (open rates, reply rates)

### Month 3: Scale
- Multi-user support (sell to other freelancers)
- Zapier integration for CRM sync
- Mobile app for push notifications

### Month 6: Monetization
- **Free tier:** 100 leads/month
- **Pro tier ($29/mo):** 1000 leads + WhatsApp + priority support
- **Agency tier ($99/mo):** Unlimited + white-label + API access

---

## 9. FINAL SETUP CHECKLIST

### Pre-Launch (Feb 1)
- [ ] Domain purchased (optional, use Vercel subdomain)
- [ ] Gmail account created (new, dedicated for outreach)
- [ ] Google Cloud Console project created
- [ ] Meta Business Manager account created
- [ ] Supabase project initialized
- [ ] GitHub repository created (private)

### Environment Setup
```bash
# Clone repo
git clone your-repo-url
cd lead-engine

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install fastapi supabase google-generativeai playwright
playwright install

# Frontend setup
cd ../frontend
npm install
npm run dev

# Database setup
# Copy SQL schema to Supabase SQL Editor and run
```

### Launch Day (Feb 28)
- [ ] Run scraper for first 50 leads
- [ ] Manually review AI-generated messages
- [ ] Send 10 test emails to yourself
- [ ] Monitor dashboard for 24 hours
- [ ] Fix any bugs
- [ ] Announce on LinkedIn/Twitter

---

## 10. CONCLUSION

This project is achievable in 28 days because:

1. **Focused Scope:** One workflow (lead → analyze → send → monitor)
2. **Proven Stack:** No experimental tech, all mature tools
3. **Free Infrastructure:** No financial risk during MVP phase
4. **Incremental Build:** Each week delivers a working component

**The End Result:**
A professional autonomous lead generation system that costs $0/month, processes 1000+ leads, sends personalized messages, and gives you full visibility and control through a real-time dashboard.

**Your February 2026 will look like this:**
- **Week 1:** "I built a scraper that found 100 leads"
- **Week 2:** "My AI scored and drafted messages for them"
- **Week 3:** "I sent 50 emails and got 5 replies"
- **Week 4:** "It's fully automated and I just landed my first client from it"

Would you like me to create the complete file structure and starter code for any specific component?