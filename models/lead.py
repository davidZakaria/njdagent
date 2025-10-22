"""
Lead data model
"""
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import Column, String, Integer, DateTime, JSON, Enum as SQLEnum, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class LeadStatus(str, Enum):
    """Lead status in the pipeline"""
    NEW = "new"
    QUALIFIED = "qualified"
    DISQUALIFIED = "disqualified"
    CONTACTED = "contacted"
    ENGAGED = "engaged"
    OPPORTUNITY = "opportunity"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"
    NURTURE = "nurture"


class LeadSource(str, Enum):
    """How the lead was acquired"""
    MANUAL = "manual"
    IMPORT = "import"
    WEBSITE = "website"
    REFERRAL = "referral"
    LINKEDIN = "linkedin"
    COLD_OUTREACH = "cold_outreach"
    INBOUND = "inbound"
    API = "api"


class Lead(BaseModel):
    """Pydantic model for lead data validation"""
    id: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    company: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    
    # Company enrichment
    company_size: Optional[str] = None
    company_industry: Optional[str] = None
    company_revenue: Optional[str] = None
    
    # Lead scoring
    lead_score: float = Field(default=0.0, ge=0.0, le=100.0)
    status: LeadStatus = LeadStatus.NEW
    source: LeadSource = LeadSource.MANUAL
    
    # BANT Qualification
    has_budget: Optional[bool] = None
    has_authority: Optional[bool] = None
    has_need: Optional[bool] = None
    has_timeline: Optional[bool] = None
    
    # Metadata
    notes: Optional[str] = None
    custom_fields: Dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_contacted_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "email": "john.doe@acme.com",
                "first_name": "John",
                "last_name": "Doe",
                "company": "Acme Corp",
                "title": "VP of Sales",
                "lead_score": 75.0,
                "status": "new"
            }
        }


class LeadDB(Base):
    """SQLAlchemy model for database persistence"""
    __tablename__ = "leads"
    
    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    company = Column(String)
    title = Column(String)
    phone = Column(String)
    linkedin_url = Column(String)
    website = Column(String)
    
    # Company enrichment
    company_size = Column(String)
    company_industry = Column(String)
    company_revenue = Column(String)
    
    # Lead scoring
    lead_score = Column(Float, default=0.0)
    status = Column(SQLEnum(LeadStatus), default=LeadStatus.NEW, index=True)
    source = Column(SQLEnum(LeadSource), default=LeadSource.MANUAL)
    
    # BANT Qualification
    has_budget = Column(Integer)  # Stored as 0/1/NULL
    has_authority = Column(Integer)
    has_need = Column(Integer)
    has_timeline = Column(Integer)
    
    # Metadata
    notes = Column(String)
    custom_fields = Column(JSON)
    tags = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_contacted_at = Column(DateTime)
    
    def to_pydantic(self) -> Lead:
        """Convert SQLAlchemy model to Pydantic model"""
        return Lead(
            id=self.id,
            email=self.email,
            first_name=self.first_name,
            last_name=self.last_name,
            company=self.company,
            title=self.title,
            phone=self.phone,
            linkedin_url=self.linkedin_url,
            website=self.website,
            company_size=self.company_size,
            company_industry=self.company_industry,
            company_revenue=self.company_revenue,
            lead_score=self.lead_score,
            status=self.status,
            source=self.source,
            has_budget=bool(self.has_budget) if self.has_budget is not None else None,
            has_authority=bool(self.has_authority) if self.has_authority is not None else None,
            has_need=bool(self.has_need) if self.has_need is not None else None,
            has_timeline=bool(self.has_timeline) if self.has_timeline is not None else None,
            notes=self.notes,
            custom_fields=self.custom_fields or {},
            tags=self.tags or [],
            created_at=self.created_at,
            updated_at=self.updated_at,
            last_contacted_at=self.last_contacted_at,
        )

