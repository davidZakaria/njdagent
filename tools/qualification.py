"""
Lead qualification tools using BANT framework
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from database import db_manager
from models.lead import LeadDB
from models.pipeline_state import PipelineStateDB

logger = logging.getLogger(__name__)


class LeadQualifier:
    """
    Qualify leads using BANT framework and scoring algorithms
    """
    
    def score_lead(
        self, 
        lead_id: str, 
        criteria: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Score a lead based on qualification criteria
        """
        logger.info(f"Scoring lead: {lead_id}")
        
        try:
            with db_manager.get_session() as session:
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not lead:
                    return f"✗ Lead {lead_id} not found"
                
                # Calculate BANT score
                bant_score = self._calculate_bant_score(lead, criteria)
                
                # Calculate overall lead score
                overall_score = self._calculate_overall_score(lead, bant_score, criteria)
                
                # Update lead score
                lead.lead_score = overall_score
                lead.updated_at = datetime.utcnow()
                
                # Update BANT fields if provided in criteria
                if criteria:
                    if 'budget' in criteria:
                        lead.has_budget = 1 if criteria['budget'] else 0
                    if 'authority' in criteria:
                        lead.has_authority = 1 if criteria['authority'] else 0
                    if 'need' in criteria:
                        lead.has_need = 1 if criteria['need'] else 0
                    if 'timeline' in criteria:
                        lead.has_timeline = 1 if criteria['timeline'] else 0
                
                session.commit()
                
                # Generate qualification report
                report = self._generate_qualification_report(lead, bant_score, overall_score)
                
                return report
                
        except Exception as e:
            logger.error(f"Error scoring lead: {e}")
            return f"✗ Error scoring lead: {str(e)}"
    
    def _calculate_bant_score(self, lead: LeadDB, criteria: Optional[Dict[str, Any]] = None) -> Dict[str, int]:
        """
        Calculate BANT score (Budget, Authority, Need, Timeline)
        Each component scored 0-25 points, total 100
        """
        scores = {
            'budget': 0,
            'authority': 0,
            'need': 0,
            'timeline': 0
        }
        
        # Budget (0-25 points)
        if lead.has_budget or (criteria and criteria.get('budget')):
            scores['budget'] = 25
        elif lead.company_revenue:
            # Estimate budget based on company revenue
            if 'M' in str(lead.company_revenue) or 'million' in str(lead.company_revenue).lower():
                scores['budget'] = 20
            else:
                scores['budget'] = 10
        
        # Authority (0-25 points)
        if lead.has_authority or (criteria and criteria.get('authority')):
            scores['authority'] = 25
        elif lead.title:
            title_lower = lead.title.lower()
            if any(word in title_lower for word in ['vp', 'ceo', 'cto', 'chief', 'director', 'head']):
                scores['authority'] = 25
            elif any(word in title_lower for word in ['manager', 'lead', 'senior']):
                scores['authority'] = 15
            else:
                scores['authority'] = 5
        
        # Need (0-25 points)
        if lead.has_need or (criteria and criteria.get('need')):
            scores['need'] = 25
        elif lead.notes:
            # Look for pain point indicators in notes
            pain_indicators = ['problem', 'challenge', 'issue', 'struggle', 'need', 'looking for']
            if any(indicator in lead.notes.lower() for indicator in pain_indicators):
                scores['need'] = 20
        
        # Timeline (0-25 points)
        if lead.has_timeline or (criteria and criteria.get('timeline')):
            scores['timeline'] = 25
        elif criteria and criteria.get('urgency'):
            urgency = criteria['urgency'].lower()
            if urgency in ['immediate', 'urgent', 'asap']:
                scores['timeline'] = 25
            elif urgency in ['soon', 'this quarter', '1-3 months']:
                scores['timeline'] = 20
            elif urgency in ['this year', '3-6 months']:
                scores['timeline'] = 15
            else:
                scores['timeline'] = 10
        
        return scores
    
    def _calculate_overall_score(
        self, 
        lead: LeadDB, 
        bant_score: Dict[str, int],
        criteria: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Calculate overall lead score (0-100)
        """
        # Start with BANT score
        base_score = sum(bant_score.values())
        
        # Adjust based on other factors
        adjustments = 0
        
        # Company size bonus
        if lead.company_size:
            size_lower = str(lead.company_size).lower()
            if any(word in size_lower for word in ['1000+', 'large', 'enterprise']):
                adjustments += 10
            elif any(word in size_lower for word in ['100-1000', 'medium', 'mid-market']):
                adjustments += 5
        
        # Industry fit bonus
        if lead.company_industry and criteria and criteria.get('target_industries'):
            if lead.company_industry.lower() in [ind.lower() for ind in criteria['target_industries']]:
                adjustments += 10
        
        # Engagement bonus
        if lead.last_contacted_at:
            days_since_contact = (datetime.utcnow() - lead.last_contacted_at).days
            if days_since_contact <= 7:
                adjustments += 5
        
        # Cap at 100
        final_score = min(100, base_score + adjustments)
        
        return final_score
    
    def _generate_qualification_report(
        self, 
        lead: LeadDB, 
        bant_score: Dict[str, int], 
        overall_score: float
    ) -> str:
        """
        Generate a qualification report
        """
        total_bant = sum(bant_score.values())
        
        # Determine qualification level
        if overall_score >= 75:
            qualification = "HIGHLY QUALIFIED ⭐⭐⭐"
            recommendation = "Prioritize immediate outreach. High conversion potential."
        elif overall_score >= 60:
            qualification = "QUALIFIED ⭐⭐"
            recommendation = "Good fit. Proceed with standard outreach sequence."
        elif overall_score >= 40:
            qualification = "MARGINALLY QUALIFIED ⭐"
            recommendation = "Moderate fit. Consider nurture campaign."
        else:
            qualification = "NOT QUALIFIED ❌"
            recommendation = "Low priority. Consider disqualifying or long-term nurture."
        
        report = f"""
=== LEAD QUALIFICATION REPORT ===

Lead: {lead.first_name} {lead.last_name}
Company: {lead.company or 'Unknown'}
Title: {lead.title or 'Unknown'}

OVERALL SCORE: {overall_score}/100
QUALIFICATION: {qualification}

BANT BREAKDOWN:
• Budget:    {bant_score['budget']}/25 {'✓' if bant_score['budget'] >= 15 else '✗'}
• Authority: {bant_score['authority']}/25 {'✓' if bant_score['authority'] >= 15 else '✗'}
• Need:      {bant_score['need']}/25 {'✓' if bant_score['need'] >= 15 else '✗'}
• Timeline:  {bant_score['timeline']}/25 {'✓' if bant_score['timeline'] >= 15 else '✗'}
Total BANT:  {total_bant}/100

RECOMMENDATION:
{recommendation}

NEXT STEPS:
"""
        
        if overall_score >= 60:
            report += "1. Research company and personalize outreach\n"
            report += "2. Craft targeted value proposition\n"
            report += "3. Initiate contact via email\n"
            report += "4. Follow up within 3-5 business days\n"
        elif overall_score >= 40:
            report += "1. Gather more information about needs and timeline\n"
            report += "2. Add to nurture campaign\n"
            report += "3. Re-evaluate in 30 days\n"
        else:
            report += "1. Consider disqualifying\n"
            report += "2. If keeping, add to long-term nurture (quarterly touch)\n"
        
        return report
    
    def qualify_from_conversation(self, lead_id: str, conversation_text: str) -> str:
        """
        Extract BANT information from a conversation
        """
        from agent.llm_client import llm_client
        
        prompt = f"""
Analyze this conversation and extract BANT qualification information:

Conversation:
{conversation_text}

Extract and return:
1. Budget: Does the lead have budget? (yes/no/unknown)
2. Authority: Is this the decision-maker? (yes/no/unknown)
3. Need: Do they have a clear need/pain point? (yes/no/unknown)
4. Timeline: Do they have a timeline for making a decision? (yes/no/unknown)
5. Urgency: How urgent is their need? (immediate/soon/later/unknown)

Provide a brief explanation for each.
"""
        
        analysis = llm_client.generate(prompt, temperature=0.1)
        
        # Update lead with extracted information
        # In production, parse the LLM response and update structured fields
        
        return f"Qualification Analysis:\n{analysis}\n\nUse this information to update the lead score."
    
    def disqualify_lead(self, lead_id: str, reason: str) -> str:
        """
        Disqualify a lead
        """
        try:
            with db_manager.get_session() as session:
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not lead:
                    return f"✗ Lead not found"
                
                from models.lead import LeadStatus
                lead.status = LeadStatus.DISQUALIFIED
                lead.lead_score = 0
                lead.updated_at = datetime.utcnow()
                
                # Add disqualification note
                note = f"[{datetime.utcnow().isoformat()}] DISQUALIFIED: {reason}"
                lead.notes = f"{lead.notes}\n{note}" if lead.notes else note
                
                session.commit()
                
                return f"✓ Lead disqualified: {reason}"
                
        except Exception as e:
            logger.error(f"Error disqualifying lead: {e}")
            return f"✗ Error: {str(e)}"

