"""
Conversation and message tracking models
"""
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import Column, String, DateTime, JSON, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class MessageRole(str, Enum):
    """Role of the message sender"""
    AGENT = "agent"
    LEAD = "lead"
    SYSTEM = "system"
    HUMAN = "human"  # Human sales rep


class MessageChannel(str, Enum):
    """Communication channel"""
    EMAIL = "email"
    LINKEDIN = "linkedin"
    PHONE = "phone"
    CHAT = "chat"
    SMS = "sms"
    MEETING = "meeting"


class Message(BaseModel):
    """Individual message in a conversation"""
    id: Optional[str] = None
    conversation_id: str
    role: MessageRole
    content: str
    channel: MessageChannel = MessageChannel.EMAIL
    
    # Metadata
    subject: Optional[str] = None  # For emails
    sentiment: Optional[str] = None  # positive, negative, neutral
    sentiment_score: Optional[float] = None  # -1.0 to 1.0
    intent: Optional[str] = None  # question, objection, interest, rejection, etc.
    extra_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    replied_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


class Conversation(BaseModel):
    """Conversation thread with a lead"""
    id: Optional[str] = None
    lead_id: str
    
    # Conversation metadata
    subject: str
    channel: MessageChannel = MessageChannel.EMAIL
    status: str = "active"  # active, closed, paused
    
    # Messages
    message_count: int = 0
    last_message_at: Optional[datetime] = None
    last_message_from: Optional[MessageRole] = None
    
    # Analysis
    overall_sentiment: Optional[str] = None
    buying_signals: list[str] = Field(default_factory=list)
    objections_raised: list[str] = Field(default_factory=list)
    next_action: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True


class MessageDB(Base):
    """SQLAlchemy model for message persistence"""
    __tablename__ = "messages"
    
    id = Column(String, primary_key=True)
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False, index=True)
    role = Column(SQLEnum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    channel = Column(SQLEnum(MessageChannel), default=MessageChannel.EMAIL)
    
    # Metadata
    subject = Column(String)
    sentiment = Column(String)
    sentiment_score = Column(String)
    intent = Column(String)
    extra_data = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime)
    delivered_at = Column(DateTime)
    opened_at = Column(DateTime)
    replied_at = Column(DateTime)


class ConversationDB(Base):
    """SQLAlchemy model for conversation persistence"""
    __tablename__ = "conversations"
    
    id = Column(String, primary_key=True)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Conversation metadata
    subject = Column(String, nullable=False)
    channel = Column(SQLEnum(MessageChannel), default=MessageChannel.EMAIL)
    status = Column(String, default="active")
    
    # Messages
    message_count = Column(String, default=0)
    last_message_at = Column(DateTime)
    last_message_from = Column(SQLEnum(MessageRole))
    
    # Analysis
    overall_sentiment = Column(String)
    buying_signals = Column(JSON)
    objections_raised = Column(JSON)
    next_action = Column(String)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

