"""Claude call. Disabled automatically when no credentials are configured, so the service still works offline."""
import os

import anthropic

MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
EFFORT = os.getenv("CLAUDE_EFFORT", "low")  # low | medium | high — diagnosis of a log snippet rarely needs more

SYSTEM_PROMPT = """You are a senior platform/SRE engineer helping diagnose container and Kubernetes incidents.
You receive redacted logs and the findings of a deterministic rule engine.
Reply in Markdown with exactly these sections:
## Root cause (most likely first, with confidence)
## Evidence (quote the log lines)
## Fix (concrete commands / config changes)
## Prevent it (CI check, policy, alert, or limit that would have caught this)
Be concise. If the logs are insufficient, say what to collect next (exact commands)."""

_client: anthropic.AsyncAnthropic | None = None


def enabled() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN"))


def _get_client() -> anthropic.AsyncAnthropic:
    global _client
    if _client is None:
        _client = anthropic.AsyncAnthropic(timeout=60.0)
    return _client


async def diagnose(redacted_logs: str, rule_findings: list[dict], context: str | None) -> str:
    user_msg = (
        f"Context: {context or 'n/a'}\n\n"
        f"Rule engine findings: {rule_findings or 'none'}\n\n"
        f"<logs>\n{redacted_logs}\n</logs>"
    )
    response = await _get_client().beta.messages.create(
        model=MODEL,
        max_tokens=8000,
        system=SYSTEM_PROMPT,
        output_config={"effort": EFFORT},
        # If a safety classifier declines, the API retries on a fallback model in the same call.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": user_msg}],
    )
    if response.stop_reason == "refusal":
        return "_The model declined to analyze these logs._"
    return "".join(block.text for block in response.content if block.type == "text").strip()
