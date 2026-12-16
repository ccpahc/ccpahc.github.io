#!/usr/bin/env python3
"""
Add links to the live website pages in a lychee Markdown report

Lychee names the source file of each broken or redirected link
("### Errors in ./docs/foo/bar.md", "### Redirects in ...").
This rewrites those headings to also link to the page built from that file
on the live site, so a failing link can be clicked from where it appears
(sending the same referrer a visitor would).

Usage: link_report_pages.py lychee/out.md   (rewrites the file in place)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Data files rendered into a page by a macro, rather than being pages themselves
DATA_PAGES = {
    "docs/data/hpc-sites.yaml": "resources/sites.md",
}

HEADING = re.compile(r"^(### (?:Errors|Redirects) in )(\S+)\s*$")


def site_url() -> str:
    """Read site_url from mkdocs.yml without a YAML parser (it has !!python tags)."""
    text = (ROOT / "mkdocs.yml").read_text()
    match = re.search(r"^site_url:\s*(\S+)", text, re.MULTILINE)
    if not match:
        sys.exit("site_url not found in mkdocs.yml")
    return match.group(1).rstrip("/") + "/"


def page_url(source: str, base: str) -> str | None:
    """Map a source path (e.g. ./docs/resources/tools.md) to its URL on the site.

    Follows MkDocs' use_directory_urls: foo/index.md -> foo/, foo/bar.md -> foo/bar/
    """
    path = source.removeprefix("./")
    path = DATA_PAGES.get(path, path)
    path = path.removeprefix("docs/")
    if not path.endswith(".md"):
        return None
    path = path.removesuffix(".md")
    if path == "index":
        path = ""
    elif path.endswith("/index"):
        path = path.removesuffix("index")
    else:
        path += "/"
    return base + path


def annotate(report: str, base: str) -> str:
    lines = []
    for line in report.splitlines():
        match = HEADING.match(line)
        url = match and page_url(match.group(2), base)
        if url:
            line = f"{match.group(1)}{match.group(2)} ([live page]({url}))"
        lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    report = Path(sys.argv[1])
    report.write_text(annotate(report.read_text(), site_url()))


if __name__ == "__main__":
    main()
