from pydantic import BaseModel
from typing import Optional, List
from models import Platform

from datetime import datetime

class ProviderCreate(BaseModel):
    alias_name: str
    platform: Platform
    base_url: str
    api_key: str
    real_model_name: str

class ProviderRead(BaseModel):
    id: int
    alias_name: str
    platform: Platform
    base_url: str
    real_model_name: str
    last_checked_at: Optional[datetime] = None
    is_alive: Optional[bool] = None
    latency_ms: Optional[float] = None
    # api_key is deliberately excluded or masked

class LocalKeyCreate(BaseModel):
    name: str

class LocalKeyRead(BaseModel):
    id: int
    key_string: str
    name: str
    is_active: bool

class TestConnectionRequest(BaseModel):
    platform: Platform
    base_url: str
    api_key: str
    model_name: str

# --- Auth Schemas ---
class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserRead(BaseModel):
    username: str

# --- Chat Schemas ---
class ConversationRead(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    content: str
    model_alias: str

class ChatResponse(BaseModel):
    conversation_id: int
    role: str
    content: str
    remaining_turns: int
