import time

from rich.console import Console
from rich.table import Table
from sqlalchemy import select

from larpedin.db import Session
from larpedin.dedupe import save_posting
from larpedin.gmail import fetch_alerts
from larpedin.linkedin import get_html, parse_alert
from larpedin.models import Event, Posting, RawEmail, User, UserPosting
from larpedin.rules import load_preferences, score_posting


def save_linkedin_jobs(session):
    posting_counter = 0
    emails = session.scalars(
        select(RawEmail).where(RawEmail.source == "linkedin")
    ).all()
    for email in emails:
        postings = parse_alert(get_html(email.storage_key))
        if len(postings) == 0:
            print("There are zero postings in this : ", email.storage_key)
        for posting in postings:
            save_posting(session, posting, email.received_at)
            posting_counter += 1
    return posting_counter


def save_scores(session, user, preferences):
    row_counter = 0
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
        row_counter += 1
        row.rule_score = score
        row.reasons = reasons
    session.commit()
    return row_counter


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


def log_event(session, user, kind, start, payload):
    duration = int((time.perf_counter() - start) * 1000)
    event = Event(user_id=user.id, kind=kind, payload=payload, duration_ms=duration)
    session.add(event)
    session.commit()


if __name__ == "__main__":
    with Session() as session:
        user = session.scalars(select(User)).one()

        start = time.perf_counter()
        new_emails = fetch_alerts(session)
        log_event(session, user, "ingest", start, {"new_emails": new_emails})
        start = time.perf_counter()
        jobs = save_linkedin_jobs(session)
        log_event(session, user, "extract", start, {"jobs": jobs})
        preferences = load_preferences()
        start = time.perf_counter()
        scores = save_scores(session, user, preferences)
        log_event(session, user, "score", start, {"scores": scores})
        show_table(session, user)
