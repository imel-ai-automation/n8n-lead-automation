# Lead Automation · n8n

A lead qualification demo for freelancers. A contact form collects the request, Flask forwards it to an authenticated webhook, and n8n qualifies the lead, stores it in Google Sheets, and sends a Gmail notification.

![Lead flow from the contact form to Google Sheets and Gmail notifications](docs/architecture.png)

## How it works

- n8n validates the required fields, normalizes the email address, and checks for duplicates in Google Sheets.
- Leads with a budget of **€1,000 or more** are marked as priority (`prioritaire`) and carry a **10%** commission. Leads below that threshold are marked as `standard` with no commission. The workflow adds **20%** to calculate the tax-inclusive budget in both cases.
- The workflow saves the lead and then sends a Gmail notification. A separate workflow sends an alert if an automatic run fails.
- The browser calls Flask, which sends the `X-API-Key` header to n8n.

## Installation

You need Python 3.9 or later, an n8n instance, and Google Sheets and Gmail credentials configured in n8n.

1. Import [`error-handler.json`](workflows/error-handler.json) and [`lead-automation.json`](workflows/lead-automation.json) into n8n using **Import from File**.
2. In the **Webhook** node, create and select a **Header Auth** credential. Set the header name to `X-API-Key` and choose a secret value.
3. Create a test spreadsheet in Google Sheets. Add the headers below as separate cells in the first row. Select the same spreadsheet and tab in both **Look Up Lead** and **Append row in sheet**. Use these exact names to match the workflow's field mapping.

   ```text
   nom | email | entreprise | budget | budget_ttc | besoin | statut | commission | date_creation
   ```

4. Configure a Gmail credential and your test recipient in the Gmail nodes of both workflows. In the settings for **TP01 - Lead Automation**, select **TP01 - Error Handler** as the **Error workflow**. Save both workflows and publish **TP01 - Lead Automation**.
5. In `.env`, set `N8N_WEBHOOK_URL` to the production webhook URL and `N8N_API_KEY` to the secret from step 2. The Flask CLI loads `.env` when you start it from the project directory. Restart Flask after editing the file.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
# Edit .env before starting Flask.
python3 -m flask --app demo.app run --host 127.0.0.1 --port 5000
```

Open the [local form](http://127.0.0.1:5000) and try the sample data in the [demo walkthrough](docs/screenshots/README.md).

## Tests

```bash
# Test Flask against a simulated n8n webhook.
bash tests/test_api.sh --local

# Test the n8n webhook configured in your environment.
# This adds a test lead and sends an email to the configured recipient.
set -a
source .env
set +a
bash tests/test_api.sh
```

| Scenario | n8n webhook response |
| --- | --- |
| Missing or incorrect API key | `403 Forbidden` |
| Invalid lead data | `400 Bad Request` |
| New lead | `201 Created` |
| Email address already exists | `409 Conflict` |

## Project structure

| Path | Contents |
| --- | --- |
| `demo/` | HTML, CSS, and JavaScript form with a Flask backend |
| `workflows/` | Importable n8n workflows that use your own credentials |
| `tests/` | Local Flask tests and a live webhook test script |
| `docs/` | Architecture diagram and demo walkthrough |

The workflow checks for duplicates in Google Sheets before inserting a row. Two simultaneous requests with the same email address can both pass the check before either writes a row. If Gmail fails after the row is saved, the row stays in the spreadsheet and the error workflow runs.
