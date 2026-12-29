# BRIEF — Essex House massing, LOD 100/200

The template from `TEMPLATE.md`, filled in for the Washington & Essex study site.
This is the message you would hand an agent; everything it needs is here.

---

**A. Objective**

Massing and envelope study for a mixed-use residential building, for review — not a
rendering job. A 2-storey brick podium with retail on both streets, a 14-storey
residential tower above the west half, a 6-storey family-unit wing on the east, and a
planted terrace in the notch between them. Context is abstract and unlit.

Artifacts: `boston-mixed-use.blend` in this directory, collections `00_SITE`,
`01_CONTEXT`, `02_MASSING`, `03_ENVELOPE`, `04_ROOF`, `05_CORE`, `06_LIGHTS`,
`07_LABELS`, cameras `CAM_AERIAL` / `CAM_CORNER` / `CAM_ELEV_N`, renders
`renders/01_aerial.png`, `renders/02_corner.png`, `renders/03_north.png`, and a
measured report.

**B. Scene contract**

- Metres, tolerance ±0.05 m.
- +X east, +Y north, +Z up. Origin at the SW lot corner. Ground slab top at z = 0.
- Reset: delete every existing object — the file holds nothing worth keeping.
- Save to `boston-mixed-use.blend`, do not save over versions.
- One object per volume, real names, no `Cube.001`. Collections per phase.

**C. Site and context**

- Lot 46.0 × 34.0 m. Washington St 18 m wide on x < 0; Essex St 14 m wide on y < 0.
- Sidewalks 4.5 m (Washington) and 4.0 m (Essex), 0.15 m high.
- Neighbors, as plain boxes on `01_CONTEXT`, material `CTX_Massing`, no roof detail:
  north 46 × 24 × 18 m at y 34–58; east 24 × 34 × 22 m at x 46–70;
  across Washington 36 × 30 × 16 m at x −58.5–−22.5, y 4–34;
  across Essex 46 × 40 × 15 m at x 0–46, y −58–−18.
- Street surfaces asphalt `MAT_Asphalt`, paving `MAT_Paving`.

**D. Massing envelope**

| Volume | X | Y | Z |
|---|---|---|---|
| `MASS_Podium` | 0–46 | 0–34 | 0.00–9.90 |
| `MASS_Tower` | 0–28 | 0–34 | 9.90–54.70 |
| `MASS_Wing` | 28–46 | 18–34 | 9.90–29.10 |
| `MASS_Penthouse` | 3–15 | 22–32 | 54.70–58.20 |

Rhythm: residential floor height 3.20 m from z = 9.90; band at every slab level,
0.35 m tall, 0.06 m proud of the tower face — 13 tower bands (`ENV_Band_01…13`) and
5 wing bands (`ENV_Band_W01…05`), one per slab line below the roof.
Parapet 1.2 m high × 0.25 m thick around tower roof and wing roof. Terrace slab
28–46 × 0–18 at z = 9.85–9.95, material `MAT_Planting`.

**E. Program** (already summed — check against it, do not re-derive)

| Level | Use | GFA m² |
|---|---|---|
| L1 | retail 944 · lobby 120 · bike 140 · BOH 360 | 1,564 |
| L2 | co-work 700 · amenity 420 · BOH 444 | 1,564 |
| L3–L16 | residential tower, 952/floor | 13,328 |
| L3–L8 | residential wing, 288/floor | 1,728 |
| **Total** | | **18,184** (FAR 11.6) |

158 dwellings, 27 of them income-restricted (not modelled).

**F. Units**

Not modelled. The plate is represented as open volume; no interior walls, no furniture.

**G. Materials** — Principled BSDF, base colour only, no textures

| Name | Hex | Roughness | Applied to |
|---|---|---|---|
| `MAT_Brick_Boston` | `#7A4B3B` | 0.85 | podium face |
| `MAT_Precast` | `#B9B2A6` | 0.70 | tower face, floor bands |
| `MAT_MetalPanel` | `#4A4A48` | 0.55 | wing face |
| `MAT_Glass_Vision` | `#2E4A57` | 0.10 | tower windows, bay hint |
| `MAT_Glass_Retail` | `#16222A` | 0.08 | storefront glazing |
| `MAT_Paving` | `#9A9A94` | 0.90 | sidewalks, roof deck |
| `MAT_Asphalt` | `#33352F` | 0.95 | streets |
| `MAT_Planting` | `#4F6B3A` | 0.95 | terrace, planted roof |
| `CTX_Massing` | `#8A8A86` | 0.90 | context volumes |
| `MAT_Metal_Dark` | `#3A3A3A` | 0.40 | parapet caps, rails, canopy |

**H. LOD and budget**

Model: volumes, terrace, 14 + 6 floor bands, storefront bays on both street faces
(8.4 m bays, 1.2 m brick piers), entry recess and canopy on Washington, parapets,
roof deck, penthouse, PV hint on roof, three cameras, one sun.
Do not model: individual windows, mullions, interiors, furniture, vehicles, people,
plants other than a flat planted surface.
Budget: under 200 objects, under 150k triangles, no subdivision. Façade detail belongs
inside the per-façade mesh as quads (mullion, cill), not as one object per window.

**I. Verification — run these before reporting**

1. `get_scene_info` with `fields: location, size, details, hidden` — individual
   field names; the `placement` / `contents` groups in the tool description are rejected.
2. No object below z = −0.05.
3. `MASS_Tower` bbox 28.0 × 34.0 × 44.80 ±0.05 m; `MASS_Podium` 46.0 × 34.0 × 9.90 ±0.05.
4. `02_MASSING` holds 4 objects; `03_ENVELOPE` holds ≥ 20.
5. Every material in G exists and is used by at least one object.
6. Every `FAC_*` mesh sits inside the volume it belongs to — its bbox must fall within
   `MASS_Tower` (0–28 × 0–34 × 9.90–54.70) or `MASS_Wing` (28–46 × 18–34 × 9.90–29.10),
   with 0.5 m tolerance for the projecting frames. Nothing may overhang a corner.
7. Render `CAM_AERIAL` and `CAM_CORNER` at 900 × 600 and save to `renders/`.
8. `MASS_Podium` has more than 6 polygons — the shop openings were actually cut, not faked —
   and `10_INTERIORS` holds one room per shop plus the entry lobby.
9. `scene.eevee.use_raytracing` is True; street, paving and podium materials each contain a
   texture node feeding a Bump node. The podium and street meshes carry a `UVMap` layer, and
   **both** street-facing podium walls must show running-bond brick — check two faces 90°
   apart in one frame, since a single-plane projection passes on one and stripes on the other.
10. Report: object count per collection, measured tower + podium bbox, top of penthouse,
   render paths, and every deviation from this brief.

**J. Change protocol**

All numbers live in one `PARAMS` block at the top of `build_massing.py`. For later
edits change a value and re-run that block; never rebuild the scene by hand and never
retype the script.

**K. Spend and ambiguity**

Ask at most 3 questions; otherwise take the defaults written here and list them under
"decisions". Do not call `generate_3d`, `generate_image`, `generate_video` or
`render_cloud` — they cost the user money.

**L. What good looks like**

At street level it reads as Boston masonry with real retail; above, an even window
rhythm turning a corner; and from the corner you can see a notch of green between the
tower and the wing.
