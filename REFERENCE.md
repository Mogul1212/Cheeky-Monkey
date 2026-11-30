# Reference names for every piece and feature

Use these codes when asking for changes, for example "make HB-1b 2 mm thick" or "move HT-M1 and HT-M2 outward 1 mm".
The drawings are in `previews/labels_*.png`. Sizes are in mm and describe the current version (v8).

## Directions (always as the clip is USED, blanket at the bottom)

| Word | Meaning |
|---|---|
| **UP** | away from the blanket |
| **LEFT / RIGHT** | along the long direction of the pieces |
| **FRONT / BACK** | along the hose; the hose runs front to back through hole **H** |
| **Length** | left to right |
| **Width** | front to back |
| **Height / thickness** | up and down |

The current pieces are symmetric, so left and right, and front and back, are the same until we make a change to one side only.

## Pieces

| Code | Piece | Size (length × width × height) |
|---|---|---|
| **BB** | Blanket Piece Bottom, goes under the blanket | 51 × 14.5 × 5.6 |
| **BT** | Blanket Piece Top, goes on top of the blanket | 51 × 14.5 × 8 |
| **HB** | Hose Piece Bottom: tray plus the lower half of the hose hole | 55 × 19.5 × 25.5 |
| **HT** | Hose Piece Top: the upper half of the hose hole | 59.5 × 24.5 × 18.5 |
| **H** | The hose hole, formed by HB and HT together | 22 diameter (21 mm hose + 1 mm clearance) |

## BB: Blanket Piece Bottom (`previews/labels_BB_blanket_bottom.png`)

| Code | Feature | Notes | Setting in `hose_anchor.py` |
|---|---|---|---|
| BB-1 | Fabric face (top) | magnets sit 0.6 below this face | `mag_skin` |
| BB-D | Alignment dot | 3 wide, 0.4 deep, centre of BB-1. **Dots face each other**, with the blanket between | `dot_d`, `dot_depth` |
| BB-2 | Underside | against you / the sheet | |
| BB-3 / BB-4 | Left / right end | | `bl_len` |
| BB-5 / BB-6 | Front / back side | | `bl_wid` |
| BB-M1 / BB-M2 | Left / right magnet | 12 × 3 disc, 2.5 from the end | `bl_mag_inset`, `mag_d`, `mag_t` |

## BT: Blanket Piece Top (`previews/labels_BT_blanket_top.png`)

| Code | Feature | Notes | Setting |
|---|---|---|---|
| BT-1 | Fabric face (bottom) | end magnets sit 0.6 above it | `mag_skin` |
| BT-D | Alignment dot | 3 wide, 0.4 deep, centre of BT-1. Faces BB-D | `dot_d`, `dot_depth` |
| BT-2 | Top face | sits inside tray HB-1, against HB-1a | |
| BT-3 / BT-4 | Left / right end | | `bl_len` |
| BT-5 / BT-6 | Front / back side | | `bl_wid` |
| BT-M1 / BT-M2 | Left / right magnets | 2 stacked (6 mm deep) | `bl_top_end_mag_stack` |
| BT-M3 | Middle magnet | 0.6 below BT-2, pairs with HB-M3 | |

## HB: Hose Piece Bottom (`previews/labels_HB_hose_bottom.png`)

| Code | Feature | Notes | Setting |
|---|---|---|---|
| HB-1 | Tray | fits over BT; 16.5 × 52 inside, 6.5 deep | `hb_tray_depth` |
| HB-1a | Tray floor | touches BT-2 | |
| HB-1b / HB-1c | Front / back tray walls | 1.5 thick, 6.5 deep; these stop the clip sliding when the hose pulls | `hb_tray_wall`, `hb_tray_depth` |
| HB-1d / HB-1e | Left / right tray end walls | 1.5 thick, 8 deep: the full height of BT, reaching the fabric; 0.5 gap to BT's ends | `hb_end_wall_depth` (follows `bl_top_thk`) |
| HB-1f | Tray rim | the bottom edge of every tray wall (closest to the blanket) | |
| HB-2 | Hose cradle | lower half of H, 2.5 wall | `hose_d`, `hose_clear`, `hose_wall` |
| HB-3 / HB-4 | Left / right wing | 5 thick | `hb_wing_thk` |
| HB-5 | Joint face | top of the wings, meets HT-5 | |
| HB-6 / HB-7 | Left / right gap | the space between each wing and the tray | `hb_tray_z` |
| HB-M1 / HB-M2 | Left / right wing magnets | 0.6 below HB-5, 19.25 from centre | `hb_wing_mag_off` |
| HB-M3 | Middle magnet | 0.6 above HB-1a, pairs with BT-M3 | |

## HT: Hose Piece Top (`previews/labels_HT_hose_top.png`)

| Code | Feature | Notes | Setting |
|---|---|---|---|
| HT-1 | Arch | upper half of H, 2.5 wall | `hose_wall` |
| HT-2 / HT-3 | Left / right wing | | `ht_wing_top` |
| HT-4a / HT-4b | Front / back lips | hang 4 over the edges of HB's wings | `ht_skirt_h`, `ht_skirt_t` |
| HT-4c / HT-4d | Left / right end lips | hang 5, the full height of HB-3/HB-4; 0.75 gap to the wing ends | `ht_end_lip_h` (follows `hb_wing_thk`) |
| HT-5 | Joint face | underside of the wings, meets HB-5 | |
| HT-M1 / HT-M2 | Left / right magnets | 0.6 above HT-5, pair with HB-M1 / HB-M2 | `ht_wing_mag_off` |

## Hose hole

| Code | Feature |
|---|---|
| H | The whole hose hole: HB-2 + HT-1 |
| H-1 / H-2 | Front / back opening (0.8 mm chamfer on the edge, set by `hose_edge`) |
