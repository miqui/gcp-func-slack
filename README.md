# GCP Cloud Function to Slack

A lightweight Python 3.11+ Cloud Function (2nd Gen) that accepts an HTTP POST request and forwards a message to a Slack channel via Incoming Webhooks.

## Project Structure

- `main.py`: The entry point for the Cloud Function logic.
- `requirements.txt`: Python dependencies (`functions-framework`, `requests`).

## Setup

### 1. Slack Configuration
1. Create a [Slack App](https://api.slack.com/apps).
2. Enable **Incoming Webhooks**.
3. Create a Webhook for your target channel and copy the URL.

### 2. Local Environment
Initialize a virtual environment and install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Local Testing

1. Set your Slack Webhook URL as an environment variable:
   ```bash
   export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
   ```

2. Start the local Functions Framework server:
   ```bash
   functions-framework --target=send_to_slack --signature-type=http --port=8080
   ```

3. In a new terminal, trigger the function:
   ```bash
   curl -X POST localhost:8080 \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello from local testing!"}'
   ```

## Deployment

Deploy to Google Cloud Functions (2nd Gen) using the `gcloud` CLI:

```bash
gcloud functions deploy slack-notifier \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=send_to_slack \
  --trigger-http \
  --set-env-vars SLACK_WEBHOOK_URL=your_webhook_url_here \
  --allow-unauthenticated
```

> **Note:** Use `--no-allow-unauthenticated` if you require IAM-based authentication for the trigger.
