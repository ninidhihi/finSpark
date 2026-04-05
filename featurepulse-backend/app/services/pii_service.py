from __future__ import annotations

import re
from copy import deepcopy
from typing import Any

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^\+?\d{7,15}$")


def mask_email(email: str) -> str:
    if "@" not in email:
        return email
    local, domain = email.split("@", 1)
    if not local:
        return f"***@{domain}"
    return f"{local[0]}***@{domain}"


def mask_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) <= 4:
        return "*" * len(digits)
    return f"{'*' * max(len(digits) - 4, 4)}{digits[-4:]}"


def mask_user_id(user_id: str) -> str:
    if EMAIL_REGEX.match(user_id):
        return mask_email(user_id)
    if len(user_id) <= 4:
        return "U***"
    return f"{user_id[0].upper()}***{user_id[-3:]}"


def _mask_scalar(value: Any) -> Any:
    if isinstance(value, str):
        normalized = re.sub(r"[\s\-()]", "", value)
        if EMAIL_REGEX.match(value):
            return mask_email(value)
        if PHONE_REGEX.match(normalized):
            return mask_phone(value)
        return value
    if isinstance(value, list):
        return [_mask_scalar(item) for item in value]
    if isinstance(value, dict):
        return {key: _mask_scalar(item) for key, item in value.items()}
    return value


def mask_event(event_dict: dict) -> dict:
    masked = deepcopy(event_dict)
    if "user_id" in masked:
        masked["user_id"] = mask_user_id(str(masked["user_id"]))
    metadata = masked.get("metadata", {})
    if isinstance(metadata, dict):
        masked["metadata"] = {key: _mask_scalar(value) for key, value in metadata.items()}
    return masked
