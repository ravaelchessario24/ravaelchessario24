import datetime
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = "ravaelchessario24"
BIRTH_DATE = datetime.date(2004, 6, 24)
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif"


def calc_age_days_label() -> str:
    today_wib = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
    years = today_wib.year - BIRTH_DATE.year - (
        (today_wib.month, today_wib.day) < (BIRTH_DATE.month, BIRTH_DATE.day)
    )
    return f"{years * 365:,}".replace(",", ".") + " days"


def fetch_contributions(fallback: int = 174) -> int:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return fallback
    query = {
        "query": f'query {{ user(login: "{USERNAME}") {{ contributionsCollection {{ contributionCalendar {{ totalContributions }} }} }} }}'
    }
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(query).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "tommy-profile-updater",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return int(
                data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
            )
    except Exception:
        return fallback


GLYPHS = {
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    ",": ["..", "..", "..", "..", "..", ".#", ".#", "#."],
    ".": ["..", "..", "..", "..", "..", "##", "##"],
    "'": [".#", ".#", "#.", "..", "..", "..", ".."],
    "m": [".....", ".....", "##.##", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#..#.", "#...#", "#...#"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".####"],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "n": [".....", ".....", "#.###", "##..#", "#...#", "#...#", "#...#"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#..."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"],
    "t": [".#..", ".#..", "####", ".#..", ".#..", ".#..", "..##"],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "h": ["#....", "#....", "#.###", "##..#", "#...#", "#...#", "#...#"],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def layout_pixel_line(text: str, start_x: float, start_y: float, px: float):
    items = []
    cx = start_x
    for idx, ch in enumerate(text):
        grid = GLYPHS[ch]
        w_cols = len(grid[0])
        rects = []
        for ry, row in enumerate(grid):
            c = 0
            while c < w_cols:
                if row[c] == "#":
                    c0 = c
                    while c < w_cols and row[c] == "#":
                        c += 1
                    rects.append(
                        (
                            round(cx + c0 * px, 2),
                            round(start_y + ry * px, 2),
                            round((c - c0) * px, 2),
                            round(px, 2),
                        )
                    )
                else:
                    c += 1
        items.append({"ch": ch, "end_x": round(cx + (w_cols + 1) * px, 2), "rects": rects})
        cx += (w_cols + 1) * px
    return items


def build_two_beat_typing(ink: str, accent: str, sub_ink: str, caret_color: str):
    total = 15.0
    b1_l1, b1_l2 = "Ravael asked me to", "introduce him, so..."
    b2_l1, b2_l2 = "Hi, i'm Ravael", "a CleanFlow Founder"
    px_b1, px_b2_1, px_b2_2 = 1.9, 2.4, 1.85

    b1_items_1 = layout_pixel_line(b1_l1, 218, 126, px_b1)
    b1_items_2 = layout_pixel_line(b1_l2, 218, 155, px_b1)
    b2_items_1 = layout_pixel_line(b2_l1, 218, 122, px_b2_1)
    b2_items_2 = layout_pixel_line(b2_l2, 218, 157, px_b2_2)

    all_events, css_rules, svg_groups = [(0.0, 218, 126, round(7 * px_b1, 2))], [], []

    def add_char(cls: str, item, fill: str, start_t: float, end_t: float, reduced_visible: bool):
        sp = round((start_t / total) * 100, 3)
        ep = round((end_t / total) * 100, 3)
        css_rules.append(
            f"@keyframes {cls}-k {{ 0%, {max(0, round(sp - 0.04, 3))}% {{ opacity: 0; }} {sp}%, {ep}% {{ opacity: 1; }} {min(100, round(ep + 0.15, 3))}%, 100% {{ opacity: 0; }} }}"
        )
        css_rules.append(f".{cls} {{ animation: {cls}-k {total}s linear infinite; }}")
        rect_tags = "".join(
            f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{fill}" />'
            for rx, ry, rw, rh in item["rects"]
        )
        r_cls = "tchar-final" if reduced_visible else "tchar-intro"
        svg_groups.append(f'<g class="{r_cls} {cls}">{rect_tags}</g>')

    # Beat 1: "Ravael asked me to / introduce him, so..." -> calm 1.8s hold -> 0.65s empty-bubble pause
    t0, step_b1, b1_clear_t = 0.25, 0.068, 4.75
    for i, item in enumerate(b1_items_1):
        at = t0 + i * step_b1
        if item["rects"]:
            add_char(f"b1a-{i}", item, accent if i < len("Ravael") else ink, at, b1_clear_t, False)
        all_events.append((at, item["end_x"], 126, round(7 * px_b1, 2)))

    t_b1_l2 = t0 + len(b1_items_1) * step_b1 + 0.14
    all_events.append((t_b1_l2 - 0.03, 218, 155, round(7 * px_b1, 2)))
    for i, item in enumerate(b1_items_2):
        at = t_b1_l2 + i * step_b1
        if item["rects"]:
            add_char(f"b1b-{i}", item, sub_ink, at, b1_clear_t, False)
        all_events.append((at, item["end_x"], 155, round(7 * px_b1, 2)))

    # Beat 2: starts after a clear pause (5.40s) -> "Hi, i'm Ravael" -> 0.95s pause -> "a CleanFlow Founder"
    t_b2_l1, step_b2_1, b2_clear_t = 5.40, 0.085, 14.55
    all_events.append((b1_clear_t + 0.05, 218, 122, round(7 * px_b2_1, 2)))
    ravael_idx = b2_l1.index("Ravael")
    for i, item in enumerate(b2_items_1):
        at = t_b2_l1 + i * step_b2_1
        if item["rects"]:
            add_char(f"b2a-{i}", item, accent if i >= ravael_idx else ink, at, b2_clear_t, True)
        all_events.append((at, item["end_x"], 122, round(7 * px_b2_1, 2)))

    t_b2_l2, step_b2_2 = t_b2_l1 + len(b2_items_1) * step_b2_1 + 0.95, 0.082
    all_events.append((t_b2_l2 - 0.04, 218, 157, round(7 * px_b2_2, 2)))
    cf_start, cf_end = b2_l2.index("CleanFlow"), b2_l2.index("CleanFlow") + len("CleanFlow")
    for i, item in enumerate(b2_items_2):
        at = t_b2_l2 + i * step_b2_2
        if item["rects"]:
            add_char(f"b2b-{i}", item, ink if cf_start <= i < cf_end else sub_ink, at, b2_clear_t, True)
        all_events.append((at, item["end_x"], 157, round(7 * px_b2_2, 2)))

    caret_kf = [
        f"{round((t_ev / total) * 100, 3)}% {{ transform: translate({cx}px, {cy}px) scaleY({round(ch / 14.0, 3)}); }}"
        for t_ev, cx, cy, ch in all_events
    ]
    last = all_events[-1]
    caret_kf.append(
        f"{round((b2_clear_t / total) * 100, 3)}% {{ transform: translate({last[1]}px, {last[2]}px) scaleY({round(last[3] / 14.0, 3)}); }}"
    )
    caret_kf.append(
        f"97.5%, 100% {{ transform: translate(218px, 126px) scaleY({round((7 * px_b1) / 14.0, 3)}); }}"
    )
    css_rules.append(f"@keyframes caret-move {{ {' '.join(caret_kf)} }}")
    css_rules.append("@keyframes caret-blink { 0%, 48% { opacity: 1; } 50%, 98% { opacity: 0; } 100% { opacity: 1; } }")
    css_rules.append(f".caret-pos {{ animation: caret-move {total}s steps(1) infinite; }}")
    css_rules.append(".caret-block { animation: caret-blink 0.85s steps(1) infinite; }")

    caret_svg = f'<g class="caret-pos"><rect class="caret-block" x="0" y="0" width="5.5" height="14" fill="{caret_color}" /></g>'
    return "\n    ".join(css_rules), "\n      ".join(svg_groups) + "\n      " + caret_svg


def render_svg(mode: str, contributions: int, age_label: str) -> str:
    is_dark = mode == "dark"
    card_bg = "#161B22" if is_dark else "#F5F5F7"
    card_border = "#30363D" if is_dark else "rgba(0,0,0,0.06)"
    ink = "#F5F5F7" if is_dark else "#1D1D1F"
    muted = "#8B949E" if is_dark else "#6E6E73"
    subtle = "#6E7681" if is_dark else "#86868B"
    hairline = "rgba(255,255,255,0.07)" if is_dark else "rgba(0,0,0,0.06)"
    accent = "#F59E0B" if is_dark else "#D96B27"
    bubble_bg = "#1C2433" if is_dark else "#FFFFFF"
    bubble_stroke = "rgba(255,255,255,0.14)" if is_dark else "rgba(0,0,0,0.06)"
    bubble_sub = "#9DA8B8" if is_dark else "#52525B"
    pill_off = "#262C36" if is_dark else "#DFDFE4"
    meadow_top = "#1D3B2B" if is_dark else "#88CA7A"
    meadow_base = "#152E21" if is_dark else "#6BB45E"
    tuft_a = "#29523B" if is_dark else "#60A653"
    tuft_b = "#326147" if is_dark else "#9BD88D"
    shadow_col = "rgba(0,0,0,0.34)" if is_dark else "rgba(26,56,24,0.20)"
    hab_stroke = "rgba(255,255,255,0.09)" if is_dark else "rgba(0,0,0,0.06)"

    typing_css, typing_svg = build_two_beat_typing(ink, accent, bubble_sub, accent)
    sky_defs = (
        '<linearGradient id="sky-grad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0B1324" /><stop offset="58%" stop-color="#14233C" /><stop offset="100%" stop-color="#1E314E" /></linearGradient><filter id="bubble-shadow" x="-15%" y="-15%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000000" flood-opacity="0.34" /></filter>'
        if is_dark
        else '<linearGradient id="sky-grad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#BFDFFF" /><stop offset="56%" stop-color="#E4F2FF" /><stop offset="100%" stop-color="#F6FAFF" /></linearGradient><filter id="bubble-shadow" x="-15%" y="-15%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#0F172A" flood-opacity="0.09" /></filter>'
    )
    sky_elements = (
        '<g transform="translate(64, 72)"><circle cx="10" cy="10" r="9" fill="#FDE68A" opacity="0.92" /><circle cx="14" cy="8" r="7.5" fill="#101B30" /></g><g class="star-a" shape-rendering="crispEdges"><rect x="116" y="76" width="2.5" height="2.5" fill="#FEF08A" /><rect x="172" y="92" width="2" height="2" fill="#E2E8F0" /><rect x="330" y="68" width="2.5" height="2.5" fill="#FEF08A" /><rect x="444" y="98" width="2" height="2" fill="#E2E8F0" /><rect x="136" y="128" width="2" height="2" fill="#CBD5E1" /></g><g class="star-b" shape-rendering="crispEdges"><rect x="96" y="114" width="2" height="2" fill="#E2E8F0" /><rect x="218" y="66" width="2" height="2" fill="#FEF08A" /><rect x="412" y="72" width="2.5" height="2.5" fill="#E2E8F0" /><rect x="448" y="156" width="2" height="2" fill="#FEF08A" /></g>'
        if is_dark
        else '<g class="cloud-1" opacity="0.88"><rect x="52" y="74" width="54" height="14" rx="7" fill="#FFFFFF" /><rect x="64" y="66" width="28" height="12" rx="6" fill="#FFFFFF" /></g><g class="cloud-2" opacity="0.72"><rect x="366" y="66" width="64" height="14" rx="7" fill="#FFFFFF" /><rect x="380" y="59" width="32" height="11" rx="5.5" fill="#FFFFFF" /></g><g opacity="0.52"><rect x="148" y="102" width="38" height="10" rx="5" fill="#FFFFFF" /></g>'
    )
    energy_colors = ["#C85A1E", "#D26422", "#DC6E27", "#E5792C", "#EC8532", "#F29238", "#F6A041", "#F8AE4A", "#FABC55"]
    energy_svg = "\n    ".join(
        f'<rect{" class=\"energy-tip\"" if i == 8 else ""} x="{602 + i * 21}" y="203" width="16" height="9" rx="4.5" fill="{energy_colors[i] if i < 9 else pill_off}" />'
        for i in range(10)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 326" width="840" height="326" role="img" aria-label="This is Tommy, my cat. Ravael asked me to introduce him, so... Hi, i'm Ravael a CleanFlow Founder">
  <defs>{sky_defs}<clipPath id="habitat-clip"><rect x="26" y="48" width="446" height="252" rx="18" /></clipPath></defs>
  <style>
    .t {{ font-family: {FONT}; }}
    .head-name {{ font-size: 13px; font-weight: 600; fill: {ink}; letter-spacing: -0.01em; }}
    .k {{ font-size: 12.5px; font-weight: 400; fill: {muted}; }}
    .v {{ font-size: 13.5px; font-weight: 500; fill: {ink}; font-variant-numeric: tabular-nums; }}
    .note {{ font-size: 12.5px; font-weight: 400; fill: {subtle}; }}
    @keyframes tail-a {{ 0%, 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes tail-b {{ 0%, 49.9% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
    @keyframes eyes-open {{ 0%, 42%, 45%, 62%, 91%, 100% {{ opacity: 1; }} 42.5%, 44.5%, 62.5%, 90.5% {{ opacity: 0; }} }}
    @keyframes eyes-blink {{ 0%, 42%, 45%, 100% {{ opacity: 0; }} 42.5%, 44.5% {{ opacity: 1; }} }}
    @keyframes eyes-happy {{ 0%, 62%, 91%, 100% {{ opacity: 0; }} 62.5%, 90.5% {{ opacity: 1; }} }}
    @keyframes ear-twitch {{ 0%, 72%, 77%, 100% {{ transform: translateY(0px); }} 74% {{ transform: translateY(-0.7px); }} }}
    @keyframes sparkle-pop {{ 0%, 62%, 91%, 100% {{ opacity: 0; transform: translateY(1px); }} 64%, 89% {{ opacity: 1; transform: translateY(-1px); }} }}
    @keyframes cloud-drift {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(10px); }} }}
    @keyframes star-twinkle {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes dot-pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
    .tail-up {{ animation: tail-a 1.8s steps(1) infinite; }}
    .tail-down {{ animation: tail-b 1.8s steps(1) infinite; }}
    .e-open {{ animation: eyes-open 15.0s steps(1) infinite; }}
    .e-blink {{ animation: eyes-blink 15.0s steps(1) infinite; }}
    .e-happy {{ animation: eyes-happy 15.0s steps(1) infinite; }}
    .ear-r {{ animation: ear-twitch 5.4s ease-in-out infinite; }}
    .sparkle {{ animation: sparkle-pop 15.0s ease-in-out infinite; }}
    .cloud-1 {{ animation: cloud-drift 11s ease-in-out infinite; }}
    .cloud-2 {{ animation: cloud-drift 14s ease-in-out reverse infinite; }}
    .star-a {{ animation: star-twinkle 3.8s ease-in-out infinite; }}
    .star-b {{ animation: star-twinkle 4.8s ease-in-out 1.6s infinite; }}
    .energy-tip {{ animation: dot-pulse 2.6s ease-in-out infinite; }}
    {typing_css}
    @media (prefers-reduced-motion: reduce) {{
      .tail-up, .tail-down, .e-open, .e-blink, .e-happy, .ear-r, .sparkle, .cloud-1, .cloud-2, .star-a, .star-b, .energy-tip, .tchar-intro, .tchar-final, .caret-pos, .caret-block {{ animation: none !important; }}
      .tail-down, .e-blink, .e-happy, .sparkle, .caret-pos, .tchar-intro {{ opacity: 0 !important; }}
      .tail-up, .e-open, .tchar-final {{ opacity: 1 !important; }}
    }}
  </style>
  <rect x="0.75" y="0.75" width="838.5" height="324.5" rx="26" fill="{card_bg}" stroke="{card_border}" stroke-width="1.2" />
  <text x="28" y="31.5" class="t head-name">This is Tommy, my cat.</text>
  <g clip-path="url(#habitat-clip)">
    <rect x="26" y="48" width="446" height="252" fill="url(#sky-grad)" />
    {sky_elements}
    <rect x="26" y="252" width="446" height="48" fill="{meadow_top}" />
    <rect x="26" y="268" width="446" height="32" fill="{meadow_base}" />
    <g shape-rendering="crispEdges"><rect x="46" y="248" width="4" height="4" fill="{tuft_a}" /><rect x="52" y="246" width="4" height="6" fill="{tuft_b}" /><rect x="196" y="248" width="4" height="4" fill="{tuft_b}" /><rect x="202" y="247" width="4" height="5" fill="{tuft_a}" /><rect x="318" y="248" width="4" height="4" fill="{tuft_a}" /><rect x="324" y="246" width="4" height="6" fill="{tuft_b}" /><rect x="424" y="248" width="4" height="4" fill="{tuft_b}" /><rect x="430" y="247" width="4" height="5" fill="{tuft_a}" /></g>
    <ellipse cx="116" cy="264" rx="44" ry="6" fill="{shadow_col}" />
    <g transform="translate(56, 160) scale(5.4)" shape-rendering="crispEdges"><g class="tail-up"><rect x="16" y="14" width="3" height="2" fill="#f2a65a" /><rect x="18" y="11" width="2" height="3" fill="#d98334" /><rect x="19" y="9" width="2" height="2" fill="#f2a65a" /><rect x="19" y="8" width="2" height="1" fill="#3a2a1f" /><rect x="21" y="9" width="1" height="3" fill="#3a2a1f" /><rect x="17" y="16" width="3" height="1" fill="#3a2a1f" /></g><g class="tail-down"><rect x="16" y="15" width="4" height="2" fill="#f2a65a" /><rect x="19" y="13" width="2" height="2" fill="#d98334" /><rect x="20" y="12" width="1" height="2" fill="#3a2a1f" /><rect x="16" y="17" width="4" height="1" fill="#3a2a1f" /></g><rect x="2" y="0" width="3" height="2" fill="#3a2a1f" /><rect x="2" y="2" width="1" height="2" fill="#3a2a1f" /><rect x="3" y="2" width="2" height="2" fill="#f4a6b8" /><rect x="5" y="2" width="1" height="2" fill="#3a2a1f" /><g class="ear-r"><rect x="14" y="0" width="3" height="2" fill="#3a2a1f" /><rect x="13" y="2" width="1" height="2" fill="#3a2a1f" /><rect x="14" y="2" width="2" height="2" fill="#f4a6b8" /><rect x="16" y="2" width="1" height="2" fill="#3a2a1f" /></g><rect x="2" y="4" width="1" height="6" fill="#3a2a1f" /><rect x="3" y="4" width="13" height="6" fill="#f2a65a" /><rect x="6" y="4" width="7" height="1" fill="#3a2a1f" /><rect x="16" y="4" width="1" height="6" fill="#3a2a1f" /><rect x="6" y="5" width="1" height="2" fill="#d98334" /><rect x="7" y="5" width="5" height="5" fill="#fffaf2" /><rect x="12" y="5" width="1" height="2" fill="#d98334" /><g class="e-open"><rect x="4" y="7" width="3" height="2" fill="#e9a23b" /><rect x="5" y="7" width="1" height="2" fill="#3a2a1f" /><rect x="11" y="7" width="3" height="2" fill="#e9a23b" /><rect x="12" y="7" width="1" height="2" fill="#3a2a1f" /><rect x="4" y="9" width="3" height="1" fill="#fbe1c7" /><rect x="11" y="9" width="3" height="1" fill="#fbe1c7" /></g><g class="e-blink"><rect x="4" y="7" width="3" height="1" fill="#f2a65a" /><rect x="4" y="8" width="3" height="1" fill="#3a2a1f" /><rect x="11" y="7" width="3" height="1" fill="#f2a65a" /><rect x="11" y="8" width="3" height="1" fill="#3a2a1f" /><rect x="4" y="9" width="3" height="1" fill="#fbe1c7" /><rect x="11" y="9" width="3" height="1" fill="#fbe1c7" /></g><g class="e-happy"><rect x="4" y="7" width="3" height="2" fill="#f2a65a" /><rect x="5" y="7" width="1" height="1" fill="#3a2a1f" /><rect x="4" y="8" width="1" height="1" fill="#3a2a1f" /><rect x="6" y="8" width="1" height="1" fill="#3a2a1f" /><rect x="11" y="7" width="3" height="2" fill="#f2a65a" /><rect x="12" y="7" width="1" height="1" fill="#3a2a1f" /><rect x="11" y="8" width="1" height="1" fill="#3a2a1f" /><rect x="13" y="8" width="1" height="1" fill="#3a2a1f" /><rect x="4" y="9" width="3" height="1" fill="#fda4af" /><rect x="11" y="9" width="3" height="1" fill="#fda4af" /></g><rect x="8" y="9" width="3" height="1" fill="#f4a6b8" /><rect x="3" y="10" width="13" height="1" fill="#3a2a1f" /><rect x="4" y="11" width="1" height="7" fill="#3a2a1f" /><rect x="5" y="11" width="10" height="7" fill="#f2a65a" /><rect x="15" y="11" width="1" height="7" fill="#3a2a1f" /><rect x="5" y="13" width="2" height="1" fill="#d98334" /><rect x="5" y="15" width="2" height="1" fill="#d98334" /><rect x="13" y="13" width="2" height="1" fill="#d98334" /><rect x="13" y="15" width="2" height="1" fill="#d98334" /><rect x="7" y="11" width="6" height="5" fill="#fffaf2" /><rect x="6" y="17" width="3" height="2" fill="#fffaf2" /><rect x="10" y="17" width="3" height="2" fill="#fffaf2" /><rect x="5" y="18" width="10" height="1" fill="#3a2a1f" /><rect x="9" y="17" width="1" height="2" fill="#3a2a1f" /><g class="sparkle"><rect x="20" y="2" width="1" height="3" fill="#f59e0b" /><rect x="19" y="3" width="3" height="1" fill="#f59e0b" /><rect x="20" y="3" width="1" height="1" fill="#fef08a" /></g></g>
    <g filter="url(#bubble-shadow)">
      <path d="M214 96 H436 A16 16 0 0 1 452 112 V184 A16 16 0 0 1 436 200 H214 A16 16 0 0 1 198 184 V174 L183 181 L198 159 V112 A16 16 0 0 1 214 96 Z" fill="{bubble_bg}" stroke="{bubble_stroke}" stroke-width="1.2" />
      <g shape-rendering="crispEdges">{typing_svg}</g>
    </g>
  </g>
  <rect x="26.5" y="48.5" width="445" height="251" rx="18" fill="none" stroke="{hab_stroke}" stroke-width="1" />
  <g>
    <text x="502" y="74" class="t k">mood</text><text x="602" y="74" class="t v">happy</text><line x1="502" y1="88" x2="812" y2="88" stroke="{hairline}" stroke-width="1" />
    <text x="502" y="110" class="t k">activity</text><text x="602" y="110" class="t v">{contributions} contributions</text><line x1="502" y1="124" x2="812" y2="124" stroke="{hairline}" stroke-width="1" />
    <text x="502" y="146" class="t k">age</text><text x="602" y="146" class="t v">{age_label}</text><line x1="502" y1="160" x2="812" y2="160" stroke="{hairline}" stroke-width="1" />
    <text x="502" y="182" class="t k">hobby</text><text x="602" y="182" class="t v">padel &amp; biking</text><line x1="502" y1="196" x2="812" y2="196" stroke="{hairline}" stroke-width="1" />
    <text x="502" y="212" class="t k">energy</text>{energy_svg}
    <text x="502" y="272" class="t note">keeps watch over my commits.</text><text x="502" y="292" class="t note">naps whenever the repo goes quiet.</text>
  </g>
</svg>
"""


def main():
    age_label = calc_age_days_label()
    contribs = fetch_contributions(174)
    for m in ("light", "dark"):
        (ASSETS / f"tommy-card-{m}.svg").write_text(render_svg(m, contribs, age_label), encoding="utf-8")
    print(f"Updated Tommy SVGs: {contribs} contributions, age {age_label}")


if __name__ == "__main__":
    main()
