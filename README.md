# CPAP hose anchor: editable model

Rebuilt from the original Tinkercad STLs (in `original/`). All sizes are in millimetres.

## Downloading the print files from GitHub

On GitHub, clicking an STL opens a 3D preview page. Saving that page, for example with right-click and
"Save link as", gives you a web page named `.stl`, and Bambu Studio reports "file does not contain any
geometry data". To get the real file:
- **One file:** open it in `out/`, then click the **Download raw file** button (the down arrow, top right).
- **Everything:** on the main project page, click the green **Code** button, then **Download ZIP**.

`out/` contains each piece as STL, as 3MF (Bambu Studio's own format) and as STEP. `out/All_Pieces.3mf` has
all four pieces in one file.

## Versions
- **v8 (current, in `out/`)**: alignment dots (3 mm wide, 0.4 mm deep) recessed in the centre of
  BB-1 and BT-1, the faces that go against the blanket. The rule is: the dots face each other.
- **v7 (`versions/v7_all_square_pockets/`)**: every magnet pocket is square (12.5 x 12.5 x 3, with 0.6 mm covers), in
  all four pieces, including HT.
- **v6 (`versions/v6_square_pockets_side_print/`)**: square 12.5 x 12.5 magnet pockets in BB, BT and HB, which are printed on
  their side. The magnet drops in edge-first, and the straight walls keep the slot open until it is full.
  HT, printed flat on its lips, kept round pockets.
- **v5 (`versions/v5_full_tray_end_walls/`)**: the tray end walls on the hose bottom (HB-1d/1e) and their rounded
  corners now come down the full 8 mm height of the blanket top (BT), so they cover its ends completely.
  The front and back tray walls (HB-1b/1c) still cover 6.5 mm.
- **v4 (`versions/v4_full_end_lips/`)**: the end lips on the hose top (HT-4c/4d) and their rounded corners now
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

Printing on the side (BB and BT on BB-5/BT-5 or BB-6/BT-6, HB with the hose hole pointing up):
- BB / BT: the pockets run from 1.0 to 13.5 mm high. Pause when the print reaches 13.5 mm.
- HB: the pockets run from 3.5 to 16.0 mm high. Pause when the print reaches 16.0 mm.
- HT (printed flat on its lips): the pockets run from 5.6 to 8.6 mm high. Pause at 8.6 mm.
On its side, the 0.6 mm cover over each magnet is a vertical wall. Check in the slicer preview that it
prints as a solid line with no gaps; Arachne wall generation (PrusaSlicer, OrcaSlicer, Cura) handles this.
