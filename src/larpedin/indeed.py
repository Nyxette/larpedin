from bs4 import BeautifulSoup

from larpedin.linkedin import get_html
from larpedin.schemas import Posting


def find_cards(html):
    soup = BeautifulSoup(html, "html.parser")
    cards = []
    for heading in soup.find_all("h2"):
        if heading.find("a"):
            cards.append(heading.find_parent("table").find_parent("table"))
    return cards


def read_card(card):
    details = list(card.stripped_strings)
    title = details[0]
    company = details[1]
    location = details[2]
    rest = details[3:]
    return title, company, location, rest


def read_link(card):
    job_id = card.find("h2").find("a")["href"].split("jk=")[1].split("&")[0]
    job_link = f"https://in.indeed.com/jobs?q={job_id}"
    return job_id, job_link


def parse_alrets(html):
    postings = []
    cards = find_cards(html)
    for card in cards:
        title, company, location, rest = read_card(card)
        job_id, job_link = read_link(card)
        postings.append(
            Posting(
                source="indeed",
                external_job_id=job_id,
                title=title,
                company=company,
                location=location,
                url=job_link,
                details=rest,
            )
        )
    return postings


if __name__ == "__main__":
    html = get_html("data/raw/1a2c1ba4837d650a.eml")
    print(len(parse_alrets(html)))
