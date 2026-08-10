# Furniture Layout Plan

Generates a modern minimalist furniture layout over the surveyed apartment shell
(**9755 × 9325 mm**).

## Output

- `artifacts/floorplan.png` — final deliverable (also copied to `floorplan/floorplan.png`)

## Regenerate

```bash
python3 floorplan/generate_floorplan.py
```

Requires: `Pillow`

## Constraints applied

- Walls, columns, doors, and windows stay fixed to the surveyed shell
- Furniture stays in clear floor area with ≥50 mm wall clearance
- Main circulation kept ≥900 mm (entrance → living → balcony; corridor → bedrooms / bathroom)
- Bed sizes 1800×2000 (master) / 1500×2000 (second); wardrobe depth 600; desk depth 600; sofa depth 900
