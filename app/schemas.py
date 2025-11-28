from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from uuid import UUID
from datetime import datetime

# --- Environment Schemas ---
class EnvironmentBase(BaseModel):
    name: str

class EnvironmentCreate(EnvironmentBase):
    pass

class Environment(EnvironmentBase):
    id: UUID
    api_key: str

    class Config:
        from_attributes = True # Allows Pydantic to read SQLAlchemy models

# --- Feature Flag Schemas ---
class FlagBase(BaseModel):
    key: str = Field(..., description="Unique key, e.g. 'new-checkout'")
    name: str
    description: Optional[str] = None

class FlagCreate(FlagBase):
    pass

class Flag(FlagBase):
    id: UUID
    created_at: datetime
    # We will return the environments config in the response too
    
    class Config:
        from_attributes = True
class FlagUpdate(BaseModel):
    is_on: Optional[bool] = None
    rules: Optional[List[Dict]] = None

# --- Flag Config Update Schema ---
class UpdateFlagRule(BaseModel):
    is_on: bool
    variants: Optional[List[Any]] = None
    default_variant: Optional[str] = None
    rules: Optional[List[Dict]] = None # We will make this stricter later
class Event(BaseModel):
    type: str  # e.g., "exposure" or "conversion"
    flag_key: str
    variant: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)