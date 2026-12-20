import logging
import time

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from app import llm
from app.redact import redact
from app.rules import analyze

logging.basicConfig(level=logging.INFO, format='{"level":"%(levelname)s","msg":"%(message)s"}')
log = logging.getLogger("copilot")

app = FastAPI(title="AI Incident Copilot", version="0.1.0")

REQUESTS = Counter("copilot_diagnose_total", "Diagnose requests", ["llm_used"])
SECRETS = Counter("copilot_secrets_redacted_total", "Secrets redacted from input", ["type"])
LATENCY = Histogram("copilot_diagnose_seconds", "End-to-end diagnose latency")

MAX_LOG_CHARS = 200_000


class DiagnoseRequest(BaseModel):
    logs: str = Field(..., min_length=1, description="container / pod logs, `kubectl describe` output, etc.")
    context: str | None = Field(None, description="e.g. 'EKS 1.31, payments-api, started after deploy v2.3'")
    use_llm: bool = True


class DiagnoseResponse(BaseModel):
    findings: list[dict]
    redactions: dict[str, int]
    llm_used: bool
    analysis: str | None


@app.get("/healthz")
def healthz():
    return {"status": "ok", "llm_enabled": llm.enabled(), "model": llm.MODEL if llm.enabled() else None}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/diagnose", response_model=DiagnoseResponse)
async def diagnose(req: DiagnoseRequest):
    if len(req.logs) > MAX_LOG_CHARS:
        raise HTTPException(413, f"logs too large (> {MAX_LOG_CHARS} chars); send the last N lines")

    start = time.perf_counter()
    clean, redactions = redact(req.logs)
    for kind, n in redactions.items():
        SECRETS.labels(kind).inc(n)
    findings = [f.__dict__ for f in analyze(clean)]

    analysis, used = None, False
    if req.use_llm and llm.enabled():
        try:
            analysis = await llm.diagnose(clean, findings, req.context)
            used = True
        except anthropic.RateLimitError:
            analysis = "_LLM rate-limited; showing rule-engine findings only._"
        except anthropic.APIStatusError as e:
            log.error("claude api error status=%s", e.status_code)
            analysis = f"_LLM unavailable (HTTP {e.status_code}); showing rule-engine findings only._"
        except anthropic.APIConnectionError:
            analysis = "_LLM unreachable; showing rule-engine findings only._"

    REQUESTS.labels(str(used).lower()).inc()
    LATENCY.observe(time.perf_counter() - start)
    return DiagnoseResponse(findings=findings, redactions=redactions, llm_used=used, analysis=analysis)
