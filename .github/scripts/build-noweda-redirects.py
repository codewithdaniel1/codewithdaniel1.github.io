"""Restore public NowEDA docs URLs from before the GitHub repository transfer."""

from pathlib import Path

NEW_DOCS = "https://nowdatalab.github.io/NowEDA/"
LEGACY_DOCS = Path(__file__).resolve().parents[2] / "NowEDA"
ROUTES = (
    "",
    "api-reference/",
    "changelog/",
    "cli/",
    "examples/basic-eda/",
    "examples/before-modeling/",
    "examples/csv-report/",
    "examples/custom-plugin/",
    "examples/multi-format/",
    "examples/security-audit/",
    "faq/",
    "future-design/",
    "html-reports/",
    "insights/",
    "installation/",
    "ml-guidance/",
    "plugins/correlation/",
    "plugins/custom/",
    "plugins/duplicates/",
    "plugins/encoding/",
    "plugins/missing/",
    "plugins/outliers/",
    "plugins/overview/",
    "plugins/pii/",
    "plugins/schema/",
    "plugins/stats/",
    "quickstart/",
    "scoring/",
    "user-guide/accessor/",
    "user-guide/reading-data/",
    "user-guide/reports/",
    "visual-diagnostics/",
)

REDIRECT_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NowEDA documentation has moved</title>
  <link rel="canonical" href="{target}">
  <noscript><meta http-equiv="refresh" content="0; url={target}"></noscript>
</head>
<body>
  <p>Continue to the <a id="destination" href="{target}">NowEDA documentation</a>.</p>
  <script>
    const target = document.getElementById("destination").href;
    window.location.replace(target + window.location.search + window.location.hash);
  </script>
</body>
</html>
"""

for route in ROUTES:
    redirect = LEGACY_DOCS / route / "index.html"
    redirect.parent.mkdir(parents=True, exist_ok=True)
    redirect.write_text(REDIRECT_PAGE.format(target=NEW_DOCS + route), encoding="utf-8")
