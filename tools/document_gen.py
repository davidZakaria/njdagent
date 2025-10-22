"""
Document generation tools (proposals, contracts, etc.)
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from database import db_manager
from models.lead import LeadDB
from models.pipeline_state import PipelineStateDB
from config import settings

logger = logging.getLogger(__name__)


class ProposalGenerator:
    """
    Generate sales proposals and documents
    """
    
    def generate_proposal(
        self,
        lead_id: str,
        package_type: str,
        custom_requirements: Optional[str] = None
    ) -> str:
        """
        Generate a customized proposal for a lead
        """
        logger.info(f"Generating {package_type} proposal for lead {lead_id}")
        
        try:
            # Get lead information
            with db_manager.get_session() as session:
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                if not lead:
                    return "✗ Lead not found"
                
                # Generate proposal content
                proposal = self._create_proposal_content(
                    lead=lead,
                    pipeline_state=pipeline_state,
                    package_type=package_type,
                    custom_requirements=custom_requirements
                )
                
                # In production, generate PDF and save to file system
                proposal_path = f"proposals/{lead_id}_{package_type}_{datetime.utcnow().strftime('%Y%m%d')}.md"
                
                return f"✓ Proposal generated: {proposal_path}\n\n{proposal}"
                
        except Exception as e:
            logger.error(f"Error generating proposal: {e}")
            return f"✗ Error generating proposal: {str(e)}"
    
    def _create_proposal_content(
        self,
        lead: LeadDB,
        pipeline_state: Optional[PipelineStateDB],
        package_type: str,
        custom_requirements: Optional[str]
    ) -> str:
        """
        Create proposal content
        """
        # Get package details
        package_details = self._get_package_details(package_type)
        
        proposal = f"""
{'='*80}
                        BUSINESS PROPOSAL
{'='*80}

Prepared for:
{lead.first_name} {lead.last_name}
{lead.title or 'Decision Maker'}
{lead.company or 'Your Company'}
{lead.email}

Prepared by:
{settings.company_name}
{settings.agent_name}

Date: {datetime.utcnow().strftime('%B %d, %Y')}
Valid Until: {(datetime.utcnow() + timedelta(days=30)).strftime('%B %d, %Y')}

{'='*80}

EXECUTIVE SUMMARY

{settings.company_name} is pleased to present this proposal for {lead.company or 'your organization'}.
Based on our discovery conversations, we understand your key challenges and goals.

This proposal outlines how we can help {lead.company or 'your organization'} achieve:
• Increased efficiency and productivity
• Reduced operational costs
• Improved scalability
• Competitive advantage in your market

{'='*80}

UNDERSTANDING YOUR NEEDS

Based on our conversations, we understand that {lead.company or 'your organization'} is facing:
"""
        
        if custom_requirements:
            proposal += f"\n{custom_requirements}\n"
        else:
            proposal += """
• Challenges with current processes
• Need for scalable solutions
• Desire to improve operational efficiency
• Requirements for better data insights
"""
        
        proposal += f"""

{'='*80}

PROPOSED SOLUTION: {package_details['name']}

{package_details['description']}

KEY FEATURES:
"""
        
        for feature in package_details['features']:
            proposal += f"✓ {feature}\n"
        
        proposal += f"""

DELIVERABLES:
"""
        
        for deliverable in package_details['deliverables']:
            proposal += f"• {deliverable}\n"
        
        proposal += f"""

{'='*80}

INVESTMENT

Package: {package_details['name']}
Investment: {package_details['price']}
Payment Terms: {package_details['payment_terms']}

WHAT'S INCLUDED:
{package_details['includes']}

{'='*80}

IMPLEMENTATION TIMELINE

Week 1-2: Onboarding and Setup
• Kickoff meeting
• Account setup and configuration
• Team training

Week 3-4: Implementation
• Data migration (if applicable)
• Customization and integration
• Testing and validation

Week 5-6: Launch and Optimization
• Go-live support
• Performance monitoring
• Optimization and fine-tuning

Ongoing: Support and Success
• Dedicated account manager
• 24/7 technical support
• Quarterly business reviews

{'='*80}

RETURN ON INVESTMENT

Expected Benefits:
• {package_details['roi_benefit_1']}
• {package_details['roi_benefit_2']}
• {package_details['roi_benefit_3']}

Conservative ROI Estimate: {package_details['roi_estimate']}

{'='*80}

WHY {settings.company_name.upper()}?

✓ Proven Track Record: Successfully serving 100+ companies
✓ Industry Expertise: Deep understanding of your sector
✓ Dedicated Support: Your success is our priority
✓ Scalable Solution: Grows with your business
✓ Security & Compliance: Enterprise-grade security

{'='*80}

TESTIMONIALS

"Working with {settings.company_name} has transformed our operations. 
We've seen a 40% increase in efficiency within the first quarter."
- Similar Customer, Similar Industry

"The ROI was clear within 2 months. Best investment we made this year."
- Another Satisfied Customer

{'='*80}

NEXT STEPS

We're excited to partner with {lead.company or 'your organization'}!

To proceed:
1. Review this proposal
2. Schedule a call to discuss any questions
3. Sign the agreement (attached separately)
4. We'll schedule your kickoff within 5 business days

Questions? Contact {settings.agent_name} at {settings.email_from}

{'='*80}

ACCEPTANCE

By signing below, you accept the terms of this proposal:

Signature: _________________________    Date: _____________

Name: {lead.first_name} {lead.last_name}
Title: {lead.title or '_________________'}
Company: {lead.company or '_________________'}

{'='*80}

Thank you for considering {settings.company_name}!
We look forward to helping {lead.company or 'your organization'} achieve its goals.

"""
        
        return proposal
    
    def _get_package_details(self, package_type: str) -> Dict[str, Any]:
        """
        Get details for different package types
        """
        packages = {
            "basic": {
                "name": "Starter Package",
                "description": "Perfect for small teams getting started",
                "price": "$2,500/month",
                "payment_terms": "Monthly or annual (save 15%)",
                "features": [
                    "Core platform access",
                    "Up to 5 users",
                    "Email support",
                    "Basic reporting",
                    "Standard integrations"
                ],
                "deliverables": [
                    "Platform setup and configuration",
                    "Initial training session",
                    "Documentation access",
                    "30-day onboarding support"
                ],
                "includes": "Everything you need to get started quickly",
                "roi_benefit_1": "20-30% time savings",
                "roi_benefit_2": "$10,000+ annual cost reduction",
                "roi_benefit_3": "Improved team collaboration",
                "roi_estimate": "3-4x return within 12 months"
            },
            "standard": {
                "name": "Professional Package",
                "description": "For growing teams that need more power",
                "price": "$5,000/month",
                "payment_terms": "Monthly, annual, or quarterly",
                "features": [
                    "Full platform access",
                    "Up to 20 users",
                    "Priority support",
                    "Advanced analytics",
                    "Custom integrations",
                    "API access",
                    "Dedicated account manager"
                ],
                "deliverables": [
                    "Complete setup and customization",
                    "Comprehensive training program",
                    "Custom integration setup",
                    "90-day onboarding support",
                    "Monthly optimization reviews"
                ],
                "includes": "Everything in Starter plus advanced features and support",
                "roi_benefit_1": "40-50% efficiency gains",
                "roi_benefit_2": "$30,000+ annual savings",
                "roi_benefit_3": "Faster time-to-market",
                "roi_estimate": "5-7x return within 12 months"
            },
            "premium": {
                "name": "Enterprise Package",
                "description": "For organizations requiring enterprise-grade solutions",
                "price": "Custom pricing (typically $15,000+/month)",
                "payment_terms": "Annual contract with flexible payment options",
                "features": [
                    "Unlimited platform access",
                    "Unlimited users",
                    "24/7 dedicated support",
                    "Enterprise analytics and BI",
                    "Unlimited custom integrations",
                    "White-label options",
                    "Dedicated success team",
                    "SLA guarantees",
                    "Advanced security features"
                ],
                "deliverables": [
                    "Enterprise setup and migration",
                    "Organization-wide training",
                    "Custom development",
                    "Dedicated implementation team",
                    "Ongoing optimization",
                    "Quarterly strategic reviews"
                ],
                "includes": "Everything + enterprise features and white-glove service",
                "roi_benefit_1": "60-80% operational efficiency",
                "roi_benefit_2": "$100,000+ annual savings",
                "roi_benefit_3": "Competitive market advantage",
                "roi_estimate": "10x+ return within 12 months"
            }
        }
        
        return packages.get(package_type.lower(), packages["standard"])
    
    def generate_contract(self, lead_id: str, proposal_terms: Dict[str, Any]) -> str:
        """
        Generate a contract document
        """
        logger.info(f"Generating contract for lead {lead_id}")
        
        # In production, use proper contract templates with legal review
        contract = f"""
SERVICE AGREEMENT

This agreement is for lead {lead_id} based on the accepted proposal.

[Standard contract terms would go here]
[This is a placeholder - use proper legal templates in production]

Terms: {proposal_terms}
"""
        
        return contract
    
    def generate_case_study_template(self, lead_id: str) -> str:
        """
        Generate a customized case study for a lead
        """
        # Generate relevant case study based on lead's industry/needs
        return "Customized case study template..."

