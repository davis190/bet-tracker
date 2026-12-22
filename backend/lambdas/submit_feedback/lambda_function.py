"""POST /feedback — the footer's "Report a problem or idea" → App Hub feedback.

Stored in this account's apphub-feedback table and bucket (made by App Hub's StackSet; schema in
shared/apphub_feedback.py). The reporter is the signed-in Cognito user, never a request field.
"""

import json
import logging
import os
import sys

shared_path = os.path.join(os.path.dirname(__file__), '..', '..', 'shared')
if os.path.exists(shared_path):
    sys.path.insert(0, shared_path)

from shared import apphub_feedback
from shared.auth import get_user_email_from_event
from shared.responses import error_response, options_response, success_response

log = logging.getLogger()
log.setLevel(logging.INFO)
MAX_BODY = 5_800_000


def lambda_handler(event, context):
    method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method")
    if method == "OPTIONS":
        return options_response()
    email = get_user_email_from_event(event)
    if not email:
        return error_response("Unauthorized", 401, "UNAUTHORIZED")
    raw = event.get("body") or "{}"
    if len(raw) > MAX_BODY:
        return error_response("That screenshot is too big (4 MB at most).", 400, "TOO_LARGE")
    try:
        body = json.loads(raw)
        fid = apphub_feedback.web_submit(app="bettracker", body=body if isinstance(body, dict) else {}, email=email)
    except (ValueError, json.JSONDecodeError) as e:
        return error_response(str(e) or "Bad request.", 400, "INVALID")
    except Exception:
        log.exception("feedback failed")
        return error_response("Couldn't log that just now. Try again in a minute.", 500, "FEEDBACK_FAILED")
    log.info(json.dumps({"event": "feedback_logged", "id": fid}))
    return success_response({"id": fid})
