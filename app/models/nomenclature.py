from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, CheckConstraint, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base
from app.models.nomenclature_category import nomenclature_categories


class Nomenclature(Base):
    
    __tablename__ = "nomenclature"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    price = Column(Numeric(12, 2), nullable=False)
    sku = Column(String(100), unique=True, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    categories = relationship(
        "Category",
        secondary=nomenclature_categories,
        backref="nomenclature_items",
        lazy="dynamic"
    )
    
    __table_args__ = (
        CheckConstraint("quantity >= 0 AND quantity <= 1000", name="nomenclature_quantity_valid"),
        CheckConstraint("price > 0", name="nomenclature_price_positive"),
    )
