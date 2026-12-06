"""The royal charter: tenants, API keys and plans.

Keys are shown once and stored only as a SHA-256 hash.
"""

import hashlib
import secrets
from dataclasses import dataclass

PLANS = {
    # clusters watched per tenant, and daily AI tokens
    "starter": {"clusters": 1, "daily_tokens": 200_000},
    "team": {"clusters": 5, "daily_tokens": 1_000_000},
    "enterprise": {"clusters": 50, "daily_tokens": 10_000_000},
}


def new_api_key() -> tuple[str, str]:
    """Return (key to show once, hash to store)."""
    key = "nw_" + secrets.token_urlsafe(32)
    return key, hash_key(key)


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


@dataclass
class KeyRing:
    """In-memory key lookup; PostgreSQL api_keys table in production."""

    hashes: dict[str, str]  # key hash -> tenant id

    def tenant_for(self, key: str | None) -> str | None:
        if not key:
            return None
        return self.hashes.get(hash_key(key))


def within_plan(plan: str, clusters_in_use: int) -> bool:
    return clusters_in_use <= PLANS.get(plan, PLANS["starter"])["clusters"]
