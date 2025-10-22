"""
Tool definitions for the AI sales agent
"""
from typing import Optional, List, Dict, Any
from langchain.tools import tool
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


# Tool input schemas
class ResearchLeadInput(BaseModel):
    """Input for researching a lead"""
    company_name: str = Field(description="Company name to research")
    lead_name: Optional[str] = Field(None, description="Lead's full name")
    additional_context: Optional[str] = Field(None, description="Additional search context")


class SendEmailInput(BaseModel):
    """Input for sending an email"""
    lead_email: str = Field(description="Lead's email address")
    subject: str = Field(description="Email subject line")
    body: str = Field(description="Email body content")
    is_follow_up: bool = Field(False, description="Whether this is a follow-up email")


class UpdateCRMInput(BaseModel):
    """Input for updating CRM"""
    lead_id: str = Field(description="Lead ID to update")
    field: str = Field(description="Field to update")
    value: Any = Field(description="New value")
    notes: Optional[str] = Field(None, description="Additional notes")


class ScoreLeadInput(BaseModel):
    """Input for scoring a lead"""
    lead_id: str = Field(description="Lead ID to score")
    criteria: Optional[Dict[str, Any]] = Field(None, description="Scoring criteria")


class ScheduleMeetingInput(BaseModel):
    """Input for scheduling a meeting"""
    lead_email: str = Field(description="Lead's email address")
    duration_minutes: int = Field(30, description="Meeting duration in minutes")
    proposed_times: List[str] = Field(description="List of proposed meeting times (ISO format)")
    meeting_type: str = Field("discovery", description="Type of meeting (discovery, demo, etc.)")


class GenerateProposalInput(BaseModel):
    """Input for generating a proposal"""
    lead_id: str = Field(description="Lead ID")
    package_type: str = Field(description="Package type (basic, standard, premium)")
    custom_requirements: Optional[str] = Field(None, description="Custom requirements to include")


class SearchKnowledgeInput(BaseModel):
    """Input for searching knowledge base"""
    query: str = Field(description="Search query")
    category: Optional[str] = Field(None, description="Knowledge category to search in")


# Tool functions
@tool
def research_lead(company_name: str, lead_name: Optional[str] = None, additional_context: Optional[str] = None) -> str:
    """
    Research a lead's company to gather intelligence for personalized outreach.
    Returns company information, recent news, and relevant insights.
    """
    from tools.research import LeadResearcher
    
    researcher = LeadResearcher()
    result = researcher.research_company(
        company_name=company_name,
        contact_name=lead_name,
        additional_context=additional_context
    )
    
    return result


@tool
def send_email(lead_email: str, subject: str, body: str, is_follow_up: bool = False) -> str:
    """
    Send an email to a lead. Use this after crafting a personalized message.
    Returns confirmation of email sent.
    """
    from tools.outreach import EmailOutreach
    
    outreach = EmailOutreach()
    result = outreach.send_email(
        to_email=lead_email,
        subject=subject,
        body=body,
        is_follow_up=is_follow_up
    )
    
    return result


@tool
def update_crm(lead_id: str, field: str, value: Any, notes: Optional[str] = None) -> str:
    """
    Update a field in the CRM for a specific lead.
    Use this to keep lead information current.
    """
    from tools.crm import CRMManager
    
    crm = CRMManager()
    result = crm.update_lead(
        lead_id=lead_id,
        field=field,
        value=value,
        notes=notes
    )
    
    return result


@tool
def score_lead(lead_id: str, criteria: Optional[Dict[str, Any]] = None) -> str:
    """
    Score a lead based on qualification criteria (BANT framework).
    Returns the lead score and qualification recommendation.
    """
    from tools.qualification import LeadQualifier
    
    qualifier = LeadQualifier()
    result = qualifier.score_lead(lead_id, criteria)
    
    return result


@tool
def schedule_meeting(
    lead_email: str, 
    duration_minutes: int = 30, 
    proposed_times: List[str] = None,
    meeting_type: str = "discovery"
) -> str:
    """
    Schedule a meeting with a lead by proposing available times.
    Returns meeting scheduling status.
    """
    from tools.scheduling import MeetingScheduler
    
    scheduler = MeetingScheduler()
    result = scheduler.propose_meeting(
        lead_email=lead_email,
        duration_minutes=duration_minutes,
        proposed_times=proposed_times or [],
        meeting_type=meeting_type
    )
    
    return result


@tool
def generate_proposal(lead_id: str, package_type: str, custom_requirements: Optional[str] = None) -> str:
    """
    Generate a customized proposal document for a lead.
    Returns path to generated proposal.
    """
    from tools.document_gen import ProposalGenerator
    
    generator = ProposalGenerator()
    result = generator.generate_proposal(
        lead_id=lead_id,
        package_type=package_type,
        custom_requirements=custom_requirements
    )
    
    return result


@tool
def search_knowledge(query: str, category: Optional[str] = None) -> str:
    """
    Search the sales knowledge base for information about objection handling,
    product details, competitive intelligence, or sales strategies.
    """
    from agent.memory import memory
    
    results = memory.search_knowledge(query, category, n_results=3)
    
    if not results:
        return "No relevant knowledge found."
    
    response = "Relevant knowledge:\n\n"
    for i, item in enumerate(results, 1):
        response += f"{i}. {item['content']}\n"
        if item['metadata'].get('category'):
            response += f"   Category: {item['metadata']['category']}\n"
        response += "\n"
    
    return response


# Get all tools
def get_agent_tools() -> List:
    """Get all available tools for the agent"""
    return [
        research_lead,
        send_email,
        update_crm,
        score_lead,
        schedule_meeting,
        generate_proposal,
        search_knowledge,
    ]

