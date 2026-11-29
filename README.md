# CPAP hose anchor: editable model

Rebuilt from the original Tinkercad STLs (in `original/`). All sizes are in millimetres.

## Versions
- **v2 (current, in `out/`)**: the hose hole is a true 22 mm cylinder (for a 21 mm hose,
  plus 1 mm of clearance), split exactly half-and-half between the hose top and hose bottom
  pieces, with a uniform 2.5 mm wall and chamfered entry edges. The magnet pockets are now
  round, for 12 x 3 mm disc magnets. The wing magnets moved 0.25 mm outward to keep
  2 mm of plastic between each magnet and the hose hole.
- **v1 (`versions/v1_matches_tinkercad/`)**: a faithful copy of the Tinkercad design.

Main settings: `hose_d` (hose size), `hose_clear` (extra room), `hose_wall` (wall thickness).

- `hose_anchor.py`: the model. Change a number in `P = dict(...)`, then run it again.
- `out/`: printable STL and STEP files for the four pieces.
- `previews/`: renders (`render_assembly.py`, `render_section.py`).

```bash
pip install cadquery trimesh matplotlib networkx
python3 hose_anchor.py && python3 render_assembly.py && python3 render_section.py
```

The magnet pockets are sealed inside the parts. Pause the print at the layer
just above each pocket, drop in the magnets, then resume the print.
