"""
Pipeline state machine for managing lead progression
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from database import db_manager
from models.pipeline_state import PipelineStateDB, SalesStage
from models.lead import LeadDB
from pipeline.stages import StageManager

logger = logging.getLogger(__name__)


class PipelineStateMachine:
    """
    State machine to manage the sales pipeline
    """
    
    def __init__(self):
        self.stage_manager = StageManager()
    
    def update_pipeline_state(self, lead_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update the pipeline state for a lead
        """
        try:
            with db_manager.get_session() as session:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                if not pipeline_state:
                    logger.error(f"Pipeline state not found for lead {lead_id}")
                    return False
                
                # Update fields
                for key, value in updates.items():
                    if hasattr(pipeline_state, key):
                        setattr(pipeline_state, key, value)
                
                # Update days in stage
                if pipeline_state.stage_entry_date:
                    days_in_stage = (datetime.utcnow() - pipeline_state.stage_entry_date).days
                    pipeline_state.days_in_stage = days_in_stage
                
                pipeline_state.updated_at = datetime.utcnow()
                session.commit()
                
                logger.info(f"Updated pipeline state for lead {lead_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error updating pipeline state: {e}")
            return False
    
    def check_stuck_leads(self, max_days_in_stage: int = 14) -> list[Dict[str, Any]]:
        """
        Identify leads that are stuck in a stage for too long
        """
        stuck_leads = []
        
        try:
            with db_manager.get_session() as session:
                cutoff_date = datetime.utcnow() - timedelta(days=max_days_in_stage)
                
                stuck_pipeline_states = session.query(PipelineStateDB).filter(
                    PipelineStateDB.stage_entry_date < cutoff_date,
                    PipelineStateDB.current_stage.notin_([SalesStage.WON, SalesStage.LOST])
                ).all()
                
                for ps in stuck_pipeline_states:
                    lead = session.query(LeadDB).filter(LeadDB.id == ps.lead_id).first()
                    
                    stuck_leads.append({
                        "lead_id": ps.lead_id,
                        "lead_name": f"{lead.first_name} {lead.last_name}" if lead else "Unknown",
                        "company": lead.company if lead else "Unknown",
                        "current_stage": ps.current_stage.value,
                        "days_in_stage": ps.days_in_stage,
                        "last_action": ps.last_action,
                        "last_action_date": ps.last_action_date.isoformat() if ps.last_action_date else None
                    })
                
                # Mark as stuck
                for ps in stuck_pipeline_states:
                    ps.is_stuck = 1
                    session.commit()
                
        except Exception as e:
            logger.error(f"Error checking stuck leads: {e}")
        
        return stuck_leads
    
    def identify_hot_leads(self) -> list[Dict[str, Any]]:
        """
        Identify hot leads (high engagement, high score, showing buying signals)
        """
        hot_leads = []
        
        try:
            with db_manager.get_session() as session:
                # High score, recent activity, in advanced stages
                pipeline_states = session.query(PipelineStateDB).join(LeadDB).filter(
                    LeadDB.lead_score >= 70,
                    PipelineStateDB.engagement_score >= 60,
                    PipelineStateDB.current_stage.in_([
                        SalesStage.DISCOVERY,
                        SalesStage.PRESENTATION,
                        SalesStage.PROPOSAL,
                        SalesStage.NEGOTIATION
                    ])
                ).all()
                
                for ps in pipeline_states:
                    lead = session.query(LeadDB).filter(LeadDB.id == ps.lead_id).first()
                    
                    hot_leads.append({
                        "lead_id": ps.lead_id,
                        "lead_name": f"{lead.first_name} {lead.last_name}",
                        "company": lead.company,
                        "lead_score": lead.lead_score,
                        "engagement_score": ps.engagement_score,
                        "current_stage": ps.current_stage.value,
                        "conversion_probability": ps.conversion_probability
                    })
                    
                    # Mark as hot
                    ps.is_hot_lead = 1
                
                session.commit()
                
        except Exception as e:
            logger.error(f"Error identifying hot leads: {e}")
        
        return hot_leads
    
    def calculate_conversion_probability(self, lead_id: str) -> float:
        """
        Calculate the probability of lead conversion based on various factors
        """
        try:
            with db_manager.get_session() as session:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not pipeline_state or not lead:
                    return 0.0
                
                # Base probability by stage
                stage_probabilities = {
                    SalesStage.PROSPECTING: 0.05,
                    SalesStage.QUALIFICATION: 0.10,
                    SalesStage.INITIAL_OUTREACH: 0.15,
                    SalesStage.FOLLOW_UP: 0.20,
                    SalesStage.DISCOVERY: 0.35,
                    SalesStage.PRESENTATION: 0.50,
                    SalesStage.PROPOSAL: 0.65,
                    SalesStage.NEGOTIATION: 0.80,
                    SalesStage.CLOSING: 0.90,
                    SalesStage.HANDOFF: 0.95,
                    SalesStage.WON: 1.00,
                    SalesStage.LOST: 0.00
                }
                
                base_prob = stage_probabilities.get(pipeline_state.current_stage, 0.20)
                
                # Adjust based on lead score
                score_multiplier = lead.lead_score / 100.0
                
                # Adjust based on engagement
                engagement_multiplier = pipeline_state.engagement_score / 100.0 if pipeline_state.engagement_score else 0.5
                
                # Adjust based on time in stage (stuck leads have lower probability)
                time_penalty = 0
                if pipeline_state.days_in_stage > 14:
                    time_penalty = min(0.2, (pipeline_state.days_in_stage - 14) * 0.01)
                
                # Calculate final probability
                probability = base_prob * (0.6 + 0.2 * score_multiplier + 0.2 * engagement_multiplier) - time_penalty
                probability = max(0.0, min(1.0, probability))
                
                # Update in database
                pipeline_state.conversion_probability = probability
                session.commit()
                
                return probability
                
        except Exception as e:
            logger.error(f"Error calculating conversion probability: {e}")
            return 0.0
    
    def get_pipeline_health(self) -> Dict[str, Any]:
        """
        Get overall pipeline health metrics
        """
        try:
            with db_manager.get_session() as session:
                from sqlalchemy import func
                
                # Count leads by stage
                stage_counts = {}
                for stage in SalesStage:
                    count = session.query(func.count(PipelineStateDB.id)).filter(
                        PipelineStateDB.current_stage == stage
                    ).scalar()
                    stage_counts[stage.value] = count
                
                # Calculate metrics
                total_active = session.query(func.count(PipelineStateDB.id)).filter(
                    PipelineStateDB.current_stage.notin_([SalesStage.WON, SalesStage.LOST])
                ).scalar()
                
                stuck_count = session.query(func.count(PipelineStateDB.id)).filter(
                    PipelineStateDB.is_stuck == 1
                ).scalar()
                
                hot_count = session.query(func.count(PipelineStateDB.id)).filter(
                    PipelineStateDB.is_hot_lead == 1
                ).scalar()
                
                avg_conversion_prob = session.query(
                    func.avg(PipelineStateDB.conversion_probability)
                ).filter(
                    PipelineStateDB.current_stage.notin_([SalesStage.WON, SalesStage.LOST])
                ).scalar() or 0.0
                
                # Calculate pipeline velocity (average days to close)
                from models.pipeline_state import StageTransitionDB
                won_transitions = session.query(StageTransitionDB).filter(
                    StageTransitionDB.to_stage == SalesStage.WON
                ).limit(50).all()
                
                total_days = 0
                count = 0
                for transition in won_transitions:
                    # Get first transition for this lead
                    first_transition = session.query(StageTransitionDB).filter(
                        StageTransitionDB.lead_id == transition.lead_id
                    ).order_by(StageTransitionDB.transitioned_at).first()
                    
                    if first_transition:
                        days = (transition.transitioned_at - first_transition.transitioned_at).days
                        total_days += days
                        count += 1
                
                avg_days_to_close = total_days / count if count > 0 else 0
                
                return {
                    "total_active_leads": total_active,
                    "stage_distribution": stage_counts,
                    "stuck_leads": stuck_count,
                    "hot_leads": hot_count,
                    "average_conversion_probability": round(avg_conversion_prob, 2),
                    "average_days_to_close": round(avg_days_to_close, 1),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Error getting pipeline health: {e}")
            return {}
    
    def recommend_next_action(self, lead_id: str) -> str:
        """
        Recommend the next best action for a lead based on their state
        """
        try:
            with db_manager.get_session() as session:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not pipeline_state or not lead:
                    return "Lead not found"
                
                stage = pipeline_state.current_stage
                days_in_stage = pipeline_state.days_in_stage
                
                # Stage-specific recommendations
                if stage == SalesStage.PROSPECTING:
                    return "Research company and enrich lead data"
                
                elif stage == SalesStage.QUALIFICATION:
                    return "Score lead using BANT framework"
                
                elif stage == SalesStage.INITIAL_OUTREACH:
                    if pipeline_state.emails_sent == 0:
                        return "Send personalized cold email"
                    else:
                        return "Wait 3-5 days before first follow-up"
                
                elif stage == SalesStage.FOLLOW_UP:
                    if pipeline_state.emails_sent < 3:
                        return f"Send follow-up email #{pipeline_state.emails_sent + 1}"
                    else:
                        return "Consider LinkedIn outreach or breakup email"
                
                elif stage == SalesStage.DISCOVERY:
                    if pipeline_state.meetings_scheduled == 0:
                        return "Schedule discovery call"
                    elif pipeline_state.meetings_completed == 0:
                        return "Prepare for and conduct discovery call"
                    else:
                        return "Send follow-up summary and schedule demo"
                
                elif stage == SalesStage.PRESENTATION:
                    if pipeline_state.meetings_scheduled < 2:
                        return "Schedule product demo"
                    else:
                        return "Deliver demo and gather feedback"
                
                elif stage == SalesStage.PROPOSAL:
                    if pipeline_state.proposals_sent == 0:
                        return "Generate and send customized proposal"
                    elif days_in_stage > 7:
                        return "Follow up on proposal - schedule review call"
                    else:
                        return "Give them time to review (follow up in 3-5 days)"
                
                elif stage == SalesStage.NEGOTIATION:
                    return "Address objections and negotiate terms"
                
                elif stage == SalesStage.CLOSING:
                    return "Request signature and close the deal"
                
                elif stage == SalesStage.HANDOFF:
                    return "Coordinate with customer success for onboarding"
                
                return "Review lead status and determine next steps"
                
        except Exception as e:
            logger.error(f"Error recommending next action: {e}")
            return "Error determining next action"

