"""
Basic usage examples for the AI Sales Agent
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.core import SalesAgent
from models import Lead, LeadSource
from tools.research import LeadResearcher
from tools.qualification import LeadQualifier
from tools.outreach import EmailOutreach


def example_1_create_and_process_lead():
    """Example 1: Create a lead and process through pipeline"""
    print("=" * 60)
    print("Example 1: Create and Process Lead")
    print("=" * 60)
    
    # Initialize agent
    agent = SalesAgent()
    
    # Create a new lead
    lead = Lead(
        email="prospect@company.com",
        first_name="Jane",
        last_name="Doe",
        company="Acme Corp",
        title="VP of Marketing",
        source=LeadSource.MANUAL
    )
    
    # Process the lead
    result = agent.process_lead(lead)
    
    print(f"\nResult: {result}")
    print(f"Success: {result['success']}")
    print(f"Stage: {result.get('stage')}")
    print(f"Action: {result.get('action')}")


def example_2_research_lead():
    """Example 2: Research a company"""
    print("\n" + "=" * 60)
    print("Example 2: Research Lead")
    print("=" * 60)
    
    researcher = LeadResearcher()
    
    # Research a company
    research_results = researcher.research_company(
        company_name="Acme Corp",
        contact_name="Jane Doe",
        additional_context="Looking for sales automation"
    )
    
    print("\nResearch Results:")
    print(research_results)


def example_3_qualify_lead():
    """Example 3: Qualify a lead using BANT"""
    print("\n" + "=" * 60)
    print("Example 3: Qualify Lead")
    print("=" * 60)
    
    agent = SalesAgent()
    qualifier = LeadQualifier()
    
    # Create and add lead
    lead = Lead(
        email="qualified@company.com",
        first_name="John",
        last_name="Smith",
        company="Tech Solutions Inc",
        title="CTO",
        source=LeadSource.MANUAL
    )
    
    result = agent.process_lead(lead)
    lead_id = result['lead_id']
    
    # Qualify the lead
    qualification = qualifier.score_lead(
        lead_id=lead_id,
        criteria={
            'budget': True,
            'authority': True,
            'need': True,
            'timeline': True,
            'urgency': 'immediate',
            'target_industries': ['Technology', 'SaaS']
        }
    )
    
    print("\nQualification Report:")
    print(qualification)


def example_4_generate_email():
    """Example 4: Generate and send personalized email"""
    print("\n" + "=" * 60)
    print("Example 4: Generate Personalized Email")
    print("=" * 60)
    
    outreach = EmailOutreach()
    
    # Generate cold email
    email = outreach.generate_cold_email(
        lead_first_name="Sarah",
        company_name="GrowthCo",
        personalization_hook="I noticed GrowthCo recently expanded to 3 new markets - congratulations!",
        value_proposition="We help fast-growing companies like yours scale operations without adding headcount."
    )
    
    print("\nGenerated Email:")
    print(f"Subject: {email['subject']}")
    print(f"\n{email['body']}")
    
    # Note: To actually send, uncomment:
    # outreach.send_email(
    #     to_email="sarah@growthco.com",
    #     subject=email['subject'],
    #     body=email['body']
    # )


def example_5_chat_with_agent():
    """Example 5: Have a conversation with the agent"""
    print("\n" + "=" * 60)
    print("Example 5: Chat with Agent")
    print("=" * 60)
    
    agent = SalesAgent()
    
    # Create lead first
    lead = Lead(
        email="chat@example.com",
        first_name="Chat",
        last_name="Example",
        company="Example Inc",
        source=LeadSource.MANUAL
    )
    
    result = agent.process_lead(lead)
    lead_id = result['lead_id']
    
    # Chat about the lead
    questions = [
        "What's the current status of this lead?",
        "What should I do next?",
        "Give me a summary of all interactions"
    ]
    
    for question in questions:
        print(f"\nYou: {question}")
        response = agent.chat(lead_id, question)
        print(f"Agent: {response}")


def example_6_pipeline_status():
    """Example 6: Get pipeline status and health"""
    print("\n" + "=" * 60)
    print("Example 6: Pipeline Status")
    print("=" * 60)
    
    agent = SalesAgent()
    
    # Get pipeline status
    status = agent.get_pipeline_status()
    
    print("\nPipeline Status:")
    print(f"Total Leads: {status.get('total_leads', 0)}")
    print("\nLeads by Stage:")
    for stage, count in status.get('by_stage', {}).items():
        print(f"  {stage}: {count}")


def run_all_examples():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("AI SALES AGENT - USAGE EXAMPLES")
    print("=" * 60)
    
    try:
        example_1_create_and_process_lead()
        example_2_research_lead()
        example_3_qualify_lead()
        example_4_generate_email()
        example_5_chat_with_agent()
        example_6_pipeline_status()
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        print("Make sure to run 'python scripts/init_db.py' first")


if __name__ == "__main__":
    run_all_examples()

