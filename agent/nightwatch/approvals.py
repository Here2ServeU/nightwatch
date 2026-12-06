"""The bell: ask a human in Slack before any risky action.

- The message shows the plain-words summary and two buttons.
- Slack requests are verified with the signing secret (HMAC-SHA256).
- No answer before the timeout means NO. The responder enforces the expiry.
"""

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qs

import httpx

from nightwatch.models import Incident

MAX_SKEW_SECONDS = 300


def verify_slack_signature(
    signing_secret: str, timestamp: str, body: bytes, signature: str, now: float | None = None
) -> bool:
    try:
        ts = int(timestamp)
    except ValueError:
        return False
    if abs((now or time.time()) - ts) > MAX_SKEW_SECONDS:
        return False
    base = b"v0:" + timestamp.encode() + b":" + body
    expected = "v0=" + hmac.new(signing_secret.encode(), base, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def approval_blocks(incident: Incident, action_name: str, resource: str) -> list[dict]:
    t = incident.triage
    summary = t.summary if t else incident.alert.message
    return [
        {"type": "header", "text": {"type": "plain_text", "text": "NightWatch needs a yes"}},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f"*{summary}*\n"
                    f"Severity: `{t.severity if t else incident.alert.severity}`  "
                    f"Pod: `{incident.alert.namespace}/{incident.alert.pod}`\n"
                    f"Proposed action: `{action_name}`\n"
                    f"Why: {t.reasoning if t else 'rule match'}"
                ),
            },
        },
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "No answer means no. Every choice is written to the audit log.",
                }
            ],
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "style": "danger",
                    "action_id": "nightwatch_approve",
                    "text": {"type": "plain_text", "text": "Approve"},
                    "value": resource,
                },
                {
                    "type": "button",
                    "action_id": "nightwatch_deny",
                    "text": {"type": "plain_text", "text": "Deny"},
                    "value": resource,
                },
            ],
        },
    ]


class SlackBell:
    def __init__(
        self, bot_token: str, channel: str, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self.client = httpx.AsyncClient(
            base_url="https://slack.com/api",
            headers={"Authorization": f"Bearer {bot_token}"},
            timeout=10,
            transport=transport,
        )
        self.channel = channel

    async def ring(self, incident: Incident, action_name: str, resource: str) -> None:
        resp = await self.client.post(
            "/chat.postMessage",
            json={
                "channel": self.channel,
                "text": f"NightWatch needs a yes: {action_name}",
                "blocks": approval_blocks(incident, action_name, resource),
            },
        )
        resp.raise_for_status()

    async def notify(self, text: str) -> None:
        resp = await self.client.post(
            "/chat.postMessage", json={"channel": self.channel, "text": text}
        )
        resp.raise_for_status()


def parse_interaction(body: bytes) -> tuple[str, str, str] | None:
    """Return (decision, resource, slack_user_id) from a Slack interaction POST."""
    form = parse_qs(body.decode())
    if "payload" not in form:
        return None
    payload = json.loads(form["payload"][0])
    actions = payload.get("actions") or []
    if not actions:
        return None
    action = actions[0]
    decision = {"nightwatch_approve": "approve", "nightwatch_deny": "deny"}.get(
        action.get("action_id", "")
    )
    if decision is None:
        return None
    user = (payload.get("user") or {}).get("id", "unknown")
    return decision, str(action.get("value", "")), user
