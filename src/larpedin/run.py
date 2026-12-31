from sqlalchemy import select

from larpedin.db import Session
from larpedin.dedupe import save_posting
from larpedin.gmail import fetch_alerts
from larpedin.linkedin import get_html, parse_alert
from larpedin.models import RawEmail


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


if __name__ == "__main__":
    with Session() as session:
        fetch_alerts(session)
        save_linkedin_jobs(session)
