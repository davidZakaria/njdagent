# AI Sales Agent - Full Pipeline System

A sophisticated AI-powered sales agent that autonomously manages the entire sales process from prospecting to closing deals.

## Features

- 🤖 **Autonomous Sales Agent**: Powered by GPT-4/Claude with multi-step reasoning
- 📊 **Full Pipeline Management**: Handles 10 sales stages from prospecting to handoff
- 🎯 **Lead Qualification**: BANT framework scoring and intelligent filtering
- ✉️ **Automated Outreach**: Personalized email and LinkedIn messaging
- 🧠 **Long-term Memory**: Remembers all interactions and context
- 🔧 **Extensible Tools**: Research, CRM, scheduling, document generation
- 📈 **Sales Intelligence**: Sentiment analysis, buying signals, optimal timing
- 🔒 **Human-in-the-Loop**: Optional approval for critical actions

## Architecture

The system uses a modular architecture with:
- **Agent Core**: LangGraph-based orchestration
- **Memory System**: Vector DB + PostgreSQL + Redis
- **Tool System**: Extensible sales tools
- **Pipeline Engine**: State machine for sales stages
- **Integration Layer**: Email, CRM, calendar APIs

## Installation

1. Clone the repository:
```bash
git clone <repo-url>
cd sales-agent
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. Initialize the database:
```bash
python -m scripts.init_db
```

## Quick Start

### CLI Interface
```bash
# Start the agent
python main.py

# Run with specific lead
python main.py --lead-email john@example.com

# Run in human-in-the-loop mode
python main.py --mode human_in_loop
```

### API Server
```bash
# Start FastAPI server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## Configuration

Edit `.env` file with your settings:
- **LLM Providers**: OpenAI or Anthropic API keys
- **Database**: PostgreSQL connection details
- **Email**: SendGrid or SMTP configuration
- **CRM**: HubSpot/Salesforce credentials (optional)
- **Enrichment**: Clearbit, Hunter.io, Proxycurl keys (optional)

## Sales Pipeline Stages

1. **Prospecting**: Find and enrich leads
2. **Qualification**: Score leads using BANT
3. **Initial Outreach**: Personalized cold emails
4. **Follow-up**: Multi-touch sequences
5. **Discovery**: Needs analysis
6. **Presentation**: Demo scheduling
7. **Proposal**: Custom proposals
8. **Negotiation**: Objection handling
9. **Closing**: Contract generation
10. **Handoff**: Transfer to customer success

## Usage Examples

### Add a New Lead
```python
from models.lead import Lead
from agent.core import SalesAgent

lead = Lead(
    email="prospect@company.com",
    first_name="John",
    last_name="Doe",
    company="Acme Corp",
    title="VP of Sales"
)

agent = SalesAgent()
agent.process_lead(lead)
```

### Query Agent Status
```python
agent = SalesAgent()
pipeline_status = agent.get_pipeline_status()
print(f"Active leads: {pipeline_status['active_leads']}")
```

## Development

### Project Structure
```
sales-agent/
├── agent/          # Core agent logic
├── pipeline/       # Sales stage management
├── tools/          # Sales tools
├── models/         # Data models
├── integrations/   # External services
├── config/         # Configuration
├── api/           # FastAPI server
└── tests/         # Test suite
```

### Running Tests
```bash
pytest tests/ -v
```

## Advanced Features

- **Multi-agent Collaboration**: Specialized agents for research, writing, closing
- **Sentiment Analysis**: Understand lead responses
- **Buying Signal Detection**: Identify ready-to-buy indicators
- **Smart Timing**: Optimal follow-up scheduling
- **Objection Handling**: Automated response generation
- **Audit Logging**: Track all agent actions

## Safety & Compliance

- Human approval for critical actions (optional)
- Rate limiting to prevent spam
- Brand voice consistency
- Compliance with email regulations (CAN-SPAM, GDPR)
- Audit trail of all interactions

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open a GitHub issue.

