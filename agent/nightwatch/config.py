"""Settings come from environment variables only. No secrets live in code."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NIGHTWATCH_", env_file=None)

    # Identity of this install
    tenant_id: str = "local"
    cluster_name: str = "kind-nightwatch"
    namespace: str = "nightwatch"

    # The messenger road (NATS JetStream)
    nats_url: str = "nats://nightwatch-nats:4222"
    nats_stream: str = "NIGHTWATCH"
    nats_subjects: list[str] = Field(
        default_factory=lambda: ["alerts.falco", "alerts.audit", "alerts.trivy", "alerts.kyverno"]
    )

    # The scribe's ledger (PostgreSQL). Empty = in-memory store for tests and demos.
    database_url: SecretStr | None = None

    # The gatekeeper (LiteLLM proxy, OpenAI-compatible API)
    gateway_url: str = "http://nightwatch-gateway:4000"
    gateway_api_key: SecretStr | None = None
    model_primary: str = "primary"
    model_fallback: str = "fallback"
    daily_token_budget: int = 200_000
    llm_timeout_seconds: float = 20.0

    # The bell (Slack approvals)
    slack_bot_token: SecretStr | None = None
    slack_signing_secret: SecretStr | None = None
    slack_channel: str = "#nightwatch"
    approval_timeout_seconds: int = 900

    # Safety switches
    dry_run: bool = True
    auto_actions_enabled: bool = True

    # Observability
    otel_endpoint: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
