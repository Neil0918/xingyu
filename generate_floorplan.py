import os
import svgwrite
import cairosvg

# Define dimensions and scale
# Bounding box of the apartment in mm: Width = 9725, Height = 9325
# Canvas size: 1600 x 1200
# Main drawing area: X = 50 to 1250, Y = 50 to 1150 (Width = 1200, Height = 1100)
# We want to center the floor plan with margins for dimensions
Scale = 0.095  # px/mm
Offset_X = 188.0
Offset_Y = 157.0

def to_px(x, y):
    """Convert mm coordinates to SVG pixel coordinates (inverting Y axis)"""
    x_px = Offset_X + x * Scale
    y_px = Offset_Y + (9325 - y) * Scale
    return x_px, y_px

def main():
    # Create SVG drawing
    dwg = svgwrite.Drawing('artifacts/floorplan.svg', size=('1600', '1200'))
    
    # Define styles and markers
    dwg.defs.add(dwg.style("""
        .border { stroke: #000000; stroke-width: 2px; fill: none; }
        .title-block { stroke: #000000; stroke-width: 1.5px; fill: none; }
        .title-text { font-family: 'SimSun', 'STSong', 'Liberation Serif', serif; font-size: 14px; fill: #000000; }
        .title-logo { font-family: 'SimSun', 'STSong', 'Liberation Serif', serif; font-size: 28px; font-weight: bold; fill: #000000; }
        .wall { fill: #222222; stroke: #000000; stroke-width: 1.5px; }
        .inner-wall { fill: #444444; stroke: #000000; stroke-width: 1.2px; }
        .window { fill: #e6f7ff; stroke: #1890ff; stroke-width: 1.5px; }
        .window-glass { stroke: #1890ff; stroke-width: 0.8px; }
        .door-swing { stroke: #8c8c8c; stroke-width: 1.2px; fill: none; stroke-dasharray: 4,4; }
        .door-leaf { stroke: #595959; stroke-width: 2px; fill: none; }
        .furniture { fill: #fafafa; stroke: #595959; stroke-width: 1px; }
        .furniture-detail { stroke: #8c8c8c; stroke-width: 0.6px; fill: none; }
        .room-label { font-family: 'Microsoft YaHei', 'Heiti SC', sans-serif; font-size: 16px; font-weight: bold; fill: #111111; text-anchor: middle; }
        .room-sub { font-family: 'Microsoft YaHei', 'Heiti SC', sans-serif; font-size: 11px; fill: #666666; text-anchor: middle; }
        .dim-line { stroke: #cf1322; stroke-width: 0.8px; fill: none; }
        .dim-tick { stroke: #cf1322; stroke-width: 1px; }
        .dim-text { font-family: 'Arial', sans-serif; font-size: 10px; fill: #cf1322; text-anchor: middle; }
        .flow-line { stroke: #fa8c16; stroke-width: 1.5px; fill: none; stroke-dasharray: 5,5; }
    """))

    # Add arrowhead marker for circulation flow lines
    marker_arrow = dwg.marker(id='arrow', insert=(10, 5), size=(10, 10), orient='auto')
    marker_arrow.add(dwg.path(d='M0,0 L10,5 L0,10 Z', fill='#fa8c16'))
    dwg.defs.add(marker_arrow)

    # 1. Background
    dwg.add(dwg.rect(insert=(0, 0), size=('1600', '1200'), fill='#ffffff'))

    # 2. Outer Border & Title Block
    dwg.add(dwg.rect(insert=(20, 20), size=(1560, 1160), class_='border'))
    dwg.add(dwg.rect(insert=(1320, 20), size=(260, 1160), class_='title-block'))

    # Title Block Grid & Content
    y_grid = [20, 180, 260, 340, 420, 500, 580, 660, 1180]
    for i in range(len(y_grid) - 1):
        dwg.add(dwg.line(start=(1320, y_grid[i]), end=(1580, y_grid[i]), stroke='#000000', stroke_width='1.5'))

    # Logo / Company Name
    dwg.add(dwg.text("WHY", insert=(1450, 80), class_='title-logo', text_anchor='middle'))
    dwg.add(dwg.text("为什么设计事务所", insert=(1450, 120), class_='title-text', font_size='16px', font_weight='bold', text_anchor='middle'))
    dwg.add(dwg.text("WHY DESIGN STUDIO", insert=(1450, 145), class_='title-text', font_size='10px', text_anchor='middle'))

    # Project Info
    labels = [
        ("项目名称 / PROJECT", "5555 室内平面布置"),
        ("图纸内容 / DRAWING", "完整家具平面布置图"),
        ("比例 / SCALE", "1 : 100"),
        ("日期 / DATE", "2026.08"),
        ("设计师 / DESIGNER", "室内平面布置 Agent"),
        ("图纸编号 / NO.", "A-01")
    ]
    for idx, (lbl, val) in enumerate(labels):
        y_start = y_grid[idx + 1]
        dwg.add(dwg.text(lbl, insert=(1340, y_start + 25), class_='title-text', font_size='10px', fill='#555555'))
        dwg.add(dwg.text(val, insert=(1340, y_start + 55), class_='title-text', font_size='14px', font_weight='bold'))

    # 3. Draw Outer Walls (厚度 240mm)
    # We will draw them as polygons or thick lines. Let's define the wall polygons.
    # Outer Wall Polygons (X_mm, Y_mm)
    # Master Bedroom & Balcony Left Wall: X=800 to 1040, Y=0 to 7170
    # Bathroom Left Wall: X=800 to 1040, Y=4720 to 7170
    # Top Wall (Bathroom): X=800 to 2630, Y=6930 to 7170
    # Top Step Wall: X=2360 to 2630, Y=7170 to 9325
    # Top Wall (Kitchen & Entrance): X=2630 to 8240, Y=9085 to 9325
    # Kitchen Right Wall: X=8000 to 8240, Y=4720 to 9325
    # Living Room Top Wall Extension: X=8240 to 9725, Y=4480 to 4720
    # Living Room Right Wall: X=9485 to 9725, Y=0 to 4720
    # Bottom Wall: X=800 to 9725, Y=0 to 240
    
    # Let's write a helper to draw wall polygons
    def draw_wall_poly(points):
        px_points = [to_px(pt[0], pt[1]) for pt in points]
        dwg.add(dwg.polygon(px_points, class_='wall'))

    # Outer wall segments
    # Left Wall (Balcony to Bathroom)
    draw_wall_poly([(800, 0), (1040, 0), (1040, 7170), (800, 7170)])
    # Top-Left Wall (Bathroom Top)
    draw_wall_poly([(1040, 6930), (2630, 6930), (2630, 7170), (1040, 7170)])
    # Small Toilet Left Wall
    draw_wall_poly([(2360, 4720), (2630, 4720), (2630, 6930), (2360, 6930)])
    # Step Wall going up to Kitchen
    draw_wall_poly([(2360, 7170), (2630, 7170), (2630, 9325), (2360, 9325)])
    # Top Wall (Kitchen & Entrance)
    draw_wall_poly([(2630, 9085), (8240, 9085), (8240, 9325), (2630, 9325)])
    # Kitchen Right Wall
    draw_wall_poly([(8000, 4720), (8240, 4720), (8240, 9085), (8000, 9085)])
    # Living Room Top-Right Wall Extension
    draw_wall_poly([(8240, 4480), (9725, 4480), (9725, 4720), (8240, 4720)])
    # Living Room Right Wall
    draw_wall_poly([(9485, 0), (9725, 0), (9725, 4480), (9485, 4480)])
    # Bottom Wall
    draw_wall_poly([(800, 0), (9725, 0), (9725, 240), (800, 240)])

    # 4. Draw Inner Partition Walls (厚度 120mm - 200mm)
    # Bedroom/Living Room Wall: X=3175 to 3375, Y=1000 to 4720
    draw_wall_poly([(3175, 1000), (3375, 1000), (3375, 4720), (3175, 4720)])
    # Bedroom/Bathroom Wall: X=1040 to 3175, Y=4520 to 4720
    draw_wall_poly([(1040, 4520), (3175, 4520), (3175, 4720), (1040, 4720)])
    # Guest Toilet Partition Wall (vertical): X=3540 to 3660, Y=4720 to 7170
    draw_wall_poly([(3540, 4720), (3660, 4720), (3660, 7170), (3540, 7170)])
    # Guest Toilet Top Wall (horizontal): X=2630 to 3540, Y=6930 to 7170
    draw_wall_poly([(2630, 6930), (3540, 6930), (3540, 7170), (2630, 7170)])

    # 5. Draw Windows
    # Windows are represented by thin parallel lines with glass hatching or light blue fill.
    def draw_window(x1, y1, x2, y2, orientation='H'):
        p1 = to_px(x1, y1)
        p2 = to_px(x2, y2)
        # Draw window frame
        dwg.add(dwg.rect(insert=(min(p1[0], p2[0]), min(p1[1], p2[1])), 
                         size=(abs(p1[0] - p2[0]), abs(p1[1] - p2[1])), 
                         class_='window'))
        # Draw glass lines
        if orientation == 'H':
            y_mid = (p1[1] + p2[1]) / 2
            dwg.add(dwg.line(start=(p1[0], y_mid), end=(p2[0], y_mid), class_='window-glass'))
        else:
            x_mid = (p1[0] + p2[0]) / 2
            dwg.add(dwg.line(start=(x_mid, p1[1]), end=(x_mid, p2[1]), class_='window-glass'))

    # Bedroom Balcony Window (Bottom-Left): X=1200 to 2800, Y=0 to 100
    draw_window(1200, 0, 2800, 100, 'H')
    # Living Room Window (Bottom-Right): X=5000 to 8500, Y=0 to 100
    draw_window(5000, 0, 8500, 100, 'H')
    # Master Bathroom Window: X=800, Y=6000 to 6800
    draw_window(800, 6000, 900, 6800, 'V')
    # Kitchen Window: X=8140 to 8240, Y=7500 to 8500
    draw_window(8140, 7500, 8240, 8500, 'V')

    # 6. Draw Doors (Door frame, door leaf, and swing arc)
    def draw_door(x_hinge, y_hinge, width, angle, swing_dir='CW'):
        """
        Draw a door swing.
        angle: 0 (right), 90 (up), 180 (left), 270 (down)
        swing_dir: 'CW' (clockwise) or 'CCW' (counter-clockwise)
        """
        p_hinge = to_px(x_hinge, y_hinge)
        w_px = width * Scale
        
        # Calculate door leaf end point
        import math
        rad = math.radians(angle)
        p_leaf_end = (p_hinge[0] + w_px * math.cos(rad), p_hinge[1] - w_px * math.sin(rad)) # Inverted Y in SVG
        
        # Draw door leaf
        dwg.add(dwg.line(start=p_hinge, end=p_leaf_end, class_='door-leaf'))
        
        # Draw swing arc
        # We can use SVG path for arc
        # Start of arc is the door leaf end, end of arc is the fully open position
        # For simplicity, we can draw a 90-degree arc
        start_angle = angle
        if swing_dir == 'CW':
            end_angle = angle - 90
            sweep_flag = 1
        else:
            end_angle = angle + 90
            sweep_flag = 0
            
        rad_end = math.radians(end_angle)
        p_arc_end = (p_hinge[0] + w_px * math.cos(rad_end), p_hinge[1] - w_px * math.sin(rad_end))
        
        path_data = f"M {p_leaf_end[0]} {p_leaf_end[1]} A {w_px} {w_px} 0 0 {sweep_flag} {p_arc_end[0]} {p_arc_end[1]}"
        dwg.add(dwg.path(d=path_data, class_='door-swing'))

    # Entrance Door: X=3660, Y=9085, width=900, hinges on the left, opens inwards (down-right)
    draw_door(3660, 9085, 900, 270, 'CCW')
    # Bedroom Door: X=3175, Y=4400, width=900, hinges on the right, opens inwards (down-left)
    draw_door(3175, 4400, 900, 180, 'CW')
    # Master Bathroom Door: X=2100, Y=4720, width=750, hinges on the left, opens inwards (up-left)
    draw_door(2100, 4720, 750, 90, 'CCW')
    # Guest Toilet Door: X=3400, Y=4720, width=750, hinges on the right, opens inwards (up-right)
    draw_door(3400, 4720, 750, 90, 'CW')
    # Sliding Door to Balcony (Bedroom): X=1500 to 2500, Y=1000
    p1 = to_px(1500, 1000)
    p2 = to_px(2500, 1000)
    dwg.add(dwg.line(start=(p1[0], p1[1]-3), end=(p2[0], p1[1]-3), stroke='#8c8c8c', stroke_width=2))
    dwg.add(dwg.line(start=(p1[0], p1[1]+3), end=(p2[0], p1[1]+3), stroke='#d9d9d9', stroke_width=2))

    # 7. Draw Furniture
    # Let's draw furniture with nice details and fills
    
    # Helper to draw a rectangle in mm
    def draw_furn_rect(x, y, w, h, fill='#fafafa', stroke='#595959', stroke_width=1):
        p1 = to_px(x, y)
        p2 = to_px(x + w, y - h) # Y goes down in SVG
        dwg.add(dwg.rect(insert=(min(p1[0], p2[0]), min(p1[1], p2[1])), 
                         size=(abs(p1[0] - p2[0]), abs(p1[1] - p2[1])), 
                         fill=fill, stroke=stroke, stroke_width=stroke_width))

    # Helper to draw a circle in mm
    def draw_furn_circle(cx, cy, r, fill='#fafafa', stroke='#595959', stroke_width=1):
        p = to_px(cx, cy)
        r_px = r * Scale
        dwg.add(dwg.circle(center=p, r=r_px, fill=fill, stroke=stroke, stroke_width=stroke_width))

    # Master Bedroom Furniture
    # Bed: 1800x2000, headboard against left wall (X=1040)
    # Bed starts at X=1040, Y=3700, width=2000 (along X), height=1800 (along Y)
    draw_furn_rect(1040, 3700, 2000, 1800, fill='#f9f9f9')
    # Pillows
    draw_furn_rect(1140, 3600, 400, 500, fill='#ffffff', stroke_width=0.8)
    draw_furn_rect(1140, 3000, 400, 500, fill='#ffffff', stroke_width=0.8)
    # Blanket fold line
    p_fold1 = to_px(1700, 3700)
    p_fold2 = to_px(1700, 1900)
    dwg.add(dwg.line(start=p_fold1, end=p_fold2, class_='furniture-detail'))
    
    # Bedside Tables: 500x500
    draw_furn_rect(1040, 4200, 500, 500)
    draw_furn_rect(1040, 2400, 500, 500)
    
    # Wardrobe (衣柜): Depth 600, along the right wall of the bedroom
    # X from 2575 to 3175, Y from 1000 to 4520
    draw_furn_rect(2575, 4520, 600, 3520, fill='#f5f5f5')
    # Wardrobe sliding door lines
    p_w1 = to_px(2575, 2760)
    p_w2 = to_px(3175, 2760)
    dwg.add(dwg.line(start=p_w1, end=p_w2, class_='furniture-detail'))

    # Balcony Furniture
    # Washing Machine (洗衣机): 600x600, bottom-left of balcony
    draw_furn_rect(1040, 800, 600, 600, fill='#f0f0f0')
    draw_furn_circle(1340, 500, 220, fill='none', stroke_width=0.8)
    # Laundry Sink: 500x600, next to washing machine
    draw_furn_rect(1640, 800, 500, 600)
    draw_furn_circle(1890, 500, 150, fill='none', stroke_width=0.8)

    # Master Bathroom Furniture
    # Toilet: 700x400, against left wall (X=1040)
    draw_furn_rect(1040, 6500, 700, 450, fill='#ffffff')
    draw_furn_circle(1240, 6275, 150, fill='#ffffff')
    # Sink: 800x500, against left wall, below toilet
    draw_furn_rect(1040, 5500, 800, 500, fill='#ffffff')
    draw_furn_rect(1140, 5400, 600, 350, fill='none', stroke_width=0.8)
    # Shower area: separated by glass partition at X=1800
    p_sh1 = to_px(1800, 4720)
    p_sh2 = to_px(1800, 6930)
    dwg.add(dwg.line(start=p_sh1, end=p_sh2, stroke='#1890ff', stroke_width=1.5)) # Glass partition
    # Shower head (circle and lines)
    draw_furn_circle(2100, 5825, 80, fill='none')
    draw_furn_circle(2100, 5825, 20, fill='#595959')

    # Guest Toilet Furniture
    # Toilet: 700x400, against left wall (X=2630)
    draw_furn_rect(2630, 6500, 700, 450, fill='#ffffff')
    draw_furn_circle(2830, 6275, 150, fill='#ffffff')
    # Sink: 600x500, against left wall, below toilet
    draw_furn_rect(2630, 5500, 600, 500, fill='#ffffff')
    draw_furn_rect(2680, 5400, 500, 350, fill='none', stroke_width=0.8)

    # Kitchen Furniture
    # L-shaped countertop
    # Top counter: X from 5900 to 8000, Y from 9085 to 8485 (depth 600)
    draw_furn_rect(5900, 9085, 2100, 600, fill='#f5f5f5')
    # Right counter: X from 7400 to 8000, Y from 8485 to 6000 (depth 600)
    draw_furn_rect(7400, 8485, 600, 2485, fill='#f5f5f5')
    # Sink: on the top counter
    draw_furn_rect(6400, 9085, 800, 500, fill='#ffffff')
    draw_furn_rect(6500, 9035, 300, 400, fill='none', stroke_width=0.8)
    draw_furn_rect(6850, 9035, 300, 400, fill='none', stroke_width=0.8)
    # Stove: on the right counter
    draw_furn_rect(7450, 7500, 500, 800, fill='#ffffff')
    draw_furn_circle(7700, 7300, 150, fill='none')
    draw_furn_circle(7700, 6900, 150, fill='none')
    # Refrigerator: 900x700, at X=5900 to 6800, Y=6000 to 6700
    draw_furn_rect(5900, 6700, 900, 700, fill='#e6f7ff')
    # Bar counter (吧台): X from 4500 to 5900, Y from 4720 to 5320 (depth 600)
    draw_furn_rect(4500, 5320, 1400, 600, fill='#fafafa')
    # Two bar stools (吧椅)
    draw_furn_circle(4900, 4400, 200, fill='#ffffff')
    draw_furn_circle(5500, 4400, 200, fill='#ffffff')

    # Living Room Furniture
    # Sofa: Large L-shaped or straight sofa
    # Let's draw a large straight sofa: X from 5000 to 7800, Y from 2000 to 2800 (depth 800)
    draw_furn_rect(5000, 2800, 2800, 800, fill='#f0f2f5')
    # Sofa cushions
    draw_furn_rect(5100, 2700, 800, 600, fill='none', stroke_width=0.8)
    draw_furn_rect(6000, 2700, 800, 600, fill='none', stroke_width=0.8)
    draw_furn_rect(6900, 2700, 800, 600, fill='none', stroke_width=0.8)
    # Coffee Table (茶几): X from 5400 to 7400, Y from 1000 to 1500
    draw_furn_rect(5400, 1500, 2000, 500, fill='#ffffff')
    # Plant (绿植): near sofa
    draw_furn_circle(4700, 2600, 250, fill='#f6ffed', stroke='#52c41a')
    # Armchair: X from 4200 to 4800, Y from 1200 to 1800
    draw_furn_rect(4100, 1800, 700, 600, fill='#f0f2f5')
    # TV Cabinet (电视柜): X from 9085 to 9485 (depth 400), Y from 1000 to 3800
    draw_furn_rect(9085, 3800, 400, 2800, fill='#f5f5f5')
    # TV: on the cabinet
    draw_furn_rect(9235, 3300, 100, 1800, fill='#222222')

    # Dining Area Furniture
    # Dining Table: 1400x800, X from 3800 to 5200, Y from 3200 to 4000
    draw_furn_rect(3800, 4000, 1400, 800, fill='#fafafa')
    # 4 Dining Chairs
    draw_furn_rect(4000, 4300, 400, 300, fill='#ffffff')
    draw_furn_rect(4600, 4300, 400, 300, fill='#ffffff')
    draw_furn_rect(4000, 3200, 400, 300, fill='#ffffff')
    draw_furn_rect(4600, 3200, 400, 300, fill='#ffffff')

    # 8. Room Labels (Bold Chinese Name + English/Area Subtitle)
    labels_data = [
        ("主 卧", "MASTER BEDROOM", 2000, 2600),
        ("阳 台", "BALCONY", 2000, 500),
        ("主 卫", "MASTER BATHROOM", 1580, 5200),
        ("客 卫", "GUEST TOILET", 3110, 5200),
        ("厨 房", "KITCHEN", 6900, 6500),
        ("客 厅", "LIVING ROOM", 6400, 2300),
        ("餐 厅", "DINING AREA", 4500, 3600)
    ]
    for name, sub, x_mm, y_mm in labels_data:
        p = to_px(x_mm, y_mm)
        dwg.add(dwg.text(name, insert=(p[0], p[1] - 10), class_='room-label'))
        dwg.add(dwg.text(sub, insert=(p[0], p[1] + 15), class_='room-sub'))

    # 9. Draw Dimension Lines
    # We will draw professional CAD dimension lines with tick marks and text.
    def draw_dimension(x1, y1, x2, y2, offset, label, orientation='H'):
        p1 = to_px(x1, y1)
        p2 = to_px(x2, y2)
        
        if orientation == 'H':
            # Dimension line is horizontal, offset is vertical in pixels
            y_dim = p1[1] + offset
            # Draw main dimension line
            dwg.add(dwg.line(start=(p1[0], y_dim), end=(p2[0], y_dim), class_='dim-line'))
            # Draw extension lines
            dwg.add(dwg.line(start=(p1[0], p1[1]), end=(p1[0], y_dim + (5 if offset > 0 else -5)), class_='dim-line'))
            dwg.add(dwg.line(start=(p2[0], p2[1]), end=(p2[0], y_dim + (5 if offset > 0 else -5)), class_='dim-line'))
            # Draw tick marks (slanted lines)
            dwg.add(dwg.line(start=(p1[0] - 5, y_dim + 5), end=(p1[0] + 5, y_dim - 5), class_='dim-tick'))
            dwg.add(dwg.line(start=(p2[0] - 5, y_dim + 5), end=(p2[0] + 5, y_dim - 5), class_='dim-tick'))
            # Draw text
            dwg.add(dwg.text(label, insert=((p1[0] + p2[0]) / 2, y_dim - 5), class_='dim-text'))
        else:
            # Dimension line is vertical, offset is horizontal in pixels
            x_dim = p1[0] + offset
            # Draw main dimension line
            dwg.add(dwg.line(start=(x_dim, p1[1]), end=(x_dim, p2[1]), class_='dim-line'))
            # Draw extension lines
            dwg.add(dwg.line(start=(p1[0], p1[1]), end=(x_dim + (5 if offset > 0 else -5), p1[1]), class_='dim-line'))
            dwg.add(dwg.line(start=(p2[0], p2[1]), end=(x_dim + (5 if offset > 0 else -5), p2[1]), class_='dim-line'))
            # Draw tick marks (slanted lines)
            dwg.add(dwg.line(start=(x_dim - 5, p1[1] + 5), end=(x_dim + 5, p1[1] - 5), class_='dim-tick'))
            dwg.add(dwg.line(start=(x_dim - 5, p2[1] + 5), end=(x_dim + 5, p2[1] - 5), class_='dim-tick'))
            # Draw text (rotated)
            text_x = x_dim - 5 if offset < 0 else x_dim + 12
            dwg.add(dwg.text(label, insert=(text_x, (p1[1] + p2[1]) / 2 + 4), class_='dim-text', 
                             transform=f"rotate(-90, {text_x}, {(p1[1] + p2[1]) / 2})"))

    # Top Dimensions (Horizontal, offset upwards)
    # Bathroom Width: 1560
    draw_dimension(800, 7170, 2360, 7170, -40, "1560", 'H')
    # Guest Toilet + Corridor: 2300
    draw_dimension(2360, 7170, 4660, 7170, -40, "2300", 'H')
    # Kitchen Width: 2100
    draw_dimension(5900, 9325, 8000, 9325, -40, "2100", 'H')
    # Total Top Width: 7440
    draw_dimension(800, 7170, 8240, 9325, -80, "7440", 'H')

    # Bottom Dimensions (Horizontal, offset downwards)
    # Balcony Left Offset: 800
    draw_dimension(0, 0, 800, 0, 40, "800", 'H')
    # Bedroom Width: 2375
    draw_dimension(800, 0, 3175, 0, 40, "2375", 'H')
    # Wall: 200
    draw_dimension(3175, 0, 3375, 0, 40, "200", 'H')
    # Living Room Part 1: 2570
    draw_dimension(3375, 0, 5945, 0, 40, "2570", 'H')
    # Wall: 230
    draw_dimension(5945, 0, 6175, 0, 40, "230", 'H')
    # Living Room Part 2: 3270
    draw_dimension(6175, 0, 9445, 0, 40, "3270", 'H')
    # Total Bottom Width: 9725
    draw_dimension(0, 0, 9725, 0, 80, "9725", 'H')

    # Left Dimensions (Vertical, offset leftwards)
    # Balcony Height: 1000
    draw_dimension(800, 0, 800, 1000, -40, "1000", 'V')
    # Bedroom Height: 3720
    draw_dimension(800, 1000, 800, 4720, -40, "3720", 'V')
    # Bathroom Height: 2450
    draw_dimension(800, 4720, 800, 7170, -40, "2450", 'V')
    # Total Left Height: 7170
    draw_dimension(800, 0, 800, 7170, -80, "7170", 'V')

    # Right Dimensions (Vertical, offset rightwards)
    # Living Room Height: 4720
    draw_dimension(9725, 0, 9725, 4720, 40, "4720", 'V')
    # Kitchen Height: 4605
    draw_dimension(8240, 4720, 8240, 9325, 40, "4605", 'V')
    # Total Right Height: 9325
    draw_dimension(9725, 0, 8240, 9325, 80, "9325", 'V')

    # 10. Draw Circulation Flow Lines (动线)
    # Dotted lines with arrowheads showing the movement flow
    def draw_flow(points):
        px_points = [to_px(pt[0], pt[1]) for pt in points]
        # Draw path
        path_data = "M " + " L ".join([f"{pt[0]} {pt[1]}" for pt in px_points])
        dwg.add(dwg.path(d=path_data, class_='flow-line', marker_end='url(#arrow)'))

    # Entrance to Dining / Living Room
    draw_flow([(4100, 8800), (4100, 6000), (4500, 4500)])
    # Dining Area to Kitchen
    draw_flow([(4500, 4500), (5500, 5000), (6200, 6200)])
    # Living Room to Bedroom
    draw_flow([(6200, 2400), (4500, 3200), (3400, 4200), (2800, 4200)])
    # Bedroom to Master Bathroom
    draw_flow([(2000, 3200), (2000, 4800)])
    # Living Room to Guest Toilet
    draw_flow([(6200, 2400), (4500, 3200), (3200, 4800)])

    # Save SVG file
    dwg.save()
    print("SVG floor plan successfully generated!")

    # Convert SVG to PNG
    cairosvg.svg2png(url='artifacts/floorplan.svg', write_to='artifacts/floorplan.png')
    print("PNG floor plan successfully generated from SVG!")

if __name__ == '__main__':
    main()
