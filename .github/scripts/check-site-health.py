from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


SITE_URL = "https://codewithdaniel1.github.io"
CHECKS = {
    "/home.html": b'<section class="about-section',
    "/project.html": b'id="github-contributions"',
    "/research.html": b'id="selected-coursework"',
    "/competition.html": b'id="competitions"',
    "/styles.css": b'.site-header',
    "/assets/github-contributions.json": b'"counts":',
}


def check_page(item):
    path, expected = item
    request = Request(
        SITE_URL + path,
        headers={"User-Agent": "Daniel-Peng-portfolio-site-health"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            status = response.status
            passed = status == 200 and expected in response.read()
    except HTTPError as error:
        status, passed = error.code, False
    except (URLError, TimeoutError):
        status, passed = None, False
    return {"path": path, "status": status, "passed": passed}


with ThreadPoolExecutor(max_workers=len(CHECKS)) as executor:
    checks = list(executor.map(check_page, CHECKS.items()))

report = {
    "date": datetime.now(ZoneInfo("America/New_York")).date().isoformat(),
    "site": SITE_URL,
    "checks": checks,
}
Path(".github/site-health.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
for check in checks:
    print(f"{check['path']}: {'passed' if check['passed'] else 'failed'} ({check['status']})")
