# Demo walkthrough

These screenshots use fictional lead data. The live test submitted one request through Flask and the published n8n workflow. A second request with the same email returned `409`. The updated export was also imported into a separate n8n draft to verify its English labels.

## Completed form

![Automation request form filled with Sofia Demo's sample request](form-filled.png)

## Request saved

![The demo confirms that the request was saved](request-saved.png)

## Duplicate email

![The demo rejects a second request for the same email address](duplicate-email.png)

## n8n workflow

![The English n8n workflow from webhook validation to lead storage and notification](n8n-workflow.png)

The editor shows the public export imported as a draft. The Google Sheets and Gmail nodes require credentials when you set it up on your instance.

## Google Sheets

![The Google Sheets headers and the single row for the Sofia Demo test lead](google-sheets.png)

The header and test row are cropped from the test sheet. One row was added for `sofia-demo@example.com`, with a €4,500 budget, €5,400 tax-inclusive budget, and €450 commission.

## Gmail notification

![The body of the Gmail notification for the Sofia Demo test lead](gmail-notification.png)

Gmail translated the notification body from the live workflow into English for this capture. The updated export already sends its notification text in English.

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
