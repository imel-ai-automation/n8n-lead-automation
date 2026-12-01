import json
import math
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from flask import Flask, render_template, request
from werkzeug.exceptions import BadRequest


TEXT_FIELDS = {
    "nom": ("Full name", 120),
    "email": ("Email address", 254),
    "entreprise": ("Company", 160),
    "besoin": ("Automation request", 2000),
}
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


class WebhookRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def webhook_status(url, api_key, lead):
    outgoing = Request(
        url,
        data=json.dumps(lead, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-API-Key": api_key},
        method="POST",
    )
    opener = build_opener(WebhookRedirectHandler())
    try:
        with opener.open(outgoing, timeout=15) as response:
            return response.status
    except HTTPError as error:
        error.close()
        return error.code


def validate_lead(data):
    if not isinstance(data, dict):
        raise ValueError("The request body must be a JSON object.")

    lead = {}
    for field, (label, limit) in TEXT_FIELDS.items():
        value = data.get(field)
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
            raise ValueError(f"{label} must be between 1 and {limit} characters long.")
        lead[field] = value.strip()

    if not EMAIL.fullmatch(lead["email"]):
        raise ValueError("Enter a valid email address.")
    lead["email"] = lead["email"].lower()

    budget = data.get("budget")
    if type(budget) not in (int, float) or not 0 <= budget <= 1e15 or not math.isfinite(budget):
        raise ValueError("Enter a budget between €0 and €1,000,000,000,000,000.")
    lead["budget"] = budget
    return lead


def create_app():
    app = Flask(__name__)
    app.config.from_mapping(
        MAX_CONTENT_LENGTH=16 * 1024,
        N8N_WEBHOOK_URL=os.getenv("N8N_WEBHOOK_URL", "").strip(),
        N8N_API_KEY=os.getenv("N8N_API_KEY", "").strip(),
    )

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(413)
    def request_too_large(_error):
        return {"success": False, "message": "The request is too large."}, 413

    @app.post("/api/leads")
    def create_lead():
        if not request.is_json:
            return {"success": False, "message": "Send the request as JSON."}, 415
        try:
            lead = validate_lead(request.get_json())
        except BadRequest:
            return {"success": False, "message": "The request body contains invalid JSON."}, 400
        except ValueError as error:
            return {"success": False, "message": str(error)}, 400

        url = app.config["N8N_WEBHOOK_URL"]
        api_key = app.config["N8N_API_KEY"]
        if not url.startswith(("http://", "https://")) or not api_key:
            app.logger.warning("Set N8N_WEBHOOK_URL and N8N_API_KEY before starting Flask.")
            return {"success": False, "message": "The service is temporarily unavailable."}, 503

        try:
            status = webhook_status(url, api_key, lead)
        except (URLError, OSError, ValueError):
            app.logger.warning("Could not reach the n8n webhook.")
        else:
            if status == 201:
                return {"success": True, "message": "Your request was saved."}, 201
            if status == 400:
                return {"success": False, "message": "n8n rejected the request data."}, 400
            if status == 409:
                return {"success": False, "message": "A request already exists for this email address."}, 409
            app.logger.warning("n8n webhook returned unexpected HTTP %s.", status)

        return {"success": False, "message": "We could not process your request."}, 502

    return app
