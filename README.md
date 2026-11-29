# CPAP hose anchor: editable model

Rebuilt from the original Tinkercad STLs (in `original/`). All sizes are in millimetres.

## Versions
- **v4 (current, in `out/`)**: the end lips on the hose top (HT-4c/4d) and their rounded corners now
  hang the full 5 mm height of the hose bottom wings (HB-3/HB-4), so they cover the wing ends completely.
  The front and back lips (HT-4a/4b) still hang 4 mm.
- **v3 (`versions/v3_magnets_0.6mm/`)**: every magnet sits 0.6 mm from the face it attracts through,
  instead of 0.9 to 1.3 mm, for a stronger hold. The blanket bottom now has a right way up: its magnets
  sit close to the face that goes against the fabric. The STL export also seals the small seams at
  rounded corners.
- **v2 (`versions/v2_round_hose_hole/`)**: the hose hole is a true 22 mm cylinder (for a 21 mm hose,
  plus 1 mm of clearance), split exactly half-and-half between the hose top and hose bottom
  pieces, with a uniform 2.5 mm wall and chamfered entry edges. The magnet pockets are now
  round, for 12 x 3 mm disc magnets. The wing magnets moved 0.25 mm outward to keep
  2 mm of plastic between each magnet and the hose hole.
- **v1 (`versions/v1_matches_tinkercad/`)**: a faithful copy of the Tinkercad design.

Main settings: `hose_d` (hose size), `hose_clear` (extra room), `hose_wall` (wall thickness).

- `REFERENCE.md`: names and codes for every piece and feature (BB, BT, HB, HT, H). Use them when asking for changes.
- `hose_anchor.py`: the model. Change a number in `P = dict(...)`, then run it again.
- `out/`: printable STL and STEP files for the four pieces.
- `previews/`: renders (`render_assembly.py`, `render_section.py`).

```bash
pip install cadquery trimesh matplotlib networkx
python3 hose_anchor.py && python3 render_assembly.py && python3 render_section.py
```

The magnet pockets are sealed inside the parts. Pause the print at the layer
just above each pocket, drop in the magnets, then resume the print.
