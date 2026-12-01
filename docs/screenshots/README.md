# Demo walkthrough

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

Use sample data in screenshots of the spreadsheet or inbox, and hide account addresses, credentials, and private URLs.
