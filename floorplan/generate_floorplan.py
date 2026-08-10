#!/usr/bin/env python3
"""Generate modern minimal CAD furniture floor plan (SVG + PNG)."""

from pathlib import Path

# ---------------------------------------------------------------------------
# Geometry (mm) from survey plan annotations
# Overall 9755 x 9325. Walls / columns / openings preserved; furniture only.
# ---------------------------------------------------------------------------
W, H = 9755, 9325
EW, IW = 200, 120

BATH_W = 1570
STUDY_W = 2305
BED_W = 3270
BALC_L_W = 2545
BALC_R_W = 3270

ix0, iy0 = EW, EW
ix1, iy1 = W - EW, H - EW

# Top band depth (bathroom / study / kitchen)
TOP_D = 2100
top_y1 = iy0 + TOP_D

# Bathroom (top-left)
bath_x0, bath_x1 = ix0, ix0 + BATH_W
bath_y0, bath_y1 = iy0, top_y1

# Study (top-center)
study_x0 = bath_x1 + IW
study_x1 = study_x0 + STUDY_W
study_y0, study_y1 = iy0, top_y1

# Kitchen (top-right, full width to east exterior)
kit_x0 = study_x1 + IW
kit_x1 = ix1
kit_y0, kit_y1 = iy0, top_y1

# Bedroom (right, south of kitchen, depth toward balcony)
bed_x0 = W - EW - BED_W
bed_x1 = ix1
bed_y0 = top_y1 + IW
# Balcony depth chosen so bedroom clear ≈ survey proportion
balc_depth = 1680
balc_y0 = iy1 - balc_depth
bed_y1 = balc_y0 - IW

# Balconies
balc_l_x0, balc_l_x1 = ix0, ix0 + BALC_L_W
balc_r_x0, balc_r_x1 = bed_x0, ix1

# Doors / openings
DOOR, DOOR_S = 900, 800
entrance_x = kit_x0 + 280
bath_door_x = bath_x0 + 380
study_door_x = study_x0 + 480
bed_door_y = bed_y0 + 900
liv_balc_door_x = balc_l_x0 + 320
bed_balc_door_x = balc_r_x0 + IW + 380
liv_slide_w = bed_slide_w = 1800


def svg_header(vb):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="2800" height="2680">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
      markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#222"/>
    </marker>
  </defs>
  <style>
    .wall {{ fill:#d0d0d0; stroke:#111; stroke-width:16; stroke-linejoin:miter; }}
    .col {{ fill:#111; stroke:#111; stroke-width:2; }}
    .win {{ fill:#ffffff; stroke:#111; stroke-width:10; }}
    .win-glass {{ stroke:#111; stroke-width:6; fill:none; }}
    .door-arc {{ fill:none; stroke:#444; stroke-width:8; stroke-dasharray:24 14; }}
    .door-leaf {{ stroke:#111; stroke-width:10; fill:none; }}
    .furn {{ fill:none; stroke:#111; stroke-width:9; }}
    .furn-thin {{ fill:none; stroke:#111; stroke-width:7; }}
    .furn-fill {{ fill:#f6f6f6; stroke:#111; stroke-width:8; }}
    .label {{ fill:#111; font-family:Arial, Helvetica, sans-serif; font-size:155px; font-weight:700; text-anchor:middle; }}
    .label-sm {{ fill:#222; font-family:Arial, Helvetica, sans-serif; font-size:115px; font-weight:600; text-anchor:middle; }}
    .dim {{ fill:#333; font-family:Arial, Helvetica, sans-serif; font-size:90px; text-anchor:middle; }}
    .dim-line {{ stroke:#555; stroke-width:5; fill:none; }}
    .circ {{ stroke:#333; stroke-width:9; fill:none; marker-end:url(#arrow); marker-start:url(#arrow); }}
    .circ-one {{ stroke:#333; stroke-width:9; fill:none; marker-end:url(#arrow); }}
  </style>
  <rect x="-900" y="-900" width="11600" height="11200" fill="#ffffff"/>
'''


def wall_rect(x, y, w, h):
    return f'<rect class="wall" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>\n'


def column(x, y, w=240, h=240):
    return f'<rect class="col" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>\n'


def window_horiz(x, y, length, wall_t=EW):
    y1, y2 = y + wall_t * 0.30, y + wall_t * 0.70
    s = f'<rect class="win" x="{x:.1f}" y="{y:.1f}" width="{length:.1f}" height="{wall_t}"/>\n'
    s += f'<line class="win-glass" x1="{x+50:.1f}" y1="{y1:.1f}" x2="{x+length-50:.1f}" y2="{y1:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x+50:.1f}" y1="{y2:.1f}" x2="{x+length-50:.1f}" y2="{y2:.1f}"/>\n'
    return s


def window_vert(x, y, length, wall_t=EW):
    x1, x2 = x + wall_t * 0.30, x + wall_t * 0.70
    s = f'<rect class="win" x="{x:.1f}" y="{y:.1f}" width="{wall_t}" height="{length:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x1:.1f}" y1="{y+50:.1f}" x2="{x1:.1f}" y2="{y+length-50:.1f}"/>\n'
    s += f'<line class="win-glass" x1="{x2:.1f}" y1="{y+50:.1f}" x2="{x2:.1f}" y2="{y+length-50:.1f}"/>\n'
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
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x:.1f}" y="{y:.1f}" width="120" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x+120:.1f}" y="{y:.1f}" width="{w-120:.1f}" height="90"/>\n'
    s += f'<rect class="furn" x="{x+120:.1f}" y="{y+d-90:.1f}" width="{w-120:.1f}" height="90"/>\n'
    s += f'<line class="furn-thin" x1="{x+120:.1f}" y1="{y+d/3:.1f}" x2="{x+w:.1f}" y2="{y+d/3:.1f}"/>\n'
    s += f'<line class="furn-thin" x1="{x+120:.1f}" y1="{y+2*d/3:.1f}" x2="{x+w:.1f}" y2="{y+2*d/3:.1f}"/>\n'
    return s


def tv_unit(x, y, w, d):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x+60:.1f}" y="{y+40:.1f}" width="{w-120:.1f}" height="{d-80:.1f}"/>\n'
    return s


def dining_set(cx, cy, tw=1500, td=900):
    s = f'<rect class="furn-fill" x="{cx-tw/2:.1f}" y="{cy-td/2:.1f}" width="{tw:.1f}" height="{td:.1f}"/>\n'
    cw = cd = 400
    xs = [cx - tw/2 + 50, cx - cw/2, cx + tw/2 - 50 - cw]
    for px in xs:
        s += f'<rect class="furn" x="{px:.1f}" y="{cy-td/2-cd-45:.1f}" width="{cw}" height="{cd}"/>\n'
        s += f'<rect class="furn" x="{px:.1f}" y="{cy+td/2+45:.1f}" width="{cw}" height="{cd}"/>\n'
    return s


def kitchen_furniture():
    """
    Galley counter on WEST wall of kitchen (against study) — keeps south passage ≥900mm
    from entry into living. Stove at south end of counter (away from north window).
    Sink mid-counter. Fridge on east wall below the east window.
    """
    s = ""
    # West-wall counter (600 deep), clear of north exterior window sill zone
    cx0 = kit_x0 + 40
    cy0 = kit_y0 + 280
    cw, ch = 600, kit_y1 - cy0 - 80
    s += f'<rect class="furn-fill" x="{cx0:.1f}" y="{cy0:.1f}" width="{cw}" height="{ch:.1f}"/>\n'
    # Sink (upper/mid — not on window)
    s += f'<rect class="furn" x="{cx0+70:.1f}" y="{cy0+120:.1f}" width="460" height="400"/>\n'
    s += f'<ellipse class="furn" cx="{cx0+300:.1f}" cy="{cy0+320:.1f}" rx="140" ry="110"/>\n'
    # Stove at south end — farthest from north window, on interior west wall
    stx, sty = cx0 + 40, cy0 + ch - 620
    s += f'<rect class="furn" x="{stx:.1f}" y="{sty:.1f}" width="520" height="560"/>\n'
    for bx, by in [(130, 140), (350, 140), (130, 360), (350, 360)]:
        s += f'<circle class="furn-thin" cx="{stx+bx:.1f}" cy="{sty+by:.1f}" r="52"/>\n'
    # Fridge SE of kitchen, below east window (window y ≈ 715–1815)
    fx = kit_x1 - 650
    fy = max(kit_y0 + 515 + 1100 + 80, kit_y1 - 720)  # below window
    fy = min(fy, kit_y1 - 650)
    s += f'<rect class="furn-fill" x="{fx:.1f}" y="{fy:.1f}" width="620" height="620"/>\n'
    s += f'<line class="furn-thin" x1="{fx+310:.1f}" y1="{fy+20:.1f}" x2="{fx+310:.1f}" y2="{fy+600:.1f}"/>\n'
    return s


def bed(x, y, w=1800, d=2000):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    s += f'<rect class="furn" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="130"/>\n'
    s += f'<rect class="furn-thin" x="{x+70:.1f}" y="{y+180:.1f}" width="{w-140:.1f}" height="{d*0.42:.1f}"/>\n'
    return s


def nightstand(x, y):
    return f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="450" height="400"/>\n'


def wardrobe(x, y, w, d):
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}"/>\n'
    n = max(2, int(d / 550))
    for i in range(1, n):
        ly = y + i * d / n
        s += f'<line class="furn-thin" x1="{x+20:.1f}" y1="{ly:.1f}" x2="{x+w-20:.1f}" y2="{ly:.1f}"/>\n'
    return s


def toilet(x, y):
    """West wall, facing east — door on south, not opposite."""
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
    w, d = 520, 400
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<ellipse class="furn" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" rx="{w*0.34:.1f}" ry="{d*0.30:.1f}"/>\n'
    return s


def washing_machine(x, y):
    w = d = 600
    s = f'<rect class="furn-fill" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{d}"/>\n'
    s += f'<circle class="furn" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" r="{w*0.30:.1f}"/>\n'
    s += f'<circle class="furn-thin" cx="{x+w/2:.1f}" cy="{y+d/2:.1f}" r="{w*0.16:.1f}"/>\n'
    return s


def build():
    p = [svg_header(f"-800 -800 {W+1600} {H+1600}")]

    # Exterior walls
    p += [wall_rect(0, 0, W, EW), wall_rect(0, H - EW, W, EW),
          wall_rect(0, 0, EW, H), wall_rect(W - EW, 0, EW, H)]

    # Bathroom east wall
    p.append(wall_rect(bath_x1, bath_y0, IW, bath_y1 - bath_y0))

    # Bathroom south + door gap
    p.append(wall_rect(bath_x0, bath_y1, bath_door_x - bath_x0, IW))
    bath_door_end = bath_door_x + DOOR_S
    p.append(wall_rect(bath_door_end, bath_y1, bath_x1 + IW - bath_door_end, IW))

    # Study south + door gap
    p.append(wall_rect(study_x0, study_y1, study_door_x - study_x0, IW))
    study_door_end = study_door_x + DOOR_S
    p.append(wall_rect(study_door_end, study_y1, study_x1 - study_door_end, IW))

    # Study east wall
    p.append(wall_rect(study_x1, study_y0, IW, study_y1 - study_y0 + IW))

    # Kitchen south wall: open to living west of bedroom; solid above bedroom north
    # Opening from kit_x0 to bed_x0 (open kitchen), wall from bed_x0 to kit_x1
    p.append(wall_rect(bed_x0, kit_y1, kit_x1 - bed_x0, IW))

    # Bedroom west wall + door
    p.append(wall_rect(bed_x0, bed_y0, IW, bed_door_y - bed_y0))
    bed_door_end = bed_door_y + DOOR
    p.append(wall_rect(bed_x0, bed_door_end, IW, bed_y1 - bed_door_end))

    # Bedroom south (balcony slider)
    p.append(wall_rect(bed_x0, bed_y1, bed_balc_door_x - bed_x0, IW))
    p.append(wall_rect(bed_balc_door_x + bed_slide_w, bed_y1,
                       bed_x1 - (bed_balc_door_x + bed_slide_w), IW))

    # Living south / left balcony
    p.append(wall_rect(ix0, balc_y0 - IW, liv_balc_door_x - ix0, IW))
    p.append(wall_rect(liv_balc_door_x + liv_slide_w, balc_y0 - IW,
                       balc_l_x1 - (liv_balc_door_x + liv_slide_w), IW))

    # Mid structural wall between balconies
    mid_x = balc_l_x1
    p.append(wall_rect(mid_x, balc_y0 - IW, bed_x0 - mid_x + IW, IW))
    p.append(wall_rect(mid_x, balc_y0 - IW, IW, iy1 - (balc_y0 - IW)))

    # Columns (load-bearing)
    for c in [
        (0, 0, EW, EW), (W - EW, 0, EW, EW), (0, H - EW, EW, EW), (W - EW, H - EW, EW, EW),
        (bath_x1 - 20, bath_y0, 200, 200),
        (study_x1 - 20, study_y0, 200, 200),
        (bed_x0 - 20, kit_y1 - 40, 240, 240),
        (bed_x0 - 20, bed_y1 - 60, 240, 200),
        (mid_x - 40, balc_y0 - IW, 200, 200),
        (W - EW - 20, iy0, 220, 220),
        (W - EW - 20, kit_y1 - 40, 220, 220),
    ]:
        p.append(column(*c))

    # Windows — preserve original locations
    p.append(window_horiz(bath_x0 + 100, 0, BATH_W - 200))
    p.append(window_horiz(study_x0 + 100, 0, STUDY_W - 200))
    # Entrance punch in kitchen north wall
    ent_w = 1000
    p.append(f'<rect fill="#ffffff" stroke="none" x="{entrance_x}" y="0" width="{ent_w}" height="{EW}"/>\n')
    # East wall window 515 from NE corner
    p.append(window_vert(W - EW, EW + 515, 1100))
    # Bedroom east window
    p.append(window_vert(W - EW, bed_y0 + 1800, 1800))
    # Balcony glazing
    p.append(window_horiz(balc_l_x0 + 80, H - EW, BALC_L_W - 160))
    p.append(window_horiz(balc_r_x0 + 80, H - EW, BALC_R_W - 280))
    # West living window
    p.append(window_vert(0, top_y1 + IW + 400, 2200))

    # Doors
    p.append(door_swing(entrance_x, EW, ent_w - 80, "N", 1))
    p.append(door_swing(bath_door_x, bath_y1, DOOR_S, "S", -1))
    p.append(door_swing(study_door_x, study_y1, DOOR_S, "S", 1))
    p.append(door_swing(bed_x0 + IW, bed_door_y, DOOR, "W", 1))
    p.append(f'<line class="door-leaf" x1="{liv_balc_door_x}" y1="{balc_y0-IW}" '
             f'x2="{liv_balc_door_x+liv_slide_w}" y2="{balc_y0-IW}"/>\n')
    p.append(f'<line class="door-leaf" x1="{bed_balc_door_x}" y1="{bed_y1}" '
             f'x2="{bed_balc_door_x+bed_slide_w}" y2="{bed_y1}"/>\n')

    # ----- Furniture -----
    # Bathroom: toilet west (≠ opposite south door), shower NE, basin on east wall
    # with ≥600mm clearance from door swing
    p.append(toilet(bath_x0 + 50, bath_y0 + 280))
    p.append(shower(bath_x1 - 960, bath_y0 + 80))
    p.append(washbasin(bath_x1 - 500, bath_y0 + 1050))

    # Study desk on east wall (not north window)
    p.append(f'<rect class="furn-fill" x="{study_x1-500:.1f}" y="{study_y0+400:.1f}" width="430" height="1100"/>\n')
    p.append(f'<rect class="furn" x="{study_x1-960:.1f}" y="{study_y0+650:.1f}" width="400" height="450"/>\n')

    # Kitchen
    p.append(kitchen_furniture())

    # Living sofa + table + TV
    sofa_x, sofa_y = ix0 + 160, top_y1 + IW + 500
    sofa_h = 2200
    p.append(sofa(sofa_x, sofa_y, 880, sofa_h))
    p.append(f'<rect class="furn-fill" x="{sofa_x+1000:.1f}" y="{sofa_y+600:.1f}" width="800" height="520"/>\n')
    # TV on bedroom west wall (living side), south of door with clearance
    tv_y = bed_door_end + 350
    tv_h = min(1800, bed_y1 - tv_y - 200)
    p.append(tv_unit(bed_x0 - 420, tv_y, 380, tv_h))

    # Dining
    din_cx = (ix0 + bed_x0) / 2
    din_cy = balc_y0 - IW - 1150
    p.append(dining_set(din_cx, din_cy))

    # Bedroom — head on north (kitchen wall), NOT opposite west door
    bed_w, bed_d = 1800, 2000
    bed_fx = bed_x0 + IW + (bed_x1 - bed_x0 - IW - bed_w) / 2
    bed_fy = bed_y0 + 550
    p.append(bed(bed_fx, bed_fy, bed_w, bed_d))
    p.append(nightstand(bed_fx - 500, bed_fy + 40))
    p.append(nightstand(bed_fx + bed_w + 50, bed_fy + 40))
    # Wardrobe on west wall south of door (≥700mm), not on east/south windows
    ward_y = bed_door_end + 700
    ward_h = min(2800, bed_y1 - ward_y - 250)
    p.append(wardrobe(bed_x0 + IW + 50, ward_y, 600, ward_h))

    # Balcony WM
    p.append(washing_machine(balc_l_x0 + 100, balc_y0 + 350))

    # Labels — placed in clear open floor, not overlapping furniture
    p.append(f'<text class="label" x="{(bath_x0+bath_x1)/2:.1f}" y="{(bath_y0+bath_y1)/2+520:.1f}">Bathroom</text>\n')
    p.append(f'<text class="label-sm" x="{(study_x0+study_x1)/2:.1f}" y="{study_y1-200:.1f}">Study</text>\n')
    p.append(f'<text class="label" x="{(kit_x0+bed_x0)/2+400:.1f}" y="{kit_y0+1100:.1f}">Kitchen</text>\n')
    p.append(f'<text class="label" x="{sofa_x+2000:.1f}" y="{sofa_y+sofa_h/2:.1f}">Living Room</text>\n')
    p.append(f'<text class="label" x="{din_cx+1600:.1f}" y="{din_cy:.1f}">Dining Room</text>\n')
    p.append(f'<text class="label" x="{(bed_x0+bed_x1)/2+80:.1f}" y="{bed_fy+bed_d+900:.1f}">Bedroom</text>\n')
    p.append(f'<text class="label" x="{(balc_l_x0+balc_l_x1)/2:.1f}" y="{(balc_y0+iy1)/2+50:.1f}">Balcony</text>\n')
    p.append(f'<text class="label" x="{(balc_r_x0+balc_r_x1)/2:.1f}" y="{(balc_y0+iy1)/2+50:.1f}">Balcony</text>\n')

    # Circulation
    live_cx = (ix0 + bed_x0) / 2 + 250
    p.append(f'<path class="circ-one" d="M {entrance_x+420:.1f} {EW+60:.1f} L {entrance_x+420:.1f} {kit_y1+400:.1f}"/>\n')
    p.append(f'<path class="circ" d="M {live_cx:.1f} {kit_y1+500:.1f} L {live_cx:.1f} {balc_y0-IW-1800:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {bed_x0-550:.1f} {bed_door_y+450:.1f} L {bed_x0+IW+450:.1f} {bed_door_y+450:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {bath_door_x+380:.1f} {bath_y1+IW+500:.1f} L {bath_door_x+380:.1f} {bath_y1-60:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {liv_balc_door_x+900:.1f} {balc_y0-IW-300:.1f} L {liv_balc_door_x+900:.1f} {balc_y0+300:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {bed_balc_door_x+900:.1f} {bed_y1-300:.1f} L {bed_balc_door_x+900:.1f} {bed_y1+300:.1f}"/>\n')
    p.append(f'<path class="circ-one" d="M {live_cx:.1f} {sofa_y+sofa_h+100:.1f} L {din_cx:.1f} {din_cy-650:.1f}"/>\n')

    # Dimensions
    p.append(dim_h(0, W, -400, str(W)))
    p.append(dim_h(0, bath_x1 + IW / 2, -180, str(BATH_W)))
    p.append(dim_h(study_x0, study_x1, -180, str(STUDY_W)))
    p.append(dim_h(bed_x0, W, -180, str(BED_W)))
    p.append(dim_h(kit_x0, W, kit_y0 + 80, str(int(W - kit_x0))))
    p.append(dim_h(balc_l_x0, balc_l_x1, H + 300, str(BALC_L_W)))
    p.append(dim_h(balc_r_x0, balc_r_x1, H + 300, str(BALC_R_W)))
    p.append(dim_h(ix0, bed_x0, top_y1 + IW + 220, str(int(bed_x0 - ix0))))
    p.append(dim_v(0, H, W + 380, str(H)))
    p.append(dim_v(bed_y0, bed_y1, W + 160, str(int(bed_y1 - bed_y0))))
    p.append(dim_v(bath_y0, bath_y1, -180, str(int(bath_y1 - bath_y0))))
    p.append(dim_v(balc_y0, H, -180, str(int(H - balc_y0))))
    liv_seg0 = top_y1 + IW
    p.append(dim_v(liv_seg0, liv_seg0 + 3720, -180, "3720"))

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
                     output_width=2800, output_height=2680)

    art = Path("/opt/cursor/artifacts")
    Image.open(png_path).save(art / "interior_furniture_plan.png")
    (art / "interior_furniture_plan.svg").write_bytes(svg_path.read_bytes())
    print(f"OK {png_path} ({png_path.stat().st_size} bytes)")
    print(f"Bedroom depth: {bed_y1 - bed_y0}")
    print(f"Balcony depth: {iy1 - balc_y0}")
    print(f"Kitchen width: {kit_x1 - kit_x0}")


if __name__ == "__main__":
    main()
