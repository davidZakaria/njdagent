"""
Workflow engine for automating sales processes
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from database import db_manager
from models.pipeline_state import PipelineStateDB, SalesStage
from models.lead import LeadDB
from pipeline.stages import StageManager
from pipeline.state_machine import PipelineStateMachine

logger = logging.getLogger(__name__)


class WorkflowEngine:
    """
    Automate workflows based on triggers and conditions
    """
    
    def __init__(self):
        self.stage_manager = StageManager()
        self.state_machine = PipelineStateMachine()
    
    def execute_daily_workflows(self) -> Dict[str, Any]:
        """
        Execute all daily automated workflows
        """
        logger.info("Executing daily workflows")
        
        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "workflows_executed": []
        }
        
        # Check for stuck leads
        stuck_leads = self.state_machine.check_stuck_leads()
        if stuck_leads:
            results["workflows_executed"].append({
                "workflow": "stuck_lead_detection",
                "count": len(stuck_leads),
                "leads": stuck_leads
            })
        
        # Identify hot leads
        hot_leads = self.state_machine.identify_hot_leads()
        if hot_leads:
            results["workflows_executed"].append({
                "workflow": "hot_lead_identification",
                "count": len(hot_leads),
                "leads": hot_leads
            })
        
        # Send scheduled follow-ups
        follow_ups = self.send_scheduled_follow_ups()
        if follow_ups:
            results["workflows_executed"].append({
                "workflow": "scheduled_follow_ups",
                "count": len(follow_ups),
                "follow_ups": follow_ups
            })
        
        # Auto-advance qualified leads
        advanced = self.auto_advance_qualified_leads()
        if advanced:
            results["workflows_executed"].append({
                "workflow": "auto_advance_leads",
                "count": len(advanced),
                "leads": advanced
            })
        
        # Update conversion probabilities
        self.update_all_conversion_probabilities()
        results["workflows_executed"].append({
            "workflow": "conversion_probability_update",
            "status": "completed"
        })
        
        return results
    
    def send_scheduled_follow_ups(self) -> List[Dict[str, Any]]:
        """
        Send follow-ups that are scheduled for today
        """
        follow_ups_sent = []
        
        try:
            with db_manager.get_session() as session:
                today = datetime.utcnow().date()
                
                # Find leads with follow-ups scheduled for today
                pipeline_states = session.query(PipelineStateDB).filter(
                    PipelineStateDB.next_action_date <= datetime.utcnow(),
                    PipelineStateDB.current_stage.in_([
                        SalesStage.INITIAL_OUTREACH,
                        SalesStage.FOLLOW_UP
                    ])
                ).all()
                
                for ps in pipeline_states:
                    lead = session.query(LeadDB).filter(LeadDB.id == ps.lead_id).first()
                    
                    if lead:
                        # Generate and send follow-up
                        # In production, this would actually send the email
                        follow_ups_sent.append({
                            "lead_id": lead.id,
                            "lead_name": f"{lead.first_name} {lead.last_name}",
                            "company": lead.company,
                            "action": "follow_up_email_sent"
                        })
                        
                        # Update pipeline state
                        ps.emails_sent = (ps.emails_sent or 0) + 1
                        ps.last_action = "Follow-up email sent"
                        ps.last_action_date = datetime.utcnow()
                        ps.next_action_date = datetime.utcnow() + timedelta(days=5)
                
                session.commit()
                
        except Exception as e:
            logger.error(f"Error sending scheduled follow-ups: {e}")
        
        return follow_ups_sent
    
    def auto_advance_qualified_leads(self) -> List[Dict[str, Any]]:
        """
        Automatically advance leads that meet stage criteria
        """
        advanced_leads = []
        
        try:
            with db_manager.get_session() as session:
                # Get all active leads
                pipeline_states = session.query(PipelineStateDB).filter(
                    PipelineStateDB.current_stage.notin_([SalesStage.WON, SalesStage.LOST])
                ).all()
                
                for ps in pipeline_states:
                    # Check if can advance
                    can_advance, reason = self.stage_manager.can_advance_stage(ps.lead_id)
                    
                    if can_advance:
                        success, message = self.stage_manager.advance_stage(ps.lead_id)
                        
                        if success:
                            lead = session.query(LeadDB).filter(LeadDB.id == ps.lead_id).first()
                            advanced_leads.append({
                                "lead_id": ps.lead_id,
                                "lead_name": f"{lead.first_name} {lead.last_name}" if lead else "Unknown",
                                "from_stage": ps.previous_stage.value if ps.previous_stage else "unknown",
                                "to_stage": ps.current_stage.value,
                                "reason": reason
                            })
        
        except Exception as e:
            logger.error(f"Error auto-advancing leads: {e}")
        
        return advanced_leads
    
    def update_all_conversion_probabilities(self):
        """
        Update conversion probabilities for all active leads
        """
        try:
            with db_manager.get_session() as session:
                pipeline_states = session.query(PipelineStateDB).filter(
                    PipelineStateDB.current_stage.notin_([SalesStage.WON, SalesStage.LOST])
                ).all()
                
                for ps in pipeline_states:
                    self.state_machine.calculate_conversion_probability(ps.lead_id)
                    
                logger.info(f"Updated conversion probabilities for {len(pipeline_states)} leads")
                
        except Exception as e:
            logger.error(f"Error updating conversion probabilities: {e}")
    
    def trigger_workflow_on_event(self, event: str, lead_id: str, data: Dict[str, Any] = None):
        """
        Trigger workflow based on an event
        """
        logger.info(f"Triggering workflow for event: {event}, lead: {lead_id}")
        
        event_handlers = {
            "email_opened": self._handle_email_opened,
            "email_replied": self._handle_email_replied,
            "meeting_scheduled": self._handle_meeting_scheduled,
            "meeting_completed": self._handle_meeting_completed,
            "proposal_sent": self._handle_proposal_sent,
            "contract_signed": self._handle_contract_signed,
        }
        
        handler = event_handlers.get(event)
        if handler:
            handler(lead_id, data or {})
        else:
            logger.warning(f"No handler for event: {event}")
    
    def _handle_email_opened(self, lead_id: str, data: Dict[str, Any]):
        """Handle email opened event"""
        # Update engagement score
        self.state_machine.update_pipeline_state(lead_id, {
            "engagement_score": 50  # Increment by some amount
        })
    
    def _handle_email_replied(self, lead_id: str, data: Dict[str, Any]):
        """Handle email replied event"""
        # High engagement signal
        self.state_machine.update_pipeline_state(lead_id, {
            "engagement_score": 75,
            "emails_received": 1
        })
        
        # Maybe advance stage
        self.stage_manager.advance_stage(lead_id)
    
    def _handle_meeting_scheduled(self, lead_id: str, data: Dict[str, Any]):
        """Handle meeting scheduled event"""
        self.state_machine.update_pipeline_state(lead_id, {
            "meetings_scheduled": 1
        })
    
    def _handle_meeting_completed(self, lead_id: str, data: Dict[str, Any]):
        """Handle meeting completed event"""
        self.state_machine.update_pipeline_state(lead_id, {
            "meetings_completed": 1,
            "engagement_score": 80
        })
        
        # Try to advance stage
        self.stage_manager.advance_stage(lead_id)
    
    def _handle_proposal_sent(self, lead_id: str, data: Dict[str, Any]):
        """Handle proposal sent event"""
        self.state_machine.update_pipeline_state(lead_id, {
            "proposals_sent": 1,
            "last_action": "Proposal sent",
            "last_action_date": datetime.utcnow(),
            "next_action": "Follow up on proposal",
            "next_action_date": datetime.utcnow() + timedelta(days=3)
        })
    
    def _handle_contract_signed(self, lead_id: str, data: Dict[str, Any]):
        """Handle contract signed event - won deal!"""
        # Move to won stage
        with db_manager.get_session() as session:
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            if pipeline_state:
                pipeline_state.current_stage = SalesStage.WON
                pipeline_state.conversion_probability = 1.0
                pipeline_state.updated_at = datetime.utcnow()
                
                # Update lead status
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                if lead:
                    from models.lead import LeadStatus
                    lead.status = LeadStatus.WON
                
                session.commit()
                logger.info(f"🎉 Deal won for lead {lead_id}!")

