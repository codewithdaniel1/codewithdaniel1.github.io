from datetime import date, timedelta
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs and "data-level" in attrs:
            self.days[attrs["id"]] = (attrs["data-date"], int(attrs["data-level"]))
        elif tag == "tool-tip":
            self.tooltip = attrs.get("for")

    def handle_data(self, data):
        if self.tooltip in self.days:
            match = re.match(r"(No|[\d,]+) contributions? on ", data.strip())
            if match:
                value = match.group(1).replace(",", "")
                self.counts[self.tooltip] = 0 if value == "No" else int(value)

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None


request = Request(
    "https://github.com/users/codewithdaniel1/contributions",
    headers={"User-Agent": "Daniel-Peng-portfolio-contribution-calendar"},
)
with urlopen(request, timeout=15) as response:
    parser = CalendarParser()
    parser.feed(response.read().decode("utf-8"))

days = sorted(
    (day, parser.counts[key], level) for key, (day, level) in parser.days.items()
)
# GitHub can include up to six extra dates to start the calendar on a Sunday.
if not 365 <= len(days) <= 373 or any(not 0 <= level <= 4 for _, _, level in days):
    raise ValueError("GitHub did not return a complete contribution calendar")

start = date.fromisoformat(days[0][0])
if any(date.fromisoformat(day) != start + timedelta(days=index)
       for index, (day, _, _) in enumerate(days)):
    raise ValueError("GitHub returned missing or duplicate calendar dates")

data = {
    "start": start.isoformat(),
    "counts": [count for _, count, _ in days],
    "levels": [level for _, _, level in days],
}
Path("assets/github-contributions.json").write_text(
    json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8"
)
print(f"Updated GitHub calendar with {sum(data['counts']):,} contributions through {days[-1][0]}")
