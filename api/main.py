"""
FastAPI server for the AI Sales Agent
"""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any, List
from datetime import datetime

from agent.core import SalesAgent
from models import Lead, LeadSource, LeadStatus, SalesStage
from pipeline.state_machine import PipelineStateMachine
from pipeline.workflows import WorkflowEngine
from database import db_manager
from models.lead import LeadDB
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title="AI Sales Agent API",
    description="Full pipeline sales automation system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
agent = SalesAgent()
state_machine = PipelineStateMachine()
workflow_engine = WorkflowEngine()


# Request/Response Models
class LeadCreate(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    company: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    source: LeadSource = LeadSource.API


class LeadResponse(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    company: Optional[str]
    lead_score: float
    status: str
    current_stage: Optional[str]


class ProcessLeadRequest(BaseModel):
    lead_id: str


class ChatRequest(BaseModel):
    lead_id: str
    message: str


class EventTrigger(BaseModel):
    event: str
    lead_id: str
    data: Optional[Dict[str, Any]] = None


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AI Sales Agent API",
        "version": "1.0.0",
        "status": "operational",
        "mode": settings.agent_mode
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        with db_manager.get_session() as session:
            session.execute("SELECT 1")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "database": "connected"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


@app.post("/leads", response_model=LeadResponse)
async def create_lead(lead: LeadCreate, background_tasks: BackgroundTasks):
    """Create a new lead"""
    try:
        new_lead = Lead(
            email=lead.email,
            first_name=lead.first_name,
            last_name=lead.last_name,
            company=lead.company,
            title=lead.title,
            phone=lead.phone,
            linkedin_url=lead.linkedin_url,
            source=lead.source,
            status=LeadStatus.NEW
        )
        
        # Process lead in background
        background_tasks.add_task(agent.process_lead, new_lead)
        
        # Get lead from DB after processing
        lead_id = agent._ensure_lead_in_db(new_lead)
        
        with db_manager.get_session() as session:
            db_lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            from models.pipeline_state import PipelineStateDB
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            return LeadResponse(
                id=db_lead.id,
                email=db_lead.email,
                first_name=db_lead.first_name,
                last_name=db_lead.last_name,
                company=db_lead.company,
                lead_score=db_lead.lead_score,
                status=db_lead.status.value,
                current_stage=pipeline_state.current_stage.value if pipeline_state else None
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str):
    """Get lead by ID"""
    try:
        with db_manager.get_session() as session:
            db_lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            
            if not db_lead:
                raise HTTPException(status_code=404, detail="Lead not found")
            
            from models.pipeline_state import PipelineStateDB
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            return LeadResponse(
                id=db_lead.id,
                email=db_lead.email,
                first_name=db_lead.first_name,
                last_name=db_lead.last_name,
                company=db_lead.company,
                lead_score=db_lead.lead_score,
                status=db_lead.status.value,
                current_stage=pipeline_state.current_stage.value if pipeline_state else None
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/leads/{lead_id}/process")
async def process_lead(lead_id: str, background_tasks: BackgroundTasks):
    """Process a lead through the pipeline"""
    try:
        with db_manager.get_session() as session:
            db_lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            
            if not db_lead:
                raise HTTPException(status_code=404, detail="Lead not found")
            
            lead = db_lead.to_pydantic()
        
        # Process in background
        background_tasks.add_task(agent.process_lead, lead)
        
        return {
            "message": "Lead processing started",
            "lead_id": lead_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
async def chat_with_agent(request: ChatRequest):
    """Chat with the agent about a lead"""
    try:
        response = agent.chat(request.lead_id, request.message)
        
        return {
            "response": response,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/pipeline/status")
async def get_pipeline_status():
    """Get pipeline status"""
    try:
        status = agent.get_pipeline_status()
        return status
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/pipeline/health")
async def get_pipeline_health():
    """Get pipeline health metrics"""
    try:
        health = state_machine.get_pipeline_health()
        return health
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/workflows/run")
async def run_workflows(background_tasks: BackgroundTasks):
    """Trigger automated workflows"""
    try:
        background_tasks.add_task(workflow_engine.execute_daily_workflows)
        
        return {
            "message": "Workflows started",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/events")
async def trigger_event(event: EventTrigger):
    """Trigger a workflow event"""
    try:
        workflow_engine.trigger_workflow_on_event(
            event=event.event,
            lead_id=event.lead_id,
            data=event.data
        )
        
        return {
            "message": "Event triggered",
            "event": event.event,
            "lead_id": event.lead_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/leads")
async def list_leads(
    skip: int = 0,
    limit: int = 50,
    stage: Optional[str] = None,
    status: Optional[str] = None
):
    """List all leads with optional filtering"""
    try:
        with db_manager.get_session() as session:
            query = session.query(LeadDB)
            
            if status:
                from models.lead import LeadStatus
                query = query.filter(LeadDB.status == LeadStatus(status))
            
            leads = query.offset(skip).limit(limit).all()
            
            from models.pipeline_state import PipelineStateDB
            
            results = []
            for lead in leads:
                pipeline_state = session.query(PipelineStateDB).filter(
                    PipelineStateDB.lead_id == lead.id
                ).first()
                
                # Apply stage filter if provided
                if stage and pipeline_state:
                    if pipeline_state.current_stage.value != stage:
                        continue
                
                results.append({
                    "id": lead.id,
                    "email": lead.email,
                    "first_name": lead.first_name,
                    "last_name": lead.last_name,
                    "company": lead.company,
                    "lead_score": lead.lead_score,
                    "status": lead.status.value,
                    "current_stage": pipeline_state.current_stage.value if pipeline_state else None,
                    "created_at": lead.created_at.isoformat() if lead.created_at else None
                })
            
            return {
                "total": len(results),
                "skip": skip,
                "limit": limit,
                "leads": results
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

