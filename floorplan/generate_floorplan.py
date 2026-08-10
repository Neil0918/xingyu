#!/usr/bin/env python3
"""
Modern minimalist furniture layout plan.
Walls, columns, doors and windows follow the surveyed shell (9755 × 9325 mm).
Furniture sits only in clear floor areas (≥50 mm wall clearance, ≥900 mm paths).
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Surveyed shell (mm)
# ---------------------------------------------------------------------------
W, H = 9755, 9325
# Exterior / partition chosen so annotated bays fit exactly:
# 180 + 1570 + 50 + 2305 + 50 + 2100 + 50 + 3270 + 180 = 9755
EW = 180
IW = 50
WALL_BALC = 240
# Visual wall thickness for exterior pouches (columns / heavy walls)
EW_DRAW = 220

# Annotated bay widths (top): 1570 | 2305 | 2100 | 3270
SECOND_W, MASTER_W, KITCHEN_W, LIVING_W = 1570, 2305, 2100, 3270

# Vertical annotations (left): 2360 | 1300 | 3720 | 1150
TOP_D, CORR_D, LOWER_D, BALC_D = 2360, 1300, 3720, 1150

# X layout — exact labeled clears
second_x0 = EW
second_x1 = second_x0 + SECOND_W
master_x0 = second_x1 + IW
master_x1 = master_x0 + MASTER_W
kit_x0 = master_x1 + IW
kit_x1 = kit_x0 + KITCHEN_W
liv_x0 = kit_x1 + IW
liv_x1 = liv_x0 + LIVING_W
assert liv_x1 + EW == W, (liv_x1 + EW, W)

# Y layout — north-up, Y increases south (screen)
top_y0 = EW
top_y1 = top_y0 + TOP_D                      # 2600
mid_y0 = top_y1                               # corridor partition north face
mid_y1 = top_y1 + IW                          # 2730
corr_y1 = mid_y1 + CORR_D                     # 4030
# Lower / study band height 3720 ending at living-south / balcony wall
balc_y1 = H - EW
balc_y0 = balc_y1 - BALC_D
liv_y1 = balc_y0 - WALL_BALC
liv_y0 = top_y0
# Master tall bay depth 3720 from north clear
master_y0_g = top_y0
master_y1_g = master_y0_g + 3720
study_y1 = liv_y1
# Study starts south of master / corridor band
study_y0 = max(corr_y1 + IW, master_y1_g)
# Prefer annotated lower depth when it fits above balcony wall
if study_y1 - LOWER_D >= corr_y1 + IW:
    study_y0 = min(study_y0, study_y1 - LOWER_D)

STUDY_W = 2545
study_x0 = EW
study_x1 = study_x0 + STUDY_W

# Bathroom — small enclosed room south of kitchen / east of corridor (central)
BATH_W, BATH_D = 1055, 1800
bath_x0 = kit_x0 + 40
bath_x1 = bath_x0 + BATH_W
bath_y0 = mid_y1 + 40
bath_y1 = bath_y0 + BATH_D

DOOR, DOOR_S, ENT_W = 900, 800, 1200
BALC_OPEN = 2800
CLR = 50


def font(size: int, chinese: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    paths = (
        ("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",)
        if chinese
        else (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        )
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


class Plan:
    def __init__(self, scale: float = 0.30, margin: int = 520):
        self.s = scale
        self.margin = margin
        self.title_w = 560
        self.pw = int(W * scale) + margin * 2 + self.title_w
        self.ph = int(H * scale) + margin * 2 + 160
        self.img = Image.new("RGB", (self.pw, self.ph), "#FFFFFF")
        self.dr = ImageDraw.Draw(self.img)
        self.origin = (margin, margin)
        self.f_title = font(34)
        self.f_lg = font(26)
        self.f_md = font(22)
        self.f_sm = font(18)
        self.f_dim = font(15)
        self.f_cn = font(24, chinese=True)
        self.meta: dict = {}

    def X(self, x: float) -> float:
        return self.origin[0] + x * self.s

    def Y(self, y: float) -> float:
        return self.origin[1] + y * self.s

    def rect(self, x, y, w, h, fill, outline="#111111", width=1):
        self.dr.rectangle(
            [self.X(x), self.Y(y), self.X(x + w), self.Y(y + h)],
            fill=fill, outline=outline, width=width,
        )

    def line(self, x1, y1, x2, y2, fill="#111111", width=2):
        self.dr.line([self.X(x1), self.Y(y1), self.X(x2), self.Y(y2)], fill=fill, width=width)

    def ellipse(self, x, y, w, h, fill=None, outline="#111111", width=1):
        self.dr.ellipse(
            [self.X(x), self.Y(y), self.X(x + w), self.Y(y + h)],
            fill=fill, outline=outline, width=width,
        )

    def text(self, x, y, text, f=None, fill="#111111", anchor="mm"):
        self.dr.text((self.X(x), self.Y(y)), text, font=f or self.f_md, fill=fill, anchor=anchor)

    def wall(self, x, y, w, h):
        if w <= 0 or h <= 0:
            return
        self.rect(x, y, w, h, fill="#1A1A1A", outline="#0D0D0D", width=1)

    def wall_v(self, x_face, y, h, thickness=None):
        """Vertical partition centered on face line for heavier CAD stroke."""
        t = thickness or max(IW, 110)
        self.wall(x_face - (t - IW) / 2, y, t, h)

    def wall_h(self, x, y_face, w, thickness=None):
        t = thickness or max(IW, 110)
        self.wall(x, y_face - (t - IW) / 2, w, t)

    def column(self, x, y, w=220, h=220):
        self.rect(x, y, w, h, fill="#111111", outline="#000000", width=1)

    def window_h(self, x, y, length, wall_t=EW):
        if length < 200:
            return
        self.rect(x, y, length, wall_t, fill="#FFFFFF", outline="#111111", width=1)
        for t in (0.30, 0.50, 0.70):
            yy = y + wall_t * t
            self.line(x + 30, yy, x + length - 30, yy, width=2)

    def window_v(self, x, y, length, wall_t=EW):
        if length < 200:
            return
        self.rect(x, y, wall_t, length, fill="#FFFFFF", outline="#111111", width=1)
        for t in (0.30, 0.50, 0.70):
            xx = x + wall_t * t
            self.line(xx, y + 30, xx, y + length - 30, width=2)

    def door_swing(self, cx, cy, w, orient: str, open_dir: int = 1):
        if orient == "N":
            hx = cx if open_dir > 0 else cx + w
            self.line(hx, cy, hx, cy + w, width=3)
            box = [self.X(hx - w), self.Y(cy), self.X(hx + w), self.Y(cy + w)]
            self.dr.arc(box, 0 if open_dir > 0 else 90, 90 if open_dir > 0 else 180, fill="#555555", width=2)
        elif orient == "S":
            hx = cx if open_dir > 0 else cx + w
            self.line(hx, cy, hx, cy - w, width=3)
            box = [self.X(hx - w), self.Y(cy - w), self.X(hx + w), self.Y(cy)]
            self.dr.arc(box, 270 if open_dir > 0 else 180, 360 if open_dir > 0 else 270, fill="#555555", width=2)
        elif orient == "W":
            hy = cy if open_dir > 0 else cy + w
            self.line(cx, hy, cx + w, hy, width=3)
            box = [self.X(cx), self.Y(hy - w), self.X(cx + w), self.Y(hy + w)]
            self.dr.arc(box, 0 if open_dir > 0 else 270, 90 if open_dir > 0 else 360, fill="#555555", width=2)
        else:
            hy = cy if open_dir > 0 else cy + w
            self.line(cx, hy, cx - w, hy, width=3)
            box = [self.X(cx - w), self.Y(hy - w), self.X(cx), self.Y(hy + w)]
            self.dr.arc(box, 90 if open_dir > 0 else 180, 180 if open_dir > 0 else 270, fill="#555555", width=2)

    def furn(self, x, y, w, h, fill="#E8E8E8"):
        self.rect(x, y, w, h, fill=fill, outline="#333333", width=1)

    def room_label(self, x, y, en: str, cn: str):
        self.text(x, y - 22, en, f=self.f_md, fill="#111111")
        self.text(x, y + 18, cn, f=self.f_cn, fill="#333333")

    def bed(self, x, y, w, d, head="N"):
        """Bed with headboard on N or W side. (w,d) = size along (X,Y)."""
        self.furn(x, y, w, d)
        if head == "N":
            self.rect(x, y, w, 110, fill="#CFCFCF", outline="#222222", width=1)
            pw = (w - 160) / 2
            self.rect(x + 50, y + 150, pw, 360, fill="#F7F7F7", outline="#333333", width=1)
            self.rect(x + 50 + pw + 60, y + 150, pw, 360, fill="#F7F7F7", outline="#333333", width=1)
            self.line(x + 30, y + d * 0.55, x + w - 30, y + d * 0.55, width=1)
        else:  # head west
            self.rect(x, y, 110, d, fill="#CFCFCF", outline="#222222", width=1)
            ph = (d - 160) / 2
            self.rect(x + 150, y + 50, 360, ph, fill="#F7F7F7", outline="#333333", width=1)
            self.rect(x + 150, y + 50 + ph + 60, 360, ph, fill="#F7F7F7", outline="#333333", width=1)
            self.line(x + w * 0.55, y + 30, x + w * 0.55, y + d - 30, width=1)

    def nightstand(self, x, y, s=400):
        self.furn(x, y, s, s)

    def wardrobe(self, x, y, w, d=600):
        self.furn(x, y, w, d)
        n = max(2, int(w / 450))
        for i in range(1, n):
            lx = x + i * w / n
            self.line(lx, y + 16, lx, y + d - 16, width=1)

    def desk(self, x, y, w, d=600):
        self.furn(x, y, w, d)
        self.rect(x + w / 2 - 200, y + d + 40, 400, 450, fill="#F0F0F0", outline="#222222", width=2)

    def bookshelf(self, x, y, w, d=350):
        self.furn(x, y, w, d)
        n = max(3, int(w / 320))
        for i in range(1, n):
            lx = x + i * w / n
            self.line(lx, y + 12, lx, y + d - 12, width=1)
        for j in (1, 2):
            ly = y + j * d / 3
            self.line(x + 8, ly, x + w - 8, ly, width=1)

    def sofa(self, x, y, w, d):
        self.furn(x, y, w, d)
        self.rect(x, y, 120, d, fill="#D0D0D0", outline="#222222", width=1)
        self.rect(x + 120, y, w - 120, 90, fill="#D0D0D0", outline="#222222", width=1)
        self.rect(x + 120, y + d - 90, w - 120, 90, fill="#D0D0D0", outline="#222222", width=1)
        for i in (1, 2):
            self.line(x + 130, y + i * d / 3, x + w - 8, y + i * d / 3, width=1)

    def tv_unit(self, x, y, w, h):
        self.furn(x, y, w, h)
        self.rect(x + 36, y + 50, w - 72, h - 100, fill="#F5F5F5", outline="#333333", width=1)

    def dining_set(self, x, y, tw, td):
        """Table + 4 chairs (2 each long side). Keep east walkway clear."""
        self.furn(x, y, tw, td)
        cw, cd = 420, 450
        # West side (toward kitchen wall) — tight to table, still ≥50 from wall via table placement
        for py in (y + 80, y + td - cd - 80):
            self.rect(x - cd - 40, py, cd, cw, fill="#F0F0F0", outline="#222222", width=2)
        # East side
        for py in (y + 80, y + td - cd - 80):
            self.rect(x + tw + 40, py, cd, cw, fill="#F0F0F0", outline="#222222", width=2)

    def kitchen(self):
        depth = 600
        kx0, ky0, kx1, ky1 = kit_x0 + IW, self.meta["kit_y0"], kit_x1, self.meta["kit_y1"]
        # L: west run + south run; ≥900 aisle on east
        self.furn(kx0 + CLR, ky0 + CLR, depth, ky1 - ky0 - 2 * CLR)
        sw = max(1400, (kx1 - kx0) - 2 * CLR - 950)
        sy = ky1 - CLR - depth
        self.furn(kx0 + CLR, sy, sw, depth)
        # Sink on south
        self.rect(kx0 + CLR + 200, sy + 70, 520, 440, fill="#F5F5F5", outline="#222222", width=1)
        self.ellipse(kx0 + CLR + 300, sy + 150, 300, 220, fill="#FFFFFF", outline="#222222", width=1)
        # Cooktop on west
        stx, sty = kx0 + CLR + 40, ky0 + CLR + 420
        self.rect(stx, sty, 520, 560, fill="#F5F5F5", outline="#222222", width=1)
        for bx, by in [(100, 120), (320, 120), (100, 340), (320, 340)]:
            self.ellipse(stx + bx, sty + by, 100, 100, outline="#333333", width=1)
        # Fridge
        self.furn(kx1 - CLR - 600, ky0 + CLR, 600, 650)
        self.line(kx1 - CLR - 300, ky0 + CLR + 20, kx1 - CLR - 300, ky0 + CLR + 630, width=1)

    def toilet(self, x, y):
        w, d = 400, 680
        self.furn(x, y, w, d)
        self.rect(x, y + d * 0.12, w * 0.28, d * 0.76, fill="#D6D6D6", outline="#222222", width=1)
        self.ellipse(x + w * 0.30, y + d * 0.22, w * 0.60, d * 0.56, fill="#FFFFFF", outline="#222222", width=1)

    def shower(self, x, y, w=880, d=880):
        self.rect(x, y, w, d, fill="#F0F0F0", outline="#222222", width=2)
        self.line(x, y, x + w, y + d, width=1)
        self.line(x + w, y, x, y + d, width=1)
        self.ellipse(x + w - 170, y + 70, 90, 90, outline="#333333", width=1)

    def basin(self, x, y, w=500, d=400):
        self.furn(x, y, w, d)
        self.ellipse(x + w * 0.18, y + d * 0.18, w * 0.64, d * 0.64, fill="#FFFFFF", outline="#222222", width=1)

    def washer(self, x, y):
        self.furn(x, y, 600, 600)
        self.ellipse(x + 90, y + 90, 420, 420, outline="#222222", width=2)
        self.ellipse(x + 180, y + 180, 240, 240, outline="#444444", width=1)

    def dim_h(self, x1, x2, y, label, tick=70):
        self.line(x1, y, x2, y, fill="#444444", width=1)
        self.line(x1, y - tick / 2, x1, y + tick / 2, fill="#444444", width=1)
        self.line(x2, y - tick / 2, x2, y + tick / 2, fill="#444444", width=1)
        self.text((x1 + x2) / 2, y - 28, label, f=self.f_dim, fill="#333333")

    def dim_v(self, y1, y2, x, label, tick=70):
        self.line(x, y1, x, y2, fill="#444444", width=1)
        self.line(x - tick / 2, y1, x + tick / 2, y1, fill="#444444", width=1)
        self.line(x - tick / 2, y2, x + tick / 2, y2, fill="#444444", width=1)
        self.dr.text((self.X(x - 34), self.Y((y1 + y2) / 2)), label, font=self.f_dim, fill="#333333", anchor="mm")

    def arrow(self, x1, y1, x2, y2, color="#333333"):
        self.line(x1, y1, x2, y2, fill=color, width=2)
        ang = math.atan2(y2 - y1, x2 - x1)
        L = 130
        for da in (0.4, -0.4):
            self.line(x2, y2, x2 - L * math.cos(ang + da), y2 - L * math.sin(ang + da), fill=color, width=2)

    # ------------------------------------------------------------------ shell
    def build_shell(self):
        # Exterior — draw heavier than clear EW for CAD weight
        self.wall(0, 0, W, EW_DRAW)
        self.wall(0, H - EW_DRAW, W, EW_DRAW)
        self.wall(0, 0, EW_DRAW, H)
        self.wall(W - EW_DRAW, 0, EW_DRAW, H)

        # Second bedroom east wall (full top depth) — shared with master
        self.wall_v(second_x1, top_y0, TOP_D)
        # Second bedroom south wall + door to corridor
        sec_door_x = second_x0 + 360
        self.wall_h(second_x0, mid_y0, sec_door_x - second_x0)
        self.wall_h(sec_door_x + DOOR_S, mid_y0, second_x1 - (sec_door_x + DOOR_S))

        # Master bedroom: tall middle-left bay 2305 × 3720 (N window → south wall)
        master_y0 = top_y0
        master_y1 = master_y0 + 3720
        # Master east wall with door into hall (bottom-right / mid-east)
        mas_door_y = mid_y1 + 200
        self.wall_v(master_x1, master_y0, mas_door_y - master_y0)
        self.wall_v(master_x1, mas_door_y + DOOR, master_y1 - (mas_door_y + DOOR))
        # Master south wall (separates master from study)
        self.wall_h(master_x0, master_y1 - IW, master_x1 - master_x0)
        # Continue west partition (second east) down through corridor into master west
        self.wall_v(second_x1, mid_y1, master_y1 - mid_y1)

        # Corridor south wall under second bedroom only → study north-west
        self.wall_h(second_x0, corr_y1, second_x1 - second_x0)

        # Study below master / under second — north wall already partly set
        # Study east wall with door from hall
        study_door_y = study_y0 + 400
        # Ensure study_y0 aligns to master south / corridor
        # study north = max(corr_y1+IW under second, master_y1 under master)
        self.wall_v(study_x1, study_y0, max(0, study_door_y - study_y0))
        self.wall_v(study_x1, study_door_y + DOOR, max(0, study_y1 - (study_door_y + DOOR)))

        # Partition between hall (under kitchen) and living
        hall_wall_y0 = mid_y1
        self.wall_v(liv_x0 - IW, hall_wall_y0, liv_y1 - hall_wall_y0)

        # Kitchen south wall — leave east pass ≥900
        kit_y0 = top_y0
        kit_y1 = top_y1 + 1100
        kit_pass = 1000
        self.wall_h(kit_x0, kit_y1, max(0, (kit_x1 - kit_pass) - kit_x0))
        # Kitchen east wall with opening into dining/living
        kit_open_y0 = kit_y0 + 180
        kit_open_h = 1100
        self.wall_v(kit_x1, kit_y0, max(0, kit_open_y0 - kit_y0))
        self.wall_v(kit_x1, kit_open_y0 + kit_open_h, max(0, kit_y1 - (kit_open_y0 + kit_open_h)))

        # Bathroom box
        self.wall_h(bath_x0, bath_y0, bath_x1 - bath_x0)
        self.wall_h(bath_x0, bath_y1 - IW, bath_x1 - bath_x0)
        self.wall_v(bath_x0, bath_y0, bath_y1 - bath_y0)
        bath_door_y = bath_y0 + 220
        self.wall_v(bath_x1 - IW, bath_y0, max(0, bath_door_y - bath_y0))
        self.wall_v(bath_x1 - IW, bath_door_y + DOOR_S, max(0, bath_y1 - (bath_door_y + DOOR_S)))

        # Balcony separator
        open_x = liv_x0 + max(0, (liv_x1 - liv_x0 - BALC_OPEN) / 2)
        self.wall(0, liv_y1, open_x, WALL_BALC)
        self.wall(open_x + BALC_OPEN, liv_y1, W - (open_x + BALC_OPEN), WALL_BALC)

        # Columns
        for c in [
            (0, 0, EW, EW), (W - EW, 0, EW, EW),
            (0, H - EW, EW, EW), (W - EW, H - EW, EW, EW),
            (second_x1 - 30, 0, 190, EW),
            (master_x1 - 30, 0, 190, EW),
            (kit_x1 - 30, 0, 190, EW),
            (study_x1 - 40, liv_y1, 220, WALL_BALC),
            (liv_x0 - 40, liv_y1, 220, WALL_BALC),
            (W - EW - 40, liv_y1, 220, WALL_BALC),
            (0, liv_y1, EW, WALL_BALC),
            (master_x1 - 40, corr_y1 - 40, 200, 200),
            (study_x1 - 40, study_y0 - 40, 200, 200),
            (liv_x0 - 40, kit_y1 - 40, 200, 200),
        ]:
            self.column(*c)

        # Windows (punch through drawn exterior thickness)
        self.window_h(second_x0 + 80, 0, SECOND_W - 160, EW_DRAW)
        self.window_h(master_x0 + 100, 0, MASTER_W - 200, EW_DRAW)
        self.window_h(kit_x0 + 80, 0, min(1400, KITCHEN_W - 160), EW_DRAW)
        entrance_x = liv_x0 + 260
        self.rect(entrance_x, 0, ENT_W, EW_DRAW, fill="#FFFFFF", outline="#111111", width=1)
        nx = entrance_x + ENT_W + 80
        if liv_x1 - nx > 400:
            self.window_h(nx, 0, min(1600, liv_x1 - nx - 60), EW_DRAW)
        self.window_v(W - EW_DRAW, liv_y0 + 500, 1600, EW_DRAW)
        self.window_v(W - EW_DRAW, liv_y1 - 2100, 1500, EW_DRAW)
        self.window_v(0, study_y0 + 300, 2000, EW_DRAW)
        self.window_h(study_x0 + 60, H - EW_DRAW, 1200, EW_DRAW)
        self.window_h(open_x - 100, H - EW_DRAW, BALC_OPEN + 600, EW_DRAW)

        # Doors
        self.door_swing(entrance_x, EW_DRAW, ENT_W - 40, "N", 1)
        self.door_swing(sec_door_x, mid_y1, DOOR_S, "S", -1)
        self.door_swing(master_x1 + IW, mas_door_y, DOOR, "W", 1)
        self.door_swing(study_x1 + IW, study_door_y, DOOR, "W", 1)
        self.door_swing(bath_x1, bath_door_y, DOOR_S, "E", 1)
        self.line(open_x, liv_y1 + WALL_BALC / 2, open_x + BALC_OPEN, liv_y1 + WALL_BALC / 2, width=3)
        self.line(kit_x1, kit_open_y0, kit_x1, kit_open_y0 + kit_open_h, width=3)
        self.text(entrance_x + ENT_W / 2, EW + 160, "W:1200", f=self.f_dim, fill="#333333")

        self.meta = dict(
            sec_door_x=sec_door_x,
            mas_door_y=mas_door_y,
            master_y0=master_y0,
            master_y1=master_y1,
            study_door_y=study_door_y,
            kit_y0=kit_y0,
            kit_y1=kit_y1,
            kit_open_y0=kit_open_y0,
            kit_open_h=kit_open_h,
            bath_door_y=bath_door_y,
            entrance_x=entrance_x,
            open_x=open_x,
        )

    def build_furniture(self):
        m = self.meta

        # Second bedroom — 1500×2000 bed, head north; leave south door clear
        bed_w, bed_d = 1500, 2000
        bx = second_x0 + CLR
        by = top_y0 + CLR
        self.bed(bx, by, bed_w, bed_d, head="N")
        # Nightstand at foot (south-west), clear of door swing on south-east
        self.nightstand(second_x0 + CLR, by + bed_d + 40, 350)
        # Wardrobe against east wall (depth 600 would eat bed; use 400 depth)
        self.wardrobe(second_x1 - CLR - 400, by + 40, 400, min(1400, bed_d - 80))

        # Master bedroom (tall 2305×3720) — 1800×2000 head west; NS + wardrobe south
        mb_along_x, mb_along_y = 2000, 1800
        mx = master_x0 + CLR
        my = m["master_y0"] + CLR + 420
        self.bed(mx, my, mb_along_x, mb_along_y, head="W")
        self.nightstand(master_x0 + CLR, my - 400 - 40, 400)
        self.nightstand(master_x0 + CLR, my + mb_along_y + 40, 400)
        # Wardrobe against south wall; keep clear of east door swing
        self.wardrobe(master_x0 + CLR, m["master_y1"] - IW - CLR - 600,
                      min(1800, MASTER_W - 2 * CLR - 200), 600)

        # Study — desk near west window, bookshelf on north wall, wardrobe south
        self.desk(study_x0 + CLR + 40, study_y0 + CLR + 80, 1500, 600)
        self.bookshelf(study_x0 + CLR + 1680, study_y0 + CLR, min(720, study_x1 - study_x0 - 1680 - CLR - 80), 350)
        self.wardrobe(study_x0 + CLR, study_y1 - CLR - 400, min(1800, STUDY_W - 2 * CLR - 200), 400)

        # Bathroom — shower NE, basin SE, toilet SW (all ≥50 from walls)
        self.shower(bath_x1 - IW - CLR - 800, bath_y0 + IW + CLR, 800, 800)
        self.basin(bath_x1 - IW - CLR - 480, bath_y1 - IW - CLR - 400, 480, 400)
        self.toilet(bath_x0 + IW + CLR, bath_y1 - IW - CLR - 680)

        # Kitchen
        self.kitchen()

        # Dining — upper living, against kitchen east; chairs not into main N–S walkway
        din_tw, din_td = 900, 1400
        din_x = liv_x0 + CLR + 80
        din_y = m["kit_y0"] + 300
        # Shift table so west chairs clear kitchen opening wall; east chairs leave ≥900 to sofa/TV path
        # Place table with west chairs in dining zone near kitchen opening
        din_x = kit_x1 + IW + CLR + 450 + 40  # room for west chairs
        # Ensure east chairs + 900 aisle to east wall furniture
        east_limit = liv_x1 - CLR - 400 - 900 - 450
        if din_x + din_tw > east_limit:
            din_tw = max(700, east_limit - din_x)
        self.dining_set(din_x, din_y, din_tw, din_td)

        # Living — sofa on west living wall south of dining, TV on east
        sofa_w, sofa_d = 900, 2200
        sx = liv_x0 + CLR
        sy = din_y + din_td + 450 + 200  # south of dining short-end chair zone
        if sy + sofa_d > liv_y1 - CLR - 80:
            sofa_d = max(1600, liv_y1 - CLR - 80 - sy)
        self.sofa(sx, sy, sofa_w, sofa_d)
        self.furn(sx + sofa_w + 180, sy + sofa_d / 2 - 300, 700, 600)
        tv_w, tv_h = 400, 1700
        self.tv_unit(liv_x1 - CLR - tv_w, sy + 100, tv_w, tv_h)

        # Balcony
        self.washer(liv_x0 + 100, balc_y0 + 180)
        self.furn(liv_x0 + 900, balc_y0 + CLR + 60, 1500, 450)

        self.meta.update(
            din_x=din_x, din_y=din_y, din_tw=din_tw, din_td=din_td,
            sx=sx, sy=sy, sofa_d=sofa_d,
        )

    def build_labels(self):
        m = self.meta
        self.room_label((second_x0 + second_x1) / 2, top_y1 - 180, "BEDROOM 2", "次卧")
        self.room_label(
            (master_x0 + master_x1) / 2,
            (m["master_y0"] + m["master_y1"]) / 2 + 500,
            "MASTER BEDROOM",
            "主卧",
        )
        self.room_label((study_x0 + study_x1) / 2, (study_y0 + study_y1) / 2 + 200, "STUDY", "书房")
        self.room_label(
            (kit_x0 + kit_x1) / 2 + 60,
            (m["kit_y0"] + m["kit_y1"]) / 2 - 40,
            "KITCHEN",
            "厨房",
        )
        self.room_label((bath_x0 + bath_x1) / 2, (bath_y0 + bath_y1) / 2, "BATHROOM", "卫生间")
        self.room_label(
            (liv_x0 + liv_x1) / 2 + 220,
            m["sy"] + m["sofa_d"] + 260,
            "LIVING ROOM",
            "客厅",
        )
        self.room_label(
            m["din_x"] + m["din_tw"] + 700,
            m["din_y"] + m["din_td"] / 2,
            "DINING",
            "餐厅",
        )
        self.room_label((liv_x0 + liv_x1) / 2, (balc_y0 + balc_y1) / 2, "BALCONY", "阳台")

        # Circulation
        ex = m["entrance_x"] + ENT_W / 2
        live_cx = liv_x0 + (liv_x1 - liv_x0) * 0.62
        self.arrow(ex, EW + 50, ex, mid_y1 + 350)
        self.arrow(ex, mid_y1 + 380, live_cx, mid_y1 + 380)
        self.arrow(live_cx, mid_y1 + 420, live_cx, m["sy"] - 60)
        self.arrow(live_cx, liv_y1 - 180, live_cx, balc_y0 + 120)
        self.arrow(m["sec_door_x"] + DOOR_S / 2, mid_y1 + 480,
                   m["sec_door_x"] + DOOR_S / 2, mid_y1 - 30)
        self.arrow(master_x1 + IW + 480, m["mas_door_y"] + DOOR / 2,
                   master_x1 - 60, m["mas_door_y"] + DOOR / 2)
        self.arrow(bath_x1 + 380, m["bath_door_y"] + DOOR_S / 2,
                   bath_x1 + 30, m["bath_door_y"] + DOOR_S / 2)
        self.arrow(study_x1 + IW + 480, m["study_door_y"] + DOOR / 2,
                   study_x1 - 60, m["study_door_y"] + DOOR / 2)

        # Dimensions (annotated survey values)
        self.dim_h(0, W, -300, str(W))
        self.dim_h(second_x0, second_x1, -140, str(SECOND_W))
        self.dim_h(master_x0, master_x1, -140, str(MASTER_W))
        self.dim_h(kit_x0, kit_x1, -140, str(int(kit_x1 - kit_x0)))
        self.dim_h(liv_x0, liv_x1, -140, str(int(liv_x1 - liv_x0)))
        self.dim_h(study_x0, study_x1, H + 150, str(STUDY_W))
        self.dim_h(m["open_x"], m["open_x"] + BALC_OPEN, H + 150, str(BALC_OPEN))
        # Balcony glazing span (survey ~5840 across living / hall south)
        self.dim_h(study_x1, liv_x1, H + 280, str(int(liv_x1 - study_x1)))
        self.dim_v(0, H, W + 170, str(H))
        self.dim_v(top_y0, top_y1, -170, str(TOP_D))
        self.dim_v(mid_y1, corr_y1, -170, str(CORR_D))
        self.dim_v(m["master_y0"], m["master_y1"], -170, "3720")
        self.dim_v(balc_y0, balc_y1, W + 80, str(BALC_D))
        self.dim_v(liv_y0, liv_y1, W + 80, str(int(liv_y1 - liv_y0)))

        # Scale
        sbx, sby = 180, H + 400
        self.rect(sbx, sby, 1000, 48, fill="#111111", outline="#111111")
        self.rect(sbx + 1000, sby, 1000, 48, fill="#FFFFFF", outline="#111111", width=2)
        self.text(sbx, sby + 110, "0", f=self.f_dim)
        self.text(sbx + 1000, sby + 110, "1000", f=self.f_dim)
        self.text(sbx + 2000, sby + 110, "2000 mm", f=self.f_dim)
        self.text(sbx + 1000, sby - 36, "SCALE 1:50", f=self.f_sm)
        self.text(W / 2, -430, "INTERIOR FURNITURE LAYOUT PLAN  ·  1:50", f=self.f_lg)
        self.text(W / 2, -370, "室内家具布置平面图", f=self.f_cn, fill="#444444")

    def build_title_block(self):
        tx = self.origin[0] + int(W * self.s) + 90
        ty = self.origin[1]
        tw = self.title_w - 50
        th = int(H * self.s)
        self.dr.rectangle([tx, ty, tx + tw, ty + th], outline="#111111", width=2)
        rows = [0, 170, 280, 390, 500, 610, 720, th]
        for y in rows:
            self.dr.line([tx, ty + y, tx + tw, ty + y], fill="#111111", width=1)
        cx = tx + tw / 2
        self.dr.text((cx, ty + 70), "WHY", font=self.f_title, fill="#111111", anchor="mm")
        self.dr.text((cx, ty + 115), "为什么设计事务所", font=self.f_cn, fill="#111111", anchor="mm")
        self.dr.text((cx, ty + 148), "WHY DESIGN STUDIO", font=self.f_dim, fill="#555555", anchor="mm")
        info = [
            ("PROJECT", "5555 Interior Layout"),
            ("DRAWING", "Furniture Plan"),
            ("SCALE", "1 : 50"),
            ("UNIT", "mm"),
            ("DATE", "2026.08"),
            ("SHEET", "A-01"),
        ]
        for i, (k, v) in enumerate(info):
            y0 = ty + rows[i + 1]
            self.dr.text((tx + 22, y0 + 30), k, font=self.f_dim, fill="#666666")
            self.dr.text((tx + 22, y0 + 72), v, font=self.f_sm, fill="#111111")

    def render(self) -> Image.Image:
        self.dr.rectangle([16, 16, self.pw - 16, self.ph - 16], outline="#111111", width=2)
        self.build_shell()
        self.build_furniture()
        self.build_labels()
        self.build_title_block()
        return self.img


def main():
    out_dir = Path("/workspace/artifacts")
    out_dir.mkdir(parents=True, exist_ok=True)
    img = Plan(scale=0.30, margin=520).render()
    out = out_dir / "floorplan.png"
    img.save(out, "PNG", optimize=True)
    Path("/opt/cursor/artifacts").mkdir(parents=True, exist_ok=True)
    img.save("/opt/cursor/artifacts/floorplan.png", "PNG", optimize=True)
    Path("/workspace/floorplan").mkdir(parents=True, exist_ok=True)
    img.save("/workspace/floorplan/floorplan.png", "PNG", optimize=True)
    size = out.stat().st_size
    print(f"Wrote {out} ({size} bytes, {img.size[0]}×{img.size[1]})")
    print(f"bays X: second {second_x0}-{second_x1}, master {master_x0}-{master_x1}, "
          f"kit {kit_x0}-{kit_x1}, liv {liv_x0}-{liv_x1} (W check {liv_x1 + EW})")
    print(f"Y: top {top_y0}-{top_y1}, corr {mid_y1}-{corr_y1}, study {study_y0}-{study_y1}, "
          f"liv_s {liv_y1}, balc {balc_y0}-{balc_y1}")
    if size < 50_000:
        raise SystemExit("PNG < 50KB")


if __name__ == "__main__":
    main()
