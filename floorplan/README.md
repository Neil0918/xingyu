# Interior Furniture Floor Plan

Modern minimal CAD furniture layout generated from the surveyed shell plan (9755 × 9325 mm).

## Outputs

- `interior_furniture_plan.svg` — vector CAD drawing
- `interior_furniture_plan.png` — high-resolution raster export (3600×3480)
- `generate_floorplan.py` — reproducible generator (mm units)

## Constraints honored

- Existing walls, load-bearing columns, doors, and windows unchanged
- Furniture only in open room areas; no new/removed partitions
- Room labels: Living Room, Dining, Kitchen, Bedroom, Bathroom, Study, Balcony
- Circulation arrows and dimension annotations
- Clearances ≥50 mm from walls; ≥600–900 mm circulation aisles
- Soft fill on soft furnishings; hard fill on casework
- Top-down orthographic 2D CAD plan view at 1:50
