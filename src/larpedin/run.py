from rich.console import Console
from rich.table import Table
from sqlalchemy import select

from larpedin.db import Session
from larpedin.dedupe import save_posting
from larpedin.gmail import fetch_alerts
from larpedin.linkedin import get_html, parse_alert
from larpedin.models import Posting, RawEmail, User, UserPosting
from larpedin.rules import load_preferences, score_posting


def save_linkedin_jobs(session):
    emails = session.scalars(
        select(RawEmail).where(RawEmail.source == "linkedin")
    ).all()
    for email in emails:
        postings = parse_alert(get_html(email.storage_key))
        if len(postings) == 0:
            print("There are zero postings in this : ", email.storage_key)
        for posting in postings:
            save_posting(session, posting, email.received_at)


def save_scores(session, user, preferences):
    for job in session.scalars(select(Posting)).all():
        score, reasons = score_posting(job, preferences)
        row = session.scalars(
            select(UserPosting).where(
                UserPosting.user_id == user.id, UserPosting.posting_id == job.id
            )
        ).first()
        if row is None:
            row = UserPosting(user_id=user.id, posting_id=job.id)
            session.add(row)
        row.rule_score = score
        row.reasons = reasons

    session.commit()


def show_table(session, user):
    rows = session.execute(
        select(UserPosting, Posting)
        .join(Posting, Posting.id == UserPosting.posting_id)
        .where(UserPosting.user_id == user.id, UserPosting.rule_score > 0)
        .order_by(UserPosting.rule_score.desc())
    ).all()
    Console().print("Number of Postings", len(rows))

    table = Table(title="All Jobs Scored")

    table.add_column("Rule Score")
    table.add_column("Title")
    table.add_column("Company")
    table.add_column("Location")
    for row, job in rows:
        table.add_row(str(int(row.rule_score)), job.title, job.company, job.location)
    Console().print(table)


if __name__ == "__main__":
    with Session() as session:
        fetch_alerts(session)
        save_linkedin_jobs(session)
        user = session.scalars(select(User)).one()
        preferences = load_preferences()
        save_scores(session, user, preferences)
        show_table(session, user)
