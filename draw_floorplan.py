import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.font_manager as fm

# Create artifacts directory if it doesn't exist
os.makedirs('artifacts', exist_ok=True)

# Set up Chinese font
font_path = '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc'
if os.path.exists(font_path):
    prop = fm.FontProperties(fname=font_path)
    plt.rcParams['font.family'] = prop.get_name()
else:
    print("Warning: Chinese font not found, text might not render correctly.")

# Create figure and axis
fig, ax = plt.subplots(figsize=(22, 16.5), dpi=120)
ax.set_aspect('equal')

# Set background color to very light grey (blueprint border feel)
fig.patch.set_facecolor('#F5F6F8')
ax.set_facecolor('#FFFFFF')

# Hide axes for a clean presentation
ax.axis('off')

# Set limits with margins
ax.set_xlim(-1500, 13200)
ax.set_ylim(-1200, 10500)

# Colors
COLOR_LOAD_BEARING = '#2C3E50'  # Dark slate for load-bearing walls
COLOR_NON_LOAD = '#7F8C8D'     # Light grey for non-load-bearing walls
COLOR_FURNITURE_LINE = '#34495E' # Dark grey for furniture lines
COLOR_FURNITURE_FILL = '#ECF0F1' # Very light grey for furniture fill
COLOR_WINDOW = '#3498DB'         # Blue for windows
COLOR_DOOR = '#D35400'           # Orange/brown for doors
COLOR_DIMENSION = '#7F8C8D'      # Grey for dimension lines
COLOR_TEXT = '#2C3E50'           # Dark slate for text

# Helper to draw a wall (polygon)
def draw_wall(coords, load_bearing=True):
    color = COLOR_LOAD_BEARING if load_bearing else COLOR_NON_LOAD
    poly = patches.Polygon(coords, closed=True, facecolor=color, edgecolor='#1A252F', linewidth=1.5, zorder=3)
    ax.add_patch(poly)

# Helper to draw a window
def draw_window(x1, y1, x2, y2, thickness=120):
    # Draw window frame (outer box)
    dx = x2 - x1
    dy = y2 - y1
    length = np.hypot(dx, dy)
    angle = np.arctan2(dy, dx)
    
    # Create transform for rotation
    t = ax.transData
    
    # Draw double line or filled box for window
    rect = patches.Rectangle((x1, y1 - thickness/2), length, thickness, angle=np.degrees(angle),
                             facecolor='#EBF5FB', edgecolor=COLOR_WINDOW, linewidth=1.5, zorder=4)
    ax.add_patch(rect)
    
    # Draw center line
    mx1, my1 = x1 + (thickness/2)*np.sin(angle), y1 - (thickness/2)*np.cos(angle)
    mx2, my2 = x2 + (thickness/2)*np.sin(angle), y2 - (thickness/2)*np.cos(angle)
    # Draw inner glass lines
    rect_inner = patches.Rectangle((x1, y1 - thickness/6), length, thickness/3, angle=np.degrees(angle),
                                   facecolor='none', edgecolor=COLOR_WINDOW, linewidth=1, zorder=4)
    ax.add_patch(rect_inner)

# Helper to draw a door
def draw_door(x, y, size, angle_deg, swing_direction=1, zorder=4):
    # angle_deg: base angle of the wall the door is attached to
    # swing_direction: 1 for clockwise/inwards, -1 for counter-clockwise
    angle_rad = np.radians(angle_deg)
    
    # Draw door frame/post
    ax.plot(x, y, 'o', color=COLOR_DOOR, markersize=4, zorder=zorder)
    
    # Door leaf (the door itself, represented as a line)
    # Swung open at 90 degrees
    door_angle_rad = angle_rad + swing_direction * np.pi / 2
    dx = size * np.cos(door_angle_rad)
    dy = size * np.sin(door_angle_rad)
    ax.plot([x, x + dx], [y, y + dy], color=COLOR_DOOR, linewidth=2.5, zorder=zorder)
    
    # Door swing arc
    # Arc parameters: center, width, height, angle (rotation of ellipse), theta1, theta2
    if swing_direction == 1:
        theta1, theta2 = np.degrees(angle_rad), np.degrees(door_angle_rad)
    else:
        theta1, theta2 = np.degrees(door_angle_rad), np.degrees(angle_rad)
        
    if theta1 > theta2:
        theta1, theta2 = theta2, theta1
        
    arc = patches.Arc((x, y), size*2, size*2, angle=0, theta1=theta1, theta2=theta2,
                      color=COLOR_DOOR, linestyle='--', linewidth=1.5, zorder=zorder-1)
    ax.add_patch(arc)

# Helper to draw sliding doors
def draw_sliding_door(x1, y1, x2, y2, thickness=80):
    dx = x2 - x1
    dy = y2 - y1
    length = np.hypot(dx, dy)
    angle = np.arctan2(dy, dx)
    
    # Draw frame
    rect = patches.Rectangle((x1, y1 - thickness/2), length, thickness, angle=np.degrees(angle),
                             facecolor='none', edgecolor=COLOR_DOOR, linewidth=1.5, zorder=4)
    ax.add_patch(rect)
    
    # Draw two sliding panels
    half_len = length / 2
    p1 = patches.Rectangle((x1, y1 - thickness/4), half_len, thickness/2, angle=np.degrees(angle),
                           facecolor='#FDEDEC', edgecolor=COLOR_DOOR, linewidth=1.2, zorder=4)
    p2 = patches.Rectangle((x1 + half_len*np.cos(angle), y1 + half_len*np.sin(angle) - thickness/2), half_len, thickness/2, angle=np.degrees(angle),
                           facecolor='#FDEDEC', edgecolor=COLOR_DOOR, linewidth=1.2, zorder=4)
    ax.add_patch(p1)
    ax.add_patch(p2)

# Helper to draw dimension lines
def draw_dimension(x1, y1, x2, y2, text, offset=300, text_offset=100, horizontal=True):
    # Draw dimension line
    if horizontal:
        dy = offset
        ax.plot([x1, x2], [y1 + dy, y2 + dy], color=COLOR_DIMENSION, linewidth=1, zorder=2)
        # Extension lines
        ax.plot([x1, x1], [y1, y1 + dy + np.sign(offset)*100], color=COLOR_DIMENSION, linewidth=0.8, zorder=2)
        ax.plot([x2, x2], [y2, y2 + dy + np.sign(offset)*100], color=COLOR_DIMENSION, linewidth=0.8, zorder=2)
        # Slash ticks
        ax.plot([x1 - 50, x1 + 50], [y1 + dy - 50, y1 + dy + 50], color=COLOR_DIMENSION, linewidth=1.2, zorder=2)
        ax.plot([x2 - 50, x2 + 50], [y2 + dy - 50, y2 + dy + 50], color=COLOR_DIMENSION, linewidth=1.2, zorder=2)
        # Text
        ax.text((x1+x2)/2, y1 + dy + text_offset, text, ha='center', va='bottom', color=COLOR_TEXT, fontsize=9, zorder=5)
    else:
        dx = offset
        ax.plot([x1 + dx, x2 + dx], [y1, y2], color=COLOR_DIMENSION, linewidth=1, zorder=2)
        # Extension lines
        ax.plot([x1, x1 + dx + np.sign(offset)*100], [y1, y1], color=COLOR_DIMENSION, linewidth=0.8, zorder=2)
        ax.plot([x2, x2 + dx + np.sign(offset)*100], [y2, y2], color=COLOR_DIMENSION, linewidth=0.8, zorder=2)
        # Slash ticks
        ax.plot([x1 + dx - 50, x1 + dx + 50], [y1 - 50, y1 + 50], color=COLOR_DIMENSION, linewidth=1.2, zorder=2)
        ax.plot([x2 + dx - 50, x2 + dx + 50], [y2 - 50, y2 + 50], color=COLOR_DIMENSION, linewidth=1.2, zorder=2)
        # Text
        ax.text(x1 + dx + text_offset, (y1+y2)/2, text, ha='left', va='center', color=COLOR_TEXT, fontsize=9, rotation=270, zorder=5)

# Helper to draw a bed
def draw_bed(x, y, width, height, angle_deg=0):
    # x, y is bottom-left corner of the bed frame
    # width: along x, height: along y (before rotation)
    fig_rect = patches.Rectangle((x, y), width, height, facecolor='#EAFAF1', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
    ax.add_patch(fig_rect)
    
    # Headboard
    hb_height = 120
    hb = patches.Rectangle((x, y + height - hb_height), width, hb_height, facecolor='#D5F5E3', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    ax.add_patch(hb)
    
    # Pillows (two for double bed)
    p_width = (width - 300) / 2
    p_height = 400
    p1 = patches.Rectangle((x + 100, y + height - hb_height - p_height - 50), p_width, p_height, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    p2 = patches.Rectangle((x + 100 + p_width + 100, y + height - hb_height - p_height - 50), p_width, p_height, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    ax.add_patch(p1)
    ax.add_patch(p2)
    
    # Blanket fold line
    ax.plot([x, x + width], [y + height/2, y + height/2], color=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    ax.plot([x, x + width/2, x + width], [y + height/2, y + height/2 - 200, y + height/2], color=COLOR_FURNITURE_LINE, linewidth=1, linestyle=':', zorder=4)

# Helper to draw a toilet
def draw_toilet(x, y, orientation='N'):
    # orientation: N, S, E, W (direction the toilet faces)
    # Tank size: 500x200, Bowl size: 400x500
    # Let's draw centered around (x, y)
    if orientation == 'N':
        # Tank at bottom, bowl extending north
        tank = patches.Rectangle((x - 250, y - 350), 500, 200, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        bowl = patches.Ellipse((x, y - 50), 400, 500, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        lid = patches.Ellipse((x, y - 50), 340, 420, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    elif orientation == 'S':
        # Tank at top, bowl extending south
        tank = patches.Rectangle((x - 250, y + 150), 500, 200, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        bowl = patches.Ellipse((x, y - 100), 400, 500, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        lid = patches.Ellipse((x, y - 100), 340, 420, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    elif orientation == 'W':
        # Tank at right, bowl extending left
        tank = patches.Rectangle((x + 150, y - 250), 200, 500, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        bowl = patches.Ellipse((x - 50, y), 500, 400, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        lid = patches.Ellipse((x - 50, y), 420, 340, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    else:  # E
        # Tank at left, bowl extending right
        tank = patches.Rectangle((x - 350, y - 250), 200, 500, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        bowl = patches.Ellipse((x + 50, y), 500, 400, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        lid = patches.Ellipse((x + 50, y), 420, 340, facecolor='#F2F4F4', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
        
    ax.add_patch(tank)
    ax.add_patch(bowl)
    ax.add_patch(lid)

# Helper to draw a washbasin
def draw_basin(x, y, width, height, orientation='N'):
    # Countertop
    counter = patches.Rectangle((x, y), width, height, facecolor='#EBF5FB', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    ax.add_patch(counter)
    
    # Basin oval
    basin_w = width * 0.7
    basin_h = height * 0.6
    basin = patches.Ellipse((x + width/2, y + height/2), basin_w, basin_h, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
    ax.add_patch(basin)
    
    # Faucet (龙头)
    if orientation == 'N':
        ax.plot([x + width/2, x + width/2], [y + height - 50, y + height - 150], color=COLOR_FURNITURE_LINE, linewidth=2, zorder=4)
    elif orientation == 'S':
        ax.plot([x + width/2, x + width/2], [y + 50, y + 150], color=COLOR_FURNITURE_LINE, linewidth=2, zorder=4)
    elif orientation == 'W':
        ax.plot([x + width - 50, x + width - 150], [y + height/2, y + height/2], color=COLOR_FURNITURE_LINE, linewidth=2, zorder=4)
    else:  # E
        ax.plot([x + 50, x + 150], [y + height/2, y + height/2], color=COLOR_FURNITURE_LINE, linewidth=2, zorder=4)

# Helper to draw a sofa
def draw_sofa(x, y, width, height, orientation='E'):
    # Sofa body
    sofa = patches.Rectangle((x, y), width, height, facecolor='#FEF9E7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
    ax.add_patch(sofa)
    
    # Armrests and backrest depending on orientation
    arm_w = 150
    back_d = 150
    if orientation == 'E':
        # Backrest on the left (x side)
        back = patches.Rectangle((x, y), back_d, height, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        # Armrests top and bottom
        arm1 = patches.Rectangle((x + back_d, y), width - back_d, arm_w, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        arm2 = patches.Rectangle((x + back_d, y + height - arm_w), width - back_d, arm_w, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        ax.add_patch(back)
        ax.add_patch(arm1)
        ax.add_patch(arm2)
        
        # Cushions
        num_cushions = 3
        c_height = (height - 2 * arm_w) / num_cushions
        for i in range(num_cushions):
            cy = y + arm_w + i * c_height
            cushion = patches.Rectangle((x + back_d + 50, cy + 30), width - back_d - 100, c_height - 60, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
            ax.add_patch(cushion)
            
    elif orientation == 'W':
        # Backrest on the right
        back = patches.Rectangle((x + width - back_d, y), back_d, height, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        arm1 = patches.Rectangle((x, y), width - back_d, arm_w, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        arm2 = patches.Rectangle((x, y + height - arm_w), width - back_d, arm_w, facecolor='#F9E79F', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
        ax.add_patch(back)
        ax.add_patch(arm1)
        ax.add_patch(arm2)
        
        num_cushions = 3
        c_height = (height - 2 * arm_w) / num_cushions
        for i in range(num_cushions):
            cy = y + arm_w + i * c_height
            cushion = patches.Rectangle((x + 50, cy + 30), width - back_d - 100, c_height - 60, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
            ax.add_patch(cushion)

# Helper to draw a dining table
def draw_dining_table(x, y, width, height):
    # Table top
    table = patches.Rectangle((x, y), width, height, facecolor='#FBEEE6', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
    ax.add_patch(table)
    
    # Wood grain lines (decorative)
    ax.plot([x + 100, x + width - 100], [y + height/2, y + height/2], color=COLOR_FURNITURE_LINE, linewidth=0.5, linestyle='-', zorder=4)
    ax.plot([x + 100, x + width - 100], [y + height/3, y + height/2 - 100], color=COLOR_FURNITURE_LINE, linewidth=0.5, linestyle=':', zorder=4)
    ax.plot([x + 100, x + width - 100], [y + 2*height/3, y + height/2 + 100], color=COLOR_FURNITURE_LINE, linewidth=0.5, linestyle=':', zorder=4)
    
    # Chairs (4 chairs)
    chair_w = 400
    chair_d = 400
    # Top chairs
    chair1 = patches.Rectangle((x + width/4 - chair_w/2, y + height), chair_w, chair_d, facecolor='#F5CBA7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    chair2 = patches.Rectangle((x + 3*width/4 - chair_w/2, y + height), chair_w, chair_d, facecolor='#F5CBA7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    # Bottom chairs
    chair3 = patches.Rectangle((x + width/4 - chair_w/2, y - chair_d), chair_w, chair_d, facecolor='#F5CBA7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    chair4 = patches.Rectangle((x + 3*width/4 - chair_w/2, y - chair_d), chair_w, chair_d, facecolor='#F5CBA7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
    
    ax.add_patch(chair1)
    ax.add_patch(chair2)
    ax.add_patch(chair3)
    ax.add_patch(chair4)

# ==================== DRAWING THE WALLS ====================

# 1. Outer Walls (Load-bearing, 240mm thick)
# Left Wall
draw_wall([
    [-240, -240], [0, -240], [0, 8407], [-240, 8407]
], load_bearing=True)

# Top Left Setback Wall (Utility Balcony)
draw_wall([
    [-240, 8407], [1980, 8407], [1980, 8167], [-240, 8167]
], load_bearing=True)

# Wall between Utility Balcony and Bathroom 1
draw_wall([
    [-240, 7682], [1980, 7682], [1980, 7442], [-240, 7442]
], load_bearing=True)

# Wall between Bathroom 1 and Master Bedroom
draw_wall([
    [-240, 4962], [1980, 4962], [1980, 4722], [-240, 4722]
], load_bearing=True)

# Wall between Master Bedroom and Balcony
draw_wall([
    [-240, 1242], [2975, 1242], [2975, 1002], [-240, 1002]
], load_bearing=True)

# Bottom Wall (Balcony)
draw_wall([
    [-240, -240], [2975, -240], [2975, 0], [-240, 0]
], load_bearing=True)

# Right Wall (Living Room, Dining Room, Kitchen)
draw_wall([
    [9425, -240], [9705, -240], [9705, 9325], [9425, 9325]
], load_bearing=True)

# Top Wall (Kitchen)
draw_wall([
    [4285, 9085], [9705, 9085], [9705, 9325], [4285, 9325]
], load_bearing=True)

# Bottom Wall (Living Room)
draw_wall([
    [6155, -240], [9705, -240], [9705, 0], [6155, 0]
], load_bearing=True)

# Column between Dining and Living Room (Structural)
draw_wall([
    [6155, 4325], [6385, 4325], [6385, 4555], [6155, 4555]
], load_bearing=True)

# Column/Wall between Bedroom and Living Room
draw_wall([
    [2975, 1002], [3175, 1002], [3175, 4722], [2975, 4722]
], load_bearing=True)


# 2. Inner Walls (Non-load-bearing, 120mm - 200mm thick)
# Wall between Bathroom 1 and Bathroom 2
draw_wall([
    [1980, 4962], [2255, 4962], [2255, 7442], [1980, 7442]
], load_bearing=False)

# Wall between Bathroom 2 and Hallway
draw_wall([
    [3175, 4962], [3295, 4962], [3295, 6462], [3175, 6462]
], load_bearing=False)

# Wall between Hallway and Kitchen/Dining
draw_wall([
    [4165, 4722], [4285, 4722], [4285, 9085], [4165, 9085]
], load_bearing=False)

# Wall of Bathroom 2 top
draw_wall([
    [2255, 6462], [3295, 6462], [3295, 6582], [2255, 6582]
], load_bearing=False)


# ==================== DRAWING WINDOWS ====================

# 1. Utility Balcony Window (Top)
draw_window(400, 8287, 1600, 8287, thickness=120)

# 2. Bathroom 1 Window (Left)
draw_window(-120, 6400, -120, 7000, thickness=120)

# 3. Bedroom Balcony Window (Bottom)
draw_window(400, -120, 2600, -120, thickness=120)

# 4. Kitchen Window (Top Right)
draw_window(7000, 9205, 8500, 9205, thickness=120)

# 5. Living Room Balcony Window (Bottom Right)
draw_window(6800, -120, 8800, -120, thickness=120)


# ==================== DRAWING DOORS ====================

# 1. Main Entrance Door (Bottom Right)
draw_door(9425, 400, size=900, angle_deg=90, swing_direction=1)

# 2. Bedroom Door (Top Right of Bedroom)
draw_door(2975, 4500, size=900, angle_deg=90, swing_direction=1)

# 3. Bathroom 1 Door (Bottom Right of Bath 1)
draw_door(1980, 5100, size=750, angle_deg=90, swing_direction=1)

# 4. Bathroom 2 Door (Bottom of Bath 2)
draw_door(3175, 5100, size=700, angle_deg=90, swing_direction=1)

# 5. Sliding door to Bedroom Balcony
draw_sliding_door(600, 1122, 2400, 1122, thickness=80)

# 6. Sliding door to Kitchen
draw_sliding_door(4285, 6325, 5285, 6325, thickness=80)


# ==================== DRAWING FURNITURE ====================

# 1. Master Bedroom (主卧)
# Double Bed (1800 x 2000)
draw_bed(240, 2100, width=1800, height=2000)

# Nightstands (500 x 500)
# Nightstand 1 (Left of bed)
ns1 = patches.Rectangle((240, 1500), 500, 500, facecolor='#FADBD8', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(ns1)
# Nightstand 2 (Right of bed)
ns2 = patches.Rectangle((240, 4200), 500, 500, facecolor='#FADBD8', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(ns2)

# Wardrobe (衣柜 - 600mm deep, along the right wall)
wardrobe = patches.Rectangle((2375, 1500), 600, 2800, facecolor='#FCF3CF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(wardrobe)
# Add some lines to indicate sliding doors
ax.plot([2675, 2675], [1500, 4300], color=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
ax.plot([2375, 2975], [2900, 2900], color=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)


# 2. Master Balcony (主卧阳台)
# Lounge Chair
chair = patches.Rectangle((1000, 300), 600, 600, facecolor='#E5E7E9', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(chair)
# Small Table
table = patches.Circle((2000, 600), radius=250, facecolor='#F5CBA7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(table)
# Plants
plant1 = patches.Circle((400, 300), radius=150, facecolor='#2ECC71', edgecolor='#27AE60', linewidth=1, zorder=4)
plant2 = patches.Circle((2600, 300), radius=150, facecolor='#2ECC71', edgecolor='#27AE60', linewidth=1, zorder=4)
ax.add_patch(plant1)
ax.add_patch(plant2)


# 3. Bathroom 1 (卫生间1)
# Shower Area (淋浴区) with glass screen
shower_glass = patches.Rectangle((240, 6642), 1740, 80, facecolor='#EAECEE', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(shower_glass)
# Shower head symbol (drain)
drain = patches.Circle((1000, 7042), radius=80, facecolor='#BDC3C7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
ax.add_patch(drain)
# Toilet
draw_toilet(600, 5900, orientation='E')
# Washbasin
draw_basin(240, 4962, width=1200, height=600, orientation='N')


# 4. Bathroom 2 (卫生间2)
# Toilet
draw_toilet(2700, 5900, orientation='W')
# Washbasin
draw_basin(2255, 4962, width=800, height=500, orientation='N')


# 5. Utility Balcony (家政间)
# Washing Machine (洗衣机)
wm = patches.Rectangle((240, 7682), 600, 485, facecolor='#D6DBDF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(wm)
# Circle on washing machine
wm_circle = patches.Circle((540, 7924), radius=180, facecolor='none', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(wm_circle)
# Laundry Sink
draw_basin(840, 7682, width=800, height=485, orientation='N')


# 6. Kitchen (厨房)
# L-shaped countertop
# Top counter
kitchen_counter_top = patches.Rectangle((4285, 8485), 5140, 600, facecolor='#EAEDED', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(kitchen_counter_top)
# Right counter
kitchen_counter_right = patches.Rectangle((8825, 6325), 600, 2160, facecolor='#EAEDED', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(kitchen_counter_right)

# Refrigerator (冰箱)
fridge = patches.Rectangle((4400, 7685), 700, 800, facecolor='#D5D8DC', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(fridge)
# Refrigerator handle
ax.plot([5050, 5050], [7785, 8385], color=COLOR_FURNITURE_LINE, linewidth=3, zorder=4)

# Double Sink (水槽)
sink = patches.Rectangle((6000, 8485), 1000, 500, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(sink)
# Sink basins
sink_b1 = patches.Rectangle((6050, 8510), 420, 450, facecolor='#EAECEE', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
sink_b2 = patches.Rectangle((6530, 8510), 420, 450, facecolor='#EAECEE', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
ax.add_patch(sink_b1)
ax.add_patch(sink_b2)

# Stove (灶台) and Range Hood
stove = patches.Rectangle((8825, 7200), 500, 800, facecolor='#D5D8DC', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.2, zorder=4)
ax.add_patch(stove)
# Burners
b1 = patches.Circle((9075, 7400), radius=120, facecolor='#566573', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
b2 = patches.Circle((9075, 7800), radius=120, facecolor='#566573', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
ax.add_patch(b1)
ax.add_patch(b2)


# 7. Dining Room (餐厅)
# Dining Table and Chairs
draw_dining_table(6500, 5000, width=1600, height=900)


# 8. Living Room (客厅)
# Sofa (L-shaped)
# Main straight part
draw_sofa(4600, 1500, width=800, height=2400, orientation='E')
# L-part (chaise lounge at the bottom)
chaise = patches.Rectangle((5400, 1500), 1000, 800, facecolor='#FEF9E7', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(chaise)
chaise_cushion = patches.Rectangle((5450, 1550), 900, 700, facecolor='#FFFFFF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1, zorder=4)
ax.add_patch(chaise_cushion)

# Coffee Table (茶几)
coffee_table = patches.Rectangle((6000, 2000), 1200, 600, facecolor='#E5E7E9', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(coffee_table)

# TV Cabinet (电视柜)
tv_cabinet = patches.Rectangle((9225, 1500), 200, 2000, facecolor='#D5F5E3', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(tv_cabinet)
# TV Screen
tv = patches.Rectangle((9285, 1800), 60, 1400, facecolor='#2C3E50', edgecolor='#1A252F', linewidth=1.5, zorder=4)
ax.add_patch(tv)

# Armchair / Single Sofa
armchair = patches.Rectangle((4800, 4200), 700, 700, facecolor='#EBDEF0', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(armchair)

# Shoe Cabinet (鞋柜) near entrance
shoe_cabinet = patches.Rectangle((8400, 240), 900, 400, facecolor='#FCF3CF', edgecolor=COLOR_FURNITURE_LINE, linewidth=1.5, zorder=4)
ax.add_patch(shoe_cabinet)


# ==================== ROOM LABELS (CHINESE) ====================

def add_room_label(x, y, name, english_name):
    ax.text(x, y + 100, name, ha='center', va='center', fontsize=14, fontweight='bold', color='#2C3E50', zorder=5)
    ax.text(x, y - 100, english_name, ha='center', va='center', fontsize=10, color='#7F8C8D', zorder=5)

add_room_label(1300, 3100, "主卧", "MASTER BEDROOM")
add_room_label(1300, 600, "主卧阳台", "BALCONY")
add_room_label(1100, 5800, "主卫", "MASTER BATH")
add_room_label(2700, 5400, "客卫", "GUEST BATH")
add_room_label(1100, 7924, "家政间", "LAUNDRY")
add_room_label(6800, 7400, "厨房", "KITCHEN")
add_room_label(7300, 5450, "餐厅", "DINING ROOM")
add_room_label(6800, 3100, "客厅", "LIVING ROOM")
add_room_label(3700, 5800, "过道", "HALLWAY")
add_room_label(8800, 600, "玄关", "FOYER")


# ==================== DIMENSION ANNOTATIONS ====================

# Top Dimensions
draw_dimension(0, 8407, 1980, 8407, "1980", offset=600, horizontal=True)
draw_dimension(1980, 8407, 2255, 8407, "275", offset=600, horizontal=True)
draw_dimension(2255, 8407, 4165, 8407, "1910", offset=600, horizontal=True)
draw_dimension(4165, 8407, 4285, 8407, "120", offset=600, horizontal=True)
draw_dimension(4285, 9325, 6385, 9325, "2100", offset=400, horizontal=True)
draw_dimension(6385, 9325, 9425, 9325, "3040", offset=400, horizontal=True)
draw_dimension(0, 9325, 9705, 9325, "总宽 9705", offset=1000, horizontal=True)

# Bottom Dimensions
draw_dimension(0, 0, 2975, 0, "2975", offset=-600, horizontal=True)
draw_dimension(2975, 0, 3175, 0, "200", offset=-600, horizontal=True)
draw_dimension(3175, 0, 6155, 0, "2980", offset=-600, horizontal=True)
draw_dimension(6155, 0, 9425, 0, "3270", offset=-600, horizontal=True)
draw_dimension(0, 0, 9705, 0, "总宽 9705", offset=-1000, horizontal=True)

# Left Dimensions
draw_dimension(0, 0, 0, 1002, "1002", offset=-600, horizontal=False)
draw_dimension(0, 1242, 0, 4722, "3480", offset=-600, horizontal=False)
draw_dimension(0, 4962, 0, 7442, "2480", offset=-600, horizontal=False)
draw_dimension(0, 7682, 0, 8167, "485", offset=-600, horizontal=False)
draw_dimension(0, 0, 0, 8407, "总深 8407", offset=-1000, horizontal=False)

# Right Dimensions
draw_dimension(9705, 0, 9705, 9325, "总深 9325", offset=600, horizontal=False)


# ==================== CIRCULATION PATHS (DASHED LINES WITH ARROWS) ====================

# 1. Living Circulation (Blue)
# Entrance -> Living Room -> Hallway -> Bedroom
circ_living_x = [8800, 6800, 3700, 3700, 1300]
circ_living_y = [600, 3100, 3100, 5800, 3100]
ax.plot(circ_living_x, circ_living_y, color='#3498DB', linestyle='--', linewidth=2.5, zorder=5, label='居住动线 (Living)')
# Draw arrowhead
ax.annotate('', xy=(1300, 3200), xytext=(1500, 3100),
            arrowprops=dict(arrowstyle="->", color='#3498DB', lw=2.5, connectionstyle="arc3,rad=.2"), zorder=5)

# 2. Housework Circulation (Red)
# Kitchen -> Dining -> Hallway -> Laundry
circ_work_x = [6800, 7300, 3700, 1100]
circ_work_y = [7400, 5450, 5800, 7924]
ax.plot(circ_work_x, circ_work_y, color='#E74C3C', linestyle='--', linewidth=2.5, zorder=5, label='家务动线 (Housework)')

# 3. Social Circulation (Green)
# Entrance -> Living Room -> Dining Room -> Guest Bath
circ_social_x = [8800, 6800, 7300, 2700]
circ_social_y = [600, 3100, 5450, 5400]
ax.plot(circ_social_x, circ_social_y, color='#2ECC71', linestyle='--', linewidth=2.5, zorder=5, label='访客动线 (Social)')


# ==================== TITLE BLOCK (RIGHT SIDE) ====================

# Title block background
tb_bg = patches.Rectangle((10500, -240), 2200, 9565, facecolor='#FFFFFF', edgecolor='#2C3E50', linewidth=2, zorder=6)
ax.add_patch(tb_bg)

# Draw lines and text in title block
def add_tb_text(y, text, fontsize=11, fontweight='normal', color='#2C3E50'):
    ax.text(11600, y, text, ha='center', va='center', fontsize=fontsize, fontweight=fontweight, color=color, zorder=7)

# Company Logo
ax.text(11600, 8800, "WHY", ha='center', va='center', fontsize=32, fontweight='bold', color='#2C3E50', zorder=7)
ax.text(11600, 8400, "为什么设计事务所", ha='center', va='center', fontsize=14, fontweight='bold', color='#2C3E50', zorder=7)
ax.plot([10600, 12600], [8100, 8100], color='#2C3E50', linewidth=1.5, zorder=7)

# Project Info
add_tb_text(7700, "项目信息 / PROJECT INFO", fontsize=12, fontweight='bold')
add_tb_text(7300, "项目编号: 5555", fontsize=11)
add_tb_text(6900, "项目名称: 现代简约住宅平面布置", fontsize=11)
ax.plot([10600, 12600], [6500, 6500], color='#2C3E50', linewidth=1.5, zorder=7)

# Drawing Info
add_tb_text(6100, "图纸信息 / DRAWING INFO", fontsize=12, fontweight='bold')
add_tb_text(5700, "图纸内容: 室内平面布置图", fontsize=11)
add_tb_text(5300, "图纸编号: ID-01", fontsize=11)
ax.plot([10600, 12600], [4900, 4900], color='#2C3E50', linewidth=1.5, zorder=7)

# Design Info
add_tb_text(4500, "设计团队 / DESIGN TEAM", fontsize=12, fontweight='bold')
add_tb_text(4100, "设计师: AI Agent", fontsize=11)
add_tb_text(3700, "审核: Senior Designer", fontsize=11)
ax.plot([10600, 12600], [3300, 3300], color='#2C3E50', linewidth=1.5, zorder=7)

# Date & Scale
add_tb_text(2900, "日期 & 比例 / DATE & SCALE", fontsize=12, fontweight='bold')
add_tb_text(2500, "日期: 2026-08-10", fontsize=11)
add_tb_text(2100, "比例: 1:50", fontsize=11)
ax.plot([10600, 12600], [1700, 1700], color='#2C3E50', linewidth=1.5, zorder=7)

# Signatures / Notes
add_tb_text(1300, "说明 & 签章 / NOTES", fontsize=12, fontweight='bold')
add_tb_text(900, "本图纸版权归事务所所有", fontsize=10, color='#7F8C8D')
add_tb_text(600, "施工前须现场核对尺寸", fontsize=10, color='#7F8C8D')


# ==================== LEGEND & NORTH ARROW ====================

# Legend (Bottom Left)
leg_bg = patches.Rectangle((-1200, 1500), 800, 1800, facecolor='#FFFFFF', edgecolor='#7F8C8D', linewidth=1, zorder=6)
ax.add_patch(leg_bg)
ax.text(-800, 3100, "图例 / LEGEND", ha='center', va='center', fontsize=11, fontweight='bold', color=COLOR_TEXT, zorder=7)

# Legend items
def add_legend_item(y, color, text, is_line=False):
    if is_line:
        ax.plot([-1100, -800], [y, y], color=color, linestyle='--', linewidth=2.5, zorder=7)
    else:
        rect = patches.Rectangle((-1100, y - 100), 300, 200, facecolor=color, edgecolor='#1A252F', linewidth=1, zorder=7)
        ax.add_patch(rect)
    ax.text(-700, y, text, ha='left', va='center', fontsize=10, color=COLOR_TEXT, zorder=7)

add_legend_item(2700, COLOR_LOAD_BEARING, "承重墙 (Wall)")
add_legend_item(2400, COLOR_NON_LOAD, "非承重墙 (Wall)")
add_legend_item(2100, '#3498DB', "居住动线", is_line=True)
add_legend_item(1800, '#E74C3C', "家务动线", is_line=True)


# North Arrow (Top Right)
# Center of North Arrow
nx, ny = 10000, 8500
# Draw circle
north_circle = patches.Circle((nx, ny), radius=300, facecolor='none', edgecolor='#2C3E50', linewidth=1.5, zorder=6)
ax.add_patch(north_circle)
# Draw arrow
ax.polygon = patches.Polygon([[nx, ny + 250], [nx - 80, ny - 150], [nx, ny - 50], [nx + 80, ny - 150]], closed=True, facecolor='#2C3E50', edgecolor='#2C3E50', zorder=7)
ax.add_patch(ax.polygon)
# Draw "N" text
ax.text(nx, ny + 400, "N", ha='center', va='center', fontsize=16, fontweight='bold', color='#2C3E50', zorder=7)


# Save the figure
plt.savefig('artifacts/floorplan.png', facecolor=fig.get_facecolor(), bbox_inches='tight', pad_inches=0.5)
plt.savefig('artifacts/floorplan.svg', facecolor=fig.get_facecolor(), bbox_inches='tight', pad_inches=0.5)
print("Floor plan saved successfully to artifacts/floorplan.png and artifacts/floorplan.svg")
