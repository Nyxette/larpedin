import hashlib

from sqlalchemy import select

from larpedin import models


def clean(text):
    return " ".join(text.lower().split())


def content_hash(posting):
    city = posting.location
    city = city.split("(")[0].split(",")[0]
    key = "|".join([clean(posting.company), clean(posting.title), clean(city)])
    return hashlib.sha256(key.encode()).hexdigest()


def find_match(session, posting):
    same_site = select(models.PostingSource.posting_id).where(
        models.PostingSource.source == posting.source
    )
    return session.scalars(
        select(models.Posting).where(
            models.Posting.content_hash == content_hash(posting),
            models.Posting.id.not_in(same_site),
        )
    ).first()


def already_saved(session, posting):
    return (
        session.scalars(
            select(models.PostingSource).where(
                models.PostingSource.source == posting.source,
                models.PostingSource.external_job_id == posting.external_job_id,
            )
        ).first()
        is not None
    )


def save_posting(session, posting, seen_at):
    if already_saved(session, posting):
        return
    job = find_match(session, posting)
    if job is None:
        job = models.Posting(
            title=posting.title,
            company=posting.company,
            location=posting.location,
            content_hash=content_hash(posting),
        )
        session.add(job)
        session.flush()

    source = models.PostingSource(
        posting_id=job.id,
        source=posting.source,
        external_job_id=posting.external_job_id,
        url=posting.url,
        seen_at=seen_at,
    )
    session.add(source)
    session.commit()
