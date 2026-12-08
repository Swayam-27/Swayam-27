"""Rebuild the open-source card of the profile README.

Asks the GitHub search API for merged pull requests by USER in the organisations
listed in ORGS, then
  * draws assets/oss.svg (one row per merged PR)
  * rewrites the link list between the OSS markers in README.md

Uses only the standard library. Set GITHUB_TOKEN to avoid the low anonymous rate limit.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from html import escape
from pathlib import Path

from cards import ACCENT, BG, BORDER, CARD, FONT, MONO, MUTED, TEXT, _svg

USER = "Swayam-27"
# Organisations whose merged PRs are shown: GitHub owner -> label and colour.
ORGS: dict[str, tuple[str, str]] = {
    "pydata": ("xarray", "#4a9eff"),
    "scipy": ("SciPy", "#8ca1af"),
    "sympy": ("SymPy", "#3fb950"),
    "qutip": ("QuTiP", "#bc8cff"),
    "sktime": ("sktime", "#f778ba"),
    "pymc-devs": ("PyMC", "#ff7b72"),
    "keras-team": ("Keras", "#ff6f61"),
}

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SVG = ROOT / "assets" / "oss.svg"
BEGIN, END = "<!-- OSS:BEGIN -->", "<!-- OSS:END -->"


@dataclass
class PR:
    owner: str
    number: int
    title: str
    url: str
    merged: date


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_prs() -> list[PR]:
    query = f"author:{USER}+type:pr+is:merged+" + "+".join(f"org:{o}" for o in ORGS)
    items = _get(f"https://api.github.com/search/issues?q={query}&per_page=100")["items"]
    prs = []
    for it in items:
        owner = it["repository_url"].split("/")[-2]
        merged = datetime.fromisoformat(it["pull_request"]["merged_at"].replace("Z", "+00:00")).date()
        prs.append(PR(owner, it["number"], it["title"], it["html_url"], merged))
    prs.sort(key=lambda p: p.merged, reverse=True)  # newest first
    return prs


def _short(title: str, n: int = 58) -> str:
    # drop tags like "[BUG]", "BUG:", "TST:", "stats:", "printing:"
    stripped = re.sub(r"^(\[\w+\]\s*|[A-Z]{2,5}:\s*|[a-z]+:\s*)+", "", title)
    if stripped != title:
        first = stripped.split(" ", 1)[0]
        # capitalise "fix ..." but leave code names such as "stats.yulesimon" alone
        title = stripped[:1].upper() + stripped[1:] if first.isalpha() else stripped
    return title if len(title) <= n else title[: n - 1].rstrip() + "…"


def render_svg(prs: list[PR]) -> str:
    w, row_h, top = 900, 46, 92
    h = top + row_h * len(prs) + 18
    orgs = len({p.owner for p in prs})
    style = f"""
    .h {{ font: 600 19px {FONT}; fill:{TEXT}; }}
    .s {{ font: 400 13px {FONT}; fill:{MUTED}; }}
    .big {{ font: 700 30px {FONT}; fill:{ACCENT}; }}
    .org {{ font: 600 12px {MONO}; }}
    .ti {{ font: 400 14.5px {FONT}; fill:{TEXT}; }}
    .num {{ font: 500 13px {MONO}; fill:{MUTED}; }}
    """
    body = [
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{CARD}" stroke="{BORDER}"/>',
        '<text x="28" y="44" class="h">Open source</text>',
        '<text x="28" y="66" class="s">bug fixes merged into scientific Python libraries</text>',
        f'<text x="{w - 28}" y="50" class="big" text-anchor="end">{len(prs)}</text>',
        f'<text x="{w - 28}" y="68" class="s" text-anchor="end">merged PRs · {orgs} projects</text>',
    ]
    for i, p in enumerate(prs):
        label, colour = ORGS[p.owner]
        y = top + row_h * i
        pill = 9 * len(label) + 22
        body.append(
            '<g>'
            f'<line x1="28" y1="{y}" x2="{w - 28}" y2="{y}" stroke="{BORDER}"/>'
            f'<rect x="28" y="{y + 11}" width="{pill}" height="24" rx="12" fill="{BG}" stroke="{colour}"/>'
            f'<text x="{28 + pill / 2}" y="{y + 27}" class="org" fill="{colour}" text-anchor="middle">{escape(label)}</text>'
            f'<text x="124" y="{y + 28}" class="ti">{escape(_short(p.title))}</text>'
            f'<text x="{w - 28}" y="{y + 28}" class="num" text-anchor="end">#{p.number} · {p.merged:%b %Y}</text>'
            "</g>"
        )
    return _svg(w, h, "".join(body), style)


def render_links(prs: list[PR]) -> str:
    links = " · ".join(f'<a href="{p.url}">{ORGS[p.owner][0]} #{p.number}</a>' for p in prs)
    return (
        '<img src="assets/oss.svg" width="100%" alt="merged open-source pull requests"/>\n'
        f'<p align="center"><sub>{links}</sub></p>'
    )


def main() -> None:
    prs = fetch_prs()
    SVG.parent.mkdir(exist_ok=True)
    SVG.write_text(render_svg(prs), encoding="utf-8")
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(BEGIN) + ".*?" + re.escape(END), re.S)
    text = pattern.sub(lambda _: f"{BEGIN}\n{render_links(prs)}\n{END}", text)
    README.write_text(text, encoding="utf-8")
    print(f"{len(prs)} merged PRs written")


if __name__ == "__main__":
    main()
