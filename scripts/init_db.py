"""
Database initialization script
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db_manager
from agent.memory import memory
from config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize all database tables"""
    logger.info("Initializing database...")
    
    try:
        # Create SQL tables
        db_manager.create_tables()
        logger.info("✓ SQL tables created successfully")
        
        # Initialize ChromaDB collections
        logger.info("✓ ChromaDB collections initialized")
        
        # Add some initial sales knowledge
        add_default_knowledge()
        
        logger.info("✓ Database initialization complete!")
        logger.info(f"\nDatabase URL: {settings.database_url}")
        logger.info(f"ChromaDB path: {settings.chroma_persist_directory}")
        
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        raise


def add_default_knowledge():
    """Add default sales knowledge to the system"""
    logger.info("Adding default sales knowledge...")
    
    # Objection handling
    objections = [
        {
            "category": "objection_handling",
            "content": "Price Objection: Focus on ROI and value, not cost. Ask 'Is it that you don't have budget, or you're not sure about the value?' Break down cost per day/user. Highlight cost of inaction."
        },
        {
            "category": "objection_handling",
            "content": "Timing Objection: Understand what makes now not ideal. Explore cost of waiting. Offer pilot or phased approach. Create helpful urgency."
        },
        {
            "category": "objection_handling",
            "content": "Competitor Objection: Respect competitors. Focus on unique differentiators. Share comparative case studies. Emphasize why customers choose us."
        },
        {
            "category": "objection_handling",
            "content": "Risk/Uncertainty: Validate concerns. Provide evidence and success stories. Offer guarantees or pilot period. Provide customer references."
        }
    ]
    
    for obj in objections:
        try:
            memory.add_knowledge(
                content=obj["content"],
                category=obj["category"],
                metadata={"added_by": "system", "verified": True}
            )
        except:
            pass  # May already exist
    
    # Sales best practices
    best_practices = [
        {
            "category": "best_practices",
            "content": "Cold Email Best Practice: Keep emails 5-7 sentences. Start with personalized hook. Lead with value, not features. Include social proof. End with simple, low-commitment CTA."
        },
        {
            "category": "best_practices",
            "content": "Discovery Call: Use SPIN framework (Situation, Problem, Implication, Need-Payoff). Listen 70%, talk 30%. Ask open-ended questions. Quantify pain points."
        },
        {
            "category": "best_practices",
            "content": "Follow-up Timing: Wait 3-5 business days between follow-ups. Change angle/value prop each time. Use different subject lines. Maximum 3-4 follow-ups before breakup email."
        }
    ]
    
    for bp in best_practices:
        try:
            memory.add_knowledge(
                content=bp["content"],
                category=bp["category"],
                metadata={"added_by": "system", "verified": True}
            )
        except:
            pass
    
    logger.info(f"✓ Added {len(objections) + len(best_practices)} knowledge items")


if __name__ == "__main__":
    init_database()

