#!/usr/bin/env python3
"""Render TunerStudio-style SVG heatmap and curve previews from a Speeduino .msq file."""

import math
import os
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MSQ_PATH = ROOT / "1990_Miata_1.6_SpeedyEFI_Drivable_Basemap.msq"
DOCS_DIR = ROOT / "docs"
NS = {"m": "http://www.msefi.com/:msq"}


def parse_msq(path: Path):
    root = ET.parse(path).getroot()
    constants = {}
    for c in root.findall(".//m:constant", NS):
        name = c.attrib["name"]
        constants[name] = (c.text or "").strip()
    return constants


def get_1d(constants, name):
    return [float(x) for x in constants[name].split()]


def get_2d(constants, name, rows=16, cols=16):
    vals = [float(x) for x in constants[name].split()]
    assert len(vals) == rows * cols, f"{name}: expected {rows*cols}, got {len(vals)}"
    return [vals[r * cols : (r + 1) * cols] for r in range(rows)]


def lerp(a, b, t):
    return a + (b - a) * t


def interp_color(stops, t):
    """stops: list of (pos, (r, g, b)) sorted by pos in [0, 1]."""
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        if t <= p1:
            u = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
            r = int(round(lerp(c0[0], c1[0], u)))
            g = int(round(lerp(c0[1], c1[1], u)))
            b = int(round(lerp(c0[2], c1[2], u)))
            return r, g, b
    return stops[-1][1]


def text_color_for_bg(r, g, b):
    # Relative luminance for crisp legibility
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    return "#0d1117" if lum > 0.56 else "#f8fafc"


def rgb_hex(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"


def render_heatmap_svg(
    title,
    subtitle,
    x_bins,
    y_bins,
    grid,
    stops,
    fmt="{:.0f}",
    x_label="Engine Speed (RPM)",
    y_label="Manifold Pressure (kPa)",
    unit="",
    vmin=None,
    vmax=None,
):
    rows = len(y_bins)
    cols = len(x_bins)
    flat = [v for row in grid for v in row]
    lo = min(flat) if vmin is None else vmin
    hi = max(flat) if vmax is None else vmax

    cell_w = 50
    cell_h = 30
    pad_left = 88
    pad_right = 92
    pad_top = 74
    pad_bottom = 66

    grid_w = cols * cell_w
    grid_h = rows * cell_h
    width = pad_left + grid_w + pad_right
    height = pad_top + grid_h + pad_bottom

    font = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    sans = "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif"

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="#0f141d" stroke="#263143" stroke-width="1.5"/>',
        f'  <text x="{pad_left}" y="31" fill="#f1f5f9" font-family="{sans}" font-size="18" font-weight="700">{title}</text>',
        f'  <text x="{pad_left}" y="52" fill="#94a3b8" font-family="{sans}" font-size="12">{subtitle}</text>',
    ]

    # Cells: row 0 = lowest kPa at bottom (TunerStudio orientation)
    for r in range(rows):
        y = pad_top + (rows - 1 - r) * cell_h
        # Y-axis bin label
        out.append(
            f'  <text x="{pad_left - 10}" y="{y + cell_h / 2 + 4:.1f}" text-anchor="end" '
            f'fill="#cbd5e1" font-family="{font}" font-size="11.5" font-weight="600">{int(round(y_bins[r]))}</text>'
        )
        for c in range(cols):
            x = pad_left + c * cell_w
            val = grid[r][c]
            t = 0.5 if hi == lo else (val - lo) / (hi - lo)
            cr, cg, cb = interp_color(stops, t)
            bg = rgb_hex(cr, cg, cb)
            fg = text_color_for_bg(cr, cg, cb)
            out.append(
                f'  <rect x="{x + 1}" y="{y + 1}" width="{cell_w - 2}" height="{cell_h - 2}" '
                f'rx="3" fill="{bg}" stroke="#0f141d" stroke-width="0.5"/>'
            )
            out.append(
                f'  <text x="{x + cell_w / 2:.1f}" y="{y + cell_h / 2 + 4:.1f}" text-anchor="middle" '
                f'fill="{fg}" font-family="{font}" font-size="11.5" font-weight="700">{fmt.format(val)}</text>'
            )

    # X-axis bin labels
    for c in range(cols):
        x = pad_left + c * cell_w + cell_w / 2
        y = pad_top + grid_h + 20
        out.append(
            f'  <text x="{x:.1f}" y="{y}" text-anchor="middle" '
            f'fill="#cbd5e1" font-family="{font}" font-size="11" font-weight="600">{int(round(x_bins[c]))}</text>'
        )

    # Axis titles
    out.append(
        f'  <text x="{pad_left + grid_w / 2:.1f}" y="{height - 16}" text-anchor="middle" '
        f'fill="#94a3b8" font-family="{sans}" font-size="12.5" font-weight="600">{x_label}</text>'
    )
    cy = pad_top + grid_h / 2
    out.append(
        f'  <text x="24" y="{cy:.1f}" text-anchor="middle" transform="rotate(-90 24 {cy:.1f})" '
        f'fill="#94a3b8" font-family="{sans}" font-size="12.5" font-weight="600">{y_label}</text>'
    )

    # Colorbar on the right
    bar_x = pad_left + grid_w + 22
    bar_w = 16
    bar_h = grid_h
    steps = 48
    step_h = bar_h / steps
    for i in range(steps):
        t = 1.0 - (i / (steps - 1))
        cr, cg, cb = interp_color(stops, t)
        by = pad_top + i * step_h
        out.append(
            f'  <rect x="{bar_x}" y="{by:.2f}" width="{bar_w}" height="{step_h + 0.8:.2f}" fill="{rgb_hex(cr, cg, cb)}"/>'
        )
    out.append(
        f'  <rect x="{bar_x}" y="{pad_top}" width="{bar_w}" height="{bar_h}" rx="3" fill="none" stroke="#334155" stroke-width="1"/>'
    )
    for frac in [1.0, 0.75, 0.5, 0.25, 0.0]:
        val = lo + frac * (hi - lo)
        ty = pad_top + (1.0 - frac) * bar_h + 4
        out.append(
            f'  <text x="{bar_x + bar_w + 7}" y="{ty:.1f}" fill="#cbd5e1" font-family="{font}" font-size="10.5">{fmt.format(val)}{unit}</text>'
        )

    out.append("</svg>")
    return "\n".join(out) + "\n"


def render_curves_svg(constants):
    width, height = 1040, 982
    font = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    sans = "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif"

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="#0f141d" stroke="#263143" stroke-width="1.5"/>',
        f'  <text x="28" y="34" fill="#f1f5f9" font-family="{sans}" font-size="18" font-weight="700">Idle, Enrichment, Boost &amp; Spark Retard Curves</text>',
        f'  <text x="28" y="54" fill="#94a3b8" font-family="{sans}" font-size="12">1990 Miata 1.6L NA6 FFS Supercharged SpeedyEFI (speeduino 202501) — Flow Force 380cc + DW200 + FFS eCool 5th-Inj Card</text>',
    ]

    def draw_panel(px, py, pw, ph, title, x_label, y_label, x_range, y_range, series, x_ticks, y_ticks):
        out.append(f'  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="#151c28" stroke="#253042" stroke-width="1"/>')
        out.append(f'  <text x="{px + 14}" y="{py + 22}" fill="#f1f5f9" font-family="{sans}" font-size="13.5" font-weight="700">{title}</text>')

        ml, mr, mt, mb = 56, 22, 38, 42
        gx, gy = px + ml, py + mt
        gw, gh = pw - ml - mr, ph - mt - mb
        xmin, xmax = x_range
        ymin, ymax = y_range

        def sx(v):
            return gx + (v - xmin) / (xmax - xmin) * gw

        def sy(v):
            return gy + gh - (v - ymin) / (ymax - ymin) * gh

        # Gridlines & ticks
        for yt in y_ticks:
            yy = sy(yt)
            out.append(f'  <line x1="{gx}" y1="{yy:.1f}" x2="{gx + gw}" y2="{yy:.1f}" stroke="#243044" stroke-width="1" stroke-dasharray="3,3"/>')
            out.append(f'  <text x="{gx - 7}" y="{yy + 3.5:.1f}" text-anchor="end" fill="#94a3b8" font-family="{font}" font-size="10">{yt:g}</text>')

        for xt in x_ticks:
            xx = sx(xt)
            out.append(f'  <line x1="{xx:.1f}" y1="{gy}" x2="{xx:.1f}" y2="{gy + gh}" stroke="#243044" stroke-width="1" stroke-dasharray="3,3"/>')
            out.append(f'  <text x="{xx:.1f}" y="{gy + gh + 15}" text-anchor="middle" fill="#94a3b8" font-family="{font}" font-size="10">{xt:g}</text>')

        # Zero line if inside y_range
        if ymin < 0 < ymax:
            y0 = sy(0)
            out.append(f'  <line x1="{gx}" y1="{y0:.1f}" x2="{gx + gw}" y2="{y0:.1f}" stroke="#475569" stroke-width="1.2"/>')

        # Plot border
        out.append(f'  <rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="none" stroke="#334155" stroke-width="1"/>')

        # Axis labels
        out.append(f'  <text x="{gx + gw / 2:.1f}" y="{py + ph - 8}" text-anchor="middle" fill="#94a3b8" font-family="{sans}" font-size="10.5">{x_label}</text>')
        yc = gy + gh / 2
        out.append(f'  <text x="{px + 15}" y="{yc:.1f}" text-anchor="middle" transform="rotate(-90 {px + 15} {yc:.1f})" fill="#94a3b8" font-family="{sans}" font-size="10.5">{y_label}</text>')

        # Series lines, points, labels, legend
        lx = px + pw - 16
        for idx, s in enumerate(series):
            xs, ys, color, label, dashed = s["x"], s["y"], s["color"], s["label"], s.get("dashed", False)
            pts = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(xs, ys))
            dash_attr = ' stroke-dasharray="6,4"' if dashed else ""
            out.append(f'  <polyline fill="none" stroke="{color}" stroke-width="2.5"{dash_attr} points="{pts}"/>')
            last_lx, last_ly = -999.0, -999.0
            for i, (x, y) in enumerate(zip(xs, ys)):
                cx, cy = sx(x), sy(y)
                out.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{color}" stroke="#0f141d" stroke-width="1"/>')
                if s.get("annotate", True):
                    dy = 14 if s.get("label_below") else -9
                    if abs(cx - last_lx) < 26 and abs((cy + dy) - last_ly) < 13:
                        dy = -9 if dy > 0 else 14
                    out.append(f'  <text x="{cx:.1f}" y="{cy + dy:.1f}" text-anchor="middle" fill="{color}" font-family="{font}" font-size="9.5" font-weight="600">{y:g}</text>')
                    last_lx, last_ly = cx, cy + dy

            # Legend top-right inside panel header
            ly = py + 20 + idx * 14
            if len(series) > 1:
                ly = gy + 14 + idx * 15
                out.append(f'  <line x1="{lx - 118}" y1="{ly - 3}" x2="{lx - 102}" y2="{ly - 3}" stroke="{color}" stroke-width="2.5"{dash_attr}/>')
                out.append(f'  <text x="{lx - 97}" y="{ly}" fill="#cbd5e1" font-family="{sans}" font-size="10">{label}</text>')

    # Panel 1: IACV Warmup & Cranking Duty
    draw_panel(
        24, 72, 486, 282,
        "PWM IACV Duty (160 Hz, Thermowax Bypassed)",
        "Coolant Temperature (°C)", "Valve Duty (%)",
        (-25, 105), (20, 85),
        [
            {"x": get_1d(constants, "iacBins"), "y": get_1d(constants, "iacOLPWMVal"), "color": "#38bdf8", "label": "Warmup (Open Loop)", "label_below": True},
            {"x": get_1d(constants, "iacCrankBins"), "y": get_1d(constants, "iacCrankDuty"), "color": "#f97316", "label": "Cranking (4s taper)", "dashed": True},
        ],
        [-20, 0, 20, 40, 60, 80, 100],
        [20, 35, 50, 65, 80],
    )

    # Panel 2: Idle Advance vs CLIdleDelta (Target - RPM)
    draw_panel(
        530, 72, 486, 282,
        "Idle Advance (Added to Base 12° Spark)",
        "CLIdleDelta = Target RPM − Actual RPM", "Timing Adder (°)",
        (-240, 240), (-5, 8),
        [
            {"x": get_1d(constants, "idleAdvBins"), "y": get_1d(constants, "idleAdvValues"), "color": "#a78bfa", "label": "Idle Advance"},
        ],
        [-200, -100, -50, 0, 50, 100, 200],
        [-4, -2, 0, 2, 4, 6, 8],
    )

    # Panel 3: TPS Acceleration Enrichment (PW Adder)
    draw_panel(
        24, 374, 486, 282,
        "TPS Acceleration Enrichment (PW Adder, 160 ms)",
        "TPSdot (%/s)  [Threshold: 45 %/s]", "Added Fuel (% Req_Fuel)",
        (0, 760), (0, 36),
        [
            {"x": get_1d(constants, "taeBins"), "y": get_1d(constants, "taeRates"), "color": "#22c55e", "label": "TPS AE Adder"},
        ],
        [0, 100, 200, 300, 400, 500, 600, 700],
        [0, 10, 20, 30],
    )

    # Panel 4: Warmup Enrichment (WUE)
    draw_panel(
        530, 374, 486, 282,
        "Warmup Enrichment (WUE)",
        "Coolant Temperature (°C)", "Fuel Multiplier (%)",
        (-45, 90), (95, 175),
        [
            {"x": get_1d(constants, "wueBins"), "y": get_1d(constants, "wueRates"), "color": "#facc15", "label": "WUE %"},
        ],
        [-40, -20, 0, 20, 40, 60, 80],
        [100, 115, 130, 145, 160, 175],
    )

    # Panel 5: Pre-Blower GM IAT Spark Retard (shown as negative deg pulled)
    iat_bins = get_1d(constants, "iatRetBins")
    iat_ret_neg = [-v for v in get_1d(constants, "iatRetRates")]
    draw_panel(
        24, 676, 486, 282,
        "IAT Spark Retard (Pre-Blower GM IAT)",
        "Pre-Blower Intake Air Temp (°C)  [Relocate post-blower -> 50–90°C]", "Timing Pulled (°)",
        (15, 75), (-9.5, 1.5),
        [
            {"x": iat_bins, "y": iat_ret_neg, "color": "#ef4444", "label": "IAT Retard (°)", "label_below": True},
        ],
        [20, 30, 40, 50, 60, 70],
        [-8, -6, -4, -2, 0],
    )

    # Panel 6: Boost Fuel Enrichment (Target AFR vs MAP 102-200 kPa)
    map_bins = get_1d(constants, "loadBinsAFR")
    afr_grid = get_2d(constants, "afrTable")
    boost_maps = map_bins[9:]
    afr_boost = [afr_grid[r][12] for r in range(9, 16)]
    draw_panel(
        530, 676, 486, 282,
        "Boost Fuel Enrichment (Target AFR, 102–200 kPa)",
        "Manifold Pressure (kPa)  [102=0psi, 162=9psi, 200=14.5psi]", "Target AFR (Stoich = 14.7)",
        (96, 208), (11.2, 13.0),
        [
            {"x": boost_maps, "y": afr_boost, "color": "#22c55e", "label": "Boost Target AFR"},
        ],
        [102, 116, 130, 146, 162, 180, 200],
        [11.4, 11.8, 12.2, 12.6, 13.0],
    )

    out.append("</svg>")
    return "\n".join(out) + "\n"


def render_single_3d_svg(
    title,
    subtitle,
    x_bins,
    y_bins,
    grid,
    zmin,
    zmax,
    z_ticks,
    z_unit,
    stops,
    flip_y=False,
    z_fmt="{:g}",
):
    """Render a full-size single 3D surface SVG (920x610) with painter's algorithm."""
    width, height = 920, 610
    font = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    sans = "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif"

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="#0f141d" stroke="#263143" stroke-width="1.5"/>',
        f'  <text x="30" y="34" fill="#f1f5f9" font-family="{sans}" font-size="18" font-weight="700">{title}</text>',
        f'  <text x="30" y="54" fill="#94a3b8" font-family="{sans}" font-size="12">{subtitle}</text>',
        f'  <rect x="24" y="70" width="{width - 48}" height="{height - 94}" rx="8" fill="#151c28" stroke="#253042" stroke-width="1"/>',
    ]

    cx = width * 0.49
    cy = 524.0
    scale_a = 290.0
    scale_b = 290.0
    scale_z = 195.0
    ang_a = math.radians(22)
    ang_b = math.radians(22)

    def to_ab(u, v):
        a = u
        b = (1.0 - v) if flip_y else v
        return a, b

    def proj(u, v, w):
        a, b = to_ab(u, v)
        sx = cx + (a * math.cos(ang_a) - b * math.cos(ang_b)) * scale_a
        sy = cy - (a * math.sin(ang_a) + b * math.sin(ang_b)) * scale_b - w * scale_z
        depth = a + b
        return sx, sy, depth

    rows = len(y_bins)
    cols = len(x_bins)

    def line3d(p1, p2, stroke="#293548", sw=1.0, dash=None):
        x1, y1, _ = proj(*p1)
        x2, y2, _ = proj(*p2)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    v_back = 0.0 if flip_y else 1.0
    v_front = 1.0 - v_back

    # Floor polygon
    fl_pts = [proj(0, v_front, 0), proj(1, v_front, 0), proj(1, v_back, 0), proj(0, v_back, 0)]
    fl_str = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in fl_pts)
    out.append(f'  <polygon points="{fl_str}" fill="#101622" stroke="#334155" stroke-width="1.2"/>')

    # Floor grid
    for i in range(1, 5):
        t = i / 5.0
        line3d((t, v_front, 0), (t, v_back, 0), "#1e293b", 0.9)
        line3d((0, t, 0), (1, t, 0), "#1e293b", 0.9)

    # Back wall Z gridlines & labels
    for zt in z_ticks:
        w = (zt - zmin) / (zmax - zmin)
        line3d((0, v_back, w), (1, v_back, w), "#273449", 1.0, "4,4")
        line3d((1, v_back, w), (1, v_front, w), "#273449", 1.0, "4,4")
        lx, ly, _ = proj(0, v_back, w)
        out.append(f'  <text x="{lx - 10:.1f}" y="{ly + 4:.1f}" text-anchor="end" fill="#cbd5e1" font-family="{font}" font-size="11">{z_fmt.format(zt)}{z_unit}</text>')

    # Vertical back pillars
    line3d((0, v_back, 0), (0, v_back, 1), "#475569", 1.2)
    line3d((1, v_back, 0), (1, v_back, 1), "#334155", 1.0)
    line3d((1, v_front, 0), (1, v_front, 1), "#334155", 1.0)

    # Surface quads sorted back-to-front
    quads = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            corners = [
                (c / (cols - 1), r / (rows - 1), grid[r][c]),
                ((c + 1) / (cols - 1), r / (rows - 1), grid[r][c + 1]),
                ((c + 1) / (cols - 1), (r + 1) / (rows - 1), grid[r + 1][c + 1]),
                (c / (cols - 1), (r + 1) / (rows - 1), grid[r + 1][c]),
            ]
            pts2d, depths, vals = [], [], []
            for u, v, val in corners:
                w = (val - zmin) / (zmax - zmin)
                sx, sy, dp = proj(u, v, w)
                pts2d.append((sx, sy))
                depths.append(dp)
                vals.append(val)

            avg_val = sum(vals) / 4.0
            avg_depth = sum(depths) / 4.0

            dz_u = (vals[1] + vals[2] - vals[0] - vals[3]) / (2.0 * (zmax - zmin))
            dz_v = (vals[2] + vals[3] - vals[0] - vals[1]) / (2.0 * (zmax - zmin))
            shade = max(0.84, min(1.12, 1.0 + 0.14 * dz_v - 0.10 * dz_u))

            t = (avg_val - zmin) / (zmax - zmin)
            cr, cg, cb = interp_color(stops, t)
            cr = min(255, max(0, int(round(cr * shade))))
            cg = min(255, max(0, int(round(cg * shade))))
            cb = min(255, max(0, int(round(cb * shade))))
            quads.append((avg_depth, pts2d, rgb_hex(cr, cg, cb)))

    quads.sort(key=lambda q: q[0], reverse=True)
    for _, pts2d, fill in quads:
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts2d)
        out.append(f'  <polygon points="{pstr}" fill="{fill}" fill-opacity="0.94" stroke="#0f141d" stroke-width="0.8" stroke-linejoin="round"/>')

    # Front-right axis ticks (RPM)
    for c_idx in [0, 3, 6, 9, 12, 15]:
        u = c_idx / (cols - 1)
        tx, ty, _ = proj(u, v_front, 0)
        out.append(f'  <text x="{tx + 8:.1f}" y="{ty + 17:.1f}" text-anchor="start" fill="#cbd5e1" font-family="{font}" font-size="11">{int(round(x_bins[c_idx]))}</text>')
    mx, my, _ = proj(0.5, v_front, 0)
    out.append(f'  <text x="{mx + 34:.1f}" y="{my + 39:.1f}" text-anchor="middle" fill="#94a3b8" font-family="{sans}" font-size="12.5" font-weight="600">Engine Speed (RPM) →</text>')

    # Front-left axis ticks (MAP kPa)
    for r_idx in [0, 3, 6, 9, 12, 15]:
        v = r_idx / (rows - 1)
        tx, ty, _ = proj(0, v, 0)
        out.append(f'  <text x="{tx - 8:.1f}" y="{ty + 16:.1f}" text-anchor="end" fill="#cbd5e1" font-family="{font}" font-size="11">{int(round(y_bins[r_idx]))}</text>')
    mx2, my2, _ = proj(0, 0.5, 0)
    map_dir = "← Manifold Pressure (kPa)" if not flip_y else "Manifold Pressure (kPa) →"
    out.append(f'  <text x="{mx2 - 38:.1f}" y="{my2 + 39:.1f}" text-anchor="middle" fill="#94a3b8" font-family="{sans}" font-size="12.5" font-weight="600">{map_dir}</text>')

    # Colorbar on the right inside panel
    bar_x = width - 92
    bar_y = 110
    bar_w = 16
    bar_h = 330
    steps = 48
    step_h = bar_h / steps
    for i in range(steps):
        t = 1.0 - (i / (steps - 1))
        cr, cg, cb = interp_color(stops, t)
        by = bar_y + i * step_h
        out.append(f'  <rect x="{bar_x}" y="{by:.2f}" width="{bar_w}" height="{step_h + 0.8:.2f}" fill="{rgb_hex(cr, cg, cb)}"/>')
    out.append(f'  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="3" fill="none" stroke="#334155" stroke-width="1"/>')
    for frac in [1.0, 0.75, 0.5, 0.25, 0.0]:
        val = zmin + frac * (zmax - zmin)
        ty = bar_y + (1.0 - frac) * bar_h + 4
        out.append(f'  <text x="{bar_x + bar_w + 8}" y="{ty:.1f}" fill="#cbd5e1" font-family="{font}" font-size="10.5">{z_fmt.format(val)}{z_unit}</text>')

    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    c = parse_msq(MSQ_PATH)

    # TunerStudio-style blue -> cyan -> green -> yellow -> orange -> red
    thermal_stops = [
        (0.00, (30, 64, 175)),
        (0.22, (14, 165, 233)),
        (0.45, (34, 197, 94)),
        (0.68, (250, 204, 21)),
        (0.85, (249, 115, 22)),
        (1.00, (220, 38, 38)),
    ]

    # Rich (blue/cyan) -> Stoich (green) -> Lean cruise (amber)
    afr_stops = [
        (0.00, (37, 99, 235)),
        (0.35, (6, 182, 212)),
        (0.75, (34, 197, 94)),
        (1.00, (245, 158, 11)),
    ]

    ve_svg = render_heatmap_svg(
        title="VE Fuel Table (%)",
        subtitle="Flow Force 380cc + DW200 + FFS 5th-Inj Card  |  Req_Fuel = 7.1 ms  |  injOpen = 1.1 ms  |  20–200 kPa",
        x_bins=get_1d(c, "rpmBins"),
        y_bins=get_1d(c, "fuelLoadBins"),
        grid=get_2d(c, "veTable"),
        stops=thermal_stops,
        fmt="{:.0f}",
        unit="%",
        vmin=32,
        vmax=100,
    )
    (DOCS_DIR / "ve_table.svg").write_text(ve_svg, encoding="utf-8")

    ign_svg = render_heatmap_svg(
        title="Ignition Advance Table (° BTDC — Boosted 91 Octane)",
        subtitle="FFS Timing Card DISABLED  |  20–200 kPa (~1.1°/psi boost retard)  |  +IAT Retard up to -8°",
        x_bins=get_1d(c, "rpmBins2"),
        y_bins=get_1d(c, "mapBins1"),
        grid=get_2d(c, "advTable1"),
        stops=thermal_stops,
        fmt="{:.0f}",
        unit="°",
        vmin=7,
        vmax=36,
    )
    (DOCS_DIR / "ignition_table.svg").write_text(ign_svg, encoding="utf-8")

    afr_svg = render_heatmap_svg(
        title="Target AFR Table (Boosted 91 Octane)",
        subtitle="14.2 Idle  |  14.7 Flat Cruise  |  12.6 @ 102 kPa  |  11.5–11.8 in Boost (EGO Off >86 kPa)",
        x_bins=get_1d(c, "rpmBinsAFR"),
        y_bins=get_1d(c, "loadBinsAFR"),
        grid=get_2d(c, "afrTable"),
        stops=afr_stops,
        fmt="{:.1f}",
        unit="",
        vmin=11.5,
        vmax=14.7,
    )
    (DOCS_DIR / "afr_table.svg").write_text(afr_svg, encoding="utf-8")

    curves_svg = render_curves_svg(c)
    (DOCS_DIR / "curves_overview.svg").write_text(curves_svg, encoding="utf-8")

    ve_3d = render_single_3d_svg(
        title="3D VE Fuel Table (%)",
        subtitle="Flow Force 380cc + DW200 (Req_Fuel = 7.1 ms)  |  Boost rows tapered for FFS eCool 5th-injector card",
        x_bins=get_1d(c, "rpmBins"),
        y_bins=get_1d(c, "fuelLoadBins"),
        grid=get_2d(c, "veTable"),
        zmin=30,
        zmax=102,
        z_ticks=[40, 60, 80, 100],
        z_unit="%",
        stops=thermal_stops,
        flip_y=False,
        z_fmt="{:.0f}",
    )
    (DOCS_DIR / "ve_table_3d.svg").write_text(ve_3d, encoding="utf-8")

    ign_3d = render_single_3d_svg(
        title="3D Ignition Advance Table (° BTDC — Boosted 91 Octane)",
        subtitle="FFS Timing Card DISABLED  |  36° Cruise  |  ~16° @ 9 psi (162 kPa)  |  ~11° @ 14.5 psi (200 kPa)",
        x_bins=get_1d(c, "rpmBins2"),
        y_bins=get_1d(c, "mapBins1"),
        grid=get_2d(c, "advTable1"),
        zmin=6,
        zmax=38,
        z_ticks=[10, 18, 26, 36],
        z_unit="°",
        stops=thermal_stops,
        flip_y=True,
        z_fmt="{:.0f}",
    )
    (DOCS_DIR / "ignition_table_3d.svg").write_text(ign_3d, encoding="utf-8")

    afr_3d = render_single_3d_svg(
        title="3D Target AFR Table (Boosted 91 Octane)",
        subtitle="14.2 Idle  |  14.7 Flat Cruise  |  11.5–11.8 Boost Target (EGO Off >86 kPa for 5th-Inj Card)",
        x_bins=get_1d(c, "rpmBinsAFR"),
        y_bins=get_1d(c, "loadBinsAFR"),
        grid=get_2d(c, "afrTable"),
        zmin=11.4,
        zmax=14.8,
        z_ticks=[11.5, 12.2, 13.0, 13.8, 14.7],
        z_unit="",
        stops=afr_stops,
        flip_y=True,
        z_fmt="{:.1f}",
    )
    (DOCS_DIR / "afr_table_3d.svg").write_text(afr_3d, encoding="utf-8")

    print("Generated SVGs in", DOCS_DIR)


if __name__ == "__main__":
    main()
