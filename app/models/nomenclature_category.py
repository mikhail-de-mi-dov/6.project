from sqlalchemy import Column, Boolean, DateTime, ForeignKey, CheckConstraint, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

nomenclature_categories = Table(
    'nomenclature_categories',
    Base.metadata,
    Column('nomenclature_id', UUID(as_uuid=True), ForeignKey('nomenclature.id', ondelete='CASCADE'), primary_key=True),
    Column('category_id', UUID(as_uuid=True), ForeignKey('categories.id', ondelete='CASCADE'), primary_key=True),
    Column('is_primary', Boolean, default=False, nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now()),
)
