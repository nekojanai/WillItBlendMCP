"""Essex House — LOD 100/200 massing, built from BRIEF-boston.md.

One PARAMS block at the top. Change a value, re-run this whole file; never
rebuild the scene by hand. Run through the Blender MCP bridge with
    exec(open('~/projects/boston-mixed-use/build_massing.py').read())
"""

import bpy
import bmesh
import os
import random
from math import radians, cos, sin, pi
from mathutils import Vector, Matrix

# ------------------------------- PARAMS -------------------------------
OUT_BLEND = os.path.expanduser("~/projects/boston-mixed-use/boston-mixed-use.blend")

SITE = dict(x0=0.0, x1=46.0, y0=0.0, y1=34.0)

# street geometry
WASHINGTON = dict(x0=-22.5, x1=-4.5)          # 18 m wide, west of the lot
ESSEX = dict(y0=-18.0, y1=-4.0)               # 14 m wide, south of the lot
SIDEWALK_W, SIDEWALK_E, SIDEWALK_H = 4.5, 4.0, 0.15

# massing
Z_PODIUM = 9.90
RES_H = 3.20
N_RES = 14
Z_ROOF = Z_PODIUM + N_RES * RES_H             # 54.70
N_WING = 6
WING_TOP = Z_PODIUM + N_WING * RES_H          # 29.10
Z_PENT = 58.20

PODIUM = (0.0, 46.0, 0.0, 34.0)
TOWER = (0.0, 28.0, 0.0, 34.0)
WING = (28.0, 46.0, 18.0, 34.0)
PENTHOUSE = (3.0, 15.0, 22.0, 32.0)
CORE = (8.0, 20.0, 12.0, 26.0)
TERRACE = (28.0, 46.0, 0.0, 18.0)

BAND_H, BAND_PROUD = 0.35, 0.06
PARAPET_H, PARAPET_T = 1.20, 0.25
BAY_W, PIER_W = 8.40, 1.20

# shopfront envelope, measured off the street wall
SHOP = dict(sill=0.45, head=3.85, transom=4.35, fascia=5.35,
            bulkhead=0.45, awning_out=1.85)

# fascia colour and sign text, one per bay
SHOPS = [
    ("#1F2A26", "COFFEE"),
    ("#243447", "BOOKS"),
    ("#3A2A22", "BAKERY"),
    ("#20241F", "MARKET"),
    ("#2A2233", "FLOWERS"),
    ("#1B2A2A", "RECORDS"),
]
ENTRY = dict(y0=14.0, y1=18.5, depth=2.4, canopy_out=2.4, canopy_z=4.40)

# facade pass — LOD 300 on the four public faces
WIN = dict(module=3.00, opening=1.90, sill=0.95, head=2.85, depth=0.22,
           proud=0.10, frame=0.08)
BAYS = dict(count=4, proud=0.45, width=2.60, centres=(5.0, 12.0, 19.0, 26.0))
BEVEL = dict(width=0.045, segments=2)

CONTEXT = [
    ("CTX_North",  (0.0, 46.0, 34.0, 58.0, 0.0, 18.0)),
    ("CTX_East",   (46.0, 70.0, 0.0, 34.0, 0.0, 22.0)),
    ("CTX_West",   (-58.5, -22.5, 4.0, 34.0, 0.0, 16.0)),
    ("CTX_South",  (0.0, 46.0, -58.0, -18.0, 0.0, 15.0)),
    ("CTX_NW",     (-58.5, -22.5, 34.0, 58.0, 0.0, 24.0)),
    ("CTX_SE",     (46.0, 70.0, -58.0, -18.0, 0.0, 12.0)),
    # distant blocks that close the two street vistas, so the road does not
    # simply dissolve into the sky at the end of the view. They are split to
    # leave the far lane open: a block spanning the whole street reads as a
    # dead end, not a street continuing.
    ("CTX_FarEastL", (76.0, 112.0, -34.0, -10.0, 0.0, 24.0)),
    ("CTX_FarEastR", (76.0, 112.0, -2.0, 8.0, 0.0, 18.0)),
    ("CTX_FarWestL", (-112.0, -76.0, -34.0, -10.0, 0.0, 20.0)),
    ("CTX_FarWestR", (-112.0, -76.0, -2.0, 8.0, 0.0, 15.0)),
    ("CTX_FarSouth", (-24.0, 44.0, -108.0, -66.0, 0.0, 17.0)),
]

MATERIALS = {
    # name:            (hex,      roughness, metallic)
    "MAT_Brick_Boston": ("#7A4B3B", 0.85, 0.0),
    "MAT_Precast":      ("#B9B2A6", 0.70, 0.0),
    "MAT_MetalPanel":   ("#4A4A48", 0.55, 0.2),
    "MAT_Glass_Vision": ("#2E4A57", 0.10, 0.0),
    "MAT_Glass_Retail": ("#16222A", 0.08, 0.0),
    "MAT_Glass_Window": ("#24333D", 0.04, 0.0),
    "MAT_Reveal":       ("#CFC8BC", 0.75, 0.0),
    "MAT_Frame":        ("#2E2E30", 0.35, 0.7),
    "MAT_Paving":       ("#9A9A94", 0.90, 0.0),
    "MAT_Asphalt":      ("#33352F", 0.95, 0.0),
    "MAT_Planting":     ("#4F6B3A", 0.95, 0.0),
    "MAT_Leaf":         ("#51713C", 0.95, 0.0),
    "CTX_Massing":      ("#8A8A86", 0.90, 0.0),
    "MAT_Far":          ("#B4C0CB", 1.00, 0.0),
    "MAT_Metal_Dark":   ("#3A3A3A", 0.40, 0.8),
    "MAT_Stone":        ("#B0A895", 0.80, 0.0),
    "MAT_Transom":      ("#1A242C", 0.10, 0.0),
    "MAT_Awning":       ("#5E2A24", 0.95, 0.0),
    "MAT_Awning_Red":   ("#7C3128", 0.95, 0.0),
    "MAT_Awning_Green": ("#33503F", 0.95, 0.0),
    "MAT_Awning_Cream": ("#CFC3A8", 0.95, 0.0),
    "MAT_Awning_Navy":  ("#2B3A4C", 0.95, 0.0),
    "MAT_Bark":         ("#43362A", 0.95, 0.0),
    "MAT_Soil":         ("#2B241C", 0.95, 0.0),
    "MAT_Line_Paint":   ("#CFC9BB", 0.85, 0.0),
    "MAT_Car_Glass":    ("#151E24", 0.10, 0.0),
    "MAT_Car_A":        ("#2E3A46", 0.35, 0.3),
    "MAT_Car_B":        ("#8A8F94", 0.30, 0.5),
    "MAT_Car_C":        ("#5E2A24", 0.35, 0.3),
    "MAT_Car_D":        ("#1E1E1E", 0.35, 0.2),
    "MAT_Lamp":         ("#FFF2D6", 0.40, 0.0),
    "MAT_Sign":         ("#EDE6D6", 0.55, 0.0),
}

CAMERAS = [
    ("CAM_AERIAL", (-42.0, -46.0, 62.0), (23.0, 17.0, 26.0), 35.0),
    ("CAM_CORNER", (-17.5, -14.5, 2.20), (11.0, 7.5, 20.0), 32.0),
    ("CAM_ELEV_N", (23.0, 95.0, 26.0), (23.0, 17.0, 28.0), 32.0),
]

RENDER = dict(res_x=900, res_y=600, samples=16)


# ------------------------------- helpers -------------------------------
def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgba(hex_colour, alpha=1.0):
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_linear(r), _linear(g), _linear(b), alpha)


def make_material(name, hex_colour, roughness, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba(hex_colour)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    mat.diffuse_color = rgba(hex_colour)
    return mat


def set_input(bsdf, label, value):
    """Set a Principled input if this Blender build has it."""
    try:
        bsdf.inputs[label].default_value = value
    except (KeyError, TypeError):
        pass


def textured_material(name, roughness=0.9):
    """A Principled material wired to Object coordinates, ready for a texture."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    # Object coordinates are in metres, so every texture below is authored at
    # real-world size and does not stretch across a 152 m slab.
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    set_input(bsdf, "Roughness", roughness)
    return mat, nt, bsdf, coord


def add_bump(nt, bsdf, height_socket, strength, distance=0.02):
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return bmp


def brick_material(name, colour_a, colour_b, mortar_colour, width, height,
                   mortar=0.012, roughness=0.85, bump=0.35):
    """Running-bond brick with a heightmap bump — the podium and the paving.

    The geometry carries box-projected UVs in metres, so the same brick reads
    correctly on every wall orientation without a per-face rotation.
    """
    mat, nt, bsdf, coord = textured_material(name, roughness)
    vector = coord.outputs["UV"]
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = rgba(colour_a)
    brick.inputs["Color2"].default_value = rgba(colour_b)
    brick.inputs["Mortar"].default_value = rgba(mortar_colour)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = width
    brick.inputs["Row Height"].default_value = height
    brick.inputs["Mortar Size"].default_value = mortar
    nt.links.new(vector, brick.inputs["Vector"])
    # weathering: a slow noise darkens patches so a long wall is not one flat tone
    weather = nt.nodes.new("ShaderNodeTexNoise")
    weather.inputs["Scale"].default_value = 0.55
    weather.inputs["Detail"].default_value = 4.0
    nt.links.new(coord.outputs["UV"], weather.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.66, 0.66, 0.66, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(weather.outputs["Fac"], ramp.inputs["Fac"])
    tint = nt.nodes.new("ShaderNodeMixRGB")
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1.0
    nt.links.new(brick.outputs["Color"], tint.inputs[1])
    nt.links.new(ramp.outputs["Color"], tint.inputs[2])
    nt.links.new(tint.outputs["Color"], bsdf.inputs["Base Color"])
    add_bump(nt, bsdf, brick.outputs["Fac"], bump, distance=0.015)
    mat.diffuse_color = rgba(colour_a)
    return mat


def asphalt_material(name):
    """Aggregate noise plus a fine crack field: oil-black, rough, bumpy."""
    mat, nt, bsdf, coord = textured_material(name, 0.95)
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 18.0
    grain.inputs["Detail"].default_value = 8.0
    grain.inputs["Roughness"].default_value = 0.7
    nt.links.new(coord.outputs["UV"], grain.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = rgba("#26281F")
    ramp.color_ramp.elements[1].color = rgba("#3E4038")
    nt.links.new(grain.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    crack = nt.nodes.new("ShaderNodeTexVoronoi")
    crack.feature = "DISTANCE_TO_EDGE"
    crack.inputs["Scale"].default_value = 0.35
    nt.links.new(coord.outputs["UV"], crack.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs[0].default_value = 0.45
    nt.links.new(grain.outputs["Fac"], mix.inputs[2])
    nt.links.new(crack.outputs["Distance"], mix.inputs[3])
    add_bump(nt, bsdf, mix.outputs[0], 0.90, distance=0.05)
    mat.diffuse_color = rgba("#2E3029")
    return mat


def paving_material(name):
    """Large stone flags for the sidewalk, with a mortar joint heightmap."""
    mat, nt, bsdf, coord = textured_material(name, 0.85)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = rgba("#9C9C95")
    brick.inputs["Color2"].default_value = rgba("#8C8C85")
    brick.inputs["Mortar"].default_value = rgba("#6E6E68")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.20
    brick.inputs["Row Height"].default_value = 0.60
    brick.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(coord.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    add_bump(nt, bsdf, brick.outputs["Fac"], 0.60, distance=0.022)
    mat.diffuse_color = rgba("#9A9A94")
    return mat


def stone_material(name, hex_colour, scale=18.0, bump=0.18):
    """Fine-grained stone for cills, coping, bulkheads and the curb."""
    mat, nt, bsdf, coord = textured_material(name, 0.8)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    tint = nt.nodes.new("ShaderNodeMixRGB")
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 0.18
    tint.inputs[1].default_value = rgba(hex_colour)
    nt.links.new(noise.outputs["Fac"], tint.inputs[2])
    nt.links.new(tint.outputs["Color"], bsdf.inputs["Base Color"])
    add_bump(nt, bsdf, noise.outputs["Fac"], bump, distance=0.006)
    mat.diffuse_color = rgba(hex_colour)
    return mat


def foliage_material(name, dark, light, scale=3.2):
    """Two greens broken up by 3D noise, so a canopy is not one flat colour."""
    mat, nt, bsdf, coord = textured_material(name, 0.92)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = rgba(dark)
    ramp.color_ramp.elements[1].color = rgba(light)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    add_bump(nt, bsdf, noise.outputs["Fac"], 0.45, distance=0.05)
    mat.diffuse_color = rgba(light)
    return mat


def glass_material(name, hex_colour, roughness=0.03, coat=0.55, metallic=0.0,
                   emission=None, emission_strength=0.0, alpha=1.0):
    """Architectural glass: low roughness and a coat layer for sky reflection.

    `alpha` below 1 lets a simple interior read behind the pane; at 1.0 the
    surface is an opaque mirror and nothing behind it is ever visible.
    """
    mat = make_material(name, hex_colour, roughness, metallic)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    set_input(bsdf, "IOR", 1.45)
    set_input(bsdf, "Specular IOR Level", 0.45)
    set_input(bsdf, "Coat Weight", coat)
    set_input(bsdf, "Coat Roughness", 0.04)
    if emission is not None:
        set_input(bsdf, "Emission Color", rgba(emission))
        set_input(bsdf, "Emission Strength", emission_strength)
    if alpha < 1.0:
        set_input(bsdf, "Alpha", alpha)
        for attribute, value in (("surface_render_method", "BLENDED"),
                                 ("blend_method", "BLEND")):
            try:
                setattr(mat, attribute, value)
            except (AttributeError, TypeError):
                pass
        mat.use_backface_culling = True
    return mat


def collection(name):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


def box(name, x0, x1, y0, y1, z0, z1, coll, mat=None):
    """Axis-aligned box whose origin sits at its own centre.

    The origin matters: a mesh built in world coordinates leaves object.location
    at (0,0,0), so every location-based check and downstream move is meaningless.
    """
    cx, cy, cz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
    hx, hy, hz = (x1 - x0) / 2.0, (y1 - y0) / 2.0, (z1 - z0) / 2.0
    verts = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    # Box-projected UVs in metres, one projection per face chosen by its dominant
    # normal. Without these a texture falls back to Object coordinates and reads
    # correctly on only one wall orientation — brick on the Y face, stripes on X.
    uvs = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        normal = poly.normal
        axis = max(range(3), key=lambda i: abs(normal[i]))
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            if axis == 0:
                u, v = co.y, co.z
            elif axis == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            uvs.data[loop].uv = (u, v)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (cx, cy, cz)
    coll.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def ring(name_prefix, x0, x1, y0, y1, z0, z1, t, coll, mat):
    """Four thin boxes forming a parapet ring."""
    out = [
        box(f"{name_prefix}_S", x0 - t, x1 + t, y0 - t, y0, z0, z1, coll, mat),
        box(f"{name_prefix}_N", x0 - t, x1 + t, y1, y1 + t, z0, z1, coll, mat),
        box(f"{name_prefix}_W", x0 - t, x0, y0, y1, z0, z1, coll, mat),
        box(f"{name_prefix}_E", x1, x1 + t, y0, y1, z0, z1, coll, mat),
    ]
    return out


def add_quad(verts, faces, pts, want_normal):
    """Append one quad, winding it so its normal follows want_normal."""
    a, b, c = (Vector(p) for p in pts[:3])
    if (b - a).cross(c - b).dot(Vector(want_normal)) < 0:
        pts = list(reversed(pts))
    base = len(verts)
    verts.extend(pts)
    faces.append((base, base + 1, base + 2, base + 3))


def facade_windows(name, axis, wall, out_dir, u0, u1, floors, coll,
                   glass_mat, frame_mat, stone_mat=None, lit_mat=None,
                   glass_b=None, glass_c=None,
                   lit_fraction=0.20, w=WIN, skip=None):
    """One mesh per facade: a glazed opening inside a projecting frame.

    The massing volumes are solid boxes, so a recess cut into the wall would be
    buried inside them and the facade would still read as a blank surface — that
    is exactly what the first pass looked like. The frame therefore projects
    `proud` out of the wall and the glass sits on the wall plane inside it: the
    frame's edges catch light and cast a shadow, which is what makes punched
    windows read at this distance without cutting holes in the shell.

    `axis` is the axis the wall plane is perpendicular to ('X' or 'Y'); `u` runs
    along the other horizontal axis.
    """
    verts, faces, mat_index = [], [], []
    rng = random.Random(f"lit:{name}")   # stable across rebuilds, per facade
    span = u1 - u0
    n = max(1, int(span // w["module"]))
    cell = span / n
    opening = min(w["opening"], cell * 0.72)
    proud = w.get("proud", 0.10)
    band = w.get("frame", 0.08)

    def P(u, z, pos):
        # axis "Y": the wall sits at y=pos and the openings run along x.
        # axis "X": the wall sits at x=pos and the openings run along y.
        return (u, pos, z) if axis == "Y" else (pos, u, z)

    out_n = (0, out_dir, 0) if axis == "Y" else (out_dir, 0, 0)
    u_vec = (1, 0, 0) if axis == "Y" else (0, 1, 0)
    face = wall + out_dir * proud          # the frame's outer, projecting plane
    glass_pos = wall + out_dir * 0.01      # glass on the wall plane, hair proud

    for z_floor in floors:
        for i in range(n):
            uc = u0 + (i + 0.5) * cell
            a0, a1 = uc - opening / 2, uc + opening / 2
            # A projecting bay already covers this stretch of wall; a window
            # behind it would show its frame poking out around the bay.
            if skip and any(a0 < hi and a1 > lo for lo, hi in skip):
                continue
            zb, zt = z_floor + w["sill"], z_floor + w["head"]
            o0, o1 = a0 - band, a1 + band
            ob, ot = zb - band, zt + band
            glass = [P(a0, zb, glass_pos), P(a1, zb, glass_pos),
                     P(a1, zt, glass_pos), P(a0, zt, glass_pos)]
            sill = [P(o0, ob, face), P(o1, ob, face), P(a1, zb, wall), P(a0, zb, wall)]
            head = [P(o0, ot, face), P(o1, ot, face), P(a1, zt, wall), P(a0, zt, wall)]
            jamb0 = [P(o0, ob, face), P(a0, zb, wall), P(a0, zt, wall), P(o0, ot, face)]
            jamb1 = [P(o1, ob, face), P(a1, zb, wall), P(a1, zt, wall), P(o1, ot, face)]
            add_quad(verts, faces, glass, out_n)
            add_quad(verts, faces, sill, (0, 0, 1))
            add_quad(verts, faces, head, (0, 0, -1))
            add_quad(verts, faces, jamb0, u_vec)
            add_quad(verts, faces, jamb1, tuple(-c for c in u_vec))
            # a centre mullion splits the pane, and a stone cill runs under the
            # surround: both are quads in this same mesh, so the object count and
            # the one-mesh-per-facade rule survive the extra detail
            mw = 0.045
            gp = glass_pos + out_dir * 0.02
            add_quad(verts, faces,
                     [P(uc - mw, zb, gp), P(uc + mw, zb, gp),
                      P(uc + mw, zt, gp), P(uc - mw, zt, gp)], out_n)
            cz0, cz1 = zb - band - 0.14, zb - band
            add_quad(verts, faces,
                     [P(o0, cz0, face), P(o1, cz0, face), P(o1, cz1, face), P(o0, cz1, face)],
                     out_n)
            roll = rng.random()
            if lit_mat is not None and roll < lit_fraction:
                glass_slot = 3          # warm, occupied
            elif roll < lit_fraction + (1.0 - lit_fraction) / 3:
                glass_slot = 0          # base glass
            elif roll < lit_fraction + 2 * (1.0 - lit_fraction) / 3:
                glass_slot = 4          # lighter, softer coat
            else:
                glass_slot = 5          # darker, sharper
            mat_index.extend([glass_slot,
                              1, 1, 1, 1, 1, 2])

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(glass_mat)
    mesh.materials.append(reveal_mat)
    mesh.materials.append(stone_mat or reveal_mat)
    mesh.materials.append(lit_mat or glass_mat)
    mesh.materials.append(glass_b or glass_mat)
    mesh.materials.append(glass_c or glass_mat)
    for poly, mi in zip(mesh.polygons, mat_index):
        poly.material_index = mi
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return len(faces) // 7      # glass + 4 frame quads + mullion + cill


def bevel(obj, width=BEVEL["width"], segments=BEVEL["segments"]):
    """Break the hard silhouette edge so highlights have somewhere to catch."""
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = 0.9
    return mod


def reset_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for datablocks in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                       bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


# ------------------------------- build -------------------------------
reset_scene()
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

M = {name: make_material(name, *spec) for name, spec in MATERIALS.items()}

# --- textured surfaces replace the flat colours: height map in, bump out ---
M["MAT_Asphalt"] = asphalt_material("MAT_Asphalt")
M["MAT_Paving"] = paving_material("MAT_Paving")
M["MAT_Brick_Boston"] = brick_material("MAT_Brick_Boston", "#7A4B3B", "#66412F",
                                       "#7E7367", width=0.22, height=0.075)
M["MAT_Stone"] = stone_material("MAT_Stone", "#B0A895")
M["MAT_Precast"] = stone_material("MAT_Precast", "#B9B2A6", scale=9.0, bump=0.10)
M["MAT_Leaf"] = foliage_material("MAT_Leaf", "#3E5A2C", "#6F8C46")
M["MAT_Planting"] = foliage_material("MAT_Planting", "#44632F", "#5C7A3E", scale=1.2)
M["MAT_Glass_Window"] = glass_material("MAT_Glass_Window", "#16232D", 0.02, 0.60)
M["MAT_Glass_Window_B"] = glass_material("MAT_Glass_Window_B", "#20303B", 0.06, 0.45)
M["MAT_Glass_Window_C"] = glass_material("MAT_Glass_Window_C", "#0F1A20", 0.01, 0.70)
M["MAT_Glass_Retail"] = glass_material("MAT_Glass_Retail", "#0E171C", 0.02, 0.55, alpha=0.52)
M["MAT_Glass_Vision"] = glass_material("MAT_Glass_Vision", "#172A33", 0.02, 0.35, alpha=0.28)
M["MAT_Glass_Lit"] = glass_material("MAT_Glass_Lit", "#241A12", 0.05, 0.40,
                                   emission="#FFB765", emission_strength=0.9)

# --- simple interiors: warm surfaces plus a light strip behind the glass ---
M["MAT_Int_Wall"] = make_material("MAT_Int_Wall", "#6F6859", 0.90)
M["MAT_Int_Ceiling"] = make_material("MAT_Int_Ceiling", "#4E4A42", 0.90)
M["MAT_Int_Floor"] = make_material("MAT_Int_Floor", "#4E3A28", 0.75)
M["MAT_Int_Counter"] = make_material("MAT_Int_Counter", "#3E2C1B", 0.65)
M["MAT_Int_Light"] = glass_material("MAT_Int_Light", "#FFE9C0", 0.50, 0.0,
                                   emission="#FFD9A0", emission_strength=0.55)

c_site = collection("00_SITE")
c_ctx = collection("01_CONTEXT")
c_mass = collection("02_MASSING")
c_env = collection("03_ENVELOPE")
c_roof = collection("04_ROOF")
c_core = collection("05_CORE")
c_light = collection("06_LIGHTS")
c_label = collection("07_LABELS")
c_shop = collection("09_SHOPFRONT")
c_int = collection("10_INTERIORS")
c_street = collection("11_STREET")

# --- site: ground, streets, sidewalks ---
box("SITE_Ground", -70, 82, -70, 70, -0.30, -0.02, c_site, M["MAT_Paving"])
box("ST_Washington", WASHINGTON["x0"], WASHINGTON["x1"], -70, 70,
    -0.30, -0.01, c_site, M["MAT_Asphalt"])
box("ST_Essex", -70, 82, ESSEX["y0"], ESSEX["y1"], -0.30, -0.01, c_site, M["MAT_Asphalt"])
box("SW_Washington", WASHINGTON["x1"], SITE["x0"], ESSEX["y1"], SITE["y1"],
    0.0, SIDEWALK_H, c_site, M["MAT_Paving"])
box("SW_Essex", SITE["x0"], SITE["x1"], ESSEX["y1"], SITE["y0"],
    0.0, SIDEWALK_H, c_site, M["MAT_Paving"])
# curbs: a stone upstand on the street edge of each sidewalk, 0.16 m of reveal
box("CURB_Washington", WASHINGTON["x1"] - 0.22, WASHINGTON["x1"], ESSEX["y1"], SITE["y1"],
    -0.02, SIDEWALK_H + 0.01, c_site, M["MAT_Stone"])
box("CURB_Essex", SITE["x0"], SITE["x1"], ESSEX["y1"] - 0.22, ESSEX["y1"],
    -0.02, SIDEWALK_H + 0.01, c_site, M["MAT_Stone"])

# --- context ---
for name, (x0, x1, y0, y1, z0, z1) in CONTEXT:
    # distant blocks get a paler tone: with no volumetric haze, colour is the
    # only depth cue the far end of the street has
    mat = M["MAT_Far"] if name.startswith("CTX_Far") else M["CTX_Massing"]
    box(name, x0, x1, y0, y1, z0, z1, c_ctx, mat)

# --- massing ---
box("MASS_Podium", *PODIUM[:2], *PODIUM[2:], 0.0, Z_PODIUM, c_mass, M["MAT_Brick_Boston"])
box("MASS_Tower", *TOWER[:2], *TOWER[2:], Z_PODIUM, Z_ROOF, c_mass, M["MAT_Precast"])
box("MASS_Wing", *WING[:2], *WING[2:], Z_PODIUM, WING_TOP, c_mass, M["MAT_MetalPanel"])
box("MASS_Penthouse", *PENTHOUSE[:2], *PENTHOUSE[2:], Z_ROOF, Z_PENT, c_mass, M["MAT_Metal_Dark"])

# --- terrace in the notch ---
box("ROOF_Terrace", *TERRACE[:2], *TERRACE[2:], Z_PODIUM - 0.04, Z_PODIUM + 0.06,
    c_roof, M["MAT_Planting"])

# --- floor bands (tower + wing) ---
# Darker than the wall on purpose: a band in the wall's own colour is invisible,
# and the horizontal shadow line is what makes a tower read as stacked floors.
band_material = M["MAT_MetalPanel"]
for i in range(1, N_RES):
    z = Z_PODIUM + i * RES_H
    box(f"ENV_Band_{i:02d}", TOWER[0] - BAND_PROUD, TOWER[1] + BAND_PROUD,
        TOWER[2] - BAND_PROUD, TOWER[3] + BAND_PROUD, z, z + BAND_H, c_env, band_material)

for i in range(1, N_WING):
    z = Z_PODIUM + i * RES_H
    box(f"ENV_Band_W{i:02d}", WING[0] - BAND_PROUD, WING[1] + BAND_PROUD,
        WING[2] - BAND_PROUD, WING[3] + BAND_PROUD, z, z + BAND_H, c_env,
        M["MAT_MetalPanel"])

# --- parapets ---
ring("ENV_Parapet_Tower", *TOWER, Z_ROOF, Z_ROOF + PARAPET_H, PARAPET_T,
     c_env, M["MAT_Metal_Dark"])
ring("ENV_Parapet_Wing", *WING, WING_TOP, WING_TOP + PARAPET_H, PARAPET_T,
     c_env, M["MAT_Metal_Dark"])
# stone coping over each parapet: the top edge is the silhouette, so it gets a cap
ring("ENV_Coping_Tower", *TOWER, Z_ROOF + PARAPET_H, Z_ROOF + PARAPET_H + 0.12,
     PARAPET_T + 0.06, c_env, M["MAT_Stone"])
ring("ENV_Coping_Wing", *WING, WING_TOP + PARAPET_H, WING_TOP + PARAPET_H + 0.12,
     PARAPET_T + 0.06, c_env, M["MAT_Stone"])

# --- shopfronts: bulkhead, paned glazing, transom, fascia, sign, awning ---
shop_materials = {}
for colour, _label in SHOPS:
    if colour not in shop_materials:
        shop_materials[colour] = make_material(f"MAT_Fascia_{colour[1:]}", colour, 0.60)


def wall_strip(name, axis, wall, out_dir, u0, u1, z0, z1, proud, mat):
    """A thin plate on a street wall, projecting `proud` metres outward."""
    a, b = wall, wall + out_dir * proud
    lo, hi = min(a, b), max(a, b)
    x0, x1 = (lo, hi) if axis == "x" else (u0, u1)
    y0, y1 = (u0, u1) if axis == "x" else (lo, hi)
    return box(name, x0, x1, y0, y1, z0, z1, c_shop, mat)


def shop_sign(text, axis, wall, out_dir, uc, zc, size=0.50):
    curve = bpy.data.curves.new(f"Sign_{text}", type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    ob = bpy.data.objects.new(f"SHOP_Sign_{text}", curve)
    off = wall + out_dir * 0.20
    ob.location = (off, uc, zc) if axis == "x" else (uc, off, zc)
    normal = (out_dir, 0, 0) if axis == "x" else (0, out_dir, 0)
    ob.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    ob.data.materials.append(M["MAT_Sign"])
    c_shop.objects.link(ob)
    return ob


SHOP_BAYS = []


def swept_awning(name, axis, wall, out_dir, u0, u1, z, out, drop, thick, mat):
    """Canvas awning swept down as it projects, with a hanging valance.

    A flat slab reads as a boxlid; the sweep is what makes it read as fabric.
    """
    def P(u, p, zz):
        return (u, p, zz) if axis == "y" else (p, u, zz)

    u_vec = Vector((1, 0, 0) if axis == "y" else (0, 1, 0))
    out_vec = Vector((0, out_dir, 0) if axis == "y" else (out_dir, 0, 0))
    near = wall + out_dir * 0.04
    far = wall + out_dir * out
    verts, faces = [], []
    nt_l, nt_r = P(u0, near, z + thick), P(u1, near, z + thick)
    ft_l, ft_r = P(u0, far, z - drop + thick), P(u1, far, z - drop + thick)
    nb_l, nb_r = P(u0, near, z), P(u1, near, z)
    fb_l, fb_r = P(u0, far, z - drop), P(u1, far, z - drop)
    add_quad(verts, faces, [nt_l, nt_r, ft_r, ft_l], (0, 0, 1))
    add_quad(verts, faces, [nb_l, fb_l, fb_r, nb_r], (0, 0, -1))
    add_quad(verts, faces, [nt_r, nb_r, fb_r, ft_r], tuple(-u_vec))
    add_quad(verts, faces, [nt_l, ft_l, fb_l, nb_l], tuple(u_vec))
    add_quad(verts, faces, [ft_l, ft_r, fb_r, fb_l], tuple(out_vec))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    c_shop.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def blade_sign(name, axis, wall, out_dir, uc, z0, z1, mat):
    """A projecting sign square to the wall, so the street reads as shops."""
    depth0 = wall + out_dir * 0.12
    depth1 = wall + out_dir * 1.05
    if axis == "y":
        plate = box(f"{name}_Plate", uc - 0.035, uc + 0.035, min(depth0, depth1),
                    max(depth0, depth1), z0, z1, c_shop, M["MAT_Metal_Dark"])
        for side in (-1, 1):
            box(f"{name}_Face{'A' if side < 0 else 'B'}",
                uc + side * 0.036 - 0.001, uc + side * 0.036 + 0.001,
                wall + out_dir * 0.28, wall + out_dir * 0.95, z0 + 0.10, z1 - 0.10,
                c_shop, mat)
    else:
        plate = box(f"{name}_Plate", min(depth0, depth1), max(depth0, depth1), uc - 0.035,
                    uc + 0.035, z0, z1, c_shop, M["MAT_Metal_Dark"])
        for side in (-1, 1):
            box(f"{name}_Face{'A' if side < 0 else 'B'}",
                wall + out_dir * 0.28, wall + out_dir * 0.95,
                uc + side * 0.036 - 0.001, uc + side * 0.036 + 0.001,
                z0 + 0.10, z1 - 0.10, c_shop, mat)
    return plate


AWNINGS = ["MAT_Awning_Red", "MAT_Awning_Green", "MAT_Awning_Cream", "MAT_Awning_Navy"]


def retail_bay(idx, axis, wall, out_dir, lo, hi, fascia_mat, label, awning=False,
               blade=False):
    """One shop: bulkhead, paned glazing on mullions, a door, transom, fascia, sign."""
    p = f"SHOP_{idx:02d}"
    SHOP_BAYS.append((idx, axis, wall, out_dir, lo, hi))
    panes = max(2, round((hi - lo) / 2.6))
    step = (hi - lo) / panes
    # the door takes the last pane, so the bulkhead has to stop short of it
    du0, du1 = lo + (panes - 1) * step + 0.28, hi - 0.28
    wall_strip(f"{p}_Bulkhead", axis, wall, out_dir, lo, du0, 0.0, SHOP["sill"],
               0.10, M["MAT_Stone"])
    for k in range(panes):
        gu0 = lo + k * step + 0.05
        gu1 = lo + (k + 1) * step - 0.05
        if gu1 > du0:                    # pane behind the door: glazing above it only
            gu0 = max(gu0, du1)
            wall_strip(f"{p}_Glass{k + 1:02d}", axis, wall, out_dir, gu0, gu1, 2.72,
                       SHOP["head"], 0.03, M["MAT_Glass_Retail"])
            continue
        wall_strip(f"{p}_Glass{k + 1:02d}", axis, wall, out_dir, gu0, gu1, SHOP["sill"],
                   SHOP["head"], 0.03, M["MAT_Glass_Retail"])
    for k in range(panes + 1):
        u = lo + k * step
        wall_strip(f"{p}_Mullion{k:02d}", axis, wall, out_dir, u - 0.035, u + 0.035,
                   SHOP["sill"], SHOP["head"], 0.11, M["MAT_Frame"])
    # shop entrance: recessed leaf, threshold, and a head bar
    wall_strip(f"{p}_Door", axis, wall, out_dir, du0, du1, 0.02, 2.72, 0.05,
               M["MAT_Glass_Vision"])
    wall_strip(f"{p}_DoorHead", axis, wall, out_dir, du0 - 0.06, du1 + 0.06, 2.72, 2.84,
               0.10, M["MAT_Frame"])
    wall_strip(f"{p}_DoorStile", axis, wall, out_dir, du0 - 0.06, du0, 0.02, 2.72,
               0.10, M["MAT_Frame"])
    wall_strip(f"{p}_Transom", axis, wall, out_dir, lo, hi, SHOP["head"], SHOP["transom"],
               0.03, M["MAT_Transom"])
    wall_strip(f"{p}_TransomBar", axis, wall, out_dir, lo, hi, SHOP["head"] - 0.04,
               SHOP["head"] + 0.04, 0.11, M["MAT_Frame"])
    wall_strip(f"{p}_Fascia", axis, wall, out_dir, lo, hi, SHOP["transom"], SHOP["fascia"],
               0.16, fascia_mat)
    shop_sign(label, axis, wall, out_dir, (lo + hi) / 2,
              (SHOP["transom"] + SHOP["fascia"]) / 2, size=0.62)
    if awning:
        # keep the canvas below the sign band and shallow enough not to eat it
        swept_awning(f"{p}_Awning", axis, wall, out_dir, lo + 0.40, hi - 0.40,
                     SHOP["head"] + 0.12, 1.50, 0.46, 0.05,
                     M[AWNINGS[(idx - 1) % len(AWNINGS)]])
    if blade:
        # mounted low and to one side, clear of the fascia lettering
        blade_sign(f"{p}_Blade", axis, wall, out_dir, lo + 0.55,
                   3.45, 4.25, fascia_mat)


def retail_run(axis, wall, out_dir, span, start_idx=0, skip=None, awning_every=2):
    """Lay out the retail bays along one street face; returns the next shop index."""
    start, end = span
    n = int((end - start + PIER_W) // (BAY_W + PIER_W))
    cursor = start + PIER_W
    made = 0
    for _ in range(n):
        lo, hi = cursor, cursor + BAY_W
        if skip and lo < skip[1] and hi > skip[0]:
            cursor += BAY_W + PIER_W
            continue
        colour, label = SHOPS[(start_idx + made) % len(SHOPS)]
        retail_bay(start_idx + made + 1, axis, wall, out_dir, lo, hi,
                   shop_materials[colour], label,
                   awning=(made % 3 != 1),      # two shops in three, colours rotate
                   blade=(made % 2 == 0))       # projecting sign on alternates
        made += 1
        cursor += BAY_W + PIER_W
    return start_idx + made


def add_box_geo(verts, faces, x0, x1, y0, y1, z0, z1):
    """Append one axis-aligned box to a vertex/face accumulator."""
    b = len(verts)
    verts.extend([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
    faces.extend([(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7),
                  (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5),
                  (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)])


def cut_openings(obj, openings, inward=5.6, z0=0.20, z1=None):
    """Boolean one opening per shop out of the massing box.

    Without the cut the podium is solid and the glass sits on brick, so there is
    nothing for an interior to occupy and no reason for the glass to reflect
    anything but the street.
    """
    z1 = SHOP["head"] + 0.02 if z1 is None else z1
    verts, faces = [], []
    for axis, wall, out_dir, lo, hi in openings:
        far = wall - out_dir * inward
        if axis == "y":
            add_box_geo(verts, faces, lo, hi, min(wall, far), max(wall, far), z0, z1)
        else:
            add_box_geo(verts, faces, min(wall, far), max(wall, far), lo, hi, z0, z1)
    mesh = bpy.data.meshes.new("CUT_Openings")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    cutter = bpy.data.objects.new("CUT_Openings", mesh)
    c_env.objects.link(cutter)
    mod = obj.modifiers.new("Cuts", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # The boolean rebuilds the mesh and leaves the UV layer with zero-area faces,
    # so most of the wall samples one pixel of brick and smears it diagonally.
    apply_box_uvs(obj)


def apply_box_uvs(obj):
    """(Re)build box-projected UVs in metres from face normals.

    Safe to call after any modifier that regenerates geometry: a texture that
    reads correctly on one wall and smears on the next is nearly always a UV
    layer that lost its data, not a shader problem.
    """
    me = obj.data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uvs = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        normal = poly.normal
        axis = max(range(3), key=lambda i: abs(normal[i]))
        for loop in poly.loop_indices:
            co = me.vertices[me.loops[loop].vertex_index].co
            if axis == 0:
                u, v = co.y, co.z
            elif axis == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            uvs.data[loop].uv = (u, v)


def retail_interior(idx, axis, wall, out_dir, lo, hi, depth=5.6):
    """A room-sized volume behind one shopfront: floor, walls, counter, light."""
    p = f"INT_{idx:02d}"
    far = wall - out_dir * depth
    d0, d1 = min(wall, far), max(wall, far)
    zb, zt = 0.02, SHOP["head"] + 0.04

    def blk(name, u0, u1, dd0, dd1, z0, z1, mat):
        if axis == "y":
            return box(name, u0, u1, dd0, dd1, z0, z1, c_int, mat)
        return box(name, dd0, dd1, u0, u1, z0, z1, c_int, mat)

    blk(f"{p}_Floor", lo + 0.02, hi - 0.02, d0, d1, zb, 0.10, M["MAT_Int_Floor"])
    blk(f"{p}_Back", lo, hi, d1 - 0.10, d1, zb, zt, M["MAT_Int_Wall"])
    blk(f"{p}_Ceil", lo, hi, d0, d1, SHOP["head"] - 0.05, zt, M["MAT_Int_Ceiling"])
    blk(f"{p}_SideL", lo, lo + 0.08, d0, d1, zb, zt, M["MAT_Int_Wall"])
    blk(f"{p}_SideR", hi - 0.08, hi, d0, d1, zb, zt, M["MAT_Int_Wall"])
    # fit-out sits square behind the glass, wide enough to be seen through any pane
    blk(f"{p}_Counter", lo + 0.6, hi - 0.6, d0 + 3.0, d0 + 3.8, zb, 1.05,
        M["MAT_Int_Counter"])
    for k, z in enumerate((1.35, 1.85, 2.35)):
        blk(f"{p}_Shelf{k}", lo + 0.5, hi - 0.5, d1 - 0.62, d1 - 0.36, z, z + 0.06,
            M["MAT_Int_Counter"])
    # two narrow light tracks, not one glowing slab: a slab this size reads as a
    # pale wedge across the top of the window with a hard dark edge under it
    span = hi - lo
    for k, frac in enumerate((0.30, 0.70)):
        c = lo + span * frac
        blk(f"{p}_Light{k}", c - 0.06, c + 0.06, d0 + 0.9, d1 - 1.0,
            SHOP["head"] - 0.135, SHOP["head"] - 0.085, M["MAT_Int_Light"])


n_shops = retail_run("y", SITE["y0"], -1, (SITE["x0"], SITE["x1"]), awning_every=2)  # Essex
retail_run("x", SITE["x0"], -1, (SITE["y0"], SITE["y1"]),                           # Washington
           start_idx=n_shops,
           skip=(ENTRY["y0"] - 0.6, ENTRY["y1"] + 0.6), awning_every=2)

# --- cut the openings, then build a room behind each one ---
podium_obj = bpy.data.objects["MASS_Podium"]
cut_openings(podium_obj, [(axis, wall, out_dir, lo, hi)
                          for _i, axis, wall, out_dir, lo, hi in SHOP_BAYS])
cut_openings(podium_obj, [("x", SITE["x0"], -1, ENTRY["y0"], ENTRY["y1"])],
             inward=6.4, z0=0.02, z1=4.62)
for idx, axis, wall, out_dir, lo, hi in SHOP_BAYS:
    retail_interior(idx, axis, wall, out_dir, lo, hi)
retail_interior(n_shops + 1, "x", SITE["x0"], -1, ENTRY["y0"], ENTRY["y1"], depth=6.2)

# --- entry: full-height glazed reveal plus canopy on Washington ---
box("ENV_Entry", SITE["x0"] - 0.06, SITE["x0"] + 0.02,
    ENTRY["y0"], ENTRY["y1"], 0.0, 4.60, c_env, M["MAT_Glass_Vision"])
box("ENV_Entry_Canopy", SITE["x0"] - ENTRY["canopy_out"], SITE["x0"] + 0.4,
    ENTRY["y0"] - 0.3, ENTRY["y1"] + 0.3, ENTRY["canopy_z"], ENTRY["canopy_z"] + 0.20,
    c_env, M["MAT_Metal_Dark"])

# --- windows: LOD 300 on every exposed face, one mesh per facade ---
c_face = collection("08_FACADE")
res_floors = [Z_PODIUM + i * RES_H for i in range(N_RES)]
wing_floors = [Z_PODIUM + i * RES_H for i in range(N_WING)]

facades = [
    ("FAC_Tower_S", "Y", TOWER[2], -1, TOWER[0], TOWER[1], res_floors, M["MAT_Reveal"], None),
    ("FAC_Tower_N", "Y", TOWER[3], +1, TOWER[0], TOWER[1], res_floors, M["MAT_Reveal"], None),
    # the bays stand in front of this wall, so the openings under them are skipped
    ("FAC_Tower_W", "X", TOWER[0], -1, TOWER[2], TOWER[3], res_floors, M["MAT_Reveal"],
     [(yc - BAYS["width"] / 2 - 0.25, yc + BAYS["width"] / 2 + 0.25) for yc in BAYS["centres"]]),
    # the east face only starts above the wing roof
    ("FAC_Tower_E", "X", TOWER[1], +1, TOWER[2], TOWER[3],
     [z for z in res_floors if z >= WING_TOP], M["MAT_Reveal"], None),
    ("FAC_Wing_S", "Y", WING[2], -1, WING[0], WING[1], wing_floors, M["MAT_MetalPanel"], None),
    ("FAC_Wing_E", "X", WING[1], +1, WING[2], WING[3], wing_floors, M["MAT_MetalPanel"], None),
    ("FAC_Wing_N", "Y", WING[3], +1, WING[0], WING[1], wing_floors, M["MAT_MetalPanel"], None),
]

opening_count = 0
for name, axis, wall, out_dir, u0, u1, floors, reveal_mat, skip in facades:
    opening_count += facade_windows(name, axis, wall, out_dir, u0, u1, floors, c_face,
                                    M["MAT_Glass_Window"], reveal_mat,
                                    stone_mat=M["MAT_Stone"],
                                    lit_mat=M["MAT_Glass_Lit"],
                                    glass_b=M["MAT_Glass_Window_B"],
                                    glass_c=M["MAT_Glass_Window_C"], skip=skip)

# --- projecting bays on Washington: the face you actually see along the street ---
for i, yc in enumerate(BAYS["centres"], start=1):
    half = BAYS["width"] / 2.0
    box(f"FAC_Bay_{i:02d}", TOWER[0] - BAYS["proud"], TOWER[0] - 0.02,
        yc - half, yc + half, Z_PODIUM + 0.25, Z_ROOF - 0.25, c_face,
        M["MAT_Glass_Window"])

# --- soften the silhouette so highlights have an edge to catch ---
for name in ("MASS_Podium", "MASS_Tower", "MASS_Wing", "MASS_Penthouse"):
    bevel(bpy.data.objects[name])

# --- tower roof: deck and PV hint ---
box("ROOF_Deck", 15.0, TOWER[1], 0.0, 20.0, Z_ROOF - 0.02, Z_ROOF + 0.06,
    c_roof, M["MAT_Paving"])
for i, y in enumerate((1.0, 5.0, 9.0)):
    box(f"ROOF_PV_{i + 1:02d}", 16.5, 26.5, y, y + 3.2, Z_ROOF + 0.10, Z_ROOF + 0.16,
        c_roof, M["MAT_Metal_Dark"])

# --- core reference (not rendered) ---
core_ref = box("CORE_Ref", *CORE[:2], *CORE[2:], Z_PODIUM, Z_ROOF, c_core,
               M["MAT_Metal_Dark"])
core_ref.hide_render = True


# ---------------------------- the street ----------------------------
def prism(name, x, y, z0, z1, r0, r1, coll, mat, sides=8, rot=0.0):
    """A vertical n-gon prism: trunks, poles, bollards."""
    verts, faces = [], []
    for k in range(sides):
        a = rot + 2 * pi * k / sides
        verts.append((x + r0 * cos(a), y + r0 * sin(a), z0))
    for k in range(sides):
        a = rot + 2 * pi * k / sides
        verts.append((x + r1 * cos(a), y + r1 * sin(a), z1))
    for k in range(sides):
        k2 = (k + 1) % sides
        faces.append((k, k2, sides + k2, sides + k))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range(sides, 2 * sides)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def blob(name, x, y, z, r, coll, mat, squash=0.78):
    """An icosphere canopy lump."""
    bm = bmesh.new()
    try:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    except TypeError:
        bmesh.ops.create_icosphere(bm, subdivisions=2, diameter=r)
    for v in bm.verts:
        v.co.z = v.co.z * squash + z
        v.co.x += x
        v.co.y += y
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def tree(name, x, y, height=7.5, spread=2.0):
    """Street tree: tapered trunk under a crown of overlapping canopy lumps.

    One or two big spheres read as a gumdrop; five smaller offset lumps, no two
    the same size, read as foliage.
    """
    box(f"{name}_Pit", x - 0.75, x + 0.75, y - 0.75, y + 0.75, 0.0, 0.03,
        c_street, M["MAT_Soil"])
    prism(f"{name}_Trunk", x, y, 0.02, height * 0.56, 0.16, 0.10, c_street,
          M["MAT_Bark"], sides=7)
    lumps = ((-0.52, 0.22, 0.64, 0.60), (0.48, -0.18, 0.68, 0.55),
             (0.12, 0.46, 0.74, 0.58), (-0.18, -0.44, 0.72, 0.52),
             (0.02, 0.02, 0.85, 0.54))
    for i, (dx, dy, hz, rr) in enumerate(lumps):
        blob(f"{name}_Canopy{i}", x + dx, y + dy, height * hz, spread * rr,
             c_street, M["MAT_Leaf"])


def street_lamp(name, x, y, rot=0.0):
    """Pole, arm and luminaire: the arm points along +x rotated by `rot`."""
    prism(f"{name}_Pole", x, y, 0.0, 4.6, 0.10, 0.08, c_street, M["MAT_Metal_Dark"])
    ax, ay = cos(rot), sin(rot)
    box(f"{name}_Arm", x + ax * 0.6 - 0.9, x + ax * 0.6 + 0.9,
        y + ay * 0.6 - 0.06, y + ay * 0.6 + 0.06, 4.52, 4.60, c_street, M["MAT_Metal_Dark"])
    box(f"{name}_Head", x + ax * 1.3 - 0.30, x + ax * 1.3 + 0.30,
        y + ay * 1.3 - 0.16, y + ay * 1.3 + 0.16, 4.42, 4.54, c_street, M["MAT_Lamp"])


def car(name, x, y, axis="x", mat=None, length=4.4, width=1.82):
    """Simple parked car: body, cabin, four wheels."""
    body = box(f"{name}_Body", x - (length / 2 if axis == "x" else width / 2),
               x + (length / 2 if axis == "x" else width / 2),
               y - (width / 2 if axis == "x" else length / 2),
               y + (width / 2 if axis == "x" else length / 2), 0.30, 0.98, c_street, mat)
    bevel(body, 0.10, 2)
    cab = box(f"{name}_Cabin", x - (length * 0.28 if axis == "x" else width / 2 - 0.06),
              x + (length * 0.20 if axis == "x" else width / 2 - 0.06),
              y - (width / 2 - 0.06 if axis == "x" else length * 0.28),
              y + (width / 2 - 0.06 if axis == "x" else length * 0.20), 0.98, 1.46,
              c_street, M["MAT_Car_Glass"])
    bevel(cab, 0.08, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bm = bmesh.new()
            depth = 0.24
            try:
                bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.33,
                                      radius2=0.33, depth=depth)
            except TypeError:
                bmesh.ops.create_cone(bm, cap_ends=True, segments=12, diameter1=0.33,
                                      diameter2=0.33, depth=depth)
            # wheel axles run across the car: Y for a car pointing along X
            rot = Matrix.Rotation(pi / 2, 4, "X" if axis == "x" else "Y")
            pos = (x + sx * (length * 0.32 if axis == "x" else width / 2),
                   y + sy * (width / 2 - 0.02 if axis == "x" else length * 0.32), 0.33)
            if axis == "y":
                pos = (x + sy * (width / 2 - 0.02), y + sx * length * 0.32, 0.33)
            bm.transform(Matrix.Translation(pos) @ rot)
            mesh = bpy.data.meshes.new(f"{name}_Wheel")
            bm.to_mesh(mesh)
            bm.free()
            ob = bpy.data.objects.new(f"{name}_Wheel_{sx}_{sy}", mesh)
            c_street.objects.link(ob)
            ob.data.materials.append(M["MAT_Metal_Dark"])


# --- street trees and lamps ---
for i, x in enumerate((8.0, 24.0, 40.0), start=1):
    # canopy cleared above the awnings (top 4.19), or the trees grow through them
    tree(f"ST_TreeEssex_{i}", x, -2.55, height=8.2, spread=2.4)
for i, y in enumerate((10.0, 26.0), start=1):
    tree(f"ST_TreeWash_{i}", -2.55, y, height=7.8, spread=2.3)

street_lamp("ST_LampEssex_1", 16.0, -3.45, rot=pi)
street_lamp("ST_LampEssex_2", 32.0, -3.45, rot=pi)
street_lamp("ST_LampWash_1", -3.45, 18.0, rot=-pi / 2)
street_lamp("ST_LampCorner", -3.45, 2.5, rot=-pi / 2)

# --- parked cars (north kerb of Essex, west kerb of Washington) ---
car("ST_CarA", 7.0, -16.6, "x", M["MAT_Car_A"])
car("ST_CarB", 19.0, -16.6, "x", M["MAT_Car_B"])
car("ST_CarC", 33.0, -16.6, "x", M["MAT_Car_C"])
car("ST_CarD", -21.0, 9.0, "y", M["MAT_Car_D"])
car("ST_CarE", -21.0, 21.0, "y", M["MAT_Car_B"])

# --- road markings: centre dashes, stop bar, kerb-side crosswalk ---
for i, x in enumerate(range(2, 44, 6)):
    box(f"ST_DashEssex_{i}", float(x), float(x) + 3.0, -11.08, -10.92, 0.0, 0.006,
        c_street, M["MAT_Line_Paint"])
for i, y in enumerate(range(-16, 28, 6)):
    box(f"ST_DashWash_{i}", -13.58, -13.42, float(y), float(y) + 3.0, 0.0, 0.006,
        c_street, M["MAT_Line_Paint"])
for i in range(10):
    yy = -17.2 + i * 1.35
    box(f"ST_Cross_{i}", 0.9, 3.6, yy, yy + 0.62, 0.0, 0.007, c_street, M["MAT_Line_Paint"])
box("ST_StopBar", 0.9, 3.6, -5.1, -4.6, 0.0, 0.007, c_street, M["MAT_Line_Paint"])

# --- bollards, hydrant, bin ---
for i, (bx, by) in enumerate(((1.2, -3.0), (2.6, -3.0), (4.0, -3.0)), start=1):
    prism(f"ST_Bollard_{i}", bx, by, 0.0, 0.85, 0.11, 0.11, c_street, M["MAT_Metal_Dark"])
prism("ST_Hydrant", 30.5, -3.2, 0.0, 0.75, 0.16, 0.13, c_street, M["MAT_Awning_Red"])
prism("ST_Bin", 26.5, -3.3, 0.0, 1.0, 0.28, 0.30, c_street, M["MAT_Metal_Dark"], sides=10)

# --- the frontage opposite: ground-floor glazing and a sign band ---
box("ST_OppGlassEssex", 0.5, 45.5, -18.0, -17.94, 0.45, 3.4, c_street, M["MAT_Glass_Retail"])
box("ST_OppFasciaEssex", 0.5, 45.5, -18.1, -17.92, 3.4, 4.3, c_street, M["MAT_MetalPanel"])
box("ST_OppGlassWash", -22.5, -22.44, 4.5, 33.5, 0.45, 3.4, c_street, M["MAT_Glass_Retail"])
box("ST_OppFasciaWash", -22.6, -22.42, 4.5, 33.5, 3.4, 4.3, c_street, M["MAT_MetalPanel"])

# windows on the buildings that enclose the street, so the shopfronts have
# something to reflect and the view does not open onto empty boxes
CTX_WIN = dict(module=4.2, opening=2.6, sill=0.9, head=3.7, depth=0.3,
               proud=0.12, frame=0.10)
facade_windows("CTX_S_South", "Y", -18.0, +1, 0.0, 46.0,
               [4.6, 9.2], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)
facade_windows("CTX_SE_South", "Y", -18.0, +1, 46.0, 70.0,
               [4.6, 9.2], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)
facade_windows("CTX_W_Wash", "X", -22.5, +1, 4.0, 34.0,
               [4.6, 9.2], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)
# the faces the hero camera actually looks at: the west block's south end and
# the east block's street end, or the view opens onto blank grey boxes
facade_windows("CTX_W_South", "Y", 4.0, -1, -58.5, -22.5,
               [4.6, 9.2], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)
facade_windows("CTX_S_West", "X", 0.0, -1, -58.0, -18.0,
               [4.6, 9.2], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)
facade_windows("CTX_E_West", "X", 46.0, -1, 0.0, 34.0,
               [4.6, 9.2, 14.0], c_ctx, M["MAT_Glass_Window"], M["MAT_Reveal"],
               stone_mat=M["MAT_Stone"], w=CTX_WIN, skip=None)

# --- lights and world ---
# A hard sun on a flat background is what makes a render look like cardboard.
# Sky + a low sun gives the reveals something to shade.
sun_data = bpy.data.lights.new("SUN_Key", type="SUN")
sun_data.energy = 2.1
sun_data.angle = 0.02
sun = bpy.data.objects.new("SUN_Key", sun_data)
c_light.objects.link(sun)
to_sun = Vector((0.62, -0.58, 0.45)).normalized()      # low, from the south-east
sun.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()

world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
node_tree = world.node_tree
node_tree.nodes.clear()
sky = node_tree.nodes.new("ShaderNodeTexSky")
for attr, value in (("sun_elevation", 0.49), ("sun_rotation", 3.75),
                    ("sun_intensity", 0.25), ("sun_disc", False),
                    ("altitude", 120.0), ("air_density", 1.2), ("dust_density", 1.0)):
    try:
        setattr(sky, attr, value)
    except (AttributeError, TypeError):
        pass
background = node_tree.nodes.new("ShaderNodeBackground")
background.inputs["Strength"].default_value = 0.55
output_node = node_tree.nodes.new("ShaderNodeOutputWorld")
node_tree.links.new(sky.outputs["Color"], background.inputs["Color"])
node_tree.links.new(background.outputs["Background"], output_node.inputs["Surface"])

# --- cameras ---
for name, loc, target, lens in CAMERAS:
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c_light.objects.link(cam)
    if name == "CAM_AERIAL":
        scene.camera = cam

# --- street labels ---
for text, loc, rot_z in (("WASHINGTON ST", (-9.0, 24.0, 0.20), 90.0),
                         ("ESSEX ST", (22.0, -11.0, 0.20), 0.0)):
    curve = bpy.data.curves.new(f"TXT_{text.split()[0]}", type="FONT")
    curve.body = text
    curve.size = 2.0
    curve.align_x = "CENTER"
    label = bpy.data.objects.new(f"LBL_{text.split()[0]}", curve)
    label.location = loc
    label.rotation_euler = (0.0, 0.0, rot_z * 3.14159265 / 180.0)
    label.data.materials.append(M["MAT_Metal_Dark"])
    c_label.objects.link(label)

# --- render settings ---
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = RENDER["res_x"]
scene.render.resolution_y = RENDER["res_y"]
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.eevee.taa_render_samples = RENDER["samples"]
# Raytraced screen-space reflections: without this the glass is a flat colour,
# because there is no probe or trace to put the sky and the street in it.
try:
    scene.eevee.use_raytracing = True
    scene.eevee.ray_tracing_method = "SCREEN"
    scene.eevee.ray_tracing_options.trace_max_roughness = 0.5
except (AttributeError, TypeError):
    pass
# AgX for the beauty frames: Standard clips the sky to white and pushes brick and
# precast into pastel, which is what made the first textured pass look like plastic.
# A numeric colour check needs Standard, so set it at render time for that pass only.
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

# ------------------------------- verify -------------------------------
# matrix_world is stale until the view layer updates; measuring without this
# reports local coordinates and invents objects "below z = 0".
bpy.context.view_layer.update()

report_counts = {}
for coll in bpy.data.collections:
    report_counts[coll.name] = len(coll.objects)


def bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return [round(hi[i] - lo[i], 2) for i in range(3)], [round(lo[i], 2) for i in range(3)]


tower_dims, tower_lo = bbox(bpy.data.objects["MASS_Tower"])
podium_dims, _ = bbox(bpy.data.objects["MASS_Podium"])
below = [o.name for o in bpy.data.objects
         if bbox(o)[1][2] < -0.05 and not o.name.startswith(("SITE_", "ST_"))]

gfa = 46.0 * 34.0 * 2 + 28.0 * 34.0 * N_RES + 18.0 * 16.0 * N_WING

print("=" * 62)
print("ESSEX HOUSE — build report")
print("=" * 62)
print(f"objects total          {len(bpy.data.objects)}")
for name, count in report_counts.items():
    print(f"  {name:<22} {count}")
print(f"massing tower bbox     {tower_dims} m at {tower_lo}")
print(f"massing podium bbox    {podium_dims} m")
print(f"top of penthouse       {Z_PENT:.2f} m")
print(f"floor bands            {N_RES - 1} tower + {N_WING - 1} wing")
print(f"window openings        {opening_count} across {len(facades)} facade meshes")
print(f"GFA from volumes       {gfa:,.0f} m2  (FAR {gfa / (46 * 34):.2f})")
print(f"objects below z=0      {below if below else 'none'}")
print(f"materials              {len(bpy.data.materials)}")
print("=" * 62)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("saved", OUT_BLEND)
