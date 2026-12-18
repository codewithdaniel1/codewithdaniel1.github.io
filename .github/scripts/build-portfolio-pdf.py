"""Print an offline snapshot of the portfolio's authored pages as one PDF."""

import argparse
from datetime import datetime
from html import escape
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urljoin, urlsplit
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[2]
SITE = "https://codewithdaniel1.github.io/"
OUTPUT = ROOT / "assets/daniel-peng-portfolio.pdf"
PORTFOLIO = ("home.html", "project.html", "research.html", "coursework.html", "competition.html")
CHROME_MAC = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

PRINT_CSS = """
@page {
  size: letter;
  margin: 0.65in 0.7in 0.68in;
  @bottom-left { content: "Daniel Peng | Website portfolio"; color: #46566a; font: 9pt Arial; }
  @bottom-right { content: counter(page) " / " counter(pages); color: #46566a; font: 9pt Arial; }
}
body { margin: 0; font: 11pt/1.44 Arial, sans-serif; color: #172438; overflow-wrap: anywhere; }
h1, h2, h3, h4 { line-height: 1.16; break-after: avoid; }
h1 { font-size: 28pt; margin: 10pt 0; }
h2 { font-size: 17pt; margin: 12pt 0 6pt; }
h3 { font-size: 13pt; margin: 11pt 0 5pt; }
h4 { font-size: 11pt; margin: 9pt 0 4pt; }
p { margin: 0 0 7pt; }
p, li { widows: 3; orphans: 3; }
a { color: #245486; text-underline-offset: 2px; }
ul, ol { margin: 4pt 0 9pt; padding-inline-start: 20pt; }
li { margin-block: 3pt; }
dt { color: #245486; font-weight: bold; }
dd { margin: 2pt 0 7pt 13pt; }
code, pre { font-family: "Liberation Mono", Menlo, monospace; font-size: 9pt; }
pre { white-space: pre-wrap; border-left: 2px solid #7994b0; margin: 5pt 0; padding: 4pt 9pt; }
blockquote { margin: 8pt 0; padding-left: 12pt; border-left: 2px solid #7994b0; }
table { width: 100%; border-collapse: collapse; margin: 6pt 0 9pt; }
th, td { padding: 4pt 6pt; text-align: left; border-bottom: 1px solid #d7dfe9; }
tr { break-inside: avoid; }
figure { margin: 9pt 0; break-inside: avoid; }
img { max-width: 100%; max-height: 2.65in; width: auto; height: auto; object-fit: contain; }
figcaption, .page-source, .cover-meta { font-size: 9.5pt; color: #46566a; }
a, .entry-meta, .ctf-event-date, .course-label { box-decoration-break: clone; }
hr { border: 0; border-top: 1px solid #d7dfe9; }
.cover { border-top: 3pt solid #245486; padding-top: 12pt; }
.cover h1 { font-size: 34pt; }
.cover ol { columns: 2; column-gap: 32pt; }
.cover li { break-inside: avoid; }
.snapshot { break-before: page; }
.snapshot > .page-source { margin-bottom: 9pt; }
.hero { display: grid; grid-template-columns: 1fr auto; gap: 16pt; align-items: center; }
.portrait-arch img { max-height: 1.3in; }
.organization-logo, .open-source-icon, .competition-host-logo { width: 19pt; height: 19pt; vertical-align: middle; margin-right: 6pt; }
.organization-heading { display: flex; align-items: center; }
.hero-role span + span::before { content: " · "; }
.social-links a + a, .project-actions a + a, .open-source-prs a { margin-left: 8pt; }
.article-meta span + span, .course-label { margin-left: 6pt; }
.entry-list, .open-source-list, .badge-grid { list-style: none; padding-left: 0; }
.entry-list > li, .open-source-item, .badge-grid > li { break-inside: avoid; }
.badge-card { display: flex; align-items: center; gap: 8pt; margin-block: 6pt; }
.badge-card img { width: 26pt; height: 26pt; }
.badge-card-copy > span { display: block; }
.badge-card-verify { margin-left: auto; font-size: 9pt; }
.toolkit-group { break-inside: avoid; }
.toolkit-skills { list-style: none; padding: 0; }
.toolkit-skills li { display: inline; }
.toolkit-skills li + li::before { content: " · "; color: #46566a; }
.research-media { display: grid; grid-template-columns: 1fr 1fr; gap: 14pt; max-width: 3.8in; }
.snapshot-media > a { display: block; }
.ctf-event-date, .competition-placement, .ctf-event-context, .entry-meta { display: block; }
"""

def authored_paths():
    yield from (ROOT / name for name in PORTFOLIO)
    for path in sorted(ROOT.glob("*.html")):
        if path.name not in PORTFOLIO:
            yield path
    for directory in ("competitions", "writeups"):
        for path in sorted((ROOT / directory).rglob("*.html")):
            if "assets" not in path.relative_to(ROOT).parts:
                yield path


def static_image(image, path, page_url):
    """Resolve a site image locally and leave other images as online references."""
    source = image.get("src", "")
    source_url = urljoin(page_url, source)
    url = urlsplit(source_url)
    local = (ROOT / unquote(url.path).lstrip("/")).resolve()
    if source and url.netloc == urlsplit(SITE).netloc and local.is_relative_to(ROOT) and local.is_file():
        image["src"] = local.as_uri()
    elif source and image.get("alt"):
        image.name = "a"
        image["href"] = source_url
        image.string = image["alt"]
    else:
        image.decompose()


def prepare_page(path):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    main = soup.find("main")
    if not main or not main.find("h1"):
        return None  # Redirects and HTML fixtures have no authored page body.

    page_url = urljoin(SITE, quote(path.relative_to(ROOT).as_posix()))
    title = main.h1.get_text(" ", strip=True).removesuffix(".").strip()
    calendar = main.select_one("#github-contributions")
    if calendar:
        data = json.loads((ROOT / "assets/github-contributions.json").read_text(encoding="utf-8"))
        summary = soup.new_tag("p")
        summary.string = f"{sum(data['counts']):,} GitHub contributions in the last year."
        calendar.replace_with(summary)

    for selector in ("nav", "script", "style", "noscript", "button", "iframe", ".back-link",
                     ".site-footer", "[hidden]", "[aria-hidden=true]", "[data-pdf-download]"):
        for element in main.select(selector):
            element.decompose()

    for player in main.select("video, audio"):
        source = player.get("src") or (player.source and player.source.get("src"))
        label = player.get("aria-label") or f"Open {player.name} on the website"
        replacement = soup.new_tag("div", attrs={"class": "snapshot-media"})
        if player.get("poster"):
            poster = soup.new_tag("img", src=player["poster"], alt=label)
            replacement.append(poster)
        if source:
            link = soup.new_tag("a", href=source)
            link.string = f"Play online: {label}" if player.get("aria-label") else label
            replacement.append(link)
        player.replace_with(replacement)

    for details in main.select("details"):
        details["open"] = ""
    for image in main.find_all("img"):
        static_image(image, path, page_url)
    for link in main.select("a[href]"):
        url = urljoin(page_url, link["href"])
        if urlsplit(url).scheme in {"http", "https", "mailto"}:
            link["href"] = url
        else:
            del link["href"]
    for element in main.find_all(True):
        for attribute in list(element.attrs):
            if attribute in {"id", "srcset", "loading", "decoding", "download", "target", "style"} or attribute.startswith("on"):
                del element.attrs[attribute]

    return title, page_url, main.decode_contents()


def build_document():
    pages = [page for path in authored_paths() if (page := prepare_page(path))]
    source_date = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    contents = "".join(
        f'<li><a href="#page-{number}">{escape(title)}</a></li>'
        for number, (title, _, _) in enumerate(pages, start=1)
    )
    sections = "".join(
        f'<article class="snapshot" id="page-{number}">'
        f'<p class="page-source"><a href="{escape(url)}">View the original page</a></p>{body}</article>'
        for number, (_, url, body) in enumerate(pages, start=1)
    )
    if not pages:
        raise ValueError("No authored pages found")
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src file: data:; style-src 'unsafe-inline'">
<title>Daniel Peng | Website portfolio</title>
<style>{PRINT_CSS}</style>
<body>
<section class="cover">
  <h1>Daniel Peng</h1>
  <p>Website portfolio</p>
  <p class="cover-meta">Snapshot dated {source_date} · <a href="{SITE}">Visit the website</a></p>
  <p>Experience, education, projects, research, competitions, and full challenge writeups.
    Interactive media and supporting files are linked from their corresponding entries.</p>
  <h2>Contents</h2>
  <ol>{contents}</ol>
</section>
{sections}
</body>
</html>
""", len(pages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium") or str(CHROME_MAC))
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    html, count = build_document()
    with TemporaryDirectory(prefix="portfolio-pdf-") as folder:
        work = Path(folder)
        document = work / "portfolio.html"
        pdf = work / OUTPUT.name
        document.write_text(html, encoding="utf-8")
        subprocess.run(
            [args.chrome, "--headless", "--no-first-run", "--disable-background-networking",
             "--no-pdf-header-footer", f"--user-data-dir={work / 'chrome'}",
             f"--print-to-pdf={pdf}", document.as_uri()],
            check=True, timeout=120,
        )
        if not pdf.is_file() or pdf.stat().st_size < 1000:
            raise RuntimeError("Chrome did not produce a usable portfolio PDF")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, args.output)
    print(f"Exported {count} source pages to {args.output}")


if __name__ == "__main__":
    main()
