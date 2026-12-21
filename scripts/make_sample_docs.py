"""Creates small sample PDF, DOCX and CSV files in data/samples/.

Run:  python scripts/make_sample_docs.py   (needs requirements-dev.txt)

The content is made up, like the rest of the Insurellm documents. The files are
already in the repo; run this only to change them.
"""

import csv
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from fpdf import FPDF

OUTPUT = Path(__file__).parent.parent / "data" / "samples"
# A fixed date, so running this again does not change the files for no reason.
FIXED_DATE = datetime(2025, 1, 1, tzinfo=timezone.utc)

# Each document: file name -> (title, list of (heading, text))
PDFS = {
    "remote_work_policy": ("Remote Work Policy", [
        ("Who can work remotely", "All Insurellm employees may work remotely. Staff who live within 50 miles of an office are encouraged to visit it twice a month."),
        ("Core hours", "Everyone should be reachable between 10:00 and 15:00 Pacific Time, Monday to Thursday. Friday has no core hours."),
        ("Home office budget", "Each employee receives a one-time home office budget of $1,200 and a monthly internet allowance of $60."),
        ("Working abroad", "Employees may work from another country for up to 30 days per calendar year. Requests go to HR at least 21 days before travel."),
    ]),
    "expense_policy": ("Travel and Expense Policy", [
        ("Submitting expenses", "Submit expenses within 45 days of the purchase. A receipt is required for anything above $25."),
        ("Meals", "The daily meal limit during travel is $75 per person."),
        ("Flights", "Economy class is the standard. Premium economy is allowed on flights longer than 7 hours."),
        ("Approval", "Managers approve expenses up to $2,500. Larger amounts also need approval from the finance team. Reimbursement is paid within 10 business days."),
    ]),
    "security_incident_response": ("Security Incident Response Plan", [
        ("Reporting", "Report a suspected incident to the security channel within 30 minutes of noticing it. Do not switch off the affected device."),
        ("Severity levels", "Severity 1 means customer data is exposed. Severity 2 means a service is down. Severity 3 covers everything else."),
        ("Response times", "The on-call engineer must respond to a Severity 1 incident within 15 minutes, Severity 2 within 1 hour and Severity 3 within 1 business day."),
        ("Customer notice", "Affected customers are told within 48 hours of a confirmed Severity 1 incident. A written review is published internally after 5 business days."),
    ]),
    "api_integration_guide": ("Insurellm API Integration Guide", [
        ("Authentication", "Every request needs an API token in the Authorization header. Tokens expire after 90 days."),
        ("Rate limits", "The standard limit is 600 requests per minute for each customer. Requests above the limit receive status code 429."),
        ("Webhooks", "Webhooks are sent when a claim or policy changes. A failed delivery is retried 6 times over 24 hours."),
        ("Versioning", "Old API versions are supported for 18 months after a new version is released."),
    ]),
    "disaster_recovery_plan": ("Disaster Recovery Plan", [
        ("Backups", "Databases are backed up every 4 hours and backups are kept for 35 days in a second cloud region."),
        ("Recovery targets", "The recovery time objective is 2 hours. The recovery point objective is 4 hours."),
        ("Practice drills", "The DevOps team runs a full recovery drill twice a year, in March and September."),
    ]),
}

DOCX = {
    "leave_policy": ("Leave Policy", [
        ("Annual leave", "Full-time employees receive 24 days of paid annual leave per year. Up to 5 unused days can be carried into the next year."),
        ("Sick leave", "Employees receive 10 paid sick days per year. A doctor's note is needed after 3 days in a row."),
        ("Parental leave", "All new parents receive 16 weeks of fully paid parental leave after 6 months of employment."),
    ]),
    "onboarding_checklist": ("New Employee Onboarding Checklist", [
        ("First day", "Collect your laptop, set up two-factor authentication and meet your onboarding buddy."),
        ("First week", "Complete the security training and shadow at least 2 customer calls."),
        ("First 90 days", "You have check-ins with your manager on days 30, 60 and 90. Probation ends after day 90."),
    ]),
    "performance_review_process": ("Performance Review Process", [
        ("Schedule", "Reviews take place twice a year, in June and December."),
        ("Ratings", "Performance is rated from 1 to 5. A rating below 2.5 starts a 60-day improvement plan."),
        ("Feedback", "Each employee asks for feedback from 3 colleagues. Salary changes are decided only in the December review."),
    ]),
    "customer_support_handbook": ("Customer Support Handbook", [
        ("Support hours", "Standard support is open from 6:00 to 18:00 Pacific Time on weekdays."),
        ("Escalation", "Escalate a ticket to tier 3 if it is not solved within 8 working hours."),
        ("Service credits", "Customers receive a 10% service credit if monthly uptime falls below 99.5%."),
    ]),
    "product_meeting_notes": ("Product Planning Meeting Notes", [
        ("Decisions", "The team agreed to build a Spanish version of the Claimllm mobile app first. A dark mode for Homellm was postponed."),
        ("Budget", "A budget of $85,000 was approved for usability research."),
        ("Next steps", "The next planning meeting reviews the results of a pilot with 4 customers."),
    ]),
}

CSVS = {
    "office_locations": [
        ["city", "address", "desks", "opened", "parking"],
        ["San Francisco (HQ)", "Pier Street 12", 20, 2015, "no"],
        ["New York", "Hudson Lane 88", 10, 2016, "no"],
        ["Austin", "Live Oak Road 5", 14, 2017, "yes"],
        ["Chicago", "Lakeside Avenue 301", 8, 2018, "yes"],
        ["Denver", "Summit Way 47", 6, 2019, "yes"],
    ],
    "training_courses": [
        ["course", "format", "hours", "required", "renewal"],
        ["Security Awareness", "online", 2, "yes", "every year"],
        ["Insurance Basics", "online", 6, "yes", "never"],
        ["Health Data Privacy", "online", 3, "Healthllm staff only", "every year"],
        ["Leading Remote Teams", "workshop", 12, "managers only", "never"],
        ["Advanced SQL", "workshop", 8, "no", "never"],
    ],
    "support_tickets": [
        ["ticket", "product", "issue", "priority", "status", "hours_to_solve"],
        ["T-1001", "Carllm", "Quote page loads slowly", "medium", "solved", 9],
        ["T-1002", "Homellm", "Sensor data is missing", "high", "solved", 5],
        ["T-1003", "Claimllm", "Photo upload fails on Android", "high", "solved", 14],
        ["T-1004", "Rellm", "Report export has the wrong currency", "medium", "open", ""],
        ["T-1005", "Healthllm", "Login code arrives late", "low", "solved", 22],
        ["T-1006", "Bizllm", "Workers comp class code is not found", "medium", "solved", 11],
    ],
}


def make_pdf(name: str, title: str, sections: list) -> None:
    pdf = FPDF()
    pdf.set_creation_date(FIXED_DATE)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.multi_cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    for heading, text in sections:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.multi_cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(OUTPUT / f"{name}.pdf"))


def make_docx(name: str, title: str, sections: list) -> None:
    document = Document()
    document.core_properties.created = FIXED_DATE
    document.add_heading(title, level=0)
    for heading, text in sections:
        document.add_heading(heading, level=1)
        document.add_paragraph(text)
    document.save(str(OUTPUT / f"{name}.docx"))


def make_csv(name: str, rows: list) -> None:
    with (OUTPUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows(rows)


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, (title, sections) in PDFS.items():
        make_pdf(name, title, sections)
    for name, (title, sections) in DOCX.items():
        make_docx(name, title, sections)
    for name, rows in CSVS.items():
        make_csv(name, rows)
    print("Created", len(PDFS) + len(DOCX) + len(CSVS), "files in", OUTPUT.name)
