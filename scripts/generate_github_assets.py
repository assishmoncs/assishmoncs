import datetime as dt
import json
import os
import re
import sys
import urllib.request
from collections import Counter, defaultdict

OWNER = os.environ.get("GITHUB_REPOSITORY", "assishmoncs/assishmoncs").split("/")[0]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

FONT_SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_MONO = "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg0": "#0d1117",
        "bg1": "#161b22",
        "card": "#0d1117",
        "border": "#30363d",
        "border_subtle": "#21262d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "blue": "#58a6ff",
        "blue_bg": "rgba(56,139,253,0.14)",
        "blue_stroke": "rgba(56,139,253,0.35)",
        "green": "#3fb950",
        "green_bg": "rgba(46,160,67,0.14)",
        "green_stroke": "rgba(46,160,67,0.38)",
        "purple": "#bc8cff",
        "amber": "#d29922",
        "coral": "#ff7b72",
        "coral_deep": "#f85149",
        "coral_bg": "rgba(248,81,73,0.14)",
        "coral_stroke": "rgba(248,81,73,0.35)",
        "track": "#21262d",
        "grid": "#21262d",
    },
    "light": {
        "bg0": "#ffffff",
        "bg1": "#f6f8fa",
        "card": "#ffffff",
        "border": "#d0d7de",
        "border_subtle": "#e5e9f0",
        "text": "#1f2328",
        "muted": "#59636e",
        "dim": "#6e7781",
        "blue": "#0969da",
        "blue_bg": "rgba(9,105,218,0.10)",
        "blue_stroke": "rgba(9,105,218,0.28)",
        "green": "#1a7f37",
        "green_bg": "rgba(26,127,55,0.10)",
        "green_stroke": "rgba(26,127,55,0.30)",
        "purple": "#8250df",
        "amber": "#9a6700",
        "coral": "#cf222e",
        "coral_deep": "#cf222e",
        "coral_bg": "rgba(207,34,46,0.10)",
        "coral_stroke": "rgba(207,34,46,0.28)",
        "track": "#eaeef2",
        "grid": "#eaeef2",
    },
}

LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "Python": "#3572A5",
    "CSS": "#563d7c",
    "TypeScript": "#3178c6",
    "Kotlin": "#A97BFF",
    "HTML": "#e34c26",
    "C": "#555555",
    "C++": "#f34b7d",
    "Go": "#00ADD8",
    "Java": "#b07219",
    "Shell": "#89e051",
    "Rust": "#dea584",
    "Swift": "#F05138",
    "PHP": "#4F5D95",
}


def esc(value):
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def gql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={**HEADERS, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        result = json.load(r)
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    return result["data"]


def generate_github_stats_card(total_contrib, commits, repos_count, stars, followers, mode="dark", width=490, height=195):
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="GitHub Overview Metrics">
  <defs>
    <linearGradient id="statsBg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" rx="16" fill="url(#statsBg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <circle cx="5" cy="7" r="4.5" fill="{t['blue']}"/>
    <text x="17" y="11" fill="{t['blue']}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1">GITHUB METRICS</text>
  </g>
  <g transform="translate(382, 18)">
    <rect width="84" height="22" rx="11" fill="{t['blue_bg']}" stroke="{t['blue_stroke']}" stroke-width="1"/>
    <text x="42" y="14.5" text-anchor="middle" fill="{t['blue']}" font-family="{FONT_MONO}" font-size="10" font-weight="600">OVERVIEW</text>
  </g>

  <!-- Tile 1: Total Contributions -->
  <g transform="translate(24, 54)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['blue']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Total Contributions</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="21" font-weight="700">{total_contrib:,}</text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['blue']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <polyline points="2 14 7 9 11 12 18 4"/>
      <polyline points="13 4 18 4 18 9"/>
    </g>
  </g>

  <!-- Tile 2: Total Commits -->
  <g transform="translate(252, 54)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['green']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Total Commits</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="21" font-weight="700">{commits:,}</text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['green']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <circle cx="10" cy="10" r="3.5"/>
      <line x1="2" y1="10" x2="6.5" y2="10"/>
      <line x1="13.5" y1="10" x2="18" y2="10"/>
    </g>
  </g>

  <!-- Tile 3: Public Repositories -->
  <g transform="translate(24, 122)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['purple']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Public Repositories</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="21" font-weight="700">{repos_count}</text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['purple']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <path d="M4 3.5A1.5 1.5 0 0 1 5.5 2H17v15H5.5A1.5 1.5 0 0 1 4 15.5z"/>
      <path d="M4 14.5A1.5 1.5 0 0 1 5.5 13H17"/>
    </g>
  </g>

  <!-- Tile 4: Stars & Followers -->
  <g transform="translate(252, 122)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['amber']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Stars &amp; Followers</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="19" font-weight="700">{stars} <tspan font-size="12" fill="{t['muted']}" font-weight="500">stars</tspan> · {followers} <tspan font-size="12" fill="{t['muted']}" font-weight="500">fol</tspan></text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['amber']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <polygon points="10 2 12.5 7 18 7.8 14 11.7 15 17.2 10 14.6 5 17.2 6 11.7 2 7.8 7.5 7 10 2"/>
    </g>
  </g>
</svg>'''


def generate_streak_card(current_streak, longest_streak, total_contrib, mode="dark", width=490, height=195):
    t = THEMES[mode]
    day_str = "Day" if current_streak == 1 else "Days"
    longest_day_str = "Day" if longest_streak == 1 else "Days"
    bar_fill = 0 if current_streak == 0 else min(178, max(16, int(178 * current_streak / max(1, longest_streak))))
    badge_text = "ACTIVE STREAK" if current_streak > 0 else "YEARLY PACE"
    badge_color = t["coral"] if current_streak > 0 else t["blue"]
    badge_bg = t["coral_bg"] if current_streak > 0 else t["blue_bg"]
    badge_stroke = t["coral_stroke"] if current_streak > 0 else t["blue_stroke"]
    sub_text = "Active daily streak" if current_streak > 0 else "Ready for next commit"
    sub_color = t["green"] if current_streak > 0 else t["muted"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Contribution Streak">
  <defs>
    <linearGradient id="streakBg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="fireGrad-{mode}" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="{t['coral_deep']}"/>
      <stop offset="100%" stop-color="{t['coral']}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" rx="16" fill="url(#streakBg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <circle cx="5" cy="7" r="4.5" fill="{t['coral']}"/>
    <text x="17" y="11" fill="{t['coral']}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1">CONTRIBUTION STREAK</text>
  </g>
  <g transform="translate(358, 18)">
    <rect width="108" height="22" rx="11" fill="{badge_bg}" stroke="{badge_stroke}" stroke-width="1"/>
    <text x="54" y="14.5" text-anchor="middle" fill="{badge_color}" font-family="{FONT_MONO}" font-size="10" font-weight="600">{badge_text}</text>
  </g>

  <!-- Left Main Card: Current Streak -->
  <g transform="translate(24, 54)">
    <rect width="214" height="126" rx="12" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="12" width="3.5" height="102" rx="1.75" fill="url(#fireGrad-{mode})"/>
    <text x="18" y="28" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.5">CURRENT STREAK</text>
    <text x="18" y="72" fill="{t['text']}" font-family="{FONT_SANS}" font-size="36" font-weight="800">{current_streak} <tspan font-size="18" font-weight="600" fill="{t['muted']}">{day_str}</tspan></text>
    <rect x="18" y="90" width="178" height="6" rx="3" fill="{t['track']}"/>
    <rect x="18" y="90" width="{bar_fill}" height="6" rx="3" fill="{t['coral']}"/>
    <circle cx="22" cy="111" r="3" fill="{sub_color}"/>
    <text x="31" y="114.5" fill="{sub_color}" font-family="{FONT_SANS}" font-size="11" font-weight="500">{sub_text}</text>
  </g>

  <!-- Right Top Card: Longest Streak -->
  <g transform="translate(252, 54)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['amber']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Longest Streak</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="20" font-weight="700">{longest_streak} {longest_day_str}</text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['amber']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <path d="M6 3h8v5a4 4 0 0 1-8 0V3z"/>
      <path d="M6 5H3v2a3 3 0 0 0 3 3"/>
      <path d="M14 5h3v2a3 3 0 0 1-3 3"/>
      <line x1="10" y1="12" x2="10" y2="16"/>
      <line x1="6.5" y1="16" x2="13.5" y2="16"/>
    </g>
  </g>

  <!-- Right Bottom Card: Past 365 Days -->
  <g transform="translate(252, 122)">
    <rect width="214" height="58" rx="11" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3.5" height="38" rx="1.75" fill="{t['green']}"/>
    <text x="16" y="23" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Past 365 Days Volume</text>
    <text x="16" y="47" fill="{t['text']}" font-family="{FONT_SANS}" font-size="20" font-weight="700">{total_contrib:,} <tspan font-size="12.5" font-weight="500" fill="{t['muted']}">contribs</tspan></text>
    <g transform="translate(178, 19)" fill="none" stroke="{t['green']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <polygon points="11 2 4 11 10 11 9 18 16 9 10 9 11 2"/>
    </g>
  </g>
</svg>'''


def generate_top_langs_card(top_langs, mode="dark", width=490, height=195):
    t = THEMES[mode]
    bar_width = 442
    bar_x = 24
    bar_y = 54
    bar_h = 9
    max_pct = max([pct for _, pct in top_langs] or [1.0])

    segments_svg = []
    current_x = bar_x
    for name, pct in top_langs:
        color = LANG_COLORS.get(name, t["blue"])
        seg_w = (pct / 100.0) * bar_width
        segments_svg.append(f'<rect x="{current_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{color}"/>')
        current_x += seg_w

    items_svg = []
    col1 = [top_langs[i] for i in range(len(top_langs)) if i % 2 == 0]
    col2 = [top_langs[i] for i in range(len(top_langs)) if i % 2 == 1]

    for col, start_x in [(col1, 24), (col2, 254)]:
        y_pos = 84
        for name, pct in col:
            color = LANG_COLORS.get(name, t["blue"])
            fill_w = min(62, max(6, int(62 * pct / max_pct)))
            items_svg.append(
                f'''    <g transform="translate({start_x}, {y_pos})">
      <circle cx="5" cy="6" r="4.5" fill="{color}"/>
      <text x="16" y="10" fill="{t['text']}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{esc(name)}</text>
      <rect x="104" y="3" width="62" height="6" rx="3" fill="{t['track']}"/>
      <rect x="104" y="3" width="{fill_w}" height="6" rx="3" fill="{color}"/>
      <text x="212" y="10" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11" font-weight="500">{pct:.1f}%</text>
    </g>'''
            )
            y_pos += 34

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Top Languages Breakdown">
  <defs>
    <linearGradient id="langsBg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <clipPath id="langBarClip-{mode}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_width}" height="{bar_h}" rx="4.5"/>
    </clipPath>
  </defs>
  <rect width="100%" height="100%" rx="16" fill="url(#langsBg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <circle cx="5" cy="7" r="4.5" fill="{t['blue']}"/>
    <text x="17" y="11" fill="{t['blue']}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1">TOP LANGUAGES</text>
  </g>
  <text x="466" y="34" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="500">BY REPO SIZE</text>

  <!-- Clipped Segmented Language Bar -->
  <rect x="{bar_x}" y="{bar_y}" width="{bar_width}" height="{bar_h}" rx="4.5" fill="{t['track']}"/>
  <g clip-path="url(#langBarClip-{mode})">
    {''.join(segments_svg)}
  </g>

  <!-- Language Grid -->
{chr(10).join(items_svg)}
</svg>'''


def _smooth_path(points):
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.1f} {points[0][1]:.1f}"
    d = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        cx = (x0 + x1) / 2.0
        d.append(f"C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}")
    return " ".join(d)


def generate_activity_card(weekly, total_contrib, commits, stars, followers, mode="dark", width=980, height=240):
    t = THEMES[mode]
    max_week = max([v for _, v in weekly] or [1])
    chart_x, chart_y, chart_w, chart_h = 34, 78, 912, 114
    n = max(1, len(weekly))
    step = chart_w / max(1, n - 1) if n > 1 else chart_w

    points = []
    bars_svg = []
    labels_svg = []
    peak_idx = 0
    peak_val = -1

    for i, (week, count) in enumerate(weekly):
        if count > peak_val:
            peak_val = count
            peak_idx = i
        px = chart_x + i * step
        ratio = (count / max_week) if max_week else 0.0
        py = chart_y + chart_h - (ratio * (chart_h - 10))
        points.append((px, py))

        bh = 3 if count == 0 else max(6.0, ratio * (chart_h - 10))
        bx = px - 5
        by = chart_y + chart_h - bh
        op = 0.16 if count == 0 else (0.20 + 0.35 * ratio)
        bars_svg.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="10" height="{bh:.1f}" rx="3" fill="{t["blue"]}" opacity="{op:.2f}"/>')

        if (i % 8 == 0 and (n - 1 - i) >= 5) or i == n - 1:
            anchor = "end" if i == n - 1 else "start"
            labels_svg.append(
                f'<text x="{px:.1f}" y="{chart_y + chart_h + 22}" text-anchor="{anchor}" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="10">{esc(week[5:7])}/{esc(week[8:])}</text>'
            )

    line_d = _smooth_path(points)
    area_d = f"{line_d} L {points[-1][0]:.1f} {chart_y + chart_h:.1f} L {points[0][0]:.1f} {chart_y + chart_h:.1f} Z" if points else ""
    peak_x, peak_y = points[peak_idx] if points else (chart_x, chart_y)
    peak_week_label = weekly[peak_idx][0][5:] if weekly else ""
    callout_x = min(width - 140, max(90, peak_x))

    grid_lines = []
    for frac in (0.0, 0.33, 0.66, 1.0):
        gy = chart_y + chart_h - frac * (chart_h - 10)
        grid_lines.append(f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="3 4"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Contribution Activity Graph">
  <defs>
    <linearGradient id="actBg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="areaFill-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{t['blue']}" stop-opacity="0.01"/>
    </linearGradient>
    <linearGradient id="lineStroke-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="60%" stop-color="{t['purple']}"/>
      <stop offset="100%" stop-color="{t['green']}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" rx="16" fill="url(#actBg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Header -->
  <g transform="translate(30, 24)">
    <circle cx="5" cy="7" r="4.5" fill="{t['blue']}"/>
    <text x="17" y="11" fill="{t['blue']}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1">CONTRIBUTION ACTIVITY</text>
    <text x="0" y="31" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="12">Weekly contribution velocity · Last 52 weeks</text>
  </g>

  <!-- Summary Pill -->
  <g transform="translate(556, 20)">
    <rect width="394" height="28" rx="14" fill="{t['card']}" stroke="{t['border_subtle']}" stroke-width="1"/>
    <text x="197" y="18" text-anchor="middle" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="11">{total_contrib:,} total · {commits:,} commits · {stars} stars · {followers} followers</text>
  </g>

  <!-- Gridlines -->
  {''.join(grid_lines)}

  <!-- Bar Underlay -->
  {''.join(bars_svg)}

  <!-- Smooth Area + Spline -->
  <path d="{area_d}" fill="url(#areaFill-{mode})"/>
  <path d="{line_d}" fill="none" stroke="url(#lineStroke-{mode})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Peak Highlight -->
  <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="5.5" fill="{t['bg0']}" stroke="{t['green']}" stroke-width="2.5"/>
  <g transform="translate({callout_x - 62:.1f}, {max(56, peak_y - 30):.1f})">
    <rect width="124" height="20" rx="10" fill="{t['green_bg']}" stroke="{t['green_stroke']}" stroke-width="1"/>
    <text x="62" y="13.5" text-anchor="middle" fill="{t['green']}" font-family="{FONT_MONO}" font-size="10" font-weight="600">PEAK · {peak_val} ({esc(peak_week_label)})</text>
  </g>

  <!-- X-Axis Labels -->
  {''.join(labels_svg)}
</svg>'''


def sync_readme_badges(total_contrib, repos_count, readme_path="README.md"):
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    rounded = (total_contrib // 50) * 50
    contrib_label = f"{rounded:,}%2B" if rounded > 0 else str(total_contrib)
    block = (
        "<!-- STATS-BADGES:START -->\n"
        f'  <img src="https://komarev.com/ghpvc/?username={OWNER}&label=Profile%20Views&color=58a6ff&style=flat-square" alt="Profile views" />\n'
        f'  <img src="https://img.shields.io/badge/Contributions-{contrib_label}-3fb950?style=flat-square&logo=github" alt="Contributions" />\n'
        f'  <img src="https://img.shields.io/badge/Public%20Repos-{repos_count}-a371f7?style=flat-square&logo=git" alt="Public Repos" />\n'
        f'  <img src="https://img.shields.io/badge/Status-Open%20for%20Opportunities-238636?style=flat-square" alt="Status" />\n'
        "  <!-- STATS-BADGES:END -->"
    )
    updated = re.sub(
        r"<!-- STATS-BADGES:START -->.*?<!-- STATS-BADGES:END -->",
        block,
        content,
        flags=re.DOTALL,
    )
    if updated != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated)


def write_all_cards(total_contrib, commits, repos_count, stars, followers, cur, longest, top_langs, weekly, out_dir="assets", readme_path="README.md"):
    os.makedirs(out_dir, exist_ok=True)
    for mode in ("dark", "light"):
        with open(os.path.join(out_dir, f"github-stats-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(generate_github_stats_card(total_contrib, commits, repos_count, stars, followers, mode=mode))
        with open(os.path.join(out_dir, f"streak-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(generate_streak_card(cur, longest, total_contrib, mode=mode))
        with open(os.path.join(out_dir, f"top-langs-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(generate_top_langs_card(top_langs, mode=mode))
        with open(os.path.join(out_dir, f"activity-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(generate_activity_card(weekly, total_contrib, commits, stars, followers, mode=mode))

    sync_readme_badges(total_contrib, repos_count, readme_path=readme_path)
    print(f"Generated dark & light assets: contributions={total_contrib}, commits={commits}, repos={repos_count}, stars={stars}, followers={followers}")


def main():
    if "--snapshot" in sys.argv:
        snap_path = sys.argv[sys.argv.index("--snapshot") + 1]
        with open(snap_path, "r", encoding="utf-8") as f:
            snap = json.load(f)
        write_all_cards(
            snap["total_contrib"],
            snap["commits"],
            snap["repos_count"],
            snap["stars"],
            snap["followers"],
            snap["current_streak"],
            snap["longest_streak"],
            [tuple(x) for x in snap["top_langs"]],
            [tuple(x) for x in snap["weekly"]],
            out_dir=snap.get("out_dir", "assets"),
            readme_path=snap.get("readme_path", "README.md"),
        )
        return

    if not TOKEN:
        print("No GITHUB_TOKEN provided, skipping live API fetch.")
        return

    query = '''query($login:String!) {
      user(login:$login) {
        followers { totalCount }
        repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false) {
          totalCount
          nodes {
            name
            stargazerCount
            languages(first:10, orderBy:{field:SIZE, direction:DESC}) {
              edges { size node { name } }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }'''

    data = gql(query, {"login": OWNER})["user"]
    repos = data["repositories"]["nodes"]
    calendar = [
        d
        for w in data["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]

    stars = sum(r["stargazerCount"] for r in repos)
    langs = Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            langs[edge["node"]["name"]] += edge["size"]
    total_bytes = sum(langs.values()) or 1
    top_langs = [(name, amount / total_bytes * 100) for name, amount in langs.most_common(6)]

    commits = data["contributionsCollection"]["totalCommitContributions"]
    total_contrib = data["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    followers = data["followers"]["totalCount"]
    repos_count = len(repos)

    # Streak calculation
    counts = {d["date"]: d["contributionCount"] for d in calendar}
    today = dt.date.today()
    cur = 0
    cursor = today
    while counts.get(cursor.isoformat(), 0) > 0:
        cur += 1
        cursor -= dt.timedelta(days=1)
    if cur == 0:
        cursor = today - dt.timedelta(days=1)
        while counts.get(cursor.isoformat(), 0) > 0:
            cur += 1
            cursor -= dt.timedelta(days=1)

    longest = 0
    run = 0
    for d in sorted(counts):
        if counts[d] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    last_year = sorted(calendar, key=lambda x: x["date"])[-365:]
    weeks = defaultdict(int)
    for day in last_year:
        d = dt.date.fromisoformat(day["date"])
        monday = d - dt.timedelta(days=d.weekday())
        weeks[monday.isoformat()] += day["contributionCount"]
    weekly = sorted(weeks.items())[-52:]

    write_all_cards(total_contrib, commits, repos_count, stars, followers, cur, longest, top_langs, weekly)


if __name__ == "__main__":
    main()
