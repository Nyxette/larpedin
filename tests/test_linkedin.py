from pathlib import Path

import pytest

from larpedin.linkedin import parse_alert

FIXTURES = sorted(Path("tests/fixtures").glob("linkedin_*.html"))


def test_first_alert():
    html = Path("tests/fixtures/linkedin_1.html").read_text(encoding="utf-8")
    postings = parse_alert(html)
    assert len(postings) == 6
    assert postings[0].title == "Perception Engineer (Founding)"
    assert postings[0].company == "Leher"
    assert postings[0].location == "Gurugram (On-site)"
    assert postings[0].external_job_id == "4504734427"


@pytest.mark.parametrize("path", FIXTURES)
def test_every_alert(path):
    html = path.read_text(encoding="utf-8")
    postings = parse_alert(html)
    assert len(postings) > 0
    assert len(postings) == html.count('data-test-id="job-card"')
    for posting in postings:
        assert " · " not in posting.title
