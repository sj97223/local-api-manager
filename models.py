from datetime import datetime
from enum import Enum
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import UniqueConstraint

class Platform(str, Enum):
    Gemini = "Gemini"
    DeepSeek = "DeepSeek"
    OpenAI = "OpenAI"
    SiliconFlow = "SiliconFlow"
    Mimo = "Mimo"
    Custom = "Custom"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str

class Provider(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("alias_name", "user_id", name="unique_user_alias"),)
    
    id: Optional[int] = Field(default=None, primary_key=True)
    alias_name: str = Field(index=True, description="Unique alias used as external model name")
    platform: Platform
    base_url: str
    encrypted_api_key: bytes
    real_model_name: str = Field(description="The upstream model ID, e.g., gemini-1.5-pro")
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    
    # Status fields
    last_checked_at: Optional[datetime] = Field(default=None)
    is_alive: Optional[bool] = Field(default=None)
    latency_ms: Optional[float] = Field(default=None)

class LocalKey(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    key_string: str = Field(index=True, unique=True, description="Key used by external apps, e.g. sk-local-xxxx")
    name: str = Field(description="User label for this key")
    is_active: bool = Field(default=True)
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_used_at: Optional[datetime] = Field(default=None)

# --- New Chat Models ---

class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    title: str = Field(default="New Chat")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    role: str # "user" or "assistant"
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
