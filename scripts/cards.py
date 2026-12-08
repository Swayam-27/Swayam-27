"""Draw the SVG cards used in the profile README (banner, projects, open source).

Everything here is drawn by hand in plain SVG, so the cards look the same in
GitHub's light and dark themes (each card carries its own dark background).
"""

from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT = "#f0883e"
ACCENT2 = "#ffb86b"
FONT = "Segoe UI, -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"


def _svg(w: int, h: int, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>{style}</style>{body}</svg>"
    )


def banner() -> str:
    """A small terminal window introducing me (the name is already in the sidebar)."""
    w, h = 900, 210
    lines = [
        ("whoami", "CSE student at Ahmedabad University"),
        ("cat interests.txt", "machine learning · deep learning · open source"),
        ("echo $NOW", "fixing bugs in xarray and SciPy · building a robot world model"),
    ]
    rows = []
    for i, (cmd, out) in enumerate(lines):
        y = 76 + 42 * i
        rows.append(
            f'<text x="32" y="{y}" class="p">➜ <tspan class="cmd">{escape(cmd)}</tspan></text>'
            f'<text x="32" y="{y + 20}" class="o">{escape(out)}</text>'
        )
    style = f"""
    .p {{ font: 600 14px {MONO}; fill:{ACCENT}; }}
    .cmd {{ fill:{TEXT}; font-weight:500; }}
    .o {{ font: 400 14px {MONO}; fill:{MUTED}; }}
    .cursor {{ animation: blink 1s step-end infinite; fill:{ACCENT}; }}
    @keyframes blink {{ 50% {{ opacity:0 }} }}
    """
    dots = "".join(
        f'<circle cx="{24 + 18 * k}" cy="22" r="6" fill="{c}"/>'
        for k, c in enumerate(["#ff5f57", "#febc2e", "#28c840"])
    )
    body = f"""
    <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>
    <path d="M.5 12.5 a12 12 0 0 1 12-12 h{w - 25} a12 12 0 0 1 12 12 v31 h-{w - 1} z" fill="{CARD}"/>
    <line x1="0" y1="43.5" x2="{w}" y2="43.5" stroke="{BORDER}"/>
    {dots}
    <text x="{w / 2}" y="27" class="o" text-anchor="middle" style="font-size:12px">swayam@github: ~</text>
    {''.join(rows)}
    <rect x="32" y="{76 + 42 * len(lines) - 12}" width="9" height="16" class="cursor"/>
    """
    return _svg(w, h, body, style)


def project_card(title: str, blurb: list[str], metric: str, metric_label: str, tags: list[str],
                 button: str = "") -> str:
    w, h = 440, 222
    lines = "".join(
        f'<text x="24" y="{104 + 20 * i}" class="b">{escape(t)}</text>' for i, t in enumerate(blurb)
    )
    chips, cx = [], 24
    for t in tags:
        tw = 7.4 * len(t) + 18
        chips.append(
            f'<rect x="{cx}" y="180" width="{tw:.0f}" height="22" rx="11" fill="{BG}" stroke="{BORDER}"/>'
            f'<text x="{cx + tw / 2:.0f}" y="195" class="c" text-anchor="middle">{escape(t)}</text>'
        )
        cx += tw + 8
    if button:  # filled pill in the bottom-right corner, e.g. a live-demo link
        bw = 7.6 * len(button) + 28
        chips.append(
            f'<rect x="{w - 24 - bw:.0f}" y="176" width="{bw:.0f}" height="28" rx="14" fill="{ACCENT}"/>'
            f'<text x="{w - 24 - bw / 2:.0f}" y="195" class="btn" text-anchor="middle">{escape(button)}</text>'
        )
    style = f"""
    .btn {{ font: 700 13px {FONT}; fill:{BG}; }}
    .t {{ font: 600 19px {FONT}; fill:{TEXT}; }}
    .b {{ font: 400 13.5px {FONT}; fill:{MUTED}; }}
    .m {{ font: 700 30px {FONT}; fill:{ACCENT}; }}
    .ml {{ font: 400 11.5px {FONT}; fill:{MUTED}; }}
    .c {{ font: 500 11.5px {MONO}; fill:{ACCENT2}; }}
    """
    body = f"""
    <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{CARD}" stroke="{BORDER}"/>
    <rect x="0" y="0" width="{w}" height="4" rx="2" fill="{ACCENT}"/>
    <text x="24" y="50" class="t">{escape(title)}</text>
    {lines}
    <text x="{w - 24}" y="52" class="m" text-anchor="end">{escape(metric)}</text>
    <text x="{w - 24}" y="72" class="ml" text-anchor="end">{escape(metric_label)}</text>
    {''.join(chips)}
    """
    return _svg(w, h, body, style)


PROJECTS = {
    "possession": dict(
        title="Who has the ball?",
        blurb=["Possession detection from FC Barcelona", "tracking data, 199k frames, 41% ball lost.",
               "Temporal CNN ensemble + Viterbi decoding."],
        metric="Top 5%", metric_label="32nd of 759 · More than a Hack",
        tags=["PyTorch", "TCN", "sports analytics"],
    ),
    "faces": dict(
        title="Real vs AI faces",
        blurb=["Can a CNN spot AI-generated faces?", "58k images: StyleGAN3, Flux, SDXL.",
               "Grad-CAM + a 'beat the AI' Streamlit game."],
        metric="93.1%", metric_label="test accuracy",
        tags=["TensorFlow", "EfficientNet", "Grad-CAM"],
    ),
    "twine": dict(
        title="Twine",
        blurb=["An AI agent that has the first dating-app", "chat in your own voice, then writes you",
               "a verdict quoting your match's words."],
        metric="Live", metric_label="Nebius × NVIDIA hackathon",
        tags=["LLM agents", "Nemotron"],
        button="Live demo ↗",
    ),
    "world-model": dict(
        title="Robot arm world model",
        blurb=["Can a diffusion model replace a robot", "simulator well enough to rank RL",
               "policies the way the real one does?"],
        metric="WIP", metric_label="in progress",
        tags=["diffusion", "MuJoCo", "RL"],
    ),
    "traffic": dict(
        title="Adaptive traffic lights",
        blurb=["Traffic signals that react to the cars", "actually waiting: the junction as an MDP,",
               "arrivals modelled as a Poisson process."],
        metric="MDP", metric_label="decisions on the fly",
        tags=["Python", "MDP", "probability"],
    ),
    "hidden-network": dict(
        title="The Hidden Network",
        blurb=["Real covert-operation data turned into", "an interactive archive: solve puzzles,",
               "unlock audio briefings, read case files."],
        metric="SPA", metric_label="interactive web app",
        tags=["React", "JavaScript", "CSS"],
    ),
}


def main() -> None:
    OUT.mkdir(exist_ok=True)

    for name, spec in PROJECTS.items():
        (OUT / f"project-{name}.svg").write_text(project_card(**spec), encoding="utf-8")
    print("cards written to", OUT)


if __name__ == "__main__":
    main()
