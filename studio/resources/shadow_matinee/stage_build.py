"""The Mouse That Filled the Theater — primitives, materials and the midnight-blue backstage theatre set.

Written fresh for this film (V2_METHOD): a real EEVEE stage with a small spot lamp (light source), a cream canvas
receiving screen in front of the burgundy velvet curtain, a rail track with a sliding carriage and a hinged
holder carrying the paper-mouse mesh, midnight-blue backstage ropes, amber footlights, a poster easel and
audience silhouettes.  Axes: X right (audience view), Y upstage (away from the audience), Z up.  Units ~ metres.
"""
import bpy as b, bmesh, math, os
from math import sin, cos, pi, sqrt, radians
from mathutils import Vector as V

# ----------------------------------------------------------------------------- palette (hex, sRGB)
INK = '140d1c'
MIDNIGHT = '1b2a5e'; MIDNIGHT_D = '111a3c'; MIDNIGHT_L = '2f4488'
BURGUNDY = '64172a'; BURGUNDY_D = '3f0d1c'; BURGUNDY_L = '8a2740'
AMBER = 'ffb347'; GOLD = 'd9a441'; GOLD_D = '9a6d22'
CREAM = 'f2e6c8'; PAPER = 'f6edd6'; PAPER_D = 'd9c9a5'
WOOD = '6c4530'; WOOD_D = '3d2519'; WOOD_L = '8f6244'
BRASS = 'b98a35'; IRON = '35323c'; STEEL = '8f95a3'
GINGER = 'e58f3f'; GINGER_D = 'a85a1e'; CAT_CREAM = 'f6d9b0'; PINK = 'e98b8f'
SKIN_T = 'a86f47'; SKIN_T_D = '7d4f30'; HAIR_T = '24140f'
SKIN_B = 'f0cfb2'; SKIN_B_D = 'd9a98a'; HAIR_B = '2a1a14'
CREAM_CLOTH = 'e9dcc0'; NAVY_CLOTH = '22376e'; MUSTARD = 'd99a2b'
WOOD_FLOOR = '4a2e20'; CANVAS = 'efe2c2'; SILH = '0e0a16'

MATS = {}

def rgb_lin(h, a=1.0):
    h = h.lstrip('#')
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (a,)


def _mat(key, color, rough=0.62, metal=0.0, emit=None, emit_strength=0.0, noise=None, bump=0.0,
         sheen=0.0, coat=0.0, spec=0.35, alpha=1.0):
    """Shared EEVEE material: Principled with optional procedural colour noise / bump / emission / sheen."""
    if key in MATS:
        return MATS[key]
    m = b.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes.get('Principled BSDF')
    c = rgb_lin(color)
    bs.inputs['Base Color'].default_value = c
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    try: bs.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if coat:
        try: bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = 0.2
        except Exception: pass
    if sheen:
        try:
            bs.inputs['Sheen Weight'].default_value = sheen; bs.inputs['Sheen Roughness'].default_value = 0.4
            bs.inputs['Sheen Tint'].default_value = tuple(min(1.0, v * 1.35) for v in c[:3]) + (1,)
        except Exception: pass
    if emit is not None:
        bs.inputs['Emission Color'].default_value = rgb_lin(emit)
        bs.inputs['Emission Strength'].default_value = emit_strength
    if noise:
        # noise dict: scale, detail, stretch, c2 (hex), bump_dist
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = noise.get('stretch', (1, 1, 1))
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise.get('scale', 5.0)
        nz.inputs['Detail'].default_value = noise.get('detail', 3.0); nz.inputs['Roughness'].default_value = noise.get('rough', 0.55)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
        rmp = nt.nodes.new('ShaderNodeValToRGB')
        rmp.color_ramp.elements[0].position = noise.get('lo', 0.3); rmp.color_ramp.elements[1].position = noise.get('hi', 0.72)
        c2 = rgb_lin(noise.get('c2', color))
        rmp.color_ramp.elements[0].color = c; rmp.color_ramp.elements[1].color = c2
        nt.links.new(nz.outputs['Fac'], rmp.inputs['Fac']); nt.links.new(rmp.outputs['Color'], bs.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = noise.get('bump_dist', 0.02)
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    if alpha < 1.0:
        bs.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'; m.use_transparency_overlap = False
        except Exception: pass
    MATS[key] = m
    return m


def M_SET():
    _mat('velvet', BURGUNDY, rough=0.86, noise=dict(scale=7.0, c2=BURGUNDY_D, stretch=(1, 1, 0.6), bump=0.25, bump_dist=0.03), sheen=0.6)
    _mat('velvet_d', BURGUNDY_D, rough=0.9, noise=dict(scale=9.0, c2='2a0812', stretch=(1, 1, 0.5), bump=0.2), sheen=0.35)
    _mat('drape', MIDNIGHT, rough=0.9, noise=dict(scale=8.0, c2=MIDNIGHT_D, stretch=(1, 1, 0.6), bump=0.22), sheen=0.4)
    _mat('drape_l', MIDNIGHT_L, rough=0.88, noise=dict(scale=7.0, c2=MIDNIGHT, bump=0.18), sheen=0.35)
    _mat('rope', MIDNIGHT_L, rough=0.82, noise=dict(scale=40.0, c2=MIDNIGHT, stretch=(1, 1, 0.35), bump=0.3, bump_dist=0.01))
    _mat('rope_h', '3b55a0', rough=0.8)
    _mat('floor', WOOD_FLOOR, rough=0.88, noise=dict(scale=2.4, c2='2f1c12', stretch=(1, 9, 1), bump=0.3, bump_dist=0.02), spec=0.04)
    _mat('wood', WOOD, rough=0.58, noise=dict(scale=4.0, c2=WOOD_D, stretch=(1, 5, 1), bump=0.3, bump_dist=0.015))
    _mat('wood_d', WOOD_D, rough=0.66, noise=dict(scale=5.0, c2='24140c', bump=0.3, bump_dist=0.015))
    _mat('wood_l', WOOD_L, rough=0.58, noise=dict(scale=4.0, c2=WOOD, bump=0.28, bump_dist=0.015))
    _mat('canvas', CANVAS, rough=0.88, noise=dict(scale=90.0, c2='e2d3ae', stretch=(1.0, 0.3, 1.0), bump=0.12, bump_dist=0.006), spec=0.15)
    _mat('canvas_d', 'd9c9a2', rough=0.9, noise=dict(scale=70.0, c2='c9b890', bump=0.1), spec=0.12)
    _mat('gold', GOLD, rough=0.32, metal=0.85, noise=dict(scale=18.0, c2=GOLD_D, bump=0.08))
    _mat('gold_d', GOLD_D, rough=0.45, metal=0.7)
    _mat('brass', BRASS, rough=0.34, metal=0.88, noise=dict(scale=16.0, c2='7a571f', bump=0.08))
    _mat('iron', IRON, rough=0.5, metal=0.6, noise=dict(scale=12.0, c2='1c1a22', bump=0.12))
    _mat('steel', STEEL, rough=0.3, metal=0.9)
    _mat('glow', AMBER, rough=0.4, emit=AMBER, emit_strength=7.0)
    _mat('glow_lamp', 'ffe4a6', rough=0.3, emit='ffd98c', emit_strength=8.0)
    _mat('glow_lamp_off', '6f6a5e', rough=0.25, emit='3a3324', emit_strength=0.25)
    _mat('glow_cool', 'bcd2ff', rough=0.4, emit='a9c4ff', emit_strength=3.5)
    _mat('silh', SILH, rough=0.95, spec=0.05)
    _mat('silh_hi', '2a2140', rough=0.9, spec=0.1)
    _mat('neck', 'd8c7a6', rough=0.9)


def M_CHAR():
    _mat('t_skin', SKIN_T, rough=0.6, noise=dict(scale=18.0, c2=SKIN_T_D, bump=0.05, bump_dist=0.006), spec=0.25)
    _mat('t_skin_d', SKIN_T_D, rough=0.62)
    _mat('t_hair', HAIR_T, rough=0.72, noise=dict(scale=12.0, c2='3a231a', bump=0.25, bump_dist=0.01))
    _mat('t_overall', NAVY_CLOTH, rough=0.78, noise=dict(scale=26.0, c2='1a2a58', stretch=(1, 1, 0.7), bump=0.2, bump_dist=0.012), sheen=0.25)
    _mat('t_shirt', CREAM_CLOTH, rough=0.8, noise=dict(scale=30.0, c2='d8c9a8', bump=0.15))
    _mat('t_scarf', MUSTARD, rough=0.75, noise=dict(scale=30.0, c2='b27a1c', bump=0.2, bump_dist=0.01), sheen=0.3)
    _mat('t_boot', '4a2d1c', rough=0.5, noise=dict(scale=10.0, c2='2c1a10', bump=0.15))
    _mat('t_white', 'f7f3ea', rough=0.35)
    _mat('t_pupil', '1a1114', rough=0.3)
    _mat('t_mouth', '5a1b22', rough=0.5)
    _mat('t_tongue', 'e2686f', rough=0.5)
    _mat('t_freckle', '6d4126', rough=0.6)
    _mat('t_cheek', 'd98a6a', rough=0.7)
    # The Great Baz
    _mat('b_coat', '7c1d36', rough=0.66, noise=dict(scale=16.0, c2='5a1226', stretch=(1, 0.8, 1), bump=0.18, bump_dist=0.012), sheen=0.3)
    _mat('b_coat_d', '55101f', rough=0.7, sheen=0.25)
    _mat('b_shirt', 'f3e7cd', rough=0.7)
    _mat('b_skin', SKIN_B, rough=0.6, noise=dict(scale=18.0, c2=SKIN_B_D, bump=0.05, bump_dist=0.006), spec=0.25)
    _mat('b_hair', HAIR_B, rough=0.7)
    _mat('b_trouser', 'e6d8b8', rough=0.68, noise=dict(scale=30.0, c2='cfbf9a', bump=0.1))
    _mat('b_hat', '6d1a30', rough=0.62, noise=dict(scale=20.0, c2='4a1022', bump=0.15, bump_dist=0.01), sheen=0.4)
    _mat('b_glove', 'f6efdd', rough=0.55)
    _mat('b_shoe', '2a1614', rough=0.35, coat=0.4)
    _mat('b_mouth', '5a1b22', rough=0.5)
    # the theatre cat
    _mat('c_fur', '241a15', rough=0.88, noise=dict(scale=26.0, c2='140e0a', stretch=(1, 1.2, 0.7), bump=0.22, bump_dist=0.012), sheen=0.10, spec=0.05)
    _mat('c_fur_d', GINGER_D, rough=0.74, sheen=0.3)
    _mat('c_cream', CAT_CREAM, rough=0.75, noise=dict(scale=24.0, c2='e8c698', bump=0.2, bump_dist=0.01), sheen=0.4)
    _mat('c_stripe', '3a2a1e', rough=0.88, sheen=0.08, spec=0.05)
    _mat('c_pink', PINK, rough=0.55)
    _mat('c_ear_in', 'f2b6a8', rough=0.6)
    _mat('c_eye', 'd8f08a', rough=0.25, emit='b6d968', emit_strength=0.25)
    _mat('c_eye_rim', '3a2c12', rough=0.5)
    _mat('c_pupil', '16110f', rough=0.2)
    _mat('c_white', 'fbf7ee', rough=0.3)
    _mat('c_whisker', 'fdf8ec', rough=0.4, emit='fdf8ec', emit_strength=0.15)
    _mat('c_tongue', 'ef7f8c', rough=0.45)
    _mat('c_claw', 'f6e9d2', rough=0.4)
    # paper mouse
    _mat('p_card', PAPER, rough=0.82, noise=dict(scale=60.0, c2=PAPER_D, bump=0.16, bump_dist=0.004), spec=0.18)
    _mat('p_card_d', PAPER_D, rough=0.84, noise=dict(scale=60.0, c2='c3b28c', bump=0.14, bump_dist=0.004), spec=0.15)
    _mat('p_line', '6e5a3e', rough=0.6)
    _mat('p_ink', '241a16', rough=0.5)
    _mat('p_pink', 'e7a19f', rough=0.7)
    # poster and paddings (ink & flat print colours)
    _mat('ink', INK, rough=0.7)
    _mat('print_cream', 'f1e3c0', rough=0.85, noise=dict(scale=20.0, c2='e3d4ae', bump=0.1))
    _mat('print_red', '8c1f2b', rough=0.8)
    _mat('print_teal', '1d6a73', rough=0.8)
    _mat('print_gold', 'e0a83a', rough=0.7)
    _mat('print_ink', '2a1630', rough=0.8)


# ----------------------------------------------------------------------------- mesh helpers
PRIMS = {}

def _prim(key):
    if key not in PRIMS:
        bm = bmesh.new()
        if key == 'ball': bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1.0)
        elif key == 'ball_lo': bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
        elif key == 'box': bmesh.ops.create_cube(bm, size=1.0)
        elif key == 'tube': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=1.0, radius2=1.0, depth=1.0)
        elif key == 'tube_lo': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=1.0, radius2=1.0, depth=1.0)
        elif key == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=1.0, radius2=0.0, depth=1.0)
        elif key == 'frustum': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=1.0, radius2=0.72, depth=1.0)
        elif key == 'torus':
            # flat ring in XY: radius major 1, minor 0.25 (scale in X/Y/Z per use)
            N, M = 28, 10
            for i in range(N + 1):
                a = 2 * pi * i / N
                for j in range(M):
                    t = 2 * pi * j / M
                    r = 1 + 0.25 * cos(t)
                    bm.verts.new((r * cos(a), r * sin(a), 0.25 * sin(t)))
            bm.verts.ensure_lookup_table()
            for i in range(N):
                for j in range(M):
                    a0 = i * M + j; a1 = i * M + (j + 1) % M; b0 = (i + 1) * M + j; b1 = (i + 1) * M + (j + 1) % M
                    bm.faces.new((bm.verts[a0], bm.verts[b0], bm.verts[b1], bm.verts[a1]))
        me = b.data.meshes.new(key); bm.to_mesh(me); bm.free(); PRIMS[key] = me
    return PRIMS[key]


def new_obj(mesh, name, mat, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, rot=(0, 0, 0)):
    o = b.data.objects.new(name, mesh); b.context.scene.collection.objects.link(o)
    if mat is not None and mesh is not None:
        if not mesh.materials: mesh.materials.append(mat)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    o.parent = parent; o.location = loc; o.scale = scale; o.rotation_euler = rot
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = b.data.objects.new(name, None); b.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    o.empty_display_size = 0.08
    return o


def ball(mat, p, d, parent=None, name='b', rot=(0, 0, 0), lo=False):
    return new_obj(_prim('ball_lo' if lo else 'ball'), name, mat, p, d, parent, rot)


def box(mat, p, d, parent=None, name='x', bevel=0.0, rot=(0, 0, 0)):
    o = new_obj(_prim('box'), name, mat, p, d, parent, rot)
    if bevel:
        m = o.modifiers.new('soft', 'BEVEL'); m.width = bevel; m.segments = 3
    return o


def tube(mat, p, radius, height, parent=None, name='t', rot=(0, 0, 0), lo=False, frustum=False, cone=False):
    key = 'cone' if cone else ('frustum' if frustum else ('tube_lo' if lo else 'tube'))
    return new_obj(_prim(key), name, mat, p, (radius, radius, height), parent, rot)


def ring(mat, p, r, tube_r=0.25, parent=None, name='r', rot=(0, 0, 0), squash=(1, 1, 1)):
    return new_obj(_prim('torus'), name, mat, p, (r, r, r), parent, rot).__class__ and new_obj(_prim('torus'), name, mat, p, (r, r, r), parent, rot)


def torus(mat, p, r, parent=None, name='r', rot=(0, 0, 0), squash=(1, 1, 1)):
    o = new_obj(_prim('torus'), name, mat, p, (r, r, r), parent, rot)
    o.scale = (r * squash[0], r * squash[1], r * squash[2])
    return o


def orient(o, a, z, r):
    """Place a unit tube (radius 1, height 1 along local Z) spanning from a to z."""
    a = V(a); z = V(z); o.location = (a + z) * 0.5
    o.scale = (r, r, max(0.001, (z - a).length))
    o.rotation_euler = (z - a).to_track_quat('Z', 'Y').to_euler()
    return o


def rod(mat, a, z, r, parent=None, name='rod', lo=False):
    o = tube(mat, (0, 0, 0), r, 1.0, parent, name, lo=lo)
    return orient(o, a, z, r)


def disc(mat, p, r, h, parent=None, name='d', rot=(pi / 2, 0, 0)):
    return tube(mat, p, r, h, parent, name, rot=rot)


def text(s, p, size, mat, parent=None, rot=(pi / 2, 0, 0), bevel=0.004, extrude=0.006, name='txt', align='CENTER'):
    d = b.data.curves.new(name, 'FONT'); d.body = s; d.align_x = align; d.align_y = 'CENTER'; d.size = size
    d.extrude = extrude; d.bevel_depth = bevel
    try: d.font = FONT
    except Exception: pass
    o = new_obj(d, name, mat, p, (1, 1, 1), parent, rot)
    return o


def card(mat, pts, thick, parent=None, name='card', p=(0, 0, 0), rot=(0, 0, 0), plane='xz'):
    """Extruded flat polygon: pts in (u,v) of the chosen plane; thickness along the third axis."""
    me = b.data.meshes.new(name)
    n = len(pts)
    if plane == 'xz':
        verts = [(u, -thick / 2, v) for (u, v) in pts] + [(u, thick / 2, v) for (u, v) in pts]
    elif plane == 'yz':
        verts = [(-thick / 2, u, v) for (u, v) in pts] + [(thick / 2, u, v) for (u, v) in pts]
    else:  # xy
        verts = [(u, v, -thick / 2) for (u, v) in pts] + [(u, v, thick / 2) for (u, v) in pts]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me.from_pydata(verts, [], faces); me.update()
    # fix normals
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = new_obj(me, name, mat, p, (1, 1, 1), parent, rot)
    return o


def ell(cx, cy, rx, ry, n=22, ry_b=None, ry_t=None):
    """Ellipse/egg outline points (u,v) in the plane."""
    out = []
    for i in range(n):
        t = 2 * pi * i / n; c, s = cos(t), sin(t)
        r = ry_t if (s < 0 and ry_t is not None) else (ry_b if (s > 0 and ry_b is not None) else ry)
        out.append((cx + rx * c, cy + r * s))
    return out


FONT = None
def set_font(path):
    global FONT
    try: FONT = b.data.fonts.load(path)
    except Exception: FONT = None


# ----------------------------------------------------------------------------- the theatre set
class Theatre:
    """Builds the whole set; exposes handles used by lighting, shots and the shadow evidence."""
    def __init__(self):
        M_SET(); M_CHAR()
        self.build()

    # ---- stage shell
    def build(self):
        sc = b.context.scene
        set_font(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Baloo2-ExtraBold.ttf'))
        # floor (top at Z=0), apron lip, gold nosing
        box(MATS['floor'], (0, 1.15, -0.06), (12.8, 8.6, 0.12), None, 'stage_floor')
        for i in range(13):                       # board seams
            box(MATS['wood_d'], (-5.6 + i * 0.93, 1.15, 0.0015), (0.022, 8.6, 0.004), None, 'seam')
        box(MATS['wood_d'], (0, -2.56, -0.13), (12.8, 0.16, 0.26), None, 'apron_lip')
        box(MATS['gold'], (0, -2.49, 0.012), (12.8, 0.07, 0.03), None, 'apron_trim')
        box(MATS['wood_d'], (0, -2.9, -0.5), (13.2, 0.7, 0.5), None, 'pit_edge')
        # footlights: brass shells with amber bulbs along the apron
        self.foot_bulbs = []
        for i in range(7):
            x = -3.3 + i * 1.1
            tube(MATS['brass'], (x, -2.2, 0.045), 0.125, 0.05, None, 'foot_base', frustum=True)
            ball(MATS['brass'], (x, -2.2, 0.07), (0.115, 0.1, 0.075), None, 'foot_shell')
            b_ = ball(MATS['glow'], (x, -2.2, 0.135), (0.06, 0.06, 0.07), None, 'foot_bulb')
            ball(MATS['brass'], (x, -2.2, 0.05), (0.155, 0.02, 0.02), None, 'foot_rim')
            self.foot_bulbs.append(b_)

        # burgundy velvet curtain: vertical folds across the back, hung at Y ~ 4.8
        self.curtain = empty('curtain_root', (0, 4.82, 0))
        for i in range(31):
            x = -5.25 + i * 0.35
            rr = 0.24 + 0.05 * sin(i * 1.7)
            yy = 0.10 * sin(i * 2.1)
            tube(MATS['velvet'] if i % 2 == 0 else MATS['velvet_d'], (x, yy, 3.3), rr, 6.6, self.curtain, f'velvet_fold{i}', lo=True)
        # swagged top valance over the curtain (burgundy half-ovals + gold tassels) at Z ~ 4.9..5.5
        for i in range(12):
            x = -4.4 + i * 0.8
            ball(MATS['velvet'] if i % 2 == 0 else MATS['velvet_d'], (x, -0.38, 4.95), (0.44, 0.2, 0.5), self.curtain, f'valance{i}', lo=True)
            ball(MATS['gold'], (x + 0.0, -0.47, 4.55), (0.055, 0.055, 0.11), self.curtain, f'tassel{i}', lo=True)
            tube(MATS['gold_d'], (x, -0.455, 4.66), 0.03, 0.08, self.curtain, 'tassel_h')
        box(MATS['velvet_d'], (0, -0.3, 5.32), (8.9, 0.14, 0.3), self.curtain, 'valance_band')

        # the receiving screen: cream canvas panel on a thin gold frame, slightly in front of the velvet
        self.screen_y = 4.30
        self.screen_bounds = dict(x0=-1.7, x1=1.7, z0=0.70, z1=3.60, y=4.30)
        self.screen = box(MATS['canvas'], (0, 4.30 + 0.035, 2.15), (3.4, 0.07, 2.9), None, 'receiving_screen')
        for nm, c, s in [('scr_top', (0, 4.27, 3.635), (3.56, 0.07, 0.07)), ('scr_bot', (0, 4.27, 0.665), (3.56, 0.07, 0.07)),
                         ('scr_l', (-1.735, 4.27, 2.15), (0.07, 0.07, 3.04)), ('scr_r', (1.735, 4.27, 2.15), (0.07, 0.07, 3.04))]:
            box(MATS['gold'], c, s, None, nm)
        for sx in (-1.35, 1.35):                    # hanging cords to the fly bar
            rod(MATS['rope'], (sx, 4.27, 3.66), (sx, 4.34, 5.45), 0.012)
            ball(MATS['brass'], (sx, 4.27, 3.68), (0.035, 0.035, 0.035), None, 'scr_ring')

        # midnight-blue wing drapes (left and right), pulled back with tie-backs
        for s in (-1, 1):
            for i in range(5):
                x = s * (4.05 + 0.13 * i + 0.03 * sin(i * 2.2))
                y = -0.4 + i * 0.34
                tube(MATS['drape'] if i % 2 else MATS['drape_l'], (x, y, 2.8), 0.19, 5.6, None, f'wing{i}{s}', lo=True)
            ball(MATS['gold'], (s * 4.12, 0.2, 2.45), (0.16, 0.12, 0.06), None, 'tieback')

        # proscenium: dark wood columns with gold bands + top entablature and scalloped border
        for s in (-1, 1):
            box(MATS['wood_d'], (s * 4.52, -1.65, 3.3), (0.5, 0.62, 6.9), None, 'pro_col')
            box(MATS['gold'], (s * 4.52, -1.97, 2.0), (0.56, 0.05, 0.12), None, 'pro_band')
            box(MATS['gold'], (s * 4.52, -1.97, 4.6), (0.56, 0.05, 0.12), None, 'pro_band2')
            box(MATS['wood'], (s * 4.52, -1.65, 6.75), (0.72, 0.8, 0.32), None, 'pro_cap')
            ball(MATS['gold'], (s * 4.52, -2.0, 6.95), (0.2, 0.2, 0.16), None, 'pro_finial')
        box(MATS['wood_d'], (0, -1.65, 6.85), (9.6, 0.66, 0.5), None, 'pro_lintel')
        box(MATS['gold'], (0, -2.0, 6.62), (9.0, 0.05, 0.07), None, 'pro_lintel_gold')
        for i in range(11):
            x = -4.2 + i * 0.84
            ball(MATS['velvet'] if i % 2 == 0 else MATS['velvet_d'], (x, -1.99, 6.28), (0.44, 0.12, 0.36), None, f'pro_swag{i}', lo=True)
            ball(MATS['gold'], (x + 0.42, -2.03, 6.02), (0.045, 0.045, 0.09), None, 'pro_tassel', lo=True)
        box(MATS['velvet_d'], (0, -1.9, 7.16), (9.8, 0.5, 0.5), None, 'pro_header')

        # fly system above the stage: wooden batten with midnight-blue ropes, pulleys, sandbag
        self.fly_root = empty('fly_root', (0, 3.2, 0))
        box(MATS['wood'], (0, 4.0, 5.62), (8.6, 0.12, 0.14), self.fly_root, 'fly_batten')
        for i, x in enumerate((-3.4, -1.7, 0.0, 1.7, 3.4)):
            rod(MATS['rope'], (x, 4.05, 5.6), (x * 0.82, 3.6, 8.4), 0.024)             # rope up to the loft
            disc(MATS['brass'], (x, 3.96, 5.76), 0.11, 0.06, self.fly_root, 'pulley', rot=(pi / 2, 0, 0))
            rod(MATS['rope_h'], (x, 3.96, 5.7), (x + 1.05, 3.96, 5.7), 0.022, self.fly_root, 'pulley_tie')
        self.ropes = []
        for i, (x, len_) in enumerate(((-2.6, 1.5), (-0.9, 2.05), (1.0, 1.25), (2.7, 1.85))):
            r_ = rod(MATS['rope'], (x, 4.2, 5.56), (x + 0.04 * sin(i), 4.2, 5.56 - len_), 0.02, self.fly_root, f'hemp{i}')
            ball(MATS['gold'], (x, 4.2, 5.56 - len_ - 0.03), (0.035, 0.035, 0.06), self.fly_root, 'rope_knob')
            self.ropes.append(r_)
        bag = ball(MATS['canvas_d'], (2.7, 4.12, 3.62), (0.14, 0.14, 0.24), self.fly_root, 'sandbag')
        rod(MATS['rope'], (2.7, 4.2, 3.86), (2.7, 4.14, 3.72), 0.012, self.fly_root, 'bag_tie')
        # loft darkness: broad dark cloth high up behind the fly bars
        box(MATS['silh'], (0, 6.5, 6.5), (13.5, 0.2, 5.0), None, 'loft_dark')
        # few faint stars/practicals up top to give the fly loft depth
        for i, (x, z) in enumerate(((-3.0, 6.2), (2.9, 6.35), (0.4, 6.05))):
            ball(MATS['glow_cool'], (x, 3.1, z), (0.04, 0.04, 0.05), None, 'fly_prac', lo=True)

        # rail track along Y (carriage slides between Y_NEAR and Y_FAR)
        self.Y_NEAR, self.Y_FAR = 1.30, 3.05
        self.track_x = 0.0
        for sx in (-0.29, 0.29):
            rod(MATS['steel'], (sx, 0.60, 0.045), (sx, 3.56, 0.045), 0.024, None, f'rail{sx}')
        for i in range(8):
            y = 0.68 + i * 0.41
            box(MATS['wood_d'], (0, y, 0.022), (0.78, 0.085, 0.036), None, f'sleeper{i}')
            for sx in (-0.29, 0.29): ball(MATS['brass'], (sx, y, 0.064), (0.03, 0.03, 0.014), None, 'rail_clip', lo=True)
        box(MATS['brass'], (0, 3.56, 0.045), (0.70, 0.06, 0.075), None, 'rail_buffer')
        box(MATS['gold'], (0, 0.58, 0.05), (0.76, 0.05, 0.1), None, 'rail_end')

        # carriage root (placed along the track by the pose); its handle bar lies at X = 1.30 for Tilly
        self.carriage = self._build_carriage()

        # lamp: low brass spotlight on a stand, barrel pointing +Y, lens at the front
        self._build_lamp()

        # poster easel stage-left
        self._build_poster()

        # wooden props crate — the theatre cat dozes on it through the first half of the film
        cr = self.crate = empty('crate', (-2.72, 1.30, 0.0), None)
        for sx in (-0.24, 0.24):
            for sy in (-0.19, 0.19):
                box(MATS['wood_d'], (sx, sy, 0.255), (0.048, 0.048, 0.51), cr, 'crate_post')
        for sy in (-0.19, 0.19):
            for z in (0.10, 0.255, 0.41):
                box(MATS['wood'], (0, sy, z), (0.52, 0.024, 0.135), cr, 'crate_plank', bevel=0.004)
        for sx in (-0.24, 0.24):
            for z in (0.10, 0.255, 0.41):
                box(MATS['wood'], (sx, 0, z), (0.024, 0.42, 0.135), cr, 'crate_plank', bevel=0.004)
        box(MATS['wood_l'], (0, 0, 0.515), (0.54, 0.44, 0.022), cr, 'crate_top')
        text('PROPS', (0, -0.206, 0.255), 0.085, MATS['print_cream'], cr, name='crate_txt')
        self.crate_top = 0.526

        # audience silhouettes in the house (rows at negative Y, below stage level)
        self._build_audience()

    # ------------------------------------------------------------------ carriage / holder / paper mouse
    def _build_carriage(self):
        car = empty('carriage', (0, self.Y_FAR, 0))
        # a rolling prop table (four legs, casters, tabletop at Z=0.98) — the paper mouse rides on it
        self.wheels = []
        for sx in (-0.29, 0.29):
            for sy in (-0.19, 0.19):
                box(MATS['wood_d'], (sx, sy, 0.50), (0.05, 0.05, 0.90), car, 'tleg', bevel=0.006)
                box(MATS['iron'], (sx, sy, 0.098), (0.06, 0.05, 0.055), car, 'caster_fork')
                w = disc(MATS['brass'], (sx, sy, 0.055), 0.055, 0.03, car, 'wheel', rot=(0, pi / 2, 0))
                self.wheels.append((w, (sx, sy, 0.055)))
                disc(MATS['iron'], (sx, sy, 0.055), 0.018, 0.034, car, 'hub', rot=(0, pi / 2, 0))
                for k in range(3):
                    a = k * pi / 3
                    box(MATS['iron'], (sx, sy, 0.055), (0.008, 0.080, 0.012), car, 'spoke', rot=(a, 0, 0))
        for sy in (-0.19, 0.19):
            box(MATS['wood_d'], (0, sy, 0.22), (0.62, 0.05, 0.05), car, 'tbrace')
        for sx in (-0.29, 0.29):
            box(MATS['wood_d'], (sx, 0, 0.22), (0.05, 0.42, 0.05), car, 'tbrace')
        box(MATS['wood'], (0, 0, 0.9575), (0.72, 0.52, 0.045), car, 'tabletop', bevel=0.012)
        box(MATS['wood_l'], (0, 0, 0.981), (0.66, 0.46, 0.008), car, 'table_top')
        box(MATS['wood_d'], (0, 0, 0.922), (0.64, 0.44, 0.028), car, 'apr0n')
        # push handle: rises from the back-right corner of the table frame to a long grip bar at (X 1.50..2.34, Y +0.78)
        rod(MATS['brass'], (0.30, 0.22, 0.90), (0.52, 0.62, 0.88), 0.026, car, 'handle_arm')
        rod(MATS['brass'], (0.52, 0.62, 0.88), (1.00, 0.78, 0.86), 0.026, car, 'handle_link')
        rod(MATS['brass'], (1.00, 0.78, 0.86), (1.50, 0.78, 0.86), 0.026, car, 'handle_neck')
        rod(MATS['wood'], (1.50, 0.78, 0.86), (2.34, 0.78, 0.86), 0.030, car, 'handle_grip')
        ball(MATS['gold'], (1.50, 0.78, 0.86), (0.045, 0.045, 0.045), car, 'grip_cap')
        ball(MATS['gold'], (2.34, 0.78, 0.86), (0.045, 0.045, 0.045), car, 'grip_cap')
        ball(MATS['gold'], (1.00, 0.78, 0.86), (0.04, 0.04, 0.04), car, 'handle_joint')
        ball(MATS['gold'], (0.52, 0.62, 0.88), (0.04, 0.04, 0.04), car, 'handle_joint2')
        self.handle_local = ((2.02, 0.78, 0.86), (2.28, 0.78, 0.86))     # L / R hand holds (carriage-local)
        # folded-paper cradle on the tabletop: two card triangles that hold the paper mouse upright; tips when swatted
        post = empty('holder_post', (0, 0.02, 0.98), car)
        box(MATS['brass'], (0, 0, 0.008), (0.16, 0.10, 0.016), post, 'cradle_base')
        for sy in (-0.030, 0.030):
            card(MATS['p_card_d'], [(-0.062, 0.0), (0.062, 0.0), (0.0, 0.075)], 0.008, post, 'cradle_side', (0, sy, 0.016), plane='xz')
        self.holder_post = post
        self.holder_mouse_local_z = 0.020                # post-local Z of the paper-mouse root (resting in the cradle)
        # paper mouse: own hierarchy parented to the post for the ride, re-parented to world when released
        self.paper_mouse = self._build_paper_mouse()
        return car

    def _build_paper_mouse(self):
        pm = empty('paper_mouse', (0, 0, 0.020))
        self.mouse = pm
        pc, pcd, ink = MATS['p_card'], MATS['p_card_d'], MATS['p_ink']
        # body: folded-paper side profile in X-Z, facing -X (nose left), thin paper thickness
        body = [(0.150, 0.015), (0.156, 0.095), (0.135, 0.150), (0.060, 0.160), (-0.020, 0.150),
                (-0.065, 0.120), (-0.075, 0.045), (-0.045, 0.012), (0.050, 0.005)]
        card(pc, body, 0.046, pm, 'pm_body', (0, 0, 0))
        # fold crease along the back
        card(pcd, [(0.118, 0.150), (0.020, 0.163), (0.020, 0.150), (0.112, 0.138)], 0.050, pm, 'pm_fold1', (0, 0, 0))
        # head: paper wedge with a pointed nose, overlapping the body card
        head = [(-0.055, 0.045), (-0.075, 0.135), (-0.130, 0.155), (-0.185, 0.125), (-0.205, 0.095),
                (-0.165, 0.060), (-0.095, 0.045)]
        card(pc, head, 0.042, pm, 'pm_head', (0, 0, 0))
        ball(MATS['p_pink'], (-0.206, 0, 0.095), (0.014, 0.017, 0.014), pm, 'pm_nose', lo=True)
        # ears: two paper rounds resting on the head (read as two round ears in the cast shadow and from the audience)
        for k, (ex, ez, r) in enumerate(((-0.092, 0.175, 0.050), (-0.176, 0.188, 0.048))):
            disc(pc, (ex, 0.0, ez), r, 0.012, pm, 'pm_ear')
            for sy in (-1, 1):
                disc(MATS['p_pink'], (ex, sy * 0.012, ez), r * 0.60, 0.007, pm, 'pm_ear_in')
        # ink eyes on both faces of the head
        for sy in (-1, 1):
            disc(ink, (-0.140, sy * 0.024, 0.114), 0.0125, 0.008, pm, 'pm_eye')
        # whiskers: three thin ink rods per side, splayed from the muzzle
        for sy in (-1, 1):
            for k in (-1, 0, 1):
                rod(ink, (-0.188, sy * 0.022, 0.090), (-0.270, sy * 0.052, 0.078 + k * 0.020), 0.0035, pm, 'pm_whisker', lo=True)
        # tiny paper feet: small folded flaps under the body
        for sx in (-0.030, 0.085):
            for sy in (-1, 1):
                card(pcd, [(sx - 0.026, 0.012), (sx + 0.026, 0.012), (sx, -0.020)], 0.040, pm, 'pm_foot', (0, sy * 0.024, 0.004))
        # tail: articulated chain of 7 thin paper ribbon segments, hinged at the rump; posed per frame
        self.tail_segs = []
        parent = empty('tail_root', (0.150, 0, 0.062), pm)
        self.tail_root = parent
        for i in range(7):
            seg = empty(f'tail_seg{i}', (0.045, 0, 0) if i else (0, 0, 0), parent)
            L = 0.050 - i * 0.002
            box(pc if i % 2 == 0 else pcd, (L / 2, 0, 0), (L * 1.02, 0.012, 0.022 - i * 0.001), seg, f'tail_bit{i}', bevel=0.004)
            self.tail_segs.append(seg); parent = seg
        return pm

    # ------------------------------------------------------------------ lamp
    def _build_lamp(self):
        # light source point L (world) — the spot light object sits exactly here (evidence uses this constant)
        self.L = V((0.0, 0.62, 0.95))
        lp = self.lamp_root = empty('lamp_root', (0, 0, 0))
        disc(MATS['iron'], (0, 0.30, 0.025), 0.20, 0.05, lp, 'lamp_base')
        disc(MATS['gold'], (0, 0.30, 0.055), 0.12, 0.02, lp, 'lamp_base_ring')
        rod(MATS['iron'], (0, 0.30, 0.05), (0, 0.30, 0.70), 0.032, lp, 'lamp_post')
        rod(MATS['brass'], (0, 0.30, 0.70), (0, 0.44, 0.86), 0.02, lp, 'lamp_yoke_l')
        for sx in (-0.1, 0.1): rod(MATS['brass'], (sx, 0.44, 0.86), (sx, 0.44, 0.95), 0.014, lp, 'lamp_arm')
        # barrel pointing +Y (toward the screen), lens at front
        tube(MATS['brass'], (0, 0.42, 0.95), 0.105, 0.24, lp, 'lamp_barrel', rot=(pi / 2, 0, 0), frustum=True)
        tube(MATS['iron'], (0, 0.30, 0.95), 0.07, 0.06, lp, 'lamp_back', rot=(pi / 2, 0, 0))
        tube(MATS['gold'], (0, 0.548, 0.95), 0.118, 0.03, lp, 'lens_ring', rot=(pi / 2, 0, 0))
        # lens: separate object so its material can switch from dark glass to glowing when the lamp clicks on
        self.lens = disc(MATS['glow_lamp_off'], (0, 0.556, 0.95), 0.098, 0.012, lp, 'lamp_lens')
        # rear pilot glow on the back of the lamp housing: shows the lamp is ON from the audience side (the lens faces the screen)
        self.lamp_tail = disc(MATS['glow_lamp_off'], (0, 0.262, 0.95), 0.050, 0.012, lp, 'lamp_tail')
        # barn-door flaps
        for sx, rz in ((-1, radians(-18)), (1, radians(18))):
            box(MATS['iron'], (sx * 0.115, 0.57, 0.95), (0.012, 0.09, 0.2), lp, 'lamp_door', rot=(0, 0, rz))
        box(MATS['iron'], (0, 0.575, 1.06), (0.22, 0.09, 0.012), lp, 'lamp_door_top', rot=(radians(16), 0, 0))
        ball(MATS['gold'], (0, 0.23, 0.95), (0.03, 0.03, 0.03), lp, 'lamp_screw', lo=True)
        rod(MATS['iron'], (0, 0.46, 0.86), (0.0, 0.30, 0.99), 0.012, lp, 'lamp_cable')

    # ------------------------------------------------------------------ monster poster on an easel (stage left)
    def _build_poster(self):
        self.poster_root = empty('poster_root', (-2.72, 2.72, 0.0), None)
        pr = self.poster_root; pr.rotation_euler = (0, 0, radians(14))     # angled toward the audience
        for sx in (-1, 1): rod(MATS['wood'], (sx * 0.34, 0.10, -0.0), (sx * 0.30, -0.06, 1.95), 0.028, pr, 'easel_leg')
        rod(MATS['wood'], (-0.25, 0.14, 1.2), (0.25, 0.14, 1.2), 0.024, pr, 'easel_bar')
        rod(MATS['wood_d'], (0, 0.12, 1.5), (0, -0.14, 1.72), 0.028, pr, 'easel_mast')
        # frame & cream card (facing -Y: front at local y = -0.10)
        box(MATS['wood_d'], (0, 0.030, 1.52), (0.96, 0.05, 1.28), pr, 'poster_frame')
        box(MATS['print_cream'], (0, 0.0, 1.52), (0.86, 0.022, 1.18), pr, 'poster_card')
        y = -0.014
        # monster graphic (own design): burgundy blob with horns, one big gold eye, zigzag teeth, claws
        ball(MATS['print_red'], (0.0, y, 1.62), (0.30, 0.008, 0.32), pr, 'mon_body', lo=True)
        ball(MATS['print_red'], (-0.18, y, 1.92), (0.13, 0.008, 0.10), pr, 'mon_ear_l', lo=True)
        ball(MATS['print_red'], (0.18, y, 1.92), (0.13, 0.008, 0.10), pr, 'mon_ear_r', lo=True)
        rod(MATS['print_ink'], (-0.14, y - 0.004, 2.0), (-0.26, y - 0.004, 2.16), 0.035, pr, 'mon_horn_l')
        rod(MATS['print_ink'], (0.14, y - 0.004, 2.0), (0.26, y - 0.004, 2.16), 0.035, pr, 'mon_horn_r')
        for sx in (-1, 1):
            ball(MATS['print_ink'], (sx * 0.13, y - 0.006, 1.75), (0.085, 0.006, 0.085), pr, 'mon_eye', lo=True)
            ball(MATS['print_gold'], (sx * 0.13, y - 0.01, 1.75), (0.045, 0.006, 0.05), pr, 'mon_iris', lo=True)
            ball(MATS['print_ink'], (sx * 0.13, y - 0.013, 1.75), (0.022, 0.006, 0.03), pr, 'mon_pupil', lo=True)
            # arms up with three claws
            rod(MATS['print_red'], (sx * 0.26, y - 0.004, 1.55), (sx * 0.40, y - 0.004, 1.72), 0.045, pr, 'mon_arm')
            for k in (-1, 0, 1): rod(MATS['print_ink'], (sx * 0.40, y - 0.006, 1.72), (sx * 0.40 + k * 0.04, y - 0.006, 1.84), 0.014, pr, 'mon_claw')
        # mouth: wide burgundy grin + cream zigzag teeth
        ball(MATS['print_ink'], (0.0, y - 0.006, 1.50), (0.22, 0.006, 0.075), pr, 'mon_mouth', lo=True)
        for k in range(5):
            tx = -0.16 + k * 0.08
            card(MATS['print_cream'], [(tx - 0.032, 1.52), (tx + 0.032, 1.52), (tx, 1.455)], 0.01, pr, 'mon_tooth', (0, y - 0.008, 0), plane='xz')
        for k in range(4):
            tx = -0.12 + k * 0.08
            card(MATS['print_cream'], [(tx - 0.03, 1.48), (tx + 0.03, 1.48), (tx, 1.545)], 0.01, pr, 'mon_tooth_u', (0, y - 0.008, 0), plane='xz')
        text('MONSTER', (0, y - 0.006, 1.19), 0.20, MATS['print_ink'], pr, name='poster_txt')
        text('TONIGHT!', (0, y - 0.006, 1.075), 0.105, MATS['print_red'], pr, name='poster_txt2')
        for sx in (-1, 1): ball(MATS['print_gold'], (sx * 0.33, y - 0.004, 1.075), (0.03, 0.006, 0.03), pr, 'poster_star', lo=True)

    # ------------------------------------------------------------------ audience silhouettes (house)
    def _build_audience(self):
        self.aud = []          # list of dicts: root, head, hat, lean pivot, hands (list), row, x
        rows = [(-3.25, 0.0, 9, 0.0), (-3.95, -0.2, 9, 0.5), (-4.65, -0.4, 10, 0.25)]
        import random as _r
        rng = _r.Random(7)
        for r, (y, zoff, n, stagger) in enumerate(rows):
            for i in range(n):
                x = (-2.9 + (i + stagger * 0.5) * (5.8 / (n - 1))) if n > 1 else 0
                grp = empty(f'aud{r}_{i}', (x, y + rng.uniform(-0.06, 0.06), -0.62 + zoff))
                g = grp
                # shoulders / body
                ball(MATS['silh'], (0, 0.0, 0.30 + 0.02 * rng.uniform(-1, 1)), (0.24 + 0.03 * rng.random(), 0.16, 0.24), g, 'aud_body', lo=True)
                # head
                hz = 0.62 + 0.03 * rng.uniform(-1, 1)
                hd = ball(MATS['silh'], (0, 0, hz), (0.135, 0.135, 0.15), g, 'aud_head', lo=True)
                # hats (own variety): bowler / top hat / bun
                k = (i * 7 + r * 3) % 4
                if k == 0: tube(MATS['silh'], (0, 0, hz + 0.15), 0.10, 0.05, g, 'hat_disc', rot=(0, 0, 0)); tube(MATS['silh'], (0, 0, hz + 0.21), 0.095, 0.12, g, 'hat_crown', frustum=True)
                elif k == 1: tube(MATS['silh'], (0, 0, hz + 0.145), 0.125, 0.035, g, 'hat_disc'); tube(MATS['silh'], (0, 0, hz + 0.24), 0.09, 0.22, g, 'hat_crown', frustum=True)
                elif k == 2: ball(MATS['silh'], (0, 0.04, hz + 0.12), (0.10, 0.10, 0.08), g, 'bun', lo=True)
                else: ball(MATS['silh'], (0, 0, hz + 0.10), (0.15, 0.16, 0.10), g, 'cloche', lo=True)
                # clapping hands (hidden until applause): two small paddles raised in front
                hands = []
                for sx in (-1, 1):
                    hnd = ball(MATS['silh_hi'], (sx * 0.09, -0.14, hz - 0.05), (0.05, 0.022, 0.075), g, 'aud_hand', lo=True)
                    hands.append(hnd)
                self.aud.append({'root': g, 'head': hd, 'hands': hands, 'row': r, 'x': x, 'base': V((x, y, -0.62 + zoff)), 'ph': rng.uniform(0, 6.28), 'hz': hz})
