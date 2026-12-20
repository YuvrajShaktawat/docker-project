from fastapi.testclient import TestClient

from app.main import app
from app.redact import redact
from app.rules import analyze

client = TestClient(app)


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_redacts_common_secrets():
    text = (
        "AWS key AKIAABCDEFGHIJKLMNOP\n"
        "db=postgresql://admin:hunter2@db:5432/app\n"
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456\n"
        "password=SuperSecret!\n"
    )
    clean, counts = redact(text)
    assert "AKIAABCDEFGHIJKLMNOP" not in clean
    assert "hunter2" not in clean
    assert "abcdefghijklmnopqrstuvwxyz123456" not in clean
    assert "SuperSecret!" not in clean
    assert {"AWS_ACCESS_KEY", "URL_CREDENTIALS", "BEARER", "KV_SECRET"} <= counts.keys()


def test_rules_detect_oom_and_crashloop():
    ids = {f.id for f in analyze("Last State: Terminated  Reason: OOMKilled  Exit Code: 137\nBack-off restarting: CrashLoopBackOff")}
    assert {"OOM", "CRASHLOOP"} <= ids


def test_diagnose_without_llm():
    r = client.post("/diagnose", json={"logs": "exec /app: exec format error", "use_llm": False})
    body = r.json()
    assert r.status_code == 200
    assert body["llm_used"] is False
    assert body["findings"][0]["id"] == "ARCH"


def test_rejects_huge_payload():
    r = client.post("/diagnose", json={"logs": "x" * 200_001, "use_llm": False})
    assert r.status_code == 413
