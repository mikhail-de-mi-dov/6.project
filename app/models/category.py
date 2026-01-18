from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Category(Base):
    
    __tablename__ = "categories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), nullable=True)
    level = Column(Integer, nullable=False, default=1)
    path = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    parent = relationship("Category", remote_side=[id], backref="children")
    
    __table_args__ = (
        CheckConstraint("level > 0", name="categories_level_positive"),
        CheckConstraint("id != parent_id", name="categories_no_self_parent"),
    )


class CategoryClosure(Base):
    
    __tablename__ = "category_closure"
    
    ancestor_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True)
    descendant_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True)
    depth = Column(Integer, nullable=False, default=0, primary_key=True)
    
    __table_args__ = (
        CheckConstraint("depth >= 0", name="category_closure_no_negative_depth"),
    )
