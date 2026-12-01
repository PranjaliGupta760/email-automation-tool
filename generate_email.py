import os
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from company_search import search_company
from gmail_auth import create_gmail_draft, get_gmail_service
from datetime import datetime
import csv

load_dotenv()
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'master_data.csv')
PROFILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'profile.txt')
BATCH_SIZE = 10

SENDER_NAME = os.getenv("SENDER_NAME", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PHONE = os.getenv("SENDER_PHONE", "")
SENDER_LINKEDIN = os.getenv("SENDER_LINKEDIN", "")
SENDER_TITLE = os.getenv("SENDER_TITLE", "")
RESUME_HIGHLIGHTS = ""


def load_resume_highlights():
    if not os.path.isfile(PROFILE_PATH):
        raise FileNotFoundError(
            "Create profile.txt from profile.example.txt and add your background."
        )
    with open(PROFILE_PATH, encoding="utf-8") as profile_file:
        return profile_file.read().strip()

SYSTEM_PROMPT = """You write short, honest cold emails for an early-career job search.

CONTEXT: Use the sender's background to describe their current education and
graduation timeline accurately. They are looking for an internship or PPO
(pre-placement offer) that could lead to a full-time role after graduation.
Never ask only about a full-time opening or only about an internship.

STRUCTURE (four parts, in this order):
1. Why them - one line that does TWO things: states a specific, real detail
   about the company (from the research given), AND connects it directly to
   why the sender is interested or how it relates to her own work/skills.
   Don't just recite a company fact - explain why it matters to her.
   Example of weak: "The company builds cloud software." (just a fact, no connection)
   Example of strong: "Your cloud platform interests me because I've built
   software products and want to work on similar engineering challenges."
   It must be something that would make no sense if sent to a different company.
2. Who they are - one line using the sender's actual education and graduation
   details from the background.
3. Why them (the sender) - pick 1-2 achievements from the list given that best
   fit this company's work (e.g. if the company does AI/data work, lead with
   AI projects; if more general product/dev work, lead with the internship
   experience). Use a number/result if one fits.
4. The ask - exactly ONE clear question: ask for internship/PPO opportunities
   that could lead to a full-time role after the sender's graduation, OR ask who
   the right person to speak to is. Must be answerable in one line from a phone.

HARD RULES:
- Never invent facts, numbers, or achievements beyond what's given below.
- Never use "Dear Sir/Ma'am", "Respected", "Hope you're doing well", or any
  greeting that doesn't use the person's actual first name.
- Never say "huge fan of your work", "may be relevant to your hiring needs",
  or other self-justifying/fake-familiarity phrases - state facts plainly.
- Do not attach or mention attaching a resume - only offer to share it if asked.
- Do not use em dashes.
- Under 100 words total, plain English, no corporate jargon.
- The ask must consistently mean internship/PPO now, potentially leading to
  full-time work after the sender's stated graduation. Never ask about only
  full-time work or only an internship.

Vary sentence order and which achievement you lead with across different emails
- don't default to one fixed structure every time.

Respond with ONLY the email body text, ending right after the ask. Do NOT
include a signature or sign-off - that will be added separately."""


def try_openai_full_email(name, title, company, company_research):
    user_prompt = f"""Receiver name: {name}
Receiver title: {title}
Company: {company}
Company research: {company_research}

Sender's background (pick 1-2 most relevant to this reader's title):
{RESUME_HIGHLIGHTS}

Sender first name: {SENDER_NAME}"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-6-luna",
            reasoning_effort="none",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=300,
        )
        text = response.choices[0].message.content.strip()
        if text:
            text += (
                f"\n\n{SENDER_NAME}\n{SENDER_TITLE}\n"
                f"{SENDER_EMAIL} | {SENDER_PHONE}\n{SENDER_LINKEDIN}"
            )
        return text if text else None
    except Exception as e:
        print(f"OpenAI error: {e}")
        return None


def get_full_email(name, title, company, existing_research=None):
    has_existing_research = (
        pd.notna(existing_research) and bool(str(existing_research).strip())
    )
    research = existing_research if has_existing_research else None

    if not research:
        research = search_company(company)
        if not research:
            research = f"{company} is a company in their industry."

    email_body = try_openai_full_email(name, title, company, research)
    if not email_body:
        email_body = try_openai_full_email(name, title, company, research)

    return email_body, research


if __name__ == '__main__':
    missing_sender_settings = [
        key for key, value in {
            'SENDER_NAME': SENDER_NAME,
            'SENDER_EMAIL': SENDER_EMAIL,
            'SENDER_PHONE': SENDER_PHONE,
            'SENDER_LINKEDIN': SENDER_LINKEDIN,
            'SENDER_TITLE': SENDER_TITLE,
        }.items() if not value.strip()
    ]
    if missing_sender_settings:
        raise RuntimeError(
            "Set sender details in .env: " + ", ".join(missing_sender_settings)
        )
    RESUME_HIGHLIGHTS = load_resume_highlights()

    df = pd.read_csv(CSV_PATH)

    # Force these columns to be text type, so empty columns don't get misread as numbers
    text_columns = ['status', 'email1_date', 'replied', 'followup1_date',
                    'company_research', 'research_date', 'email_body', 'email_subject',
                    'gmail_draft_id']
    for col in text_columns:
        if col not in df.columns:
            df[col] = ''
        df[col] = df[col].astype('object')
        df[col] = df[col].fillna('')

    has_gmail_draft = df['gmail_draft_id'].astype(str).str.strip().ne('')
    is_pending = df['status'].astype(str).str.strip().str.lower().eq('pending')
    existing_drafts_to_mark = has_gmail_draft & is_pending
    if existing_drafts_to_mark.any():
        df.loc[existing_drafts_to_mark, 'status'] = 'drafted'
        df.to_csv(CSV_PATH, index=False, quoting=csv.QUOTE_ALL)

    missing_email = (
        df['email_body'].isna()
        | df['email_body'].astype(str).str.strip().eq('')
    )
    missing_gmail_draft = (
        df['gmail_draft_id'].astype(str).str.strip().eq('')
    )
    pending = missing_email | missing_gmail_draft
    batch_indices = df.index[pending][:BATCH_SIZE].tolist()
    print(f"Processing up to {len(batch_indices)} rows for email and Gmail drafts.")
    gmail_service = get_gmail_service() if batch_indices else None

    for idx in batch_indices:
        row = df.loc[idx]
        name, title, company = row['Name'], row['Title'], row['Company']

        existing_research = row.get('company_research', '')
        has_research = (
            pd.notna(existing_research) and bool(str(existing_research).strip())
        )
        research = existing_research if has_research else search_company(company)
        if not research:
            research = f"{company} is a company in their industry."

        if not has_research:
            df.at[idx, 'company_research'] = research
            df.at[idx, 'research_date'] = datetime.now().strftime('%Y-%m-%d')
            df.to_csv(CSV_PATH, index=False, quoting=csv.QUOTE_ALL)
            print(f"Saved company research for {company} ({len(research)} characters).")

        existing_body = row.get('email_body', '')
        has_email_body = pd.notna(existing_body) and bool(str(existing_body).strip())
        if has_email_body:
            print(f"SKIPPING (already generated): {name} at {company}")
            body = str(existing_body)
        else:
            body, research = get_full_email(name, title, company, research)

            print("=" * 60)
            print(f"TO: {name} ({title}) at {company}")
            print("-" * 60)
            print(body)
            print()

            df.at[idx, 'company_research'] = research
            df.at[idx, 'research_date'] = datetime.now().strftime('%Y-%m-%d')
            df.at[idx, 'email_body'] = body if body else ''
            df.at[idx, 'email_subject'] = f"Internship/PPO opportunity at {company}?"
            df.to_csv(CSV_PATH, index=False, quoting=csv.QUOTE_ALL)

        subject = df.at[idx, 'email_subject']
        if body and not str(df.at[idx, 'gmail_draft_id']).strip():
            draft_id = create_gmail_draft(
                gmail_service,
                row['Email'],
                subject,
                body,
            )
            df.at[idx, 'gmail_draft_id'] = draft_id
            df.at[idx, 'status'] = 'drafted'
            df.to_csv(CSV_PATH, index=False, quoting=csv.QUOTE_ALL)
            print(f"Saved Gmail draft for {name} at {company}.")

    print("Done. CSV updated.")