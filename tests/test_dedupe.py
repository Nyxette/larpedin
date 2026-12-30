from datetime import UTC, datetime

from sqlalchemy import select

from larpedin import models
from larpedin.dedupe import content_hash, save_posting
from larpedin.schemas import Posting


def make_posting(source, title, company, location, job_id="1"):
    return Posting(
        source=source,
        external_job_id=job_id,
        title=title,
        company=company,
        location=location,
        url="https://example.com",
        details=[],
    )


def count_rows(session, posting):
    jobs = session.scalars(
        select(models.Posting).where(
            models.Posting.content_hash == content_hash(posting)
        )
    ).all()
    sources = session.scalars(
        select(models.PostingSource).where(
            models.PostingSource.posting_id.in_([job.id for job in jobs])
        )
    ).all()
    return len(jobs), len(sources)


def test_same_job_on_two_sites():
    a = make_posting(
        source="linkedin",
        title="Python Developer",
        company="Acme",
        location="Gurugram (On-Site)",
    )
    b = make_posting(
        source="indeed",
        title="python developer",
        company="ACME",
        location="Gurugram, Haryana",
    )
    assert content_hash(a) == content_hash(b)


def test_different_jobs():
    a = make_posting(
        source="linkedin", title="Python Developer", company="Acme", location="Gurugram"
    )
    b = make_posting(
        source="linkedin", title="Java Developer", company="Acme", location="Gurugram"
    )
    assert content_hash(a) != content_hash(b)


def test_one_job_from_two_sites(session):
    now = datetime.now(UTC)
    a = make_posting(
        source="linkedin",
        title="Python Developer",
        company="Test Company",
        location="Gurugram",
    )
    b = make_posting(
        source="indeed",
        title="Python Developer",
        company="Test Company",
        location="Gurugram",
    )
    save_posting(session, a, now)
    save_posting(session, b, now)
    assert count_rows(session, a) == (1, 2)


def test_lookalikes_stay_separate(session):
    now = datetime.now(UTC)
    a = make_posting(
        source="linkedin",
        title="Python Developer",
        company="Test Company",
        location="Gurugram",
        job_id="1",
    )
    b = make_posting(
        source="linkedin",
        title="Python Developer",
        company="Test Company",
        location="Gurugram",
        job_id="2",
    )
    save_posting(session, a, now)
    save_posting(session, b, now)
    assert count_rows(session, a) == (2, 2)


def test_saving_twice_adds_nothing(session):
    now = datetime.now(UTC)
    a = make_posting(
        source="linkedin",
        title="Python Developer",
        company="Test Company",
        location="Gurugram",
    )
    save_posting(session, a, now)
    save_posting(session, a, now)
    assert count_rows(session, a) == (1, 1)
