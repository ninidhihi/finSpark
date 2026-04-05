from __future__ import annotations

import random
from collections import defaultdict
from datetime import timedelta
from uuid import uuid4

from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession

from app import utcnow
from app.models import AuditLog, Event, EventChannel, Feature, FeatureStatus, Funnel, StorageType, Tenant, TenantPlan, User, UserRole
from app.services.auth_service import hash_password
from app.services.pii_service import mask_user_id

faker = Faker()
random.seed(42)
Faker.seed(42)

TENANTS = [
    {"id": "T001", "name": "Bank A", "plan": "enterprise"},
    {"id": "T002", "name": "Bank B", "plan": "pro"},
    {"id": "T003", "name": "Bank C", "plan": "free"},
]

FEATURES = [
    "loan_approval", "kyc_verification", "account_summary",
    "fund_transfer", "statement_download", "loan_apply",
    "credit_score_check", "emi_calculator", "customer_support_chat",
    "investment_portfolio", "fixed_deposit", "upi_payment"
]

USERS = [
    {"email": "admin@banka.com", "password": "password123", "tenant_id": "T001", "role": "admin"},
    {"email": "admin@bankb.com", "password": "password123", "tenant_id": "T002", "role": "admin"},
    {"email": "analyst@banka.com", "password": "password123", "tenant_id": "T001", "role": "analyst"},
]


def _feature_status(total_uses: int) -> FeatureStatus:
    if total_uses < 10:
        return FeatureStatus.dead
    if total_uses < 100:
        return FeatureStatus.underused
    return FeatureStatus.active


def _weighted_feature_pool() -> list[str]:
    weights = {
        "loan_approval": 42,
        "kyc_verification": 35,
        "account_summary": 60,
        "fund_transfer": 40,
        "statement_download": 18,
        "loan_apply": 38,
        "credit_score_check": 22,
        "emi_calculator": 16,
        "customer_support_chat": 12,
        "investment_portfolio": 1,
        "fixed_deposit": 1,
        "upi_payment": 56,
    }
    pool: list[str] = []
    for feature_name, weight in weights.items():
        pool.extend([feature_name] * weight)
    return pool


async def seed_database(db: AsyncSession) -> None:
    tenant_rows: list[Tenant] = []
    for index, payload in enumerate(TENANTS):
        tenant = Tenant(
            id=payload["id"],
            name=payload["name"],
            plan=TenantPlan(payload["plan"]),
            api_key=f"fp_{payload['id'].lower()}_{uuid4().hex[:16]}",
            tracking_enabled=payload["id"] != "T003",
            data_retention_days=90,
            storage_type=StorageType.cloud if index < 2 else StorageType.on_prem,
        )
        tenant_rows.append(tenant)
        db.add(tenant)

    user_rows: dict[str, User] = {}
    for payload in USERS:
        user = User(
            id=str(uuid4()),
            tenant_id=payload["tenant_id"],
            email=payload["email"],
            hashed_password=hash_password(payload["password"]),
            role=UserRole(payload["role"]),
            is_active=True,
        )
        user_rows[payload["email"]] = user
        db.add(user)

    viewer = User(
        id=str(uuid4()),
        tenant_id="T003",
        email="viewer@bankc.com",
        hashed_password=hash_password("password123"),
        role=UserRole.viewer,
        is_active=True,
    )
    user_rows[viewer.email] = viewer
    db.add(viewer)
    await db.flush()

    weighted_pool = _weighted_feature_pool()
    now = utcnow()
    tenant_event_targets = {"T001": 100, "T002": 96, "T003": 91}
    event_rows: list[Event] = []

    def add_event(tenant_id: str, feature_name: str, timestamp_offset_days: int, channel: EventChannel, event_type: str) -> None:
        metadata = {"email": faker.email(domain="bank.com"), "phone": faker.msisdn()[:10], "source": random.choice(["campaign", "organic", "crm"])}
        event_rows.append(
            Event(
                id=str(uuid4()),
                tenant_id=tenant_id,
                feature_name=feature_name,
                user_id=mask_user_id(f"USR_{random.randint(100000, 999999)}"),
                session_id=faker.uuid4(),
                channel=channel,
                event_type=event_type,
                metadata_json=metadata,
                timestamp=now - timedelta(days=timestamp_offset_days, hours=random.randint(0, 23), minutes=random.randint(0, 59)),
            )
        )

    for tenant_id, target in tenant_event_targets.items():
        for _ in range(target):
            feature_name = random.choice(weighted_pool)
            if feature_name in {"fixed_deposit", "investment_portfolio"} and random.random() > 0.12:
                feature_name = "account_summary"
            add_event(tenant_id, feature_name, random.randint(8, 29), random.choice([EventChannel.web, EventChannel.mobile, EventChannel.api]), feature_name)

        for _ in range(8):
            add_event(tenant_id, "loan_apply", random.randint(8, 14), EventChannel.web, "loan_apply")
            add_event(tenant_id, "loan_approval", random.randint(8, 14), EventChannel.web, "loan_approval")
        for _ in range(3):
            add_event(tenant_id, "loan_apply", random.randint(0, 6), EventChannel.mobile, "loan_apply")
            add_event(tenant_id, "loan_approval", random.randint(0, 6), EventChannel.mobile, "loan_approval")

        for _ in range(5):
            add_event(tenant_id, "emi_calculator", random.randint(8, 14), EventChannel.web, "emi_calculator")
        for _ in range(14):
            add_event(tenant_id, "emi_calculator", random.randint(0, 6), EventChannel.mobile, "emi_calculator")

        for step_name in ["login", "dashboard", "loan_apply", "document_upload", "submit", "approval"]:
            count = {"login": 8, "dashboard": 7, "loan_apply": 6, "document_upload": 4, "submit": 3, "approval": 2}[step_name]
            for _ in range(count):
                add_event(tenant_id, "loan_apply", random.randint(0, 14), EventChannel.web, step_name)

    for event in event_rows:
        db.add(event)

    feature_counts: dict[tuple[str, str], int] = defaultdict(int)
    feature_users: dict[tuple[str, str], set[str]] = defaultdict(set)
    feature_last_used: dict[tuple[str, str], object] = {}
    for event in event_rows:
        key = (event.tenant_id, event.feature_name)
        feature_counts[key] += 1
        feature_users[key].add(event.user_id)
        current_last = feature_last_used.get(key)
        feature_last_used[key] = event.timestamp if current_last is None or event.timestamp > current_last else current_last

    for tenant in tenant_rows:
        for feature_name in FEATURES:
            total_uses = feature_counts.get((tenant.id, feature_name), 0)
            db.add(
                Feature(
                    id=str(uuid4()),
                    tenant_id=tenant.id,
                    feature_name=feature_name,
                    total_uses=total_uses,
                    unique_users=len(feature_users.get((tenant.id, feature_name), set())),
                    last_used_at=feature_last_used.get((tenant.id, feature_name)),
                    status=_feature_status(total_uses),
                    flagged_for_removal=feature_name in {"fixed_deposit", "investment_portfolio"} and total_uses < 10,
                )
            )

    for tenant in tenant_rows:
        acting_user = next(user for user in user_rows.values() if user.tenant_id == tenant.id)
        for _ in range(10):
            db.add(
                AuditLog(
                    id=str(uuid4()),
                    tenant_id=tenant.id,
                    user_id=acting_user.id,
                    action=random.choice(["updated_tracking", "changed_retention", "invited_user", "reviewed_insights", "flagged_feature"]),
                    entity_type=random.choice(["tenant", "feature", "user", "settings"]),
                    entity_id=faker.uuid4(),
                    old_value={"before": random.choice(["true", "false", "30", "60"])},
                    new_value={"after": random.choice(["true", "false", "60", "90"])},
                    ip_address=faker.ipv4_public(),
                    timestamp=now - timedelta(days=random.randint(0, 20), hours=random.randint(0, 23)),
                )
            )

    for tenant in tenant_rows:
        creator = next(user for user in user_rows.values() if user.tenant_id == tenant.id)
        db.add(
            Funnel(
                id=str(uuid4()),
                tenant_id=tenant.id,
                name="Loan Application Flow",
                steps=["login", "dashboard", "loan_apply", "document_upload", "submit", "approval"],
                created_by=creator.id,
            )
        )

    await db.commit()
