from datetime import datetime
from typing import List, Optional
from sqlmodel import Field, Relationship, SQLModel
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Product(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    name: str
    description: str
    industry: Optional[str] = None
    business_model: Optional[str] = None
    launch_decision: str = Field(default="NOT READY") # READY | CAUTION | NOT READY
    weighted_risk_index: float = Field(default=3.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    objections: List["Objection"] = Relationship(back_populates="product", cascade_delete=True)
    discussion_logs: List["DiscussionLog"] = Relationship(back_populates="product", cascade_delete=True)

class Objection(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    product_id: str = Field(foreign_key="product.id")
    category: str  # PRICE | TRUST | CONVENIENCE
    title: str
    severity: str  # HIGH | MEDIUM | LOW
    status: str = Field(default="ACTIVE")  # ACTIVE | RESOLVED | MITIGATED
    description: str
    round_1_summary: Optional[str] = None
    round_2_summary: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    product: Product = Relationship(back_populates="objections")
    discussion_logs: List["DiscussionLog"] = Relationship(back_populates="objection", cascade_delete=True)
    band_post: Optional["BandPost"] = Relationship(back_populates="objection", cascade_delete=True)

class DiscussionLog(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    product_id: str = Field(foreign_key="product.id")
    objection_id: str = Field(foreign_key="objection.id")
    agent_name: str  # PriceAgent | TrustAgent | ConvenienceAgent
    content: str
    round: int  # 1 | 2
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    product: Product = Relationship(back_populates="discussion_logs")
    objection: Objection = Relationship(back_populates="discussion_logs")

class BandPost(SQLModel, table=True):
    id: str = Field(default_factory=generate_uuid, primary_key=True)
    objection_id: str = Field(foreign_key="objection.id", unique=True)
    band_post_id: str
    band_link: str
    poll_id: Optional[str] = None
    poll_ready_votes: int = Field(default=0)
    poll_caution_votes: int = Field(default=0)
    poll_not_ready_votes: int = Field(default=0)
    
    objection: Objection = Relationship(back_populates="band_post")
