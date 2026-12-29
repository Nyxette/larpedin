import email
from email import policy
from pathlib import Path

from bs4 import BeautifulSoup


def get_html(path):
    message = email.message_from_bytes(Path(path).read_bytes(), policy=policy.default)
    return message.get_body(preferencelist=("html",)).get_content()


def find_cards(html):
    soup = BeautifulSoup(html, "html.parser")
    return soup.find_all(attrs={"data-test-id": "job-card"})


def read_card(card):
    pieces = list(card.stripped_strings)
    job_title = pieces[0]
    company_name, location = pieces[1].split(" · ")
    rest = pieces[2:]
    return job_title, company_name, location, rest


def read_link(card):
    link = card.find("a")["href"]
    job_id = link.split("?")[0].split("/")[6]
    return job_id, f"https://www.linkedin.com/jobs/view/{job_id}/"


if __name__ == "__main__":
    html = get_html("data/raw/1a2bfe616a103ce6.eml")
    cards = find_cards(html)
    for card in cards:
        title, company, location, remainder = read_card(card)
        print(read_link(card))
