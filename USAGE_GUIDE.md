# AI Sales Agent - Usage Guide

Complete guide to using the AI Sales Agent system.

## Table of Contents

1. [Setup](#setup)
2. [Quick Start](#quick-start)
3. [CLI Usage](#cli-usage)
4. [API Usage](#api-usage)
5. [Core Concepts](#core-concepts)
6. [Agent Capabilities](#agent-capabilities)
7. [Pipeline Management](#pipeline-management)
8. [Automation](#automation)
9. [Customization](#customization)
10. [Best Practices](#best-practices)

---

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 12+
- Redis (optional, for caching)
- API keys for:
  - OpenAI or Anthropic
  - Email service (SendGrid or SMTP)
  - Optional: Clearbit, Hunter.io, Proxycurl

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

3. **Initialize database:**
```bash
python scripts/init_db.py
```

4. **Add sample data (optional):**
```bash
python scripts/add_sample_leads.py
```

---

## Quick Start

### CLI Mode

```bash
# View pipeline status
python main.py --status

# Add a new lead
python main.py --add-lead

# Process a specific lead
python main.py --lead-email john@company.com

# Run automated workflows
python main.py --workflows

# Chat with the agent
python main.py --chat
```

### API Mode

```bash
# Start API server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Access API docs at: http://localhost:8000/docs
```

---

## CLI Usage

### Initialize Database

```bash
python main.py --init-db
```

### Add and Process Leads

**Interactive lead creation:**
```bash
python main.py --add-lead
```

**Process specific lead:**
```bash
python main.py --lead-email prospect@company.com
```

### View Pipeline

**Pipeline status:**
```bash
python main.py --status
```

**Pipeline health:**
```bash
python main.py --health
```

### Run Workflows

```bash
python main.py --workflows
```

### Agent Mode

**Autonomous mode (default):**
```bash
python main.py --mode autonomous
```

**Human-in-the-loop mode:**
```bash
python main.py --mode human_in_loop
```

---

## API Usage

### Create a Lead

```bash
curl -X POST "http://localhost:8000/leads" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@company.com",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Acme Corp",
    "title": "VP of Sales"
  }'
```

### Get Lead Information

```bash
curl "http://localhost:8000/leads/{lead_id}"
```

### Process a Lead

```bash
curl -X POST "http://localhost:8000/leads/{lead_id}/process"
```

### Chat with Agent

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_id": "lead-uuid",
    "message": "What should I do next with this lead?"
  }'
```

### Get Pipeline Status

```bash
curl "http://localhost:8000/pipeline/status"
```

### Trigger Event

```bash
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{
    "event": "email_replied",
    "lead_id": "lead-uuid",
    "data": {"sentiment": "positive"}
  }'
```

---

## Core Concepts

### Sales Pipeline Stages

1. **Prospecting** - Find and research leads
2. **Qualification** - Score leads using BANT
3. **Initial Outreach** - First contact email
4. **Follow-up** - Multi-touch email sequence
5. **Discovery** - Needs analysis call
6. **Presentation** - Product demo
7. **Proposal** - Customized proposal
8. **Negotiation** - Handle objections
9. **Closing** - Get the signature
10. **Handoff** - Transfer to customer success

### BANT Framework

**Budget:** Do they have budget allocated?
**Authority:** Are they the decision-maker?
**Need:** Do they have a clear pain point?
**Timeline:** Is there urgency?

Each component scored 0-25 points (100 total).

### Lead Scoring

- **75-100:** Highly qualified (immediate priority)
- **60-74:** Qualified (proceed)
- **40-59:** Marginally qualified (nurture)
- **0-39:** Not qualified (disqualify or long-term nurture)

---

## Agent Capabilities

### Autonomous Actions

The agent can autonomously:

1. **Research leads** - Gather company information
2. **Score and qualify** - BANT framework assessment
3. **Generate emails** - Personalized cold emails and follow-ups
4. **Schedule meetings** - Propose and book meeting times
5. **Create proposals** - Customized proposals with pricing
6. **Handle objections** - Context-aware objection responses
7. **Move pipeline stages** - Advance leads through pipeline
8. **Trigger workflows** - Automated follow-up sequences

### Human-in-the-Loop

When enabled, agent requests approval for:
- Sending emails
- Scheduling meetings
- Sending proposals
- Major stage transitions

### Tools Available

1. **research_lead** - Company and contact research
2. **send_email** - Email outreach
3. **update_crm** - Update lead fields
4. **score_lead** - BANT qualification
5. **schedule_meeting** - Meeting scheduling
6. **generate_proposal** - Proposal generation
7. **search_knowledge** - Sales knowledge base

---

## Pipeline Management

### Manual Stage Transitions

```python
from tools.crm import CRMManager

crm = CRMManager()
crm.move_stage(
    lead_id="lead-uuid",
    new_stage="discovery",
    reason="Discovery call scheduled"
)
```

### Stage Requirements

Each stage has exit criteria that must be met to advance:

- **Qualification:** Lead score ≥ 40
- **Initial Outreach:** ≥ 1 email sent
- **Follow-up:** ≥ 2 interactions
- **Discovery:** ≥ 1 meeting completed
- **Presentation:** ≥ 2 meetings completed
- **Proposal:** ≥ 1 proposal sent

### Pipeline Health Monitoring

```python
from pipeline.state_machine import PipelineStateMachine

state_machine = PipelineStateMachine()
health = state_machine.get_pipeline_health()

print(f"Active Leads: {health['total_active_leads']}")
print(f"Stuck Leads: {health['stuck_leads']}")
print(f"Hot Leads: {health['hot_leads']}")
print(f"Avg Conversion Probability: {health['average_conversion_probability']}")
```

---

## Automation

### Daily Workflows

Run automatically or on schedule:

```bash
python main.py --workflows
```

**Automated workflows include:**
- Stuck lead detection (>14 days in stage)
- Hot lead identification (high score + engagement)
- Scheduled follow-ups
- Auto-advance qualified leads
- Conversion probability updates

### Event-Driven Workflows

Trigger workflows based on events:

```python
from pipeline.workflows import WorkflowEngine

workflow_engine = WorkflowEngine()

# Trigger on email reply
workflow_engine.trigger_workflow_on_event(
    event="email_replied",
    lead_id="lead-uuid",
    data={"sentiment": "positive"}
)
```

**Supported events:**
- `email_opened`
- `email_replied`
- `meeting_scheduled`
- `meeting_completed`
- `proposal_sent`
- `contract_signed`

### Scheduling Automation

Use cron or scheduler service:

```bash
# Crontab example - run daily at 9 AM
0 9 * * * cd /path/to/sales-agent && python main.py --workflows
```

---

## Customization

### Custom Prompts

Edit `agent/prompts.py` to customize:
- Stage-specific prompts
- Objection handling
- Email templates
- Communication style

### Custom Tools

Create new tools in `tools/` directory:

```python
from langchain.tools import tool

@tool
def custom_tool(param: str) -> str:
    """Custom tool description"""
    # Your logic here
    return result
```

Add to `agent/tools.py`:

```python
from tools.custom import custom_tool

def get_agent_tools():
    return [
        # ... existing tools
        custom_tool,
    ]
```

### Custom Workflows

Add workflows in `pipeline/workflows.py`:

```python
def custom_workflow(self):
    """Custom workflow logic"""
    # Your workflow implementation
    pass
```

### Package Types

Customize proposals in `tools/document_gen.py`:

```python
packages = {
    "custom": {
        "name": "Custom Package",
        "price": "$X/month",
        # ... other details
    }
}
```

---

## Best Practices

### Email Outreach

1. **Personalize every email** - Reference specific company info
2. **Lead with value** - Benefits before features
3. **Keep it brief** - 5-7 sentences maximum
4. **Clear CTA** - One simple ask
5. **Follow up** - 3-5 day intervals, max 3-4 follow-ups

### Lead Qualification

1. **Qualify early** - Don't waste time on bad fits
2. **Use BANT framework** - Structured approach
3. **Document everything** - Notes help future conversations
4. **Re-qualify regularly** - Situations change

### Pipeline Management

1. **Monitor stuck leads** - >14 days requires intervention
2. **Prioritize hot leads** - High score + high engagement
3. **Regular pipeline reviews** - Weekly health checks
4. **Clean your pipeline** - Disqualify dead leads

### Automation Guidelines

1. **Start human-in-loop** - Build trust before full automation
2. **Monitor closely** - Review automated actions
3. **Set limits** - Rate limiting prevents spam
4. **Provide override** - Always allow human intervention
5. **Compliance first** - Respect opt-outs and regulations

### Data Management

1. **Enrich leads early** - More data = better personalization
2. **Keep CRM updated** - Single source of truth
3. **Tag strategically** - Useful for segmentation
4. **Archive old data** - Keep database performant

---

## Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT version();"

# Verify connection string in .env
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

### API Key Issues

```bash
# Test OpenAI key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_API_KEY"

# Test Anthropic key
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: YOUR_API_KEY"
```

### Email Sending Issues

1. Check SMTP credentials
2. Verify SendGrid API key
3. Check rate limits
4. Review spam filters

### Performance Issues

1. Add database indexes
2. Enable Redis caching
3. Batch process leads
4. Optimize queries

---

## Support & Resources

- **Documentation:** See README.md
- **Examples:** Check `examples/` directory
- **API Docs:** http://localhost:8000/docs (when running)
- **Issues:** Open a GitHub issue

---

## Next Steps

1. **Customize prompts** for your business
2. **Add knowledge base** content (objections, case studies)
3. **Set up automation** with cron jobs
4. **Integrate external CRM** (HubSpot/Salesforce)
5. **Train on your data** - fine-tune for your industry
6. **Monitor and optimize** - track conversion rates
7. **Scale gradually** - start small, expand carefully

Happy selling! 🚀

