import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("submit_feedback", ROOT / "lambdas" / "submit_feedback" / "lambda_function.py")
fn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fn)


def ev(body, email="pat@example.test"):
    return {"httpMethod": "POST", "body": json.dumps(body),
            "requestContext": {"authorizer": {"claims": {"email": email} if email else {}}}}


def test_logs_as_the_signed_in_user(monkeypatch):
    got = []
    monkeypatch.setattr(fn.apphub_feedback, "web_submit", lambda **kw: got.append(kw) or "FB-ABCDEF")
    r = fn.lambda_handler(ev({"text": "parlay odds wrong", "page": "/"}), None)
    assert r["statusCode"] == 200 and json.loads(r["body"])["data"] == {"id": "FB-ABCDEF"}
    assert got[0]["app"] == "bettracker" and got[0]["email"] == "pat@example.test"


def test_needs_sign_in_and_text(monkeypatch):
    assert fn.lambda_handler(ev({"text": "x"}, email=None), None)["statusCode"] == 401
    assert fn.lambda_handler(ev({"text": " "}), None)["statusCode"] == 400
