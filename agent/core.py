"""
Core AI Sales Agent with LangGraph orchestration
"""
import uuid
import logging
from typing import Dict, Any, List, Optional, Annotated
from datetime import datetime

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from agent.llm_client import llm_client
from agent.memory import memory
from agent.tools import get_agent_tools
from agent.prompts import BASE_SYSTEM_PROMPT, get_stage_prompt
from models import Lead, SalesStage, PipelineState
from database import db_manager
from models.lead import LeadDB
from models.pipeline_state import PipelineStateDB
from config import settings

logger = logging.getLogger(__name__)


class AgentState(Dict):
    """State for the sales agent"""
    lead_id: str
    current_stage: str
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    next_action: Optional[str]
    requires_approval: bool
    tools_used: List[str]
    iteration: int


class SalesAgent:
    """
    Main AI Sales Agent orchestrating the entire sales process
    """
    
    def __init__(self):
        self.llm = llm_client
        self.memory = memory
        self.tools = get_agent_tools()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow for the agent
        """
        workflow = StateGraph(AgentState)
        
        # Define nodes
        workflow.add_node("analyze", self._analyze_situation)
        workflow.add_node("plan", self._plan_action)
        workflow.add_node("execute", self._execute_action)
        workflow.add_node("reflect", self._reflect_on_result)
        workflow.add_node("tools", ToolNode(self.tools))
        
        # Define edges
        workflow.set_entry_point("analyze")
        workflow.add_edge("analyze", "plan")
        workflow.add_conditional_edges(
            "plan",
            self._should_use_tools,
            {
                "execute": "execute",
                "tools": "tools",
                "end": END
            }
        )
        workflow.add_edge("execute", "reflect")
        workflow.add_edge("tools", "reflect")
        workflow.add_conditional_edges(
            "reflect",
            self._should_continue,
            {
                "continue": "plan",
                "end": END
            }
        )
        
        return workflow.compile()
    
    def _analyze_situation(self, state: AgentState) -> AgentState:
        """Analyze the current situation and context"""
        logger.info(f"Analyzing situation for lead {state['lead_id']}")
        
        # Get lead context from memory
        context = self.memory.get_lead_context(state['lead_id'])
        lead = context.get('lead')
        pipeline_state = context.get('pipeline_state')
        
        if not lead:
            state['context']['error'] = "Lead not found"
            return state
        
        # Get current stage
        current_stage = pipeline_state.current_stage if pipeline_state else "prospecting"
        state['current_stage'] = current_stage
        
        # Build context
        state['context'] = {
            'lead': lead.dict() if hasattr(lead, 'dict') else lead,
            'pipeline_state': pipeline_state,
            'stage': current_stage,
            'conversation_history': self.memory.get_conversation_history(state['lead_id']),
            'recent_interactions': self.memory.recall_similar_interactions(
                f"interactions with {lead.first_name} {lead.last_name}",
                lead_id=state['lead_id'],
                n_results=5
            )
        }
        
        logger.info(f"Current stage: {current_stage}")
        return state
    
    def _plan_action(self, state: AgentState) -> AgentState:
        """Plan the next action based on current situation"""
        logger.info("Planning next action")
        
        current_stage = state['current_stage']
        context = state['context']
        
        # Get stage-specific prompt
        stage_prompt = get_stage_prompt(current_stage)
        
        # Build planning prompt
        planning_context = f"""
Current Context:
- Lead: {context['lead']['first_name']} {context['lead']['last_name']} ({context['lead']['email']})
- Company: {context['lead'].get('company', 'Unknown')}
- Stage: {current_stage}
- Lead Score: {context['lead'].get('lead_score', 0)}/100

Recent Activity:
{self._format_recent_activity(context)}

Based on the current stage and context, what should be the next action?
Consider:
1. What information do we need?
2. What value can we provide?
3. What's the appropriate next step?
4. Do we need to use any tools?

Provide a specific, actionable plan.
"""
        
        # Get LLM to plan
        messages = [
            {"role": "user", "content": planning_context}
        ]
        
        system_prompt = f"{BASE_SYSTEM_PROMPT}\n\n{stage_prompt}"
        
        # Check if we should use tools
        response = self.llm.generate_with_tools(
            messages=messages,
            tools=self.tools,
            system_prompt=system_prompt
        )
        
        state['messages'].append({
            "role": "assistant",
            "content": response['content']
        })
        
        # Store tool calls if any
        if response.get('tool_calls'):
            state['context']['pending_tool_calls'] = response['tool_calls']
        
        state['next_action'] = response['content']
        
        return state
    
    def _should_use_tools(self, state: AgentState) -> str:
        """Decide if tools should be used"""
        if state['context'].get('pending_tool_calls'):
            return "tools"
        elif state['iteration'] >= 5:
            return "end"
        else:
            return "execute"
    
    def _execute_action(self, state: AgentState) -> AgentState:
        """Execute the planned action"""
        logger.info("Executing planned action")
        
        # Check if human approval needed
        if settings.agent_mode == "human_in_loop":
            state['requires_approval'] = True
            logger.info("Human approval required before executing")
        
        # For now, just log the action
        # In a full implementation, this would execute the specific action
        state['context']['action_executed'] = True
        
        return state
    
    def _reflect_on_result(self, state: AgentState) -> AgentState:
        """Reflect on the results and decide if more action is needed"""
        logger.info("Reflecting on results")
        
        state['iteration'] += 1
        
        # Evaluate if goal is achieved
        reflection_prompt = f"""
Action taken: {state['next_action']}

Based on the action taken, evaluate:
1. Was the action successful?
2. Did we achieve the goal for this stage?
3. Should we take additional actions?
4. Should we move to the next stage?

Provide a brief assessment.
"""
        
        reflection = self.llm.generate(reflection_prompt, temperature=0.3)
        state['context']['reflection'] = reflection
        
        return state
    
    def _should_continue(self, state: AgentState) -> str:
        """Decide if agent should continue or stop"""
        if state['iteration'] >= 5:
            return "end"
        
        reflection = state['context'].get('reflection', '').lower()
        
        # Simple heuristic - in production, this would be more sophisticated
        if any(word in reflection for word in ['complete', 'achieved', 'done', 'successful']):
            return "end"
        elif any(word in reflection for word in ['additional', 'more', 'continue', 'need to']):
            return "continue"
        
        return "end"
    
    def _format_recent_activity(self, context: Dict[str, Any]) -> str:
        """Format recent activity for context"""
        lines = []
        
        if context.get('recent_interactions'):
            lines.append("Recent Interactions:")
            for interaction in context['recent_interactions'][:3]:
                lines.append(f"  - {interaction['content'][:100]}...")
        
        if context.get('conversation_history'):
            lines.append("\nRecent Messages:")
            for msg in context['conversation_history'][-3:]:
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')[:100]
                lines.append(f"  - [{role}] {content}...")
        
        return "\n".join(lines) if lines else "No recent activity"
    
    def process_lead(self, lead: Lead) -> Dict[str, Any]:
        """
        Main entry point: Process a lead through the sales pipeline
        """
        logger.info(f"Processing lead: {lead.email}")
        
        # Ensure lead exists in database
        lead_id = self._ensure_lead_in_db(lead)
        
        # Initialize state
        initial_state = {
            'lead_id': lead_id,
            'current_stage': 'prospecting',
            'messages': [],
            'context': {},
            'next_action': None,
            'requires_approval': False,
            'tools_used': [],
            'iteration': 0
        }
        
        # Run the agent workflow
        try:
            final_state = self.graph.invoke(initial_state)
            
            # Store interaction in memory
            self.memory.add_interaction(
                lead_id=lead_id,
                content=f"Agent processed lead with result: {final_state.get('next_action', 'No action')}",
                metadata={
                    'stage': final_state['current_stage'],
                    'iteration': final_state['iteration'],
                    'success': True
                }
            )
            
            return {
                'success': True,
                'lead_id': lead_id,
                'stage': final_state['current_stage'],
                'action': final_state.get('next_action'),
                'requires_approval': final_state.get('requires_approval', False)
            }
            
        except Exception as e:
            logger.error(f"Error processing lead: {e}", exc_info=True)
            return {
                'success': False,
                'lead_id': lead_id,
                'error': str(e)
            }
    
    def _ensure_lead_in_db(self, lead: Lead) -> str:
        """Ensure lead exists in database and return ID"""
        with db_manager.get_session() as session:
            # Check if lead exists
            existing_lead = session.query(LeadDB).filter(LeadDB.email == lead.email).first()
            
            if existing_lead:
                return existing_lead.id
            
            # Create new lead
            lead_id = str(uuid.uuid4())
            lead.id = lead_id
            
            db_lead = LeadDB(
                id=lead_id,
                email=lead.email,
                first_name=lead.first_name,
                last_name=lead.last_name,
                company=lead.company,
                title=lead.title,
                phone=lead.phone,
                linkedin_url=lead.linkedin_url,
                website=lead.website,
                lead_score=lead.lead_score,
                status=lead.status,
                source=lead.source,
                custom_fields=lead.custom_fields,
                tags=lead.tags
            )
            
            session.add(db_lead)
            
            # Create initial pipeline state
            pipeline_state = PipelineStateDB(
                id=str(uuid.uuid4()),
                lead_id=lead_id,
                current_stage=SalesStage.PROSPECTING,
                stage_entry_date=datetime.utcnow()
            )
            
            session.add(pipeline_state)
            session.commit()
            
            return lead_id
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get overall pipeline status"""
        with db_manager.get_session() as session:
            # Count leads by stage
            from sqlalchemy import func
            
            stage_counts = session.query(
                PipelineStateDB.current_stage,
                func.count(PipelineStateDB.id)
            ).group_by(PipelineStateDB.current_stage).all()
            
            total_leads = session.query(func.count(LeadDB.id)).scalar()
            
            return {
                'total_leads': total_leads,
                'by_stage': {stage: count for stage, count in stage_counts},
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def chat(self, lead_id: str, message: str) -> str:
        """
        Have a conversation with the agent about a specific lead
        """
        context = self.memory.get_lead_context(lead_id)
        lead = context.get('lead')
        
        if not lead:
            return "Lead not found."
        
        # Add to short-term memory
        self.memory.add_to_short_term("user", message)
        
        # Build context
        chat_context = f"""
You are having a conversation about lead: {lead.first_name} {lead.last_name} ({lead.email})

Context:
{self.memory.summarize_lead_history(lead_id)}

User message: {message}

Respond helpfully based on the lead's context and history.
"""
        
        response = self.llm.generate(chat_context, system_prompt=BASE_SYSTEM_PROMPT)
        
        # Add to short-term memory
        self.memory.add_to_short_term("assistant", response)
        
        return response

