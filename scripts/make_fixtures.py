from pathlib import Path

from larpedin.linkedin import find_cards, get_html

number = 1
for path in sorted(Path("data/raw").glob("*.eml")):
    html = get_html(path)
    cards = find_cards(html)
    if len(cards) == 0:
        continue
    for card in cards:
        for link in card.find_all("a"):
            link["href"] = link["href"].split("?")[0]
        for picture in card.find_all("img"):
            picture.decompose()
    text = "\n".join(str(card) for card in cards)
    Path(f"tests/fixtures/linkedin_{number}.html").write_text(text, encoding="utf-8")
    number = number + 1
