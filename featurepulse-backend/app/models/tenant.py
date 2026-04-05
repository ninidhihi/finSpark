from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Enum as SqlEnum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import utcnow
from app.database import Base


class TenantPlan(str, Enum):
    free = "free"
    pro = "pro"
    enterprise = "enterprise"


class StorageType(str, Enum):
    cloud = "cloud"
    on_prem = "on_prem"


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    plan: Mapped[TenantPlan] = mapped_column(SqlEnum(TenantPlan, name="tenant_plan"), nullable=False)
    api_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    tracking_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    data_retention_days: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    storage_type: Mapped[StorageType] = mapped_column(
        SqlEnum(StorageType, name="storage_type"), default=StorageType.cloud, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="tenant", cascade="all, delete-orphan")
    features = relationship("Feature", back_populates="tenant", cascade="all, delete-orphan")
    funnels = relationship("Funnel", back_populates="tenant", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="tenant", cascade="all, delete-orphan")
