"""
Memory management system for the AI agent
Combines vector memory (ChromaDB) with structured memory (PostgreSQL)
"""
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from config import settings
from database import get_db
from models.lead import LeadDB
from models.conversation import MessageDB, ConversationDB
from models.pipeline_state import PipelineStateDB


class MemorySystem:
    """
    Hybrid memory system combining:
    - Vector memory for semantic search (ChromaDB)
    - Structured memory for lead/conversation data (PostgreSQL)
    - Short-term memory for current conversation context
    """
    
    def __init__(self):
        # Initialize ChromaDB for vector memory
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collections
        self.lead_memory = self.chroma_client.get_or_create_collection(
            name="lead_interactions",
            metadata={"description": "All lead interactions and context"}
        )
        
        self.knowledge_base = self.chroma_client.get_or_create_collection(
            name="sales_knowledge",
            metadata={"description": "Sales strategies, objection handling, product info"}
        )
        
        # Initialize embedding model
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Short-term memory (current conversation)
        self.short_term_memory: List[Dict[str, Any]] = []
    
    def add_interaction(
        self, 
        lead_id: str, 
        content: str, 
        metadata: Dict[str, Any]
    ) -> str:
        """
        Store an interaction in vector memory for semantic search
        """
        interaction_id = str(uuid.uuid4())
        
        self.lead_memory.add(
            ids=[interaction_id],
            documents=[content],
            metadatas=[{
                "lead_id": lead_id,
                "timestamp": datetime.utcnow().isoformat(),
                **metadata
            }]
        )
        
        return interaction_id
    
    def recall_similar_interactions(
        self, 
        query: str, 
        lead_id: Optional[str] = None,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar past interactions using semantic search
        """
        where_filter = {"lead_id": lead_id} if lead_id else None
        
        results = self.lead_memory.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )
        
        interactions = []
        if results['documents'] and results['documents'][0]:
            for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
                interactions.append({
                    "content": doc,
                    "metadata": metadata
                })
        
        return interactions
    
    def get_lead_context(self, lead_id: str) -> Dict[str, Any]:
        """
        Retrieve complete context for a lead from structured memory
        """
        from database import db_manager
        
        with db_manager.get_session() as session:
            # Get lead data
            lead = session.query(LeadDB).filter(LeadDB.id == lead_id).first()
            if not lead:
                return {}
            
            # Get pipeline state
            pipeline_state = session.query(PipelineStateDB).filter(
                PipelineStateDB.lead_id == lead_id
            ).first()
            
            # Get recent conversations
            conversations = session.query(ConversationDB).filter(
                ConversationDB.lead_id == lead_id
            ).order_by(ConversationDB.updated_at.desc()).limit(5).all()
            
            # Get recent messages
            recent_messages = session.query(MessageDB).join(
                ConversationDB
            ).filter(
                ConversationDB.lead_id == lead_id
            ).order_by(MessageDB.created_at.desc()).limit(20).all()
            
            return {
                "lead": lead.to_pydantic() if lead else None,
                "pipeline_state": pipeline_state,
                "conversations": conversations,
                "recent_messages": recent_messages
            }
    
    def add_to_short_term(self, role: str, content: str, metadata: Dict[str, Any] = None):
        """Add message to short-term memory (current conversation)"""
        self.short_term_memory.append({
            "role": role,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def get_short_term_memory(self, last_n: int = 10) -> List[Dict[str, Any]]:
        """Get recent short-term memory"""
        return self.short_term_memory[-last_n:]
    
    def clear_short_term(self):
        """Clear short-term memory"""
        self.short_term_memory = []
    
    def add_knowledge(self, content: str, category: str, metadata: Dict[str, Any] = None):
        """
        Add sales knowledge to the knowledge base
        (e.g., objection handling, product info, competitive intel)
        """
        knowledge_id = str(uuid.uuid4())
        
        self.knowledge_base.add(
            ids=[knowledge_id],
            documents=[content],
            metadatas=[{
                "category": category,
                "added_at": datetime.utcnow().isoformat(),
                **(metadata or {})
            }]
        )
        
        return knowledge_id
    
    def search_knowledge(self, query: str, category: Optional[str] = None, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Search the sales knowledge base
        """
        where_filter = {"category": category} if category else None
        
        results = self.knowledge_base.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )
        
        knowledge_items = []
        if results['documents'] and results['documents'][0]:
            for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
                knowledge_items.append({
                    "content": doc,
                    "metadata": metadata
                })
        
        return knowledge_items
    
    def get_conversation_history(
        self, 
        lead_id: str, 
        conversation_id: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get conversation history from structured memory
        """
        from database import db_manager
        
        with db_manager.get_session() as session:
            query = session.query(MessageDB).join(ConversationDB)
            
            if conversation_id:
                query = query.filter(MessageDB.conversation_id == conversation_id)
            else:
                query = query.filter(ConversationDB.lead_id == lead_id)
            
            messages = query.order_by(MessageDB.created_at.desc()).limit(limit).all()
            
            return [
                {
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "channel": msg.channel,
                    "created_at": msg.created_at.isoformat(),
                    "sentiment": msg.sentiment
                }
                for msg in reversed(messages)
            ]
    
    def summarize_lead_history(self, lead_id: str) -> str:
        """
        Generate a summary of all interactions with a lead
        """
        context = self.get_lead_context(lead_id)
        
        if not context.get("lead"):
            return "No history found for this lead."
        
        lead = context["lead"]
        pipeline_state = context.get("pipeline_state")
        recent_messages = context.get("recent_messages", [])
        
        summary_parts = [
            f"Lead: {lead.first_name} {lead.last_name} ({lead.email})",
            f"Company: {lead.company or 'Unknown'}",
            f"Title: {lead.title or 'Unknown'}",
            f"Status: {lead.status}",
            f"Lead Score: {lead.lead_score}/100",
        ]
        
        if pipeline_state:
            summary_parts.extend([
                f"\nCurrent Stage: {pipeline_state.current_stage}",
                f"Days in Stage: {pipeline_state.days_in_stage}",
                f"Total Interactions: {pipeline_state.total_interactions}",
                f"Emails Sent: {pipeline_state.emails_sent}",
                f"Meetings: {pipeline_state.meetings_completed}/{pipeline_state.meetings_scheduled}",
            ])
        
        if recent_messages:
            summary_parts.append(f"\nRecent Messages: {len(recent_messages)}")
            for msg in recent_messages[:3]:
                summary_parts.append(
                    f"  - [{msg.role}] {msg.content[:100]}..."
                )
        
        return "\n".join(summary_parts)


# Global memory instance
memory = MemorySystem()

