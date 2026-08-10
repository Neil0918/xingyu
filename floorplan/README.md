# Interior Furniture Floor Plan

Modern minimal CAD furniture layout generated from the surveyed shell plan.

## Outputs

- `interior_furniture_plan.svg` — vector CAD drawing
- `interior_furniture_plan.png` — raster export
- `generate_floorplan.py` — reproducible generator (mm units)

## Constraints honored

- Existing walls, load-bearing columns, doors, and windows unchanged
- Furniture only in open room areas; no new/removed partitions
- Room labels: Living Room, Dining Room, Kitchen, Bedroom, Bathroom, Balcony
- Circulation arrows and dimension annotations
- Clearances 600–900 mm; wardrobe not on window; bed head not opposite door;
  toilet not opposite door; stove not against window
- Monochrome line work, light gray wall fill, no legend/title block
