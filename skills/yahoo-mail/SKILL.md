---
name: yahoo-mail
description: Search, read, and send emails using Yahoo Mail. Use when the user needs to interact with their Yahoo inbox or send messages through their Yahoo account.
---

# Yahoo Mail Skill

This skill provides a Python client to interact with Yahoo Mail via IMAP and SMTP using an App Password.

## Prerequisites

- A Yahoo account with an **App Password** generated.
- Credentials stored in a `.secret_yahoo_pass` file in the project root or accessible via Windows Credential Manager.

## Common Workflows

### 1. Search for Emails
Search for specific emails in the inbox. Supports IMAP search criteria (e.g., `ALL`, `FROM "Amazon"`, `SUBJECT "Order"`).

```bash
python scripts/yahoo_mail_client.py search ALL
python scripts/yahoo_mail_client.py search FROM "Amazon"
```

### 2. Read an Email
Read the content of a specific email by its ID (obtained from the search results).

```bash
python scripts/yahoo_mail_client.py read 12345
```

### 3. Send an Email
Compose and send a plain text email.

```bash
python scripts/yahoo_mail_client.py send "recipient@example.com" "Subject Line" "Message body goes here."
```

## Security Note

Always ensure `.secret_yahoo_pass` is listed in your `.gitignore` to prevent accidental commits of sensitive credentials.
