"""
Sales stage definitions and management
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from models.pipeline_state import SalesStage
from database import db_manager
from models.pipeline_state import PipelineStateDB, StageTransitionDB
import uuid

logger = logging.getLogger(__name__)


class StageManager:
    """
    Manage sales stages and stage transitions
    """
    
    # Define stage order and requirements
    STAGE_ORDER = [
        SalesStage.PROSPECTING,
        SalesStage.QUALIFICATION,
        SalesStage.INITIAL_OUTREACH,
        SalesStage.FOLLOW_UP,
        SalesStage.DISCOVERY,
        SalesStage.PRESENTATION,
        SalesStage.PROPOSAL,
        SalesStage.NEGOTIATION,
        SalesStage.CLOSING,
        SalesStage.HANDOFF
    ]
    
    # Requirements to exit each stage
    STAGE_EXIT_CRITERIA = {
        SalesStage.PROSPECTING: {
            "required_fields": ["company", "title"],
            "min_score": 0,
            "description": "Lead researched and enriched"
        },
        SalesStage.QUALIFICATION: {
            "required_fields": ["lead_score"],
            "min_score": 40,
            "description": "Lead scored and qualified"
        },
        SalesStage.INITIAL_OUTREACH: {
            "min_emails_sent": 1,
            "description": "Initial contact made"
        },
        SalesStage.FOLLOW_UP: {
            "min_interactions": 2,
            "description": "Follow-up sequence initiated"
        },
        SalesStage.DISCOVERY: {
            "min_meetings": 1,
            "description": "Discovery call completed"
        },
        SalesStage.PRESENTATION: {
            "min_meetings": 2,
            "description": "Demo/presentation delivered"
        },
        SalesStage.PROPOSAL: {
            "min_proposals": 1,
            "description": "Proposal sent"
        },
        SalesStage.NEGOTIATION: {
            "description": "Terms being negotiated"
        },
        SalesStage.CLOSING: {
            "description": "Agreement ready for signature"
        },
        SalesStage.HANDOFF: {
            "description": "Customer onboarding"
        }
    }
    
    def get_current_stage(self, lead_id: str) -> Optional[SalesStage]:
        """
        Get the current stage for a lead
        """
        with db_manager.get_session() as session:
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            if pipeline_state:
                return pipeline_state.current_stage
            
            return None
    
    def can_advance_stage(self, lead_id: str) -> tuple[bool, str]:
        """
        Check if a lead can advance to the next stage
        Returns (can_advance, reason)
        """
        with db_manager.get_session() as session:
            from models.lead import LeadDB
            
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            
            if not pipeline_state or not lead:
                return False, "Lead or pipeline state not found"
            
            current_stage = pipeline_state.current_stage
            criteria = self.STAGE_EXIT_CRITERIA.get(current_stage, {})
            
            # Check required fields
            if "required_fields" in criteria:
                for field in criteria["required_fields"]:
                    if not getattr(lead, field, None):
                        return False, f"Missing required field: {field}"
            
            # Check minimum score
            if "min_score" in criteria:
                if lead.lead_score < criteria["min_score"]:
                    return False, f"Lead score {lead.lead_score} below minimum {criteria['min_score']}"
            
            # Check emails sent
            if "min_emails_sent" in criteria:
                if pipeline_state.emails_sent < criteria["min_emails_sent"]:
                    return False, f"Need to send at least {criteria['min_emails_sent']} emails"
            
            # Check interactions
            if "min_interactions" in criteria:
                if pipeline_state.total_interactions < criteria["min_interactions"]:
                    return False, f"Need at least {criteria['min_interactions']} interactions"
            
            # Check meetings
            if "min_meetings" in criteria:
                if pipeline_state.meetings_completed < criteria["min_meetings"]:
                    return False, f"Need at least {criteria['min_meetings']} meetings completed"
            
            # Check proposals
            if "min_proposals" in criteria:
                if pipeline_state.proposals_sent < criteria["min_proposals"]:
                    return False, f"Need to send at least {criteria['min_proposals']} proposals"
            
            return True, "All criteria met"
    
    def advance_stage(self, lead_id: str, force: bool = False) -> tuple[bool, str]:
        """
        Advance a lead to the next stage
        """
        with db_manager.get_session() as session:
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            if not pipeline_state:
                return False, "Pipeline state not found"
            
            current_stage = pipeline_state.current_stage
            
            # Check if can advance (unless forced)
            if not force:
                can_advance, reason = self.can_advance_stage(lead_id)
                if not can_advance:
                    return False, f"Cannot advance: {reason}"
            
            # Get next stage
            try:
                current_index = self.STAGE_ORDER.index(current_stage)
                if current_index >= len(self.STAGE_ORDER) - 1:
                    return False, "Already at final stage"
                
                next_stage = self.STAGE_ORDER[current_index + 1]
            except ValueError:
                return False, "Invalid current stage"
            
            # Update pipeline state
            pipeline_state.previous_stage = current_stage
            pipeline_state.current_stage = next_stage
            pipeline_state.stage_entry_date = datetime.utcnow()
            pipeline_state.days_in_stage = 0
            pipeline_state.updated_at = datetime.utcnow()
            
            # Log transition
            transition = StageTransitionDB(
                id=str(uuid.uuid4()),
                lead_id=lead_id,
                from_stage=current_stage,
                to_stage=next_stage,
                reason="Stage criteria met" if not force else "Manual advancement",
                automated=1 if not force else 0,
                transitioned_at=datetime.utcnow()
            )
            
            session.add(transition)
            session.commit()
            
            logger.info(f"Advanced lead {lead_id} from {current_stage} to {next_stage}")
            return True, f"Advanced to {next_stage.value}"
    
    def regress_stage(self, lead_id: str, target_stage: SalesStage, reason: str) -> tuple[bool, str]:
        """
        Move a lead back to an earlier stage
        """
        with db_manager.get_session() as session:
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            if not pipeline_state:
                return False, "Pipeline state not found"
            
            current_stage = pipeline_state.current_stage
            
            # Update pipeline state
            pipeline_state.previous_stage = current_stage
            pipeline_state.current_stage = target_stage
            pipeline_state.stage_entry_date = datetime.utcnow()
            pipeline_state.days_in_stage = 0
            pipeline_state.updated_at = datetime.utcnow()
            
            # Log transition
            transition = StageTransitionDB(
                id=str(uuid.uuid4()),
                lead_id=lead_id,
                from_stage=current_stage,
                to_stage=target_stage,
                reason=reason,
                automated=0,
                transitioned_at=datetime.utcnow()
            )
            
            session.add(transition)
            session.commit()
            
            logger.info(f"Regressed lead {lead_id} from {current_stage} to {target_stage}: {reason}")
            return True, f"Moved back to {target_stage.value}"
    
    def get_stage_info(self, stage: SalesStage) -> Dict[str, Any]:
        """
        Get information about a specific stage
        """
        return {
            "stage": stage.value,
            "exit_criteria": self.STAGE_EXIT_CRITERIA.get(stage, {}),
            "order": self.STAGE_ORDER.index(stage) if stage in self.STAGE_ORDER else -1
        }
    
    def get_stage_history(self, lead_id: str) -> List[Dict[str, Any]]:
        """
        Get the stage transition history for a lead
        """
        with db_manager.get_session() as session:
            transitions = session.query(StageTransitionDB).filter(
                StageTransitionDB.lead_id == lead_id
            ).order_by(StageTransitionDB.transitioned_at).all()
            
            return [
                {
                    "from_stage": t.from_stage.value if t.from_stage else None,
                    "to_stage": t.to_stage.value,
                    "reason": t.reason,
                    "automated": bool(t.automated),
                    "transitioned_at": t.transitioned_at.isoformat()
                }
                for t in transitions
            ]

