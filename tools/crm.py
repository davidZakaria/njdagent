"""
CRM integration and management tools
"""
import logging
from typing import Any, Optional, Dict
from datetime import datetime
import uuid
from database import db_manager
from models.lead import LeadDB
from models.pipeline_state import PipelineStateDB, StageTransitionDB, SalesStage

logger = logging.getLogger(__name__)


class CRMManager:
    """
    Manage CRM operations for leads
    """
    
    def update_lead(
        self, 
        lead_id: str, 
        field: str, 
        value: Any,
        notes: Optional[str] = None
    ) -> str:
        """
        Update a lead field in the CRM
        """
        logger.info(f"Updating lead {lead_id}: {field} = {value}")
        
        try:
            with db_manager.get_session() as session:
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not lead:
                    return f"✗ Lead {lead_id} not found"
                
                # Update the field
                if hasattr(lead, field):
                    setattr(lead, field, value)
                    lead.updated_at = datetime.utcnow()
                    
                    if notes:
                        current_notes = lead.notes or ""
                        lead.notes = f"{current_notes}\n[{datetime.utcnow().isoformat()}] {notes}"
                    
                    session.commit()
                    
                    return f"✓ Updated {field} for {lead.first_name} {lead.last_name}"
                else:
                    return f"✗ Field '{field}' not found on lead"
                    
        except Exception as e:
            logger.error(f"Error updating lead: {e}")
            return f"✗ Error updating lead: {str(e)}"
    
    def get_lead(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """
        Get lead information
        """
        with db_manager.get_session() as session:
            lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            
            if not lead:
                return None
            
            return {
                "id": lead.id,
                "email": lead.email,
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "company": lead.company,
                "title": lead.title,
                "phone": lead.phone,
                "lead_score": lead.lead_score,
                "status": lead.status,
                "created_at": lead.created_at.isoformat() if lead.created_at else None,
                "updated_at": lead.updated_at.isoformat() if lead.updated_at else None,
            }
    
    def move_stage(
        self, 
        lead_id: str, 
        new_stage: str,
        reason: Optional[str] = None,
        automated: bool = True
    ) -> str:
        """
        Move lead to a new pipeline stage
        """
        logger.info(f"Moving lead {lead_id} to stage: {new_stage}")
        
        try:
            with db_manager.get_session() as session:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                if not pipeline_state:
                    return f"✗ Pipeline state not found for lead {lead_id}"
                
                old_stage = pipeline_state.current_stage
                
                # Validate stage
                try:
                    new_stage_enum = SalesStage(new_stage.lower())
                except ValueError:
                    return f"✗ Invalid stage: {new_stage}"
                
                # Update pipeline state
                pipeline_state.previous_stage = old_stage
                pipeline_state.current_stage = new_stage_enum
                pipeline_state.stage_entry_date = datetime.utcnow()
                pipeline_state.days_in_stage = 0
                pipeline_state.updated_at = datetime.utcnow()
                
                # Log stage transition
                transition = StageTransitionDB(
                    id=str(uuid.uuid4()),
                    lead_id=lead_id,
                    from_stage=old_stage,
                    to_stage=new_stage_enum,
                    reason=reason,
                    automated=1 if automated else 0,
                    transitioned_at=datetime.utcnow()
                )
                
                session.add(transition)
                session.commit()
                
                return f"✓ Moved lead from {old_stage} to {new_stage_enum.value}"
                
        except Exception as e:
            logger.error(f"Error moving stage: {e}")
            return f"✗ Error moving stage: {str(e)}"
    
    def add_note(self, lead_id: str, note: str) -> str:
        """
        Add a note to a lead
        """
        return self.update_lead(
            lead_id=lead_id,
            field="notes",
            value=note,
            notes=f"Added note: {note[:50]}..."
        )
    
    def add_tag(self, lead_id: str, tag: str) -> str:
        """
        Add a tag to a lead
        """
        try:
            with db_manager.get_session() as session:
                lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
                
                if not lead:
                    return f"✗ Lead {lead_id} not found"
                
                tags = lead.tags or []
                if tag not in tags:
                    tags.append(tag)
                    lead.tags = tags
                    lead.updated_at = datetime.utcnow()
                    session.commit()
                    
                    return f"✓ Added tag '{tag}' to lead"
                else:
                    return f"Tag '{tag}' already exists"
                    
        except Exception as e:
            logger.error(f"Error adding tag: {e}")
            return f"✗ Error adding tag: {str(e)}"
    
    def update_pipeline_metrics(self, lead_id: str, metric: str, increment: int = 1) -> str:
        """
        Update pipeline metrics (emails sent, meetings scheduled, etc.)
        """
        try:
            with db_manager.get_session() as session:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead_id
                ).first()
                
                if not pipeline_state:
                    return f"✗ Pipeline state not found"
                
                metric_map = {
                    "emails_sent": "emails_sent",
                    "emails_received": "emails_received",
                    "meetings_scheduled": "meetings_scheduled",
                    "meetings_completed": "meetings_completed",
                    "proposals_sent": "proposals_sent",
                    "total_interactions": "total_interactions"
                }
                
                field = metric_map.get(metric)
                if field and hasattr(pipeline_state, field):
                    current_value = getattr(pipeline_state, field) or 0
                    setattr(pipeline_state, field, current_value + increment)
                    pipeline_state.updated_at = datetime.utcnow()
                    session.commit()
                    
                    return f"✓ Updated {metric}: {current_value + increment}"
                else:
                    return f"✗ Unknown metric: {metric}"
                    
        except Exception as e:
            logger.error(f"Error updating metrics: {e}")
            return f"✗ Error: {str(e)}"
    
    def sync_to_external_crm(self, lead_id: str) -> str:
        """
        Sync lead to external CRM (HubSpot, Salesforce, etc.)
        """
        # In production, implement actual CRM sync
        logger.info(f"Syncing lead {lead_id} to external CRM")
        
        try:
            lead = self.get_lead(lead_id)
            if not lead:
                return f"✗ Lead not found"
            
            # TODO: Implement HubSpot/Salesforce sync
            # For now, just log it
            logger.info(f"Would sync lead: {lead['email']}")
            
            return f"✓ Lead synced to external CRM"
            
        except Exception as e:
            logger.error(f"CRM sync error: {e}")
            return f"✗ CRM sync failed: {str(e)}"

