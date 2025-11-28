from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from .database import Base

class FeatureFlag(Base):
    __tablename__ = "feature_flags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String, unique=True, index=True, nullable=False) # e.g. "new-checkout"
    name = Column(String)
    description = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    environments = relationship("FlagEnvironment", back_populates="flag")

class Environment(Base):
    __tablename__ = "environments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, nullable=False) # e.g. "Production", "Staging"
    api_key = Column(String, unique=True, index=True, nullable=False) # The SDK Key
    
    # Relationships
    flag_configs = relationship("FlagEnvironment", back_populates="environment")

class FlagEnvironment(Base):
    """
    This is a Join Table. A Flag exists in global scope, but its state (ON/OFF) 
    and Rules are scoped to an Environment (Prod vs Dev).
    """
    __tablename__ = "flag_environments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flag_id = Column(UUID(as_uuid=True), ForeignKey("feature_flags.id"))
    environment_id = Column(UUID(as_uuid=True), ForeignKey("environments.id"))
    
    is_on = Column(Boolean, default=False)
    
    # The crucial parts for logic:
    variants = Column(JSONB, default=list) # e.g., ["A", "B"] or [true, false]
    default_variant = Column(String)       # What to serve if no rules match
    rules = Column(JSONB, default=list)    # Complex targeting logic
    
    flag = relationship("FeatureFlag", back_populates="environments")
    environment = relationship("Environment", back_populates="flag_configs")

class FlagEvent(Base): 
    __tablename__ = "flag_events"

    id = Column(Integer, primary_key=True, index=True)
    flag_key = Column(String, index=True)
    variant = Column(String)     # "True", "False", "A", "B"
    user_id = Column(String)     # "user_123"
    timestamp = Column(DateTime(timezone=True), server_default=func.now())