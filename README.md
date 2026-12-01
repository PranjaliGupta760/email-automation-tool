# Email Outreach Automation

This project researches companies with Tavily, generates personalized email drafts with OpenAI, and saves them to Gmail Drafts. It updates a local CSV as it works. It does **not** send emails; review and send drafts yourself in Gmail.

## Requirements

- Python 3.11
- OpenAI API key
- Tavily API key
- Google Cloud OAuth desktop-app credentials with the Gmail API enabled

## Setup

Run commands from the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Run the `Copy-Item` command only if `.env` does not already exist; otherwise edit the existing file so you don't overwrite your API keys. Set `OPENAI_API_KEY` and `TAVILY_API_KEY` in `.env`.
Also replace the sender placeholders in `.env` with your own details. Copy `profile.example.txt` to `profile.txt` and add your background; both `.env` and `profile.txt` are excluded from Git.

Create an OAuth 2.0 Desktop app client in Google Cloud, enable the Gmail API, and save the downloaded client file as `credentials.json` in the project root. The first run may open a browser for Google authorization. The app requests the `gmail.compose` scope and stores its local token in `token.pickle`.

## Input data

Place your contact list at `data/master_data.csv`. It should include at least these columns:

- `Name`
- `Email`
- `Title`
- `Company`

The workflow adds or updates research, email, subject, and Gmail draft ID columns as needed. Keep this CSV private: it contains contact information and generated email content.

## Run

```powershell
.\.venv\Scripts\python.exe .\generate_email.py
```

Each run processes up to 10 rows needing an email or a Gmail draft. Missing company research is fetched with Tavily, missing email copy is generated with OpenAI, and completed messages are saved to Gmail Drafts. After Gmail confirms a draft, its ID is stored in `gmail_draft_id` and the row's `status` becomes `drafted`. The sent-date column remains unchanged until you send the message yourself.

Close `data\master_data.csv` in spreadsheet applications while the script runs so it can write updates.

## Keep private files out of Git

The `.gitignore` excludes `.env`, `credentials.json`, `token.pickle`, `profile.txt`, virtual environments, and CSV files under `data\`. Do not force-add these files; they contain API credentials, OAuth tokens, personal contact data, or profile details.
