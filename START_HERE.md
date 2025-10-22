# 🚀 START HERE - AI Sales Agent

## Welcome! Your AI Sales Agent is Ready

This is a **complete, production-ready AI Sales Agent** that autonomously handles your entire sales process from prospecting to closing deals.

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure API Keys
Edit the `.env` file (or create from .env.example):
```bash
OPENAI_API_KEY=your_key_here
# OR
ANTHROPIC_API_KEY=your_key_here

# Email configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_password
```

### Step 3: Initialize Database
```bash
python scripts/init_db.py
```

### Step 4: Add Sample Data (Optional)
```bash
python scripts/add_sample_leads.py
```

### Step 5: Run!
```bash
# CLI Mode
python main.py --status

# OR API Mode
uvicorn api.main:app --reload
# Visit http://localhost:8000/docs
```

---

## 📋 What You Get

### ✅ Complete Sales Automation
- **10-Stage Pipeline:** Prospecting → Qualification → Outreach → Follow-up → Discovery → Presentation → Proposal → Negotiation → Closing → Handoff
- **7 Intelligent Tools:** Research, Outreach, CRM, Scheduling, Qualification, Proposals, Knowledge Base
- **Autonomous Operation:** Runs 24/7 without human intervention (or use human-in-loop mode)
- **Smart Memory:** Remembers every interaction for context-aware conversations

### ✅ Multiple Interfaces
- **CLI:** Rich command-line interface
- **REST API:** FastAPI with 15+ endpoints
- **Python SDK:** Direct code integration

### ✅ Enterprise Features
- **Multi-LLM:** GPT-4 and Claude support with fallback
- **CRM Integration:** HubSpot, Salesforce connectors
- **Email:** SendGrid and SMTP support
- **Lead Enrichment:** Clearbit, Hunter.io, Proxycurl APIs
- **Hybrid Memory:** Vector DB + SQL for context

---

## 📖 Documentation Guide

### New to the System?
**Start here:** [README.md](README.md) (5 min)

### Ready to Use?
**Read this:** [USAGE_GUIDE.md](USAGE_GUIDE.md) (20 min)
- Complete usage instructions
- CLI and API examples
- Best practices
- Troubleshooting

### Want Advanced Features?
**Check out:** [ADVANCED_GUIDE.md](ADVANCED_GUIDE.md) (30 min)
- Custom tools and prompts
- Multi-agent systems
- Performance optimization
- Scaling strategies

### Understanding the Architecture?
**See:** [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) (15 min)
- System architecture
- Component details
- Metrics and KPIs
- ROI calculator

### Want to Contribute?
**Read:** [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 🎯 Common Use Cases

### Scenario 1: Startup Sales Automation
```bash
# Add your first lead
python main.py --add-lead

# Process it
python main.py --lead-email prospect@company.com

# Monitor pipeline
python main.py --status
```

### Scenario 2: Import Existing Leads
```python
from agent.core import SalesAgent
from models import Lead, LeadSource
import pandas as pd

agent = SalesAgent()

# Import from CSV
leads_df = pd.read_csv('leads.csv')
for _, row in leads_df.iterrows():
    lead = Lead(
        email=row['email'],
        first_name=row['first_name'],
        last_name=row['last_name'],
        company=row['company'],
        source=LeadSource.IMPORT
    )
    agent.process_lead(lead)
```

### Scenario 3: API Integration
```python
import requests

# Add lead via API
response = requests.post('http://localhost:8000/leads', json={
    "email": "john@company.com",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Acme Corp",
    "title": "VP of Sales"
})

lead_id = response.json()['id']

# Check status
status = requests.get(f'http://localhost:8000/leads/{lead_id}')
print(status.json())
```

### Scenario 4: Automated Workflows
```bash
# Set up daily automation (cron job)
0 9 * * * cd /path/to/sales-agent && python main.py --workflows

# Or run manually
python main.py --workflows
```

---

## 🎨 Customization Quick Guide

### 1. Customize Prompts
Edit `agent/prompts.py`:
```python
BASE_SYSTEM_PROMPT = f"""You are {settings.agent_name}, 
an expert AI sales agent for {settings.company_name}.

[Customize your agent's personality and approach here]
"""
```

### 2. Add Custom Tools
Create `tools/my_tool.py`:
```python
from langchain.tools import tool

@tool
def my_custom_tool(param: str) -> str:
    """Tool description for the LLM"""
    # Your logic here
    return result
```

Add to `agent/tools.py`:
```python
from tools.my_tool import my_custom_tool

def get_agent_tools():
    return [
        # existing tools...
        my_custom_tool,
    ]
```

### 3. Configure for Your Business
Update `.env`:
```bash
COMPANY_NAME="Your Company Name"
COMPANY_DESCRIPTION="We help businesses..."
AGENT_NAME="Sarah"  # Give your agent a name
AGENT_MODE="human_in_loop"  # Start safe!
```

---

## 🔍 Quick Commands Reference

### CLI Commands
```bash
# View pipeline status
python main.py --status

# Show pipeline health
python main.py --health

# Add new lead (interactive)
python main.py --add-lead

# Process specific lead
python main.py --lead-email john@company.com

# Run automated workflows
python main.py --workflows

# Chat with agent
python main.py --chat

# Initialize database
python main.py --init-db

# Set mode
python main.py --mode autonomous
python main.py --mode human_in_loop
```

### API Endpoints
```
POST   /leads              # Create lead
GET    /leads              # List leads
GET    /leads/{id}         # Get lead details
POST   /leads/{id}/process # Process lead
POST   /chat               # Chat with agent
GET    /pipeline/status    # Pipeline status
GET    /pipeline/health    # Pipeline health
POST   /workflows/run      # Run workflows
POST   /events             # Trigger event
```

---

## 📊 Project Structure

```
sales-agent/
├── 📄 START_HERE.md          ← You are here!
├── 📄 README.md               ← Quick overview
├── 📄 USAGE_GUIDE.md          ← Complete usage guide
├── 📄 ADVANCED_GUIDE.md       ← Advanced features
├── 📄 SYSTEM_OVERVIEW.md      ← Architecture details
├── 📄 PROJECT_SUMMARY.md      ← What we built
│
├── 🤖 agent/                  ← Core AI agent
│   ├── core.py               ← Main agent (LangGraph)
│   ├── llm_client.py         ← LLM interface
│   ├── memory.py             ← Memory system
│   ├── prompts.py            ← Prompts library
│   └── tools.py              ← Tool definitions
│
├── 🗂️ models/                 ← Data models
│   ├── lead.py               ← Lead schema
│   ├── conversation.py       ← Messages
│   └── pipeline_state.py     ← Pipeline state
│
├── 🔧 tools/                  ← Sales tools
│   ├── research.py           ← Lead research
│   ├── outreach.py           ← Email automation
│   ├── crm.py                ← CRM operations
│   ├── scheduling.py         ← Meeting booking
│   ├── qualification.py      ← BANT scoring
│   └── document_gen.py       ← Proposals
│
├── 🔄 pipeline/               ← Pipeline engine
│   ├── stages.py             ← Stage management
│   ├── state_machine.py      ← State transitions
│   └── workflows.py          ← Automation
│
├── 🌐 api/                    ← REST API
│   └── main.py               ← FastAPI server
│
├── 📜 scripts/                ← Utility scripts
│   ├── init_db.py            ← Setup database
│   └── add_sample_leads.py   ← Sample data
│
├── 💡 examples/               ← Code examples
│   └── basic_usage.py        ← Usage examples
│
└── ⚙️ config/                 ← Configuration
    └── settings.py           ← Settings
```

---

## ✅ Pre-Flight Checklist

Before going live, ensure:

- [ ] ✅ Database initialized (`python scripts/init_db.py`)
- [ ] ✅ API keys configured in `.env`
- [ ] ✅ Email service configured (SendGrid or SMTP)
- [ ] ✅ PostgreSQL running and accessible
- [ ] ✅ Test with sample leads first
- [ ] ✅ Start in `human_in_loop` mode
- [ ] ✅ Customize prompts for your business
- [ ] ✅ Add your sales knowledge base
- [ ] ✅ Test email sending
- [ ] ✅ Review generated content quality

---

## 🎯 Success Metrics to Track

Monitor these KPIs:

### Lead Metrics
- Total leads in pipeline
- Leads by stage
- Lead score distribution
- Conversion rate by stage

### Engagement Metrics
- Email open rate
- Email response rate
- Meeting booking rate
- Proposal acceptance rate

### Efficiency Metrics
- Leads processed per day
- Average time in stage
- Stuck lead count
- Pipeline velocity

### Business Metrics
- Win rate
- Average deal size
- Revenue generated
- Cost per acquisition

---

## 🚨 Common Issues & Solutions

### Issue: Database connection failed
**Solution:** Check PostgreSQL is running and credentials in `.env` are correct

### Issue: LLM API errors
**Solution:** Verify API keys in `.env` and check usage limits

### Issue: Emails not sending
**Solution:** Confirm SMTP settings or SendGrid API key

### Issue: "Module not found"
**Solution:** Install dependencies: `pip install -r requirements.txt`

### Issue: Permissions error
**Solution:** Ensure write permissions for `data/` directory

---

## 💡 Pro Tips

1. **Start Safe:** Use `human_in_loop` mode initially
2. **Test Thoroughly:** Run with sample leads first
3. **Customize Early:** Adapt prompts before scaling
4. **Monitor Closely:** Watch agent actions initially
5. **Build Knowledge:** Add objection handling and FAQs
6. **Iterate Fast:** A/B test different approaches
7. **Scale Gradually:** Increase autonomy over time

---

## 🎓 Learning Path

### Day 1: Setup & Exploration
- [ ] Complete quick start
- [ ] Run sample leads
- [ ] Explore CLI commands
- [ ] Read USAGE_GUIDE.md

### Day 2-3: Customization
- [ ] Customize prompts
- [ ] Add sales knowledge
- [ ] Configure integrations
- [ ] Test with real leads

### Week 1: Integration
- [ ] Import existing leads
- [ ] Connect to CRM
- [ ] Set up workflows
- [ ] Train team

### Week 2+: Optimization
- [ ] Monitor metrics
- [ ] A/B test messaging
- [ ] Refine qualification
- [ ] Scale operations

---

## 🎉 You're Ready!

Everything is set up and ready to go. The AI Sales Agent will:

✅ Research and qualify leads automatically  
✅ Send personalized outreach at scale  
✅ Handle follow-ups intelligently  
✅ Schedule meetings and demos  
✅ Generate custom proposals  
✅ Move deals through your pipeline  
✅ Learn and improve over time  

---

## 📞 Next Steps

### Right Now
```bash
python main.py --status
```

### Next Hour
- Configure your API keys
- Add your first real lead
- Customize agent prompts

### This Week
- Import existing leads
- Set up automated workflows
- Integrate with your CRM

### This Month
- Train your team
- Monitor and optimize
- Scale to handle more leads

---

## 🚀 Let's Go!

**Your AI Sales Agent is ready to revolutionize your sales process.**

Choose your adventure:
- 🖥️ **CLI User?** Run `python main.py --help`
- 🌐 **API User?** Run `uvicorn api.main:app --reload`
- 💻 **Developer?** Check `examples/basic_usage.py`
- 📚 **Need More Info?** Read USAGE_GUIDE.md

---

**Questions?** Check the documentation or examples folder.

**Ready to sell?** Let's do this! 🎯

---

*Built with ❤️ for sales teams who want to move faster, close more deals, and scale intelligently.*

