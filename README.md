# xingyu

Modern minimalist **1:50** interior furniture layout (CAD-style top view) for the surveyed apartment shell (**9755 × 9325 mm**).

## Output

- `artifacts/floorplan.png` — rendered plan (walls, columns, doors, and windows fixed; furniture, labels, dimensions)

## Regenerate

```bash
pip install -r requirements.txt
python floorplan/generate_floorplan.py
```

See `floorplan/README.md` for room list and constraints.
