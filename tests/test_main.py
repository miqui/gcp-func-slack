import os
from typing import Any

import pytest
import requests
from flask import Flask, Response

from main import send_to_slack


@pytest.fixture
def app() -> Flask:
    """Create a Flask app for testing context."""
    return Flask(__name__)


def test_send_to_slack_success(app: Flask, mocker: Any) -> None:
    """Test successful message delivery to Slack."""
    mocker.patch.dict(os.environ, {"SLACK_WEBHOOK_URL": "https://hooks.slack.com/test"})
    mock_post = mocker.patch("requests.post")
    mock_post.return_value.status_code = 200

    with app.test_request_context(json={"text": "Hello Slack!"}):
        from flask import request

        # Cast to Any to satisfy mypy's complex type union for flask responses
        res: Any = send_to_slack(request)
        response: Response = res[0]
        status_code: int = res[1]

    assert status_code == 200
    assert response.get_json() == {"status": "Message sent successfully"}
    mock_post.assert_called_once()


def test_send_to_slack_missing_text(app: Flask) -> None:
    """Test error when 'text' is missing from payload."""
    with app.test_request_context(json={}):
        from flask import request

        res: Any = send_to_slack(request)
        response: Response = res[0]
        status_code: int = res[1]

    assert status_code == 400
    assert response.get_json() == {"error": "Missing 'text' in JSON payload"}


def test_send_to_slack_missing_env_var(app: Flask, mocker: Any) -> None:
    """Test error when SLACK_WEBHOOK_URL is not set."""
    mocker.patch.dict(os.environ, {}, clear=True)

    with app.test_request_context(json={"text": "Hello Slack!"}):
        from flask import request

        res: Any = send_to_slack(request)
        response: Response = res[0]
        status_code: int = res[1]

    assert status_code == 500
    assert response.get_json() == {
        "error": "SLACK_WEBHOOK_URL environment variable is not set"
    }


def test_send_to_slack_request_failure(app: Flask, mocker: Any) -> None:
    """Test error when Slack webhook request fails."""
    mocker.patch.dict(os.environ, {"SLACK_WEBHOOK_URL": "https://hooks.slack.com/test"})
    mock_post = mocker.patch("requests.post")
    mock_post.side_effect = requests.exceptions.RequestException("Connection error")

    with app.test_request_context(json={"text": "Hello Slack!"}):
        from flask import request

        res: Any = send_to_slack(request)
        response: Response = res[0]
        status_code: int = res[1]

    assert status_code == 500
    assert "Failed to send message to Slack" in str(response.get_json()["error"])

