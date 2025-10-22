"""
Add sample leads for testing
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.core import SalesAgent
from models import Lead, LeadSource
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_sample_leads():
    """Add sample leads for testing"""
    logger.info("Adding sample leads...")
    
    agent = SalesAgent()
    
    sample_leads = [
        Lead(
            email="john.smith@techcorp.com",
            first_name="John",
            last_name="Smith",
            company="TechCorp Solutions",
            title="VP of Sales",
            source=LeadSource.MANUAL,
            company_size="100-500",
            company_industry="Technology"
        ),
        Lead(
            email="sarah.johnson@growthco.com",
            first_name="Sarah",
            last_name="Johnson",
            company="GrowthCo Inc",
            title="Director of Operations",
            source=LeadSource.WEBSITE,
            company_size="50-100",
            company_industry="SaaS"
        ),
        Lead(
            email="michael.brown@enterprise.com",
            first_name="Michael",
            last_name="Brown",
            company="Enterprise Systems Ltd",
            title="CTO",
            source=LeadSource.REFERRAL,
            company_size="1000+",
            company_industry="Enterprise Software"
        ),
        Lead(
            email="emily.davis@startup.io",
            first_name="Emily",
            last_name="Davis",
            company="Startup.io",
            title="Founder & CEO",
            source=LeadSource.LINKEDIN,
            company_size="10-50",
            company_industry="Startup"
        ),
        Lead(
            email="david.wilson@consulting.com",
            first_name="David",
            last_name="Wilson",
            company="Wilson Consulting Group",
            title="Managing Partner",
            source=LeadSource.COLD_OUTREACH,
            company_size="50-100",
            company_industry="Consulting"
        )
    ]
    
    for lead in sample_leads:
        try:
            logger.info(f"Adding lead: {lead.email}")
            result = agent.process_lead(lead)
            
            if result['success']:
                logger.info(f"✓ Added: {lead.first_name} {lead.last_name}")
            else:
                logger.error(f"✗ Failed: {lead.email} - {result.get('error')}")
                
        except Exception as e:
            logger.error(f"✗ Error adding {lead.email}: {e}")
    
    logger.info(f"\n✓ Sample leads added successfully!")
    logger.info("Run 'python main.py --status' to view pipeline status")


if __name__ == "__main__":
    add_sample_leads()

