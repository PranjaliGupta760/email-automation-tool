import os
from dotenv import load_dotenv

load_dotenv()

YOUR_NAME = os.getenv("SENDER_NAME", "Your Name")
YOUR_EMAIL = os.getenv("SENDER_EMAIL", "your.email@example.com")
YOUR_PHONE = os.getenv("SENDER_PHONE", "Your phone")

def build_email1(name, company, company_line=None):
    subject = f"Internship/FT opening at {company}?"

    opener = f"{company_line} " if company_line else ""

    body = f"""Hi {name},

{opener}I'm {YOUR_NAME}, a final-year IT student interested in software and AI.

I've built projects in full-stack development and applied AI.

Any internship or full-time openings at {company} right now? Or if you're not the right person, who should I ask?

Thanks,
{YOUR_NAME}
{YOUR_EMAIL} | {YOUR_PHONE}"""
    return subject, body


def build_followup1(name, company):
    subject = f"Re: Internship/FT opening at {company}?"
    body = f"""Hi {name}, just bumping this up in case it got buried. Still hoping to hear if {company} has any openings. Thanks!
— {YOUR_NAME}"""
    return subject, body


def build_followup2(name, company):
    subject = f"Re: Internship/FT opening at {company}?"
    body = f"""Hi {name}, one last check-in. If nothing's open right now that's okay — if you know who else I should reach out to, that'd help a lot.
— {YOUR_NAME}"""
    return subject, body


if __name__ == '__main__':
    subj, body = build_email1("Alex", "Example Company")
    print("SUBJECT:", subj)
    print("\nBODY:\n", body)