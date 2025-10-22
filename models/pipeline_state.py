"""
Sales pipeline state management models
"""
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import Column, String, Integer, DateTime, JSON, Enum as SQLEnum, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class SalesStage(str, Enum):
    """Sales pipeline stages"""
    PROSPECTING = "prospecting"
    QUALIFICATION = "qualification"
    INITIAL_OUTREACH = "initial_outreach"
    FOLLOW_UP = "follow_up"
    DISCOVERY = "discovery"
    PRESENTATION = "presentation"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSING = "closing"
    HANDOFF = "handoff"
    WON = "won"
    LOST = "lost"


class PipelineState(BaseModel):
    """Current state of a lead in the sales pipeline"""
    id: Optional[str] = None
    lead_id: str
    
    # Stage information
    current_stage: SalesStage = SalesStage.PROSPECTING
    previous_stage: Optional[SalesStage] = None
    stage_entry_date: datetime = Field(default_factory=datetime.utcnow)
    days_in_stage: int = 0
    
    # Progress tracking
    total_interactions: int = 0
    emails_sent: int = 0
    emails_received: int = 0
    meetings_scheduled: int = 0
    meetings_completed: int = 0
    proposals_sent: int = 0
    
    # Qualification scores
    qualification_score: float = Field(default=0.0, ge=0.0, le=100.0)
    engagement_score: float = Field(default=0.0, ge=0.0, le=100.0)
    conversion_probability: float = Field(default=0.0, ge=0.0, le=1.0)
    
    # Deal information
    estimated_value: Optional[float] = None
    expected_close_date: Optional[datetime] = None
    
    # Actions and next steps
    last_action: Optional[str] = None
    last_action_date: Optional[datetime] = None
    next_action: Optional[str] = None
    next_action_date: Optional[datetime] = None
    
    # Stage-specific data
    stage_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Flags
    is_stuck: bool = False
    requires_human_intervention: bool = False
    is_hot_lead: bool = False
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True


class PipelineStateDB(Base):
    """SQLAlchemy model for pipeline state persistence"""
    __tablename__ = "pipeline_states"
    
    id = Column(String, primary_key=True)
    lead_id = Column(String, ForeignKey("leads.id"), unique=True, nullable=False, index=True)
    
    # Stage information
    current_stage = Column(SQLEnum(SalesStage), default=SalesStage.PROSPECTING, index=True)
    previous_stage = Column(SQLEnum(SalesStage))
    stage_entry_date = Column(DateTime, default=datetime.utcnow)
    days_in_stage = Column(Integer, default=0)
    
    # Progress tracking
    total_interactions = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    emails_received = Column(Integer, default=0)
    meetings_scheduled = Column(Integer, default=0)
    meetings_completed = Column(Integer, default=0)
    proposals_sent = Column(Integer, default=0)
    
    # Qualification scores
    qualification_score = Column(Float, default=0.0)
    engagement_score = Column(Float, default=0.0)
    conversion_probability = Column(Float, default=0.0)
    
    # Deal information
    estimated_value = Column(Float)
    expected_close_date = Column(DateTime)
    
    # Actions and next steps
    last_action = Column(String)
    last_action_date = Column(DateTime)
    next_action = Column(String)
    next_action_date = Column(DateTime)
    
    # Stage-specific data
    stage_data = Column(JSON)
    
    # Flags
    is_stuck = Column(Integer, default=0)
    requires_human_intervention = Column(Integer, default=0)
    is_hot_lead = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class StageTransition(BaseModel):
    """Track stage transitions for analytics"""
    id: Optional[str] = None
    lead_id: str
    from_stage: SalesStage
    to_stage: SalesStage
    reason: Optional[str] = None
    automated: bool = True
    transitioned_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True


class StageTransitionDB(Base):
    """SQLAlchemy model for stage transition tracking"""
    __tablename__ = "stage_transitions"
    
    id = Column(String, primary_key=True)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=False, index=True)
    from_stage = Column(SQLEnum(SalesStage), nullable=False)
    to_stage = Column(SQLEnum(SalesStage), nullable=False)
    reason = Column(String)
    automated = Column(Integer, default=1)
    transitioned_at = Column(DateTime, default=datetime.utcnow)

