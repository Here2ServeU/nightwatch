import hashlib
import hmac
import json
from urllib.parse import urlencode

from nightwatch.approvals import parse_interaction, verify_slack_signature
from nightwatch.rules import rule_triage
from nightwatch.runbooks import KeywordLibrary
from nightwatch.tenants import KeyRing, new_api_key, within_plan


def sign(secret: str, ts: str, body: bytes) -> str:
    return (
        "v0="
        + hmac.new(secret.encode(), b"v0:" + ts.encode() + b":" + body, hashlib.sha256).hexdigest()
    )


def test_slack_signature_valid_and_invalid():
    body, ts = b"payload=x", "1700000000"
    good = sign("s3cret", ts, body)
    assert verify_slack_signature("s3cret", ts, body, good, now=1700000010)
    assert not verify_slack_signature("wrong", ts, body, good, now=1700000010)
    assert not verify_slack_signature("s3cret", ts, body, good, now=1700009999)  # too old


def test_parse_interaction():
    payload = {
        "user": {"id": "U123"},
        "actions": [{"action_id": "nightwatch_approve", "value": "nw-abc-delete-pod"}],
    }
    body = urlencode({"payload": json.dumps(payload)}).encode()
    assert parse_interaction(body) == ("approve", "nw-abc-delete-pod", "U123")


def test_api_keys_are_hashed():
    key, digest = new_api_key()
    assert key.startswith("nw_") and digest != key
    ring = KeyRing({digest: "tenant-a"})
    assert ring.tenant_for(key) == "tenant-a"
    assert ring.tenant_for("nw_wrong") is None


def test_plans():
    assert within_plan("starter", 1)
    assert not within_plan("starter", 2)


def test_rules_never_crash(shell_alert):
    triage = rule_triage(shell_alert, None)
    assert triage.decided_by == "rules"


def test_keyword_library(tmp_path):
    (tmp_path / "shell-in-container.md").write_text(
        "# Shell\n\n## When a shell opens in a container\nCheck who exec'd into the pod.\n"
    )
    lib = KeywordLibrary(tmp_path)
    assert lib.search("shell opened in container web pod")
