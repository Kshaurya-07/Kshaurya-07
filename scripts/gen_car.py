#!/usr/bin/env python3
"""Generate car-animation.svg from Kumar Shaurya's REAL GitHub contribution
graph (last 26 weeks), so a car drives across and 'builds' his actual
contributions. Run daily by the car-contribution GitHub Action.

No API token needed: reads the public contributions page
https://github.com/users/Kshaurya-07/contributions and parses the
data-date / data-level attributes (GitHub's own 0-4 intensity scale).
"""

import re
import urllib.request

USERNAME = "Kshaurya-07"
CONTRIB_URL = f"https://github.com/users/{USERNAME}/contributions"
OUT_PATH = "car-animation.svg"

# GitHub's contribution green scale (dark mode)
LEVEL_COLORS = {
    0: "#161b22",  # no contributions
    1: "#0e4429",
    2: "#006d32",
    3: "#26a641",
    4: "#39d353",
}
DARK = "#161b22"

W, H = 800, 320
ROWS, COLS = 7, 26          # 7 days x last 26 weeks
CELL, GAP = 13, 3
PITCH = CELL + GAP
GRID_W = COLS * PITCH - GAP
GRID_H = ROWS * PITCH - GAP
GRID_X = (W - GRID_W) // 2
GRID_Y = 58
DUR = 9.0                   # seconds for one full drive across
CAR_START, CAR_END = -130, W + 130
TRAVEL = CAR_END - CAR_START


def fetch_levels():
    """Return grid[row][col] = level (0-4) for the full contribution calendar."""
    req = urllib.request.Request(CONTRIB_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    # id="contribution-day-component-{row}-{col}" data-level="{0-4}"
    pat = re.compile(
        r'id="contribution-day-component-(\d+)-(\d+)"[^>]*data-level="(\d+)"'
    )
    grid = {}
    max_col = -1
    for row_s, col_s, level_s in pat.findall(html):
        row, col, level = int(row_s), int(col_s), int(level_s)
        grid[(row, col)] = level
        max_col = max(max_col, col)
    if max_col < 0:
        raise SystemExit("ERROR: no contribution data parsed from the page")
    return grid, max_col


def build_svg(grid, max_col):
    # keep only the last COLS weeks (most recent)
    first_col = max_col - COLS + 1
    parts = []
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="320" viewBox="0 0 800 320">')
    parts.append('<rect width="800" height="320" fill="#0d1117"/>')
    parts.append('<text x="400" y="34" text-anchor="middle" font-family="Arial, sans-serif" '
                 'font-size="26" font-weight="900" fill="#e6edf3">My Contributions</text>')
    parts.append('<text x="400" y="56" text-anchor="middle" font-family="Arial, sans-serif" '
                 'font-size="13" fill="#8b949e">Watch the car build my contribution graph</text>')

    for r in range(ROWS):
        for c in range(COLS):
            col = first_col + c
            level = grid.get((r, col), 0)
            x = GRID_X + c * PITCH
            y = GRID_Y + r * PITCH
            if level == 0:
                parts.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{DARK}"/>')
                continue
            green = LEVEL_COLORS[level]
            col_cx = x + CELL / 2
            f = (col_cx - CAR_START) / TRAVEL
            f = max(0.02, min(0.88, f))
            f2 = min(0.92, f + 0.04)
            parts.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{DARK}">'
                f'<animate attributeName="fill" values="{DARK};{DARK};{green};{green};{DARK};{DARK}" '
                f'keyTimes="0;{f:.3f};{f2:.3f};0.92;0.97;1" dur="{DUR}s" repeatCount="indefinite"/>'
                f'</rect>'
            )

    road_y = 252
    parts.append(f'<rect x="0" y="{road_y}" width="800" height="34" fill="#21262d"/>')
    parts.append(f'<rect x="0" y="{road_y}" width="800" height="4" fill="#30363d"/>')
    parts.append(
        f'<line x1="0" y1="{road_y + 19}" x2="800" y2="{road_y + 19}" stroke="#f0c420" '
        f'stroke-width="4" stroke-dasharray="28 22">'
        f'<animate attributeName="stroke-dashoffset" values="0;-100" dur="0.6s" repeatCount="indefinite"/>'
        f'</line>'
    )
    parts.append(f'<rect x="0" y="{road_y + 30}" width="800" height="4" fill="#30363d"/>')

    car_y = road_y - 34
    parts.append(f'<g transform="translate({CAR_START},{car_y})">')
    parts.append(
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{CAR_START} {car_y};{CAR_END} {car_y}" dur="{DUR}s" repeatCount="indefinite"/>'
    )
    parts.append('<path d="M 0 26 L 0 16 Q 0 12 6 12 L 14 12 L 22 2 Q 24 0 28 0 L 52 0 Q 56 0 58 2 L 66 12 L 84 12 Q 90 12 90 16 L 90 26 Q 90 28 86 28 L 4 28 Q 0 28 0 26 Z" fill="#ff4757"/>')
    parts.append('<path d="M 26 4 L 32 4 L 32 10 L 22 10 Z" fill="#a5d8ff"/>')
    parts.append('<path d="M 36 4 L 52 4 L 54 10 L 36 10 Z" fill="#a5d8ff"/>')
    parts.append('<circle cx="88" cy="18" r="3" fill="#ffe66d"/>')
    for wx in (20, 68):
        parts.append(
            f'<g transform="translate({wx},28)">'
            f'<animateTransform attributeName="transform" type="rotate" values="0;360" '
            f'dur="0.5s" repeatCount="indefinite" additive="sum"/>'
            f'<circle r="8" fill="#111111"/><circle r="3.5" fill="#8b949e"/>'
            f'</g>'
        )
    parts.append('</g>')
    parts.append('</svg>')
    return "\n".join(parts)


def main():
    grid, max_col = fetch_levels()
    svg = build_svg(grid, max_col)
    with open(OUT_PATH, "w") as fh:
        fh.write(svg)
    total = sum(1 for v in grid.values() if v > 0)
    print(f"car-animation.svg written ({total} active days in full calendar)")


if __name__ == "__main__":
    main()
