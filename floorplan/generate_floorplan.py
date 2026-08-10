#!/usr/bin/env python3
"""
Modern minimal CAD furniture floor plan (SVG + PNG).
Structure from surveyed shell: walls / columns / doors / windows fixed.
Furniture layout only inside clear floor areas. Units: millimetres.
Scale 1:50 drafting style, monochrome with light-gray furniture fill.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Shell geometry (mm) — preserve existing walls / openings exactly
# Overall 9755 × 9325. Exterior 240, interior partitions 130 (some 230/300).
# ---------------------------------------------------------------------------
W, H = 9755, 9325
EW, IW = 240, 130
WALL_BALC = 300
BALC_D = 1150
WALL_S = 240

# Top chain: 240 | 1570 | 130 | 2305 | 130 | (living north remainder)
BATH_W, STUDY_W = 1570, 2305
bath_x0 = EW
bath_x1 = bath_x0 + BATH_W
study_x0 = bath_x1 + IW
study_x1 = study_x0 + STUDY_W
# Living / open area starts east of study partition
liv_x0 = study_x1 + IW  # 4375
liv_x1 = W - EW

# Vertical: align living south with balcony band from right dims
# Right: 515 + 7120 + 300 + 1150 + 240 = 9325
TOP_OFF = 515
LIV_H = 7120
liv_y0 = TOP_OFF
liv_y1 = liv_y0 + LIV_H  # 7635
balc_y0 = liv_y1 + WALL_BALC  # 7935
balc_y1 = balc_y0 + BALC_D  # 9085

# Top rooms clear height 2360
TOP_D = 2360
top_y0 = EW
top_y1 = top_y0 + TOP_D  # 2600
# Partition under top rooms
mid_y0 = top_y1  # north face of partition
mid_y1 = top_y1 + IW  # 2730

# Bottom chain: 650 | 2545 | 230 | 2570 | 230 | 3270 | 260
BALC_L_W, KIT_W, BALC_R_W = 2545, 2570, 3270
SEP = 230
balc_l_x0 = 650
balc_l_x1 = balc_l_x0 + BALC_L_W  # 3195
kit_x0 = balc_l_x1 + SEP  # 3425
kit_x1 = kit_x0 + KIT_W  # 5995
balc_r_x0 = kit_x1 + SEP  # 6225
balc_r_x1 = balc_r_x0 + BALC_R_W  # 9495

# Bedroom (left, south of bathroom): west bay under bathroom, to living south
bed_x0 = EW
bed_x1 = bath_x1  # 1810 — west bedroom bay
bed_y0 = mid_y1
bed_y1 = liv_y1

# Kitchen enclosure (center-bottom, 2570 wide), north wall below hall/dining
# Kitchen depth from balcony wall up — leave dining/hall north of it
KIT_D = 2100
kit_y1 = liv_y1  # shares living south wall line
kit_y0 = kit_y1 - KIT_D  # 5535

# Study / bathroom share top band; hall south of study to kitchen north
hall_y0 = mid_y1
hall_y1 = kit_y0

# Door / opening sizes from annotations
DOOR = 900
DOOR_S = 800
ENT_W = 1200  # W:1200 at living north
BALC_OPEN = 2380  # living → balcony opening


def svg_header(vb):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="3000" height="2900">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
      markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#222"/>
    </marker>
  </defs>
  <style>
    .wall {{ fill:#111; stroke:#111; stroke-width:2; }}
    .wall-lite {{ fill:#d8d8d8; stroke:#111; stroke-width:14; stroke-linejoin:miter; }}
    .col {{ fill:#111; stroke:#111; stroke-width:2; }}
    .win {{ fill:#ffffff; stroke:#111; stroke-width:10; }}
    .win-glass {{ stroke:#111; stroke-width:6; fill:none; }}
    .door-arc {{ fill:none; stroke:#444; stroke-width:8; stroke-dasharray:24 14; }}
    .door-leaf {{ stroke:#111; stroke-width:10; fill:none; }}
    .furn {{ fill:none; stroke:#111; stroke-width:9; }}
    .furn-thin {{ fill:none; stroke:#111; stroke-width:7; }}
    .furn-fill {{ fill:#e8e8e8; stroke:#111; stroke-width:8; }}
    .label {{ fill:#111; font-family:"Helvetica Neue",Arial,sans-serif; font-size:150px; font-weight:700; text-anchor:middle; }}
    .label-sm {{ fill:#222; font-family:"Helvetica Neue",Arial,sans-serif; font-size:110px; font-weight:600; text-anchor:middle; }}
    .dim {{ fill:#333; font-family:"Helvetica Neue",Arial,sans-serif; font-size:88px; text-anchor:middle; }}
    .dim-line {{ stroke:#555; stroke-width:5; fill:none; }}
    .circ {{ stroke:#333; stroke-width:9; fill:none; marker-end:url(#arrow); marker-start:url(#arrow); }}
    .circ-one {{ stroke:#333; stroke-width:9; fill:none; marker-end:url(#arrow); }}
    .scale {{ stroke:#111; stroke-width:8; fill:none; }}
    .scale-fill {{ fill:#111; stroke:none; }}
  </style>
  <rect x="-1000" y="-1000" width="12000" height="11500" fill="#ffffff"/>
'''


def wall(x, y, w, h, heavy=True):
    cls = "wall" if heavy else "wall-lite"
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>\n'


def column(x, y, w=240, h=240):
    return f'<rect class="col" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>\n'


def window_horiz(x, y, length, wall_t=EW):
    y1, y2 = y + wall_t * 0.30, y + wall_t * 0.70
    s = f'<rect class="win" x="{x:.1f}" y="{y:.1f}" width="{length:.1f}" height="{wall_t}"/>\n'
    s += f'<line class="win-glass" x1="{x+40:.1f}" y1="{y1:.1f}" x2="{x+length-40:.1f}" y2="{y1:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x+40:.1f}" y1="{y2:.1f}" x2="{x+length-40:.1f}" y2="{y2:.1f}"/>\n'
    return s


def window_vert(x, y, length, wall_t=EW):
    x1, x2 = x + wall_t * 0.30, x + wall_t * 0.70
    s = f'<rect class="win" x="{x:.1f}" y="{y:.1f}" width="{wall_t}" height="{length:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x1:.1f}" y1="{y+40:.1f}" x2="{x1:.1f}" y2="{y+length-40:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x2:.1f}" y1="{y+40:.1f}" x2="{x2:.1f}" y2="{y+length-40:.1f}"/>\n'
    return s


def door_swing(cx, cy, w, orient, open_dir=1):
    if orient == "N":
        hx = cx if open_dir > 0 else cx + w
        s = f'<line class="door-leaf" x1="{hx:.1f}" y1="{cy:.1f}" x2="{hx:.1f}" y2="{cy+w:.1f}"/>\n'
        s += (f'<path class="door-arc" d="M {hx+w*open_dir:.1f} {cy:.1f} '
              f'A {w} {w} 0 0 {1 if open_dir>0 else 0} {hx:.1f} {cy+w:.1f}"/>\n')
    elif orient == "S":
        hx = cx if open_dir > 0 else cx + w
        s = f'<line class="door-leaf" x1="{hx:.1f}" y1="{cy:.1f}" x2="{hx:.1f}" y2="{cy-w:.1f}"/>\n'
        s += (f'<path class="door-arc" d="M {hx+w*open_dir:.1f} {cy:.1f} '
              f'A {w} {w} 0 0 {0 if open_dir>0 else 1} {hx:.1f} {cy-w:.1f}"/>\n')
    elif orient == "W":
        hy = cy if open_dir > 0 else cy + w
        s = f'<line class="door-leaf" x1="{cx:.1f}" y1="{hy:.1f}" x2="{cx+w:.1f}" y2="{hy:.1f}"/>\n'
        s += (f'<path class="door-arc" d="M {cx:.1f} {hy+w*open_dir:.1f} '
              f'A {w} {w} 0 0 {0 if open_dir>0 else 1} {cx+w:.1f} {hy:.1f}"/>\n')
    else:
        hy = cy if open_dir > 0 else cy + w
        s = f'<line class="door-leaf" x1="{cx:.1f}" y1="{hy:.1f}" x2="{cx-w:.1f}" y2="{hy:.1f}"/>\n'
        s += (f'<path class="door-arc" d="M {cx:.1f} {hy+w*open_dir:.1f} '
              f'A {w} {w} 0 0 {1 if open_dir>0 else 0} {cx-w:.1f} {hy:.1f}"/>\n')
    return s


def dim_h(x1_, x2_, y, label, tick=70):
    mid = (x1_ + x2_) / 2
    s = f'<line class="dim-line" x1="{x1_:.1f}" y1="{y:.1f}" x2="{x2_:.1f}" y2="{y:.1f}"/>\n'
    s += f'<line class="dim-line" x1="{x1_:.1f}" y1="{y-tick:.1f}" x2="{x1_:.1f}" y2="{y+tick:.1f}"/>\n'
    s += f'<line class="dim-line" x1="{x2_:.1f}" y1="{y-tick:.1f}" x2="{x2_:.1f}" y2="{y+tick:.1f}"/>\n'
    s += f'<text class="dim" x="{mid:.1f}" y="{y-36:.1f}">{label}</text>\n'
    return s


def dim_v(y1_, y2_, x, label, tick=70):
    mid = (y1_ + y2_) / 2
    s = f'<line class="dim-line" x1="{x:.1f}" y1="{y1_:.1f}" x2="{x:.1f}" y2="{y2_:.1f}"/>\n'
    s += f'<line class="dim-line" x1="{x-tick:.1f}" y1="{y1_:.1f}" x2="{x+tick:.1f}" y2="{y1_:.1f}"/>\n'
    s += f'<line class="dim-line" x1="{x-tick:.1f}" y1="{y2_:.1f}" x2="{x+tick:.1f}" y2="{y2_:.1f}"/>\n'
    s += (f'<text class="dim" x="{x-40:.1f}" y="{mid:.1f}" '
          f'transform="rotate(-90 {x-40:.1f} {mid:.1f})">{label}</text>\n')
    return s


def sofa(x, y, w, d):
    """Sofa with back on left (west) — against living west wall."""
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x:.1f}" y="{y:.1f}" width="120" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x+120:.1f}" y="{y:.1f}" width="{w-120:.1f}" height="90"/>\n'
    s += f'<rect class="furn" x="{x+120:.1f}" y="{y+d-90:.1f}" width="{w-120:.1f}" height="90"/>\n'
    s += f'<line class="furn-thin" x1="{x+120:.1f}" y1="{y+d/3:.1f}" x2="{x+w:.1f}" y2="{y+d/3:.1f}"/>\n'
    s += f'<line class="furn-thin" x1="{x+120:.1f}" y1="{y+2*d/3:.1f}" x2="{x+w:.1f}" y2="{y+2*d/3:.1f}"/>\n'
    return s


def tv_unit(x, y, w, d):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x+50:.1f}" y="{y+40:.1f}" width="{w-100:.1f}" height="{d-80:.1f}"/>\n'
    return s


def dining_set(x, y, tw=1400, td=800):
    """Table against wall (west side of dining near kitchen), chairs east with 750mm pull-out."""
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{tw:.1f}" height="{td:.1f}"/>\n'
    cw = cd = 400
    # Chairs on east long side only (away from wall) + one each on short ends
    for py in (y + 40, y + td / 2 - cd / 2, y + td - cd - 40):
        s += f'<rect class="furn" x="{x+tw+50:.1f}" y="{py:.1f}" width="{cd}" height="{cw}"/>\n'
    s += f'<rect class="furn" x="{x+tw/2-cw/2:.1f}" y="{y-cd-45:.1f}" width="{cw}" height="{cd}"/>\n'
    s += f'<rect class="furn" x="{x+tw/2-cw/2:.1f}" y="{y+td+45:.1f}" width="{cw}" height="{cd}"/>\n'
    return s


def kitchen_l():
    """L-shaped counter along south + west walls of kitchen, 50mm clearance."""
    s = ""
    clr = 50
    depth = 600
    # West leg (along west kitchen wall)
    wx = kit_x0 + clr
    wy = kit_y0 + clr
    wh = kit_y1 - kit_y0 - 2 * clr
    s += f'<rect class="furn-fill" x="{wx:.1f}" y="{wy:.1f}" width="{depth}" height="{wh:.1f}"/>\n'
    # South leg (along south wall), L return — leave east passage ≥900
    sx = wx
    sy = kit_y1 - clr - depth
    sw = kit_x1 - kit_x0 - 2 * clr - 950  # leave ≥900 aisle on east
    sw = max(sw, 1400)
    s += f'<rect class="furn-fill" x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{depth}"/>\n'
    # Sink on south leg
    s += f'<rect class="furn" x="{sx+200:.1f}" y="{sy+80:.1f}" width="520" height="440"/>\n'
    s += f'<ellipse class="furn" cx="{sx+460:.1f}" cy="{sy+300:.1f}" rx="150" ry="110"/>\n'
    # Cooktop on west leg (away from north if any window; mid-run)
    stx, sty = wx + 40, wy + 500
    s += f'<rect class="furn" x="{stx:.1f}" y="{sty:.1f}" width="520" height="560"/>\n'
    for bx, by in [(130, 140), (350, 140), (130, 360), (350, 360)]:
        s += f'<circle class="furn-thin" cx="{stx+bx:.1f}" cy="{sty+by:.1f}" r="52"/>\n'
    # Fridge on east wall, north corner — clear of door swing / aisle
    fx = kit_x1 - clr - 600
    fy = kit_y0 + clr
    s += f'<rect class="furn-fill" x="{fx:.1f}" y="{fy:.1f}" width="600" height="650"/>\n'
    s += f'<line class="furn-thin" x1="{fx+300:.1f}" y1="{fy+20:.1f}" x2="{fx+300:.1f}" y2="{fy+630:.1f}"/>\n'
    return s


def bed(x, y, w=1500, d=2000):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="120"/>\n'
    s += f'<rect class="furn-thin" x="{x+60:.1f}" y="{y+160:.1f}" width="{w-120:.1f}" height="{d*0.42:.1f}"/>\n'
    return s


def nightstand(x, y):
    return f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="400" height="400"/>\n'


def wardrobe(x, y, w, d):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    n = max(2, int(w / 500))
    for i in range(1, n):
        lx = x + i * w / n
        s += f'<line class="furn-thin" x1="{lx:.1f}" y1="{y+20:.1f}" x2="{lx:.1f}" y2="{y+d-20:.1f}"/>\n'
    return s


def toilet(x, y):
    w, d = 400, 680
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<rect class="furn" x="{x:.1f}" y="{y+d*0.12:.1f}" width="{w*0.28:.1f}" height="{d*0.76:.1f}"/>\n'
    s += f'<ellipse class="furn" cx="{x+w*0.58:.1f}" cy="{y+d/2:.1f}" rx="{w*0.30:.1f}" ry="{d*0.28:.1f}"/>\n'
    return s


def shower(x, y, w=900, d=900):
    s = f'<rect class="furn" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<line class="furn-thin" x1="{x:.1f}" y1="{y:.1f}" x2="{x+w:.1f}" y2="{y+d:.1f}"/>\n'
    s += f'<line class="furn-thin" x1="{x+w:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+d:.1f}"/>\n'
    s += f'<circle class="furn-thin" cx="{x+w-130:.1f}" cy="{y+130:.1f}" r="45"/>\n'
    return s


def washbasin(x, y):
    w, d = 500, 400
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<ellipse class="furn" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" rx="{w*0.34:.1f}" ry="{d*0.30:.1f}"/>\n'
    return s


def desk(x, y, w, d):
    """Desk body + chair; desk oriented perpendicular to window wall."""
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    # Chair south of desk
    s += f'<rect class="furn" x="{x+w/2-200:.1f}" y="{y+d+50:.1f}" width="400" height="400"/>\n'
    return s


def washing_machine(x, y):
    w = d = 600
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<circle class="furn" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" r="{w*0.30:.1f}"/>\n'
    s += f'<circle class="furn-thin" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" r="{w*0.16:.1f}"/>\n'
    return s


def scale_bar(x, y):
    """1:50 scale bar — 0 to 2000 mm (drawn length 2000 SVG units = 2000 mm)."""
    s = f'<text class="dim" x="{x+1000:.1f}" y="{y-40:.1f}">SCALE 1:50</text>\n'
    # 0–1000–2000 mm
    s += f'<rect class="scale-fill" x="{x:.1f}" y="{y:.1f}" width="1000" height="40"/>\n'
    s += f'<rect class="scale" x="{x+1000:.1f}" y="{y:.1f}" width="1000" height="40"/>\n'
    s += f'<line class="scale" x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+70:.1f}"/>\n'
    s += f'<line class="scale" x1="{x+1000:.1f}" y1="{y:.1f}" x2="{x+1000:.1f}" y2="{y+70:.1f}"/>\n'
    s += f'<line class="scale" x1="{x+2000:.1f}" y1="{y:.1f}" x2="{x+2000:.1f}" y2="{y+70:.1f}"/>\n'
    s += f'<text class="dim" x="{x:.1f}" y="{y+140:.1f}">0</text>\n'
    s += f'<text class="dim" x="{x+1000:.1f}" y="{y+140:.1f}">1000</text>\n'
    s += f'<text class="dim" x="{x+2000:.1f}" y="{y+140:.1f}">2000 mm</text>\n'
    return s


def build():
    p = [svg_header(f"-900 -900 {W+1800} {H+2000}")]

    # ----- Exterior walls (with openings punched later via white fills / windows) -----
    # North
    p.append(wall(0, 0, W, EW))
    # South
    p.append(wall(0, H - WALL_S, W, WALL_S))
    # West
    p.append(wall(0, 0, EW, H))
    # East
    p.append(wall(W - EW, 0, EW, H))

    # ----- Interior walls -----
    # Bathroom east wall (full top-room depth)
    p.append(wall(bath_x1, top_y0, IW, TOP_D))

    # Bathroom south wall with door gap (door into hall/bedroom corridor)
    bath_door_x = bath_x0 + 350
    p.append(wall(bath_x0, mid_y0, bath_door_x - bath_x0, IW))
    p.append(wall(bath_door_x + DOOR_S, mid_y0, bath_x1 - (bath_door_x + DOOR_S), IW))

    # Study south wall with door gap
    study_door_x = study_x0 + 500
    p.append(wall(study_x0, mid_y0, study_door_x - study_x0, IW))
    p.append(wall(study_door_x + DOOR_S, mid_y0, study_x1 - (study_door_x + DOOR_S), IW))

    # Study east wall (down through hall to kitchen north)
    p.append(wall(study_x1, top_y0, IW, kit_y0 - top_y0))

    # Bedroom east wall (bath east continues) with door to hall
    bed_door_y = bed_y0 + 1200
    p.append(wall(bed_x1, bed_y0, IW, bed_door_y - bed_y0))
    p.append(wall(bed_x1, bed_door_y + DOOR, IW, bed_y1 - (bed_door_y + DOOR)))

    # Kitchen walls
    # North wall of kitchen (hall south) — opening on east for pass-through ≥900
    kit_pass = 1000
    p.append(wall(kit_x0, kit_y0, (kit_x1 - kit_pass) - kit_x0, IW))
    # West wall of kitchen (from hall down) — above bedroom east if needed
    # Kitchen west spans from kit_y0 to kit_y1; west of kitchen may be hall/dining
    p.append(wall(kit_x0, kit_y0, IW, kit_y1 - kit_y0))
    # East wall of kitchen (separates kitchen from living) with opening north for circulation
    kit_east_door_y = kit_y0 + IW + 100
    p.append(wall(kit_x1, kit_y0, IW, 200))  # stub at north
    p.append(wall(kit_x1, kit_y0 + 200 + 1000, IW, kit_y1 - (kit_y0 + 200 + 1000)))  # south portion; 1000 opening

    # Living / balcony separator wall with 2380 opening
    open_x = balc_r_x0 + (BALC_R_W - BALC_OPEN) / 2
    p.append(wall(0, liv_y1, open_x, WALL_BALC))
    p.append(wall(open_x + BALC_OPEN, liv_y1, W - (open_x + BALC_OPEN), WALL_BALC))

    # Balcony separators (vertical)
    p.append(wall(balc_l_x1, balc_y0 - WALL_BALC, SEP, H - (balc_y0 - WALL_BALC) - WALL_S))
    p.append(wall(kit_x1, balc_y0 - WALL_BALC, SEP, H - (balc_y0 - WALL_BALC) - WALL_S))

    # Extend kitchen south wall onto balcony divider line already handled

    # Columns at corners / intersections
    for c in [
        (0, 0, EW, EW), (W - EW, 0, EW, EW),
        (0, H - WALL_S, EW, WALL_S), (W - EW, H - WALL_S, EW, WALL_S),
        (bath_x1 - 20, 0, 200, EW),
        (study_x1 - 20, 0, 200, EW),
        (kit_x0 - 20, liv_y1, 260, WALL_BALC),
        (kit_x1 - 20, liv_y1, 260, WALL_BALC),
        (W - EW - 20, liv_y1, 220, WALL_BALC),
        (0, liv_y1, EW, WALL_BALC),
        (balc_l_x1 - 20, balc_y0 - 20, 200, 200),
        (kit_x1 - 20, balc_y0 - 20, 200, 200),
    ]:
        p.append(column(*c))

    # ----- Windows & entrance -----
    # North windows: bathroom, study; entrance in living north
    p.append(window_horiz(bath_x0 + 120, 0, BATH_W - 240))
    p.append(window_horiz(study_x0 + 150, 0, STUDY_W - 300))
    # Entrance punch + door (W:1200) on living north
    entrance_x = liv_x0 + 400
    p.append(f'<rect fill="#ffffff" stroke="none" x="{entrance_x}" y="0" width="{ENT_W}" height="{EW}"/>\n')
    # North living windows segments (from top dims 1720, 2100, 1050, 510)
    # Remaining north wall east of entrance
    nx = entrance_x + ENT_W + 80
    if liv_x1 - nx > 400:
        p.append(window_horiz(nx, 0, min(2100, liv_x1 - nx - 100)))

    # East living window (avoid TV overlap zone — window north portion)
    p.append(window_vert(W - EW, liv_y0 + 200, 1400))
    # East lower window near balcony
    p.append(window_vert(W - EW, liv_y1 - 2200, 1600))

    # West bedroom / living window
    p.append(window_vert(0, bed_y0 + 800, 2200))
    # Bedroom south-west corner window (per survey note)
    p.append(window_vert(0, bed_y1 - 1400, 900))

    # Balcony glazing
    p.append(window_horiz(balc_l_x0 + 60, H - WALL_S, BALC_L_W - 120))
    p.append(window_horiz(balc_r_x0 + 60, H - WALL_S, BALC_R_W - 200))
    # Kitchen / shaft niche indication (plumbing stack)
    stack_x = kit_x0 + 80
    stack_y = kit_y0 + 80
    p.append(f'<rect class="col" x="{stack_x:.1f}" y="{stack_y:.1f}" width="180" height="180"/>\n')
    p.append(f'<circle fill="#fff" stroke="#111" stroke-width="8" cx="{stack_x+90:.1f}" cy="{stack_y+90:.1f}" r="45"/>\n')

    # Doors
    p.append(door_swing(entrance_x, EW, ENT_W - 40, "N", 1))
    p.append(door_swing(bath_door_x, mid_y1, DOOR_S, "S", -1))
    p.append(door_swing(study_door_x, mid_y1, DOOR_S, "S", 1))
    p.append(door_swing(bed_x1 + IW, bed_door_y, DOOR, "W", 1))
    # Sliding / opening leaf marks at balcony
    p.append(f'<line class="door-leaf" x1="{open_x}" y1="{liv_y1}" '
             f'x2="{open_x+BALC_OPEN}" y2="{liv_y1}"/>\n')
    # Kitchen opening mark
    p.append(f'<line class="door-leaf" x1="{kit_x1}" y1="{kit_y0+200}" '
             f'x2="{kit_x1}" y2="{kit_y0+200+1000}"/>\n')

    # ----- Furniture (50mm min clearance; clear doors / corridors) -----
    CLR = 50

    # Bathroom fixtures along walls — toilet west, shower NE, basin east
    p.append(toilet(bath_x0 + CLR, top_y0 + 200))
    p.append(shower(bath_x1 - 920, top_y0 + CLR, 880, 880))
    p.append(washbasin(bath_x1 - 520, top_y0 + 1100))

    # Study: desk perpendicular to north window wall (desk runs N–S along east wall)
    desk_w, desk_d = 600, 1200
    desk_x = study_x1 - CLR - desk_w
    desk_y = top_y0 + 350
    p.append(desk(desk_x, desk_y, desk_w, desk_d))

    # Kitchen L-counter
    p.append(kitchen_l())

    # Bedroom: bed centered with nightstands; 600mm ergonomic clearance
    # Bed head against west wall (window wall is west — headboard on west is OK if not blocking window)
    # Prefer head on north (partition) to keep west window clear and door clear on east
    bed_w, bed_d = 1500, 2000
    # Center in bedroom with ≥600 around bed where possible
    bed_fx = bed_x0 + CLR + 80
    bed_fy = bed_y0 + 900
    # Ensure 600mm to east wall / door zone
    max_bed_w = bed_x1 - bed_fx - 600
    if bed_w > max_bed_w:
        bed_w = max(1200, max_bed_w)
    p.append(bed(bed_fx, bed_fy, bed_w, bed_d))
    p.append(nightstand(bed_fx + bed_w + 50, bed_fy + 40))
    # Second nightstand south of first if width tight — place on south side of head
    if bed_fx - bed_x0 >= 450:
        p.append(nightstand(bed_fx - 420, bed_fy + 40))
    else:
        p.append(nightstand(bed_fx + bed_w + 50, bed_fy + bed_d - 450))
    # Wardrobe against south bedroom wall (not exceeding wall; clear of door)
    ward_h = 600
    ward_w = min(1400, bed_x1 - bed_x0 - 2 * CLR)
    ward_x = bed_x0 + CLR
    ward_y = bed_y1 - CLR - ward_h
    p.append(wardrobe(ward_x, ward_y, ward_w, ward_h))

    # Living: sofa against west living wall (interior — not on window)
    # Living west is study_x1+IW = liv_x0, but kitchen occupies south-west of living zone.
    # Sofa in living against east face of study/hall wall, north of kitchen.
    sofa_x = liv_x0 + CLR
    sofa_y = mid_y1 + 400
    sofa_d = 2200
    sofa_w = 900
    # Keep sofa north of kitchen and clear of circulation to bedroom
    if sofa_y + sofa_d > kit_y0 - 200:
        sofa_d = max(1600, kit_y0 - 200 - sofa_y)
    p.append(sofa(sofa_x, sofa_y, sofa_w, sofa_d))
    # Coffee table
    p.append(f'<rect class="furn-fill" x="{sofa_x+sofa_w+200:.1f}" y="{sofa_y+sofa_d/2-300:.1f}" '
             f'width="700" height="600"/>\n')

    # TV on opposite (east) wall — between windows, 50mm clearance
    tv_w, tv_h = 400, 1800
    tv_x = liv_x1 - CLR - tv_w
    tv_y = sofa_y + 200
    # Keep clear of east windows: windows at liv_y0+200..1600 and liv_y1-2200..liv_y1-600
    # Place TV mid living facing sofa
    tv_y = max(tv_y, liv_y0 + 1700)
    if tv_y + tv_h > liv_y1 - 2400:
        tv_h = liv_y1 - 2400 - tv_y
    if tv_h < 1000:
        tv_h = 1400
        tv_y = sofa_y + 100
    p.append(tv_unit(tv_x, tv_y, tv_w, tv_h))

    # Dining near kitchen, against kitchen east wall (living side), 900mm aisle east of chairs
    # Table against kit east wall exterior face
    din_tw, din_td = 800, 1400
    din_x = kit_x1 + IW + CLR
    din_y = kit_y0 + 250
    # Chairs on east need 750mm pull-out + 900 aisle beyond
    # Ensure din_x + din_tw + 400 + 750 + 900 < tv_x
    max_tw = tv_x - 900 - 750 - 400 - din_x
    if din_tw > max_tw:
        din_tw = max(700, max_tw)
    p.append(dining_set(din_x, din_y, din_tw, din_td))

    # Balcony WM on left balcony
    p.append(washing_machine(balc_l_x0 + 80, balc_y0 + 200))

    # ----- Room labels (clear floor, not on furniture) -----
    p.append(f'<text class="label-sm" x="{(bath_x0+bath_x1)/2:.1f}" y="{top_y1-80:.1f}">Bathroom</text>\n')
    p.append(f'<text class="label-sm" x="{(study_x0+study_x1)/2-200:.1f}" y="{top_y1-80:.1f}">Study</text>\n')
    p.append(f'<text class="label" x="{(kit_x0+kit_x1)/2+200:.1f}" y="{(kit_y0+kit_y1)/2-200:.1f}">Kitchen</text>\n')
    p.append(f'<text class="label" x="{bed_x0+700:.1f}" y="{bed_fy+bed_d+500:.1f}">Bedroom</text>\n')
    p.append(f'<text class="label" x="{(liv_x0+liv_x1)/2+400:.1f}" y="{sofa_y+sofa_d+700:.1f}">Living Room</text>\n')
    p.append(f'<text class="label-sm" x="{din_x+din_tw+900:.1f}" y="{din_y+din_td/2:.1f}">Dining</text>\n')
    p.append(f'<text class="label" x="{(balc_l_x0+balc_l_x1)/2:.1f}" y="{(balc_y0+balc_y1)/2+40:.1f}">Balcony</text>\n')
    p.append(f'<text class="label" x="{(balc_r_x0+balc_r_x1)/2:.1f}" y="{(balc_y0+balc_y1)/2+40:.1f}">Balcony</text>\n')

    # ----- Circulation: entrance → each room, corridors clear -----
    ent_cx = entrance_x + ENT_W / 2
    hall_cx = (study_x0 + study_x1) / 2
    live_cx = (kit_x1 + IW + liv_x1) / 2
    p.append(f'<path class="circ-one" d="M {ent_cx:.1f} {EW+40:.1f} L {ent_cx:.1f} {mid_y1+300:.1f}"/>\n')
    p.append(f'<path class="circ" d="M {ent_cx:.1f} {mid_y1+350:.1f} L {live_cx:.1f} {mid_y1+350:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {live_cx:.1f} {mid_y1+400:.1f} L {live_cx:.1f} {din_y-100:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {hall_cx:.1f} {mid_y1+600:.1f} L {hall_cx:.1f} {mid_y1+80:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {bed_x1+IW+500:.1f} {bed_door_y+DOOR/2:.1f} '
             f'L {bed_x1-100:.1f} {bed_door_y+DOOR/2:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {bath_door_x+DOOR_S/2:.1f} {mid_y1+500:.1f} '
             f'L {bath_door_x+DOOR_S/2:.1f} {mid_y1-40:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {open_x+BALC_OPEN/2:.1f} {liv_y1-250:.1f} '
             f'L {open_x+BALC_OPEN/2:.1f} {balc_y0+200:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {(balc_l_x0+balc_l_x1)/2:.1f} {liv_y1-200:.1f} '
             f'L {(balc_l_x0+balc_l_x1)/2:.1f} {balc_y0+200:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {kit_x1+IW+200:.1f} {kit_y0+700:.1f} '
             f'L {kit_x1-100:.1f} {kit_y0+700:.1f}"/>\n')

    # ----- Dimensions along walls (never through furniture) -----
    p.append(dim_h(0, W, -450, str(W)))
    p.append(dim_h(0, bath_x1 + IW / 2, -200, str(BATH_W)))
    p.append(dim_h(study_x0, study_x1, -200, str(STUDY_W)))
    p.append(dim_h(liv_x0, W, -200, str(int(W - liv_x0))))
    p.append(dim_h(balc_l_x0, balc_l_x1, H + 280, str(BALC_L_W)))
    p.append(dim_h(kit_x0, kit_x1, H + 280, str(KIT_W)))
    p.append(dim_h(balc_r_x0, balc_r_x1, H + 280, str(BALC_R_W)))
    p.append(dim_v(0, H, W + 420, str(H)))
    p.append(dim_v(liv_y0, liv_y1, W + 180, str(LIV_H)))
    p.append(dim_v(balc_y0, balc_y1, W + 180, str(BALC_D)))
    p.append(dim_v(top_y0, top_y1, -220, str(TOP_D)))
    p.append(dim_v(bed_y0, bed_y1, -220, str(int(bed_y1 - bed_y0))))

    # Scale bar
    p.append(scale_bar(200, H + 550))

    # Title (minimal, monochrome)
    p.append(f'<text class="label" x="{W/2:.1f}" y="-600">FURNITURE LAYOUT PLAN · 1:50</text>\n')

    p.append("</svg>\n")
    return "".join(p)


def main():
    out_dir = Path("/workspace/floorplan")
    out_dir.mkdir(parents=True, exist_ok=True)
    svg = build()
    svg_path = out_dir / "interior_furniture_plan.svg"
    svg_path.write_text(svg, encoding="utf-8")

    import cairosvg
    from PIL import Image

    png_path = out_dir / "interior_furniture_plan.png"
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(png_path),
                     output_width=3000, output_height=2900)

    art = Path("/opt/cursor/artifacts")
    art.mkdir(parents=True, exist_ok=True)
    Image.open(png_path).save(art / "interior_furniture_plan.png")
    (art / "interior_furniture_plan.svg").write_bytes(svg_path.read_bytes())
    print(f"OK {png_path} ({png_path.stat().st_size} bytes)")
    print(f"bed {bed_x0, bed_y0} -> {bed_x1, bed_y1}")
    print(f"kit {kit_x0, kit_y0} -> {kit_x1, kit_y1}")
    print(f"liv {liv_x0, liv_y0} -> {liv_x1, liv_y1}")
    print(f"balc y {balc_y0}..{balc_y1}")


if __name__ == "__main__":
    main()
