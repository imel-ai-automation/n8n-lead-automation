# Lead Automation · n8n

A lead qualification demo for freelancers. A contact form collects the request, Flask forwards it to an authenticated webhook, and n8n qualifies the lead, stores it in Google Sheets, and sends a Gmail notification.

![Automation request form filled with fictional sample data](docs/screenshots/form-filled.png)

[See the demo screenshots and walkthrough](docs/screenshots/README.md).

## How it works

![Lead flow from the contact form to Google Sheets and Gmail notifications](docs/architecture.png)

- n8n validates the required fields, normalizes the email address, and checks for duplicates in Google Sheets.
- Leads with a budget of **€1,000 or more** are marked as priority (`prioritaire`) and carry a **10%** commission. Leads below that threshold are marked as `standard` with no commission. The workflow adds **20%** to calculate the tax-inclusive budget in both cases.
- The workflow saves the lead and returns `201` before sending a Gmail notification. A separate workflow can alert you if an automatic run fails.
- The browser calls Flask, which sends the `X-API-Key` header to n8n.

## Installation

You need Python 3.9 or later, an n8n instance, and Google Sheets and Gmail credentials configured in n8n.

1. Import [`error-handler.json`](workflows/error-handler.json) and [`lead-automation.json`](workflows/lead-automation.json) into n8n using **Import from File**.
2. In the **Webhook** node, create and select a **Header Auth** credential. Set the header name to `X-API-Key` and choose a secret value.
3. Create a test spreadsheet in Google Sheets. Add the headers below as separate cells in the first row. Select the same spreadsheet and tab in both **Look Up Lead** and **Save Lead to Google Sheets**. The workflow sends only these fields and writes their values without asking Sheets to interpret the submitted text.

   ```text
   nom | email | entreprise | budget | budget_ttc | besoin | statut | commission | date_creation
   ```

   The export uses the original webhook path, request keys, and sheet headers so that existing installations can keep using their current configuration. The headers correspond to full name, email, company, budget, tax-inclusive budget, request, status, commission, and creation time.

4. Configure a Gmail credential and your test recipient in the Gmail nodes of both workflows. In the settings for **Lead Automation**, select **Lead Automation Error Handler** as the **Error workflow**. Save both workflows and publish **Lead Automation**.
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

GitHub Actions runs the Flask tests on Python 3.9 and 3.13 after each push.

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

## Troubleshooting

| What the Flask terminal reports | What to check |
| --- | --- |
| `Set N8N_WEBHOOK_URL and N8N_API_KEY` | Check both values in `.env` and restart Flask from the project directory. |
| `n8n webhook returned unexpected HTTP 404` | Use the production webhook URL and publish the workflow in n8n. |
| `n8n webhook returned unexpected HTTP 401` or `403` | Check that the n8n Webhook uses **Header Auth** with the same `X-API-Key` value as Flask. |
| `Could not reach the n8n webhook` | Check that Flask can reach the n8n host and port. |

## Project structure

| Path | Contents |
| --- | --- |
| `demo/` | HTML, CSS, and JavaScript form with a Flask backend |
| `workflows/` | Importable n8n workflows that use your own credentials |
| `tests/` | Local Flask tests and a live webhook test script |
| `docs/` | Architecture diagram, demo screenshots, and walkthrough |

The workflow checks for duplicates in Google Sheets before inserting a row. Two simultaneous requests with the same email address can both pass the check before either writes a row. If Gmail fails after the row is saved, the row stays in the spreadsheet and the configured error workflow runs.
