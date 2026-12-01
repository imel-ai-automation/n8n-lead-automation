# Demo walkthrough

These screenshots show the Flask demo in a browser with fictional data and a simulated n8n webhook.

## Completed form

![Automation request form filled with Sofia Demo's sample request](form-filled.png)

## Request saved

![The demo confirms that the request was saved](request-saved.png)

## Duplicate email

![The demo rejects a second request for the same email address](duplicate-email.png)

## Try it locally

After [setting up the project](../../README.md#installation), open the local form and submit the following sample data.

| Field | Example |
| --- | --- |
| Full name | Sofia Demo |
| Adresse e-mail | sofia-demo@example.com |
| Company | Demo Studio |
| Estimated budget | €4,500 |
| What would you like to automate? | Qualify incoming leads automatically |

1. The form shows a confirmation and the request returns `201`.
2. Google Sheets shows a priority lead with a tax-inclusive budget of €5,400 and a commission of €450. The configured inbox receives a notification.
3. Submit the same email address again to see the duplicate message and a `409` response.
4. Submit another lead with a new test address and a budget of €750 to see the `standard` status and zero commission.
