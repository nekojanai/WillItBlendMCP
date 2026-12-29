# The brief — how to describe a building to an agent driving Blender over MCP

A template for handing a modelling job to an agent that has
`get_scene_info`, `execute_blender_code`, `look`, `search_assets`/`import_asset`,
`render_cloud` and the paid generators — and for getting back something you can
check instead of something you have to argue about.

The rule the whole document comes from:

> **A description is good when it can be executed.** Every adjective has to
> cash out into a number, a rule, or a named object. If the agent has to guess,
> it will guess differently from you, twice.

---

## 1. The brief itself (blocks A–L)

Copy the block headings, fill what the job needs, delete the rest. Minimum
viable is marked; everything else is paid for in the agent's attention, so keep
it short and numeric.

### A. Objective and artifact list *(minimum)*

One paragraph of intent, then a literal list of what must exist at the end.

> Intent: "a two-storey brick podium with a 14-storey residential tower above, for
> massing study and client review — not a rendering job."
>
> Artifacts: scene saved to `…/boston-mixed-use.blend`; collections `00_SITE`,
> `01_CONTEXT`, `02_MASSING`, `03_ENVELOPE`, `04_ROOF`, `06_CAMERAS`; three
> cameras named `CAM_AERIAL`, `CAM_CORNER`, `CAM_ELEV_N`; renders
> `renders/01_aerial.png`, `renders/02_corner.png`, `renders/03_north.png`;
> a one-paragraph report of what exists.

Name the *files you want back*. "Save it" produces a save somewhere.

### B. Scene contract *(minimum)*

The rules of the room: units, axes, origin, datum, and what may be deleted.

| Item | Write it as |
|---|---|
| Units | "metres, centimetre tolerance" (Blender's default is metres; say so anyway) |
| Axes | "+X east, +Y north, +Z up; origin at the SW lot corner; ground slab top at z = 0" |
| Reset policy | "delete all existing objects; nothing in the file is worth keeping" **or** "add to the existing scene; do not touch objects prefixed `REF_`" |
| Save policy | "save versions, never overwrite: `…_v01.blend`, `_v02`" |
| Namespace | "collections per phase; one object per volume; no `Cube.001` — name things" |

If you skip this block the agent will pick -Y forward, centre the model on the
origin, and bury your site plan at z = -3.

### C. Site and context *(minimum)*

Lot dimensions, street names and widths, the two or three neighbor masses that
set the composition, and what to abstract them to.

> Lot 46 × 34 m. Washington St 18 m wide on x < 0; Essex St 14 m wide on y < 0;
> sidewalks 4.5 m. Neighbors as unlit boxes: north 46 × 24 × 18 m, east 24 × 34 ×
> 22 m, across Washington 36 × 30 × 16 m, across Essex 46 × 40 × 15 m. Context
> material `CTX_Massing`, roughness 0.9, no detail, no roof plant.

Say **volumes, not buildings**. Context is there to make the subject read.

### D. Massing envelope *(minimum)*

A z-table beats a paragraph. Give footprints and heights; let the agent derive floors.

| Volume | X | Y | Z | Note |
|---|---|---|---|---|
| Podium | 0–46 | 0–34 | 0.00–9.90 | retail both streets |
| Tower | 0–28 | 0–34 | 9.90–54.70 | 14 floors @ 3.20 |
| Wing | 28–46 | 18–34 | 9.90–29.10 | 6 floors @ 3.20 |
| Penthouse | 3–15 | 22–32 | 54.70–58.20 | mechanical |

Also say which *rule* generates repetition: "residential floor height is 3.20 m
from L3 up; floor bands at every slab level, 0.35 m tall, 0.06 m proud."

### E. Program table

Per level: use, floor-to-floor, GFA. This is what the agent's numeric report
gets checked against, so it must be arithmetic you have already done, not a
target for the agent to invent.

### F. Unit schedule *(only if units are modelled)*

Type, count, net area, which floors. If units are only diagrammatic, say
"units are not modelled; the plate is not divided".

### G. Materials — names, hex, rules

| Name | Base colour | Roughness | Where |
|---|---|---|---|
| `MAT_Brick_Boston` | `#7A4B3B` | 0.85 | podium face, both streets |
| `MAT_Precast` | `#B9B2A6` | 0.70 | tower face, floor bands |
| `MAT_Glass_Vision` | `#2E4A57` | 0.10 | tower windows |

Say "Principled BSDF, base colour only, no textures" unless you want textures —
and if you do, name the images you expect. Unnamed materials are how you get
`Material.004` everywhere and no way to ask for a change later.

### H. Level of detail and budget

> LOD 200. Model: volumes, floor bands, storefront bays, entry recess, parapet,
> roof objects. Do not model: windows individually, mullions, interiors,
> furniture, vehicles, site planting beyond a flat planted surface.
>
> Budget: under 120 objects, under 150k triangles, no subdivision modifiers.

Budgets are how you stop a massing study from arriving as 4,000 balusters.

### I. Verification — the acceptance block *(minimum)*

Write the checks as things the agent runs, not things you hope for.

> Before reporting done: run `get_scene_info` with `fields: location, size, details,
> hidden` (individual names — the `placement` / `contents` groups in the tool
> description are rejected) and confirm: no object is below z = -0.05;
> `MASS_Tower` bbox is 28.0 × 34.0 × 44.80 ±0.05 m; collection
> `02_MASSING` has 4 objects; every material listed in section G exists and is
> used by at least one object. Render `CAM_AERIAL` at 900 × 600 and save it.
> Report the numbers you measured, not "done".

Tolerances turn a vibe into a pass/fail.

### J. Change protocol

> Every parameter lives in one `PARAMS` block at the top of `build_massing.py`.
> For later edits, change the value and re-run that block; do not rebuild the
> scene from scratch, do not retype the script.

Templates that get re-typed rot within two rounds.

### K. Spend and ambiguity rules

> Ask at most 3 questions; for anything else take the stated default and list it
> under "decisions" in your report. Do not call `generate_3d`, `generate_image`,
> `generate_video` or `render_cloud` — they cost the user money — unless I ask.
> Asset libraries are fine but say what you imported.

Put the paid tools behind an explicit gate in every brief. They are one tool call away.

### L. What good looks like

One line, human: "Reads as Boston masonry at street level, an even window rhythm
above, and a visible notch of green from the corner." This is the only place
adjectives are allowed, and it is a tie-breaker, not a spec.

---

## 2. Turning adjectives into numbers

The most useful table in this document. Left column is what people say; right
column is what the agent can build.

| Said | Written instead |
|---|---|
| "modern" | "flat-plate tower, 3.0 m window module, 45% WWR, 0.35 m floor band, no cornice" |
| "contextual / fits in" | "podium within 1 storey of the 18 m neighbor, same brick family, storefront at grade" |
| "inviting ground floor" | "storefront glazing 0.9–4.4 m, entry recess 4.5 m wide × 2.4 m deep, canopy 3.6 × 2.2 m at 4.4 m" |
| "light and airy" | "bay windows 0.45 m proud on the 34 m face; corner unit glazing to 2.9 m" |
| "green" | "planted surface = 324 m² terrace + 60% of roof, material `MAT_Planting`, 0.15 m raised" |
| "a landmark" | "tower height 58.2 m, 3.2× the tallest neighbor; crown set back 3 m at L15" |
| "pedestrian scale" | "bays 8.4 m on centre, 1.2 m piers, awnings at 3.4 m" |
| "nice materials" | hex + roughness + which faces, per material |

If you cannot cash an adjective out, you do not have a requirement yet — you
have a conversation.

---

## 3. The prompt skeleton

The whole thing, compressed. Replace the brackets; keep the structure.

```
Build [building] from the spec below. Work in metres, +X east, +Y north, +Z up,
origin at the SW lot corner, ground at z=0. Delete everything currently in the
scene. Save to [path].blend, renders to [dir]/.

SITE: [lot dims]; [street names, widths]; [neighbor boxes with heights].
MASSING: [z-table: volume | x | y | z-range].
RHYTHM: [floor height, band spec, window module, setback rule].
PROGRAM: [per-level use + area, already summed].
MATERIALS: [name | hex | roughness | face].
LOD: model [list]; do not model [list]. Budget: [objects], [triangles].
VERIFY: [bbox + tolerance, collection membership, material use, one render].
RULES: parameters in one PARAMS block at the top; ask ≤3 questions, otherwise
use the defaults in this brief and list them; do not use generate_* or
render_cloud; report measured numbers, not "done".

Report back: object count by collection, the measured bbox of [key volumes],
the render path, and any deviation from this brief.
```

That is a complete, executable brief in ~200 words. Everything else in this
document is elaboration.

---

## 4. What each tool is for

| Intent | Call | Cost on this machine |
|---|---|---|
| Does the add-on/session look healthy? | `get_addon_status` | instant |
| What is in the scene, how big, how many? | `get_scene_info` with `fields: location, size, details, hidden` | instant |
| Build, edit, measure, save, render to file | `execute_blender_code` | seconds (render time dominates) |
| Look at it | `look` `mode: viewport/camera/angles`, `shading: solid` | instant |
| Look at it, lit | `look` `shading: rendered` | **5–7 s** at 900×600/24 samples here (EEVEE on CPU) |
| Real furniture / trees / HDRIs | `search_assets` → `import_asset` | download time; free/CC0 sources |
| A finished-looking still | `look shading: rendered`, or `generate_image` | **paid** for `generate_image` |
| A new mesh from text | `generate_3d` | **paid**, 1–3 min |
| High-quality final frames | `render_cloud` | **paid**, ask first |

Two habits that matter more than the tool list:

1. **Batch into one script.** One `execute_blender_code` that builds 60 objects
   beats 60 calls that each build one. The script is also the artifact you edit later.
2. **Look before you render.** `look shading: solid` and `get_scene_info` are free;
   a lit render is a minute you spend to learn something a bbox already told you.

---

## 5. The working protocol (five phases)

| Phase | You write | The agent does | You check |
|---|---|---|---|
| 1. Frame | blocks A–C, H, K | confirms axes/origin/units, lists the scene it found | are the units and datum right before anything else happens? |
| 2. Mass | block D + E | one script: volumes, floor bands, context | `get_scene_info` bbox numbers, solid `look` from 2 angles |
| 3. Enrich | blocks G + H | materials, storefront, entries, roof objects | material names exist and are used; object count inside budget |
| 4. Present | block A (artifacts) | cameras, sun, renders to files | do the renders show what the brief promised? |
| 5. Verify | block I | its own acceptance checks + a measured report | numbers match the tolerance; deviations listed |

Do not skip from 1 to 4. Massing approved as numbers is cheap; massing approved
as a beautiful render is expensive and wrong.

---

## 6. Anti-patterns

- **Adjectives without numbers.** "Contemporary", "warm", "iconic", "sustainable".
- **One-object-at-a-time micromanagement.** 40 messages to place 40 boxes, and a
  scene nobody can parameterise afterwards.
- **Unstated reset policy.** The agent either nukes work you wanted or builds inside it.
- **No names.** If you cannot say "tower", you cannot say "drop the tower 3 m".
- **Photoreal before massing.** Lighting and materials cannot rescue a wrong envelope.
- **Asking for detail you will not look at.** Every window modelled is a minute lost
  and 3,000 triangles you will never see at the camera distance you chose.
- **Report-free finishes.** "Done" without numbers is unverifiable; ask for the bbox.
- **Unleashing paid tools.** `generate_3d` / `render_cloud` cost money per call.

---

## 7. Worked example

`examples/BRIEF-boston.md` is this template filled in for Essex House, and
`examples/build_massing.py` is what an agent produced from it — one script, one
`PARAMS` block, four massing volumes, three cameras, a measured report.
Read them side by side: the brief is prose and tables, the script is the same
information as arithmetic.
