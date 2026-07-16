"""Generates a small corpus of synthetic company policy PDFs.

Standing in for the 500+ real policy PDFs this project was originally built
against (which aren't ours to publish), these documents are long enough and
specific enough to exercise chunking, retrieval, and citation end-to-end.
"""
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"

POLICIES = {
    "leave-and-time-off-policy": (
        "Leave and Time Off Policy",
        [
            "All full-time employees accrue 18 days of paid vacation leave per "
            "calendar year, credited at 1.5 days per completed month of service. "
            "Unused vacation leave may be carried over into the next year up to "
            "a maximum of 10 days; any balance beyond that is forfeited on "
            "December 31st unless local law requires payout.",
            "Employees are entitled to 10 paid sick days per year. A doctor's "
            "note is required for any sick leave lasting more than 3 consecutive "
            "days. Sick leave does not carry over between calendar years.",
            "Parental leave provides 16 weeks of fully paid leave for the "
            "primary caregiver and 6 weeks for the secondary caregiver, "
            "available to employees who have completed at least 6 months of "
            "continuous service prior to the leave start date.",
            "Bereavement leave grants up to 5 paid days for the death of an "
            "immediate family member and 2 paid days for an extended family "
            "member. Requests should be submitted to HR as soon as practical.",
            "All leave requests must be submitted through the HR portal at "
            "least 2 weeks in advance for planned leave exceeding 3 days, "
            "except in emergencies, which may be reported retroactively within "
            "48 hours.",
        ],
    ),
    "remote-work-policy": (
        "Remote Work Policy",
        [
            "Employees in roles designated as remote-eligible may work from "
            "home up to 4 days per week, with at least 1 day per week spent "
            "in the office for team collaboration, unless their manager "
            "approves a fully remote arrangement in writing.",
            "Remote employees must maintain a stable internet connection of "
            "at least 25 Mbps download speed and be reachable via company "
            "chat and video tools during their designated core hours of "
            "10:00 AM to 4:00 PM local time.",
            "The company provides a one-time home office stipend of $500 for "
            "new remote hires, covering equipment such as monitors, chairs, "
            "or desks, reimbursed upon submission of itemized receipts within "
            "90 days of the hire date.",
            "Working from a country other than the employee's home country "
            "for more than 20 consecutive business days requires prior "
            "approval from HR and Legal due to tax and employment law "
            "implications.",
            "Remote work arrangements are reviewed annually and may be revoked "
            "if performance metrics fall below team expectations for two "
            "consecutive quarters.",
        ],
    ),
    "expense-reimbursement-policy": (
        "Expense Reimbursement Policy",
        [
            "Employees may claim reimbursement for reasonable business "
            "expenses including travel, client meals, and approved software "
            "subscriptions. All claims must be submitted within 30 days of "
            "the expense being incurred, accompanied by an itemized receipt.",
            "Airfare must be booked in economy class for flights under 6 "
            "hours; business class is permitted for flights exceeding 6 hours "
            "with director-level approval obtained in advance.",
            "Client meal expenses are capped at $75 per person per meal. "
            "Alcohol is reimbursable only when accompanying a client meal and "
            "must not exceed 20% of the total bill.",
            "Reimbursement requests are processed within 10 business days of "
            "approval and are paid out in the same currency the expense was "
            "incurred in, via direct deposit to the employee's payroll "
            "account.",
            "Expenses without an itemized receipt over $25 will not be "
            "reimbursed except for standard mileage claims, which use the "
            "current published per-mile rate.",
        ],
    ),
    "data-privacy-and-security-policy": (
        "Data Privacy and Security Policy",
        [
            "All company laptops must have full-disk encryption enabled and "
            "automatic screen lock configured to trigger after 5 minutes of "
            "inactivity. Employees must not disable these controls under any "
            "circumstance.",
            "Customer personal data classified as Confidential or Restricted "
            "must never be exported to personal devices, personal cloud "
            "storage, or personal email accounts. Violations are treated as "
            "a serious disciplinary matter.",
            "Multi-factor authentication is mandatory for all systems that "
            "store or process customer data. Shared accounts without "
            "individual attribution are prohibited except for designated "
            "service accounts approved by the Security team.",
            "Any suspected data breach, lost device, or phishing compromise "
            "must be reported to the Security team within 1 hour of "
            "discovery via the incident hotline, regardless of the time of "
            "day.",
            "Data retention for customer records is limited to 7 years after "
            "the end of the customer relationship, after which records must "
            "be securely deleted in accordance with the data deletion "
            "runbook.",
        ],
    ),
    "code-of-conduct": (
        "Code of Conduct",
        [
            "Employees are expected to treat colleagues, customers, and "
            "partners with respect and professionalism at all times. "
            "Harassment, discrimination, or retaliation of any kind will not "
            "be tolerated and may result in immediate termination.",
            "Conflicts of interest, including outside employment, financial "
            "interests in vendors, or hiring relatives into direct reporting "
            "lines, must be disclosed to HR before they arise or as soon as "
            "they are identified.",
            "Gifts from vendors or clients valued over $100 must be declined "
            "or, if declining would be culturally inappropriate, disclosed to "
            "the employee's manager and logged with Legal.",
            "Employees must not use company resources, including email or "
            "internal tools, for personal commercial activity or political "
            "campaigning.",
            "Violations of this Code of Conduct should be reported through "
            "the confidential ethics hotline, which allows for anonymous "
            "reporting and prohibits retaliation against good-faith "
            "reporters.",
        ],
    ),
    "procurement-and-vendor-policy": (
        "Procurement and Vendor Policy",
        [
            "Purchases under $1,000 may be approved by a direct manager. "
            "Purchases between $1,000 and $25,000 require director "
            "approval and a signed vendor agreement reviewed by Legal.",
            "Any purchase exceeding $25,000 requires a competitive bidding "
            "process with at least 3 vendor quotes, unless a sole-source "
            "justification is approved by the VP of Finance.",
            "All vendors handling customer data must complete a security "
            "questionnaire and sign a data processing agreement before "
            "onboarding, administered jointly by Procurement and Security.",
            "Vendor payment terms default to net-30 unless otherwise "
            "negotiated. Early payment discounts should be evaluated by "
            "Finance before being accepted.",
            "Vendor performance is reviewed annually, and any vendor scoring "
            "below the minimum threshold two years in a row is placed on a "
            "remediation plan or replaced.",
        ],
    ),
    "it-acceptable-use-policy": (
        "IT Acceptable Use Policy",
        [
            "Company-issued devices are for business use, with reasonable "
            "personal use permitted as long as it does not interfere with "
            "job performance or violate any other company policy.",
            "Installing unapproved software on company devices requires "
            "prior IT approval. Employees must not disable endpoint security "
            "agents or firewall software under any circumstances.",
            "Access to internal systems is granted on a least-privilege "
            "basis and is reviewed quarterly. Access no longer required for "
            "an employee's role must be revoked within 5 business days of "
            "the review.",
            "Company email must not be used to sign up for personal "
            "accounts on external services unrelated to work duties.",
            "Lost or stolen devices must be reported to IT immediately so "
            "that remote wipe can be triggered within the hour to protect "
            "any locally cached company data.",
        ],
    ),
    "health-and-safety-policy": (
        "Workplace Health and Safety Policy",
        [
            "All office locations maintain a first aid kit and at least one "
            "trained first aid responder per floor. Emergency evacuation "
            "routes are posted at every exit and reviewed during quarterly "
            "fire drills.",
            "Employees experiencing a workplace injury must report it to "
            "their manager and HR within 24 hours, regardless of severity, "
            "so that an incident report can be filed with the safety "
            "committee.",
            "Ergonomic assessments are available on request for any "
            "employee experiencing discomfort at their workstation, "
            "conducted by a certified ergonomics consultant within 2 weeks "
            "of the request.",
            "Visitors to any office must sign in at reception and be "
            "escorted by an employee at all times, except in designated "
            "public lobby areas.",
            "The safety committee meets monthly and publishes an incident "
            "summary to all employees, with personally identifying details "
            "removed.",
        ],
    ),
}


def build_pdf(doc_id: str, title: str, paragraphs: list[str]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{doc_id}.pdf"
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=LETTER)

    story = [Paragraph(title, styles["Title"]), Spacer(1, 16)]
    for i, para in enumerate(paragraphs, start=1):
        story.append(Paragraph(f"{i}. {para}", styles["BodyText"]))
        story.append(Spacer(1, 10))

    doc.build(story)
    return path


def main() -> None:
    for doc_id, (title, paragraphs) in POLICIES.items():
        path = build_pdf(doc_id, title, paragraphs)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
