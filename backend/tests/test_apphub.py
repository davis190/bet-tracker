"""App Hub: the bet-slip model call reports model + token counts + who asked (never the image or reply)."""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared import apphub_usage, bedrock_client  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def test_betslip_call_reports_usage(monkeypatch):
    sent = []
    resp = {"usage": {"inputTokens": 1500, "outputTokens": 200},
            "output": {"message": {"content": [{"text": "{}"}]}}}
    monkeypatch.setenv("BEDROCK_MODEL_ID", "global.anthropic.claude-sonnet-4-6")
    monkeypatch.setattr(bedrock_client, "get_bedrock_client", lambda: SimpleNamespace(converse=lambda **kw: resp))
    monkeypatch.setattr(apphub_usage, "report", lambda **kw: sent.append(kw))
    assert bedrock_client.analyze_betslip_image(PNG, email="a@example.test") == "{}"
    r = sent[0]
    assert r["app"] == "bettracker" and r["email"] == "a@example.test" and r["feature"] == "betslip_import"
    assert r["tokens"]["input"] == 1500 and r["model"] == "global.anthropic.claude-sonnet-4-6"
