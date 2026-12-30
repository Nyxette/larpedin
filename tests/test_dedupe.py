from larpedin.dedupe import content_hash
from larpedin.schemas import Posting


def make_posting(source, title, company, location):
    return Posting(
        source=source,
        external_job_id="1",
        title=title,
        company=company,
        location=location,
        url="https://example.com",
        details=[],
    )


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
