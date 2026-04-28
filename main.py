import os
from typing import Any

import functions_framework
import requests
from flask import Request, Response, jsonify


def _send_to_slack_webhook(webhook_url: str, message: str) -> None:
    """Internal helper to send a POST request to Slack.

    Args:
        webhook_url: The Slack Incoming Webhook URL.
        message: The text message to send.

    Raises:
        requests.exceptions.RequestException: If the HTTP request fails.
    """
    payload = {"text": message}
    response = requests.post(
        webhook_url,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    response.raise_for_status()


@functions_framework.http
def send_to_slack(request: Request) -> tuple[Response, int]:
    """HTTP Cloud Function to forward messages to Slack.

    Args:
        request: The Flask request object containing the JSON payload.
            Expected format: {"text": "message content"}

    Returns:
        A tuple containing the JSON response and the HTTP status code.
    """
    request_json: dict[str, Any] | None = request.get_json(silent=True)

    if not request_json or "text" not in request_json:
        return jsonify({"error": "Missing 'text' in JSON payload"}), 400

    message: str = str(request_json["text"])
    slack_webhook_url: str | None = os.environ.get("SLACK_WEBHOOK_URL")

    if not slack_webhook_url:
        return (
            jsonify({"error": "SLACK_WEBHOOK_URL environment variable is not set"}),
            500,
        )

    try:
        _send_to_slack_webhook(slack_webhook_url, message)
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to send message to Slack: {e!s}"}), 500

    return jsonify({"status": "Message sent successfully"}), 200
