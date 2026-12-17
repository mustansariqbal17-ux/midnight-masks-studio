"""Original cast for 'The Mouse That Filled the Theater': Tilly (stagehand), The Great Baz (performer) and the
theatre cat, built from primitives with articulated limbs, expressive eyes/brows/mouths and a full tail chain."""
import bpy as b, math
from math import sin, cos, pi, sqrt, radians
from mathutils import Vector as V, Euler, Matrix
import stage_build as S
from stage_build import MATS, M_CHAR, ball, box, tube, disc, rod, orient, card, ell, empty, torus


def rz(yaw):
    a = yaw
    return lambda v: V((v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a), v[2]))


def two_bone(a, z, l1, l2, hint):
    """Analytic 2-bone IK. Returns elbow position and the reachable fraction (1 = comfortable)."""
    a = V(a); z = V(z); d = z - a; L = d.length
    reach = l1 + l2
    if L < 1e-5:
        return a + V((0, 0, 1)) * l1, 1.0
    u = d / L
    Lc = max(abs(l1 - l2) + 1e-4, min(reach * 0.9995, L))
    x = (l1 * l1 - l2 * l2 + Lc * Lc) / (2 * Lc)
    hh = sqrt(max(0.0, l1 * l1 - x * x))          # scalar: distance of the elbow from the a-z line
    hdir = hint - u * hint.dot(u)                 # perpendicular direction chosen by the hint
    if hdir.length < 1e-5:
        hdir = V((1, 0, 0)) - u * u.x
    hdir.normalize()
    return a + u * x + hdir * hh, L / reach


class Limb:
    """World-space two-bone limb (upper + fore + joint + end effector)."""
    def __init__(self, prefix, mat_u, mat_f, mat_j, mat_end, r_u, r_f, l1, l2, end_scale=(1, 1, 1), end_mat=None, end_lo=True):
        self.u = tube(mat_u, (0, 0, 0), r_u, 1, None, prefix + '_up', lo=True)
        self.f = tube(mat_f, (0, 0, 0), r_f, 1, None, prefix + '_fore', lo=True)
        self.j = ball(mat_j, (0, 0, 0), (r_u * 1.02, r_u * 1.02, r_u * 1.02), None, prefix + '_joint', lo=True)
        self.e = ball(end_mat or mat_f, (0, 0, 0), end_scale, None, prefix + '_end', lo=True)
        self.l1, self.l2 = l1, l2
        self.r_u, self.r_f = r_u, r_f
        self.end_scale = end_scale

    def pose(self, a, z, hint):
        z = V(z)
        e, frac = two_bone(a, z, self.l1, self.l2, hint)
        orient(self.u, a, e, self.r_u); orient(self.f, e, z, self.r_f)
        self.j.location = e
        self.e.location = z
        return frac


# ============================================================================= Tilly (stagehand)
class Tilly:
    def __init__(self):
        self.root = empty('Tilly', (0, 1.6, 0))
        r = self.root
        # legs (navy trousers, boots) — stored so she can take small planted steps while pushing
        self.legs = []
        for sx in (-1, 1):
            leg = [tube(MATS['t_overall'], (sx * 0.105, 0, 0.38), 0.082, 0.56, r, 't_leg', lo=True),
                   tube(MATS['t_overall'], (sx * 0.105, 0, 0.115), 0.07, 0.06, r, 't_cuff', lo=True),
                   ball(MATS['t_boot'], (sx * 0.105, -0.045, 0.062), (0.10, 0.16, 0.068), r, 't_boot', lo=True),
                   ball(MATS['t_boot'], (sx * 0.105, 0.025, 0.12), (0.088, 0.10, 0.06), r, 't_boot_top', lo=True)]
            self.legs.append([(o, tuple(o.location)) for o in leg])
        # torso: navy overalls with cream shirt above, bib, straps, mustard neckerchief
        ball(MATS['t_overall'], (0, 0, 0.86), (0.25, 0.19, 0.30), r, 't_hips', lo=True)
        ball(MATS['t_shirt'], (0, 0.005, 1.12), (0.225, 0.175, 0.16), r, 't_chest', lo=True)
        box(MATS['t_overall'], (0, -0.175, 1.02), (0.25, 0.05, 0.25), r, 't_bib', bevel=0.03)
        for sx in (-1, 1):
            box(MATS['t_overall'], (sx * 0.085, -0.145, 1.19), (0.045, 0.03, 0.22), r, 't_strap', bevel=0.012, rot=(-0.42, 0, 0))
            ball(MATS['brass'], (sx * 0.09, -0.205, 1.10), (0.022, 0.016, 0.022), r, 't_button', lo=True)
        box(MATS['t_overall'], (0, -0.206, 1.005), (0.12, 0.012, 0.085), r, 't_pocket', bevel=0.012)
        ball(MATS['t_scarf'], (0, -0.01, 1.265), (0.155, 0.145, 0.055), r, 't_scarf', lo=True)
        ball(MATS['t_scarf'], (0.055, -0.16, 1.245), (0.05, 0.035, 0.05), r, 't_knot', lo=True)
        card(MATS['t_scarf'], [(0.02, 0.0), (0.10, -0.01), (0.075, -0.16), (0.035, -0.15)], 0.02, r, 't_scarf_tail', (0.055, -0.165, 1.235), rot=(-0.25, 0, 0.15))
        # brass tape-ring at the belt
        torus(MATS['brass'], (0.245, -0.03, 0.72), 0.045, r, 't_ring', rot=(0, pi / 2, 0))
        # head group
        self.head = h = empty('tilly_head', (0, 0, 1.335), r)
        ball(MATS['t_skin'], (0, 0, 0.13), (0.205, 0.185, 0.20), h, 't_head', lo=True)
        ball(MATS['t_hair'], (0, 0.035, 0.205), (0.215, 0.19, 0.145), h, 't_hair_cap', lo=True)
        ball(MATS['t_hair'], (0, -0.095, 0.262), (0.155, 0.095, 0.065), h, 't_fringe', lo=True)
        for sx in (-1, 1):
            ball(MATS['t_hair'], (sx * 0.175, 0.055, 0.29), (0.08, 0.08, 0.08), h, 't_bun', lo=True)
            ball(MATS['t_skin'], (sx * 0.20, 0.0, 0.12), (0.036, 0.03, 0.05), h, 't_ear', lo=True)
            ball(MATS['t_cheek'], (sx * 0.135, -0.155, 0.098), (0.038, 0.012, 0.026), h, 't_cheek', lo=True)
            for k in range(3):
                ball(MATS['t_freckle'], (sx * (0.095 + k * 0.022), -0.171 + k * 0.004, 0.118 - k * 0.012 + (k % 2) * 0.022), (0.007, 0.006, 0.007), h, 't_freckle', lo=True)
        # eyes
        self.eyes = {}
        for key, sx in (('L', -1), ('R', 1)):
            grp = empty(f't_eye_{key}', (sx * 0.082, -0.158, 0.165), h)
            ball(MATS['t_white'], (0, 0, 0), (0.048, 0.032, 0.060), grp, 't_white', lo=True)
            ball(MATS['t_pupil'], (0, -0.022, 0), (0.026, 0.018, 0.036), grp, 't_pupil', lo=True)
            ball(MATS['t_white'], (0.009, -0.034, 0.014), (0.008, 0.006, 0.010), grp, 't_glint', lo=True)
            brow = box(MATS['t_hair'], (sx * 0.088, -0.183, 0.243), (0.088, 0.022, 0.024), h, 't_brow', bevel=0.008)
            self.eyes[key] = {'grp': grp, 'pupil': grp.children[1], 'brow': brow, 'sx': sx}
        ball(MATS['t_skin_d'], (0, -0.215, 0.122), (0.028, 0.03, 0.026), h, 't_nose', lo=True)
        # mouth: dark interior scaled per mood; tongue optional
        self.mouth = m = empty('t_mouth', (0, -0.176, 0.062), h)
        ball(MATS['t_mouth'], (0, 0, 0), (0.07, 0.022, 0.03), m, 't_mouth_in', lo=True)
        self.tongue = ball(MATS['t_tongue'], (0, -0.012, -0.012), (0.04, 0.018, 0.02), m, 't_tongue', lo=True)
        # arms (world-space limbs)
        self.armL = Limb('t_armL', MATS['t_shirt'], MATS['t_skin'], MATS['t_skin'], MATS['t_skin'], 0.062, 0.050, 0.30, 0.30, end_scale=(0.072, 0.060, 0.082))
        self.armR = Limb('t_armR', MATS['t_shirt'], MATS['t_skin'], MATS['t_skin'], MATS['t_skin'], 0.062, 0.050, 0.30, 0.30, end_scale=(0.072, 0.060, 0.082))
        # wrists cuffs (rolled sleeves)
        self.cuffL = tube(MATS['t_shirt'], (0, 0, 0), 0.066, 1, None, 't_cuffL', lo=True)
        self.cuffR = tube(MATS['t_shirt'], (0, 0, 0), 0.066, 1, None, 't_cuffR', lo=True)
        self.pos = V((0, 0, 0)); self.yaw = 0.0; self.bob = 0.0; self.lean = 0.0; self.sway = 0.0

    def shoulders(self):
        R = rz(self.yaw)
        base = self.pos + V((0, 0, 0.0))
        out = {}
        for key, sx in (('L', -1), ('R', 1)):
            loc = V((sx * 0.245 + self.sway, -self.lean, 1.18 + self.bob))
            out[key] = base + R(loc)
        return out

    def pose(self, x, y, yaw, bob=0.0, lean=0.0, sway=0.0, look=(0.0, 0.0), mood='calm', hands=None, head_tilt=0.0, head_nod=0.0, blink=0.0, crouch=0.0, steps=None):
        self.pos = V((x, y, 0)); self.yaw = yaw; self.bob = bob - crouch * 0.35; self.lean = lean; self.sway = sway
        # planted sidesteps: steps = (stride_phase_left, lift_left, stride_left, stride_right, lift_right)
        st = steps or (0.0, 0.0, 0.0, 0.0)
        for k, side in enumerate((-1, 1)):
            dx, lift = st[k * 2], st[k * 2 + 1]
            for o, base in self.legs[k]:
                o.location = (base[0], base[1] - dx * 1.0, base[2] + lift)      # steps along her facing direction (local -Y)
        self.root.location = self.pos; self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (1, 1, 1 - crouch * 0.18) if crouch else (1, 1, 1)
        self.head.rotation_euler = (head_nod, head_tilt + lean * 0.25, 0)
        lx, ly = look
        # eyes follow gaze; mood drives brows, lids and mouth
        specs = {
            'calm': dict(ey=1.0, bz=0.243, brot=0.0, m=(0.065, 0.02, 0.024), tongue=0.0),
            'smile': dict(ey=0.95, bz=0.250, brot=-0.10, m=(0.085, 0.024, 0.032), tongue=0.0),
            'worry': dict(ey=1.06, bz=0.255, brot=0.26, m=(0.055, 0.02, 0.03), tongue=0.0),
            'awe': dict(ey=1.16, bz=0.262, brot=-0.16, m=(0.05, 0.024, 0.05), tongue=0.0),
            'happy': dict(ey=0.85, bz=0.252, brot=-0.14, m=(0.095, 0.026, 0.038), tongue=0.3),
            'shush': dict(ey=1.1, bz=0.248, brot=0.1, m=(0.03, 0.02, 0.026), tongue=0.0),
        }
        sp = specs.get(mood, specs['calm'])
        for key, e in self.eyes.items():
            sx = e['sx']
            e['pupil'].location = (lx * 0.022, -0.022, ly * 0.022)
            e['grp'].scale = (1.0, 1.0, sp['ey'] * (0.12 if blink > 0.5 else 1.0))
            e['brow'].location = (sx * 0.088, -0.183, sp['bz'])
            e['brow'].rotation_euler = (0, -sx * sp['brot'], 0)
        self.mouth.scale = sp['m']
        self.tongue.scale = (sp['tongue'] * 0.9, 1, sp['tongue'])
        self.tongue.hide_render = sp['tongue'] <= 0.0
        sh = self.shoulders()
        for key, limb, cuff in (('L', self.armL, self.cuffL), ('R', self.armR, self.cuffR)):
            tgt = V(hands[key]) if hands and hands.get(key) is not None else (sh[key] + V((0, 0, -0.36)))
            hint = V((0.55 if key == 'L' else -0.55, 0.75, -0.35))
            frac = limb.pose(sh[key], tgt, hint)
            # rolled cuff sits near the elbow
            mid = sh[key].lerp(tgt, 0.52)
            orient(cuff, mid, mid + (V(tgt) - sh[key]).normalized() * 0.09, 0.066)
        return sh


# ============================================================================= The Great Baz (performer)
class Baz:
    def __init__(self):
        self.root = empty('Baz', (0, 1.4, 0)); r = self.root
        for sx in (-1, 1):
            tube(MATS['b_trouser'], (sx * 0.09, 0, 0.47), 0.058, 0.78, r, 'b_leg', lo=True)
            ball(MATS['b_shoe'], (sx * 0.09, -0.055, 0.062), (0.078, 0.15, 0.062), r, 'b_shoe', lo=True)
            ball(MATS['gold'], (sx * 0.092, -0.115, 0.085), (0.026, 0.02, 0.026), r, 'b_buckle', lo=True)
            tube(MATS['b_coat'], (sx * 0.09, 0, 0.14), 0.064, 0.1, r, 'b_spat', lo=True)
        # tailcoat torso
        ball(MATS['b_coat'], (0, 0, 1.12), (0.235, 0.175, 0.31), r, 'b_torso', lo=True)
        ball(MATS['b_shirt'], (0, -0.068, 1.2), (0.12, 0.125, 0.235), r, 'b_shirtfront', lo=True)
        for k in range(3):
            ball(MATS['gold'], (k % 2 * 0.0 + (0.055 if k == 1 else -0.055) * 0, -0.188, 1.06 + k * 0.075), (0.022, 0.014, 0.022), r, 'b_button', lo=True)
        # cravat + wing collar
        for sx in (-1, 1):
            ball(MATS['b_shirt'], (sx * 0.055, -0.165, 1.355), (0.06, 0.035, 0.05), r, 'b_collar', lo=True)
            ball(MATS['t_scarf'], (sx * 0.055, -0.185, 1.31), (0.06, 0.03, 0.042), r, 'b_bow', lo=True, rot=(0, sx * 0.4, 0))
        ball(MATS['t_scarf'], (0, -0.19, 1.31), (0.035, 0.03, 0.035), r, 'b_knot', lo=True)
        # tails at the back
        for sx in (-1, 1):
            card(MATS['b_coat_d'], [(-0.065, 0.0), (0.065, 0.0), (0.05, -0.42), (-0.035, -0.46)], 0.035, r, 'b_tail', (sx * 0.07, 0.155, 0.95), rot=(0.16, 0, sx * 0.08))
        # epaulettes
        for sx in (-1, 1):
            ball(MATS['gold'], (sx * 0.245, 0.0, 1.395), (0.085, 0.075, 0.03), r, 'b_epaulette', lo=True)
            for k in range(4):
                rod(MATS['gold'], (sx * (0.20 + k * 0.028), -0.03, 1.385), (sx * (0.20 + k * 0.03), -0.03, 1.30), 0.012, r, 'b_fringe', lo=True)
        tube(MATS['b_shirt'], (0, 0, 1.43), 0.06, 0.1, r, 'b_neck', lo=True)
        # head
        self.head = h = empty('baz_head', (0, 0, 1.47), r)
        ball(MATS['b_skin'], (0, 0, 0.13), (0.185, 0.165, 0.20), h, 'b_head', lo=True)
        for sx in (-1, 1):
            ball(MATS['b_skin'], (sx * 0.18, 0, 0.12), (0.032, 0.028, 0.048), h, 'b_ear', lo=True)
            ball(MATS['b_hair'], (sx * 0.165, 0.03, 0.135), (0.06, 0.07, 0.085), h, 'b_sideburn', lo=True)
            ball(MATS['t_cheek'] if False else MATS['b_skin'], (0, 0, 0), (0.001, 0.001, 0.001), h, 'b_dummy', lo=True).hide_render = True
        ball(MATS['b_skin'], (0, -0.205, 0.128), (0.04, 0.06, 0.032), h, 'b_nose', lo=True)
        # moustache: two curled tapered tubes
        for sx in (-1, 1):
            pts = [(sx * 0.012, -0.178, 0.088), (sx * 0.075, -0.185, 0.075), (sx * 0.14, -0.172, 0.082), (sx * 0.185, -0.15, 0.118), (sx * 0.20, -0.14, 0.155)]
            for k in range(4):
                rod(MATS['b_hair'], pts[k], pts[k + 1], 0.022 - k * 0.003, h, 'b_stache', lo=True)
        card(MATS['b_hair'], [(-0.035, 0.0), (0.035, 0.0), (0.0, -0.09)], 0.03, h, 'b_goatee', (0, -0.14, 0.0))
        self.eyes = {}
        for key, sx in (('L', -1), ('R', 1)):
            grp = empty(f'b_eye_{key}', (sx * 0.075, -0.142, 0.165), h)
            ball(MATS['t_white'], (0, 0, 0), (0.044, 0.03, 0.055), grp, 'b_white', lo=True)
            ball(MATS['t_pupil'], (0, -0.02, 0), (0.022, 0.016, 0.03), grp, 'b_pupil', lo=True)
            ball(MATS['t_white'], (0.008, -0.03, 0.012), (0.007, 0.005, 0.008), grp, 'b_glint', lo=True)
            brow = box(MATS['b_hair'], (sx * 0.08, -0.168, 0.232), (0.09, 0.024, 0.026), h, 'b_brow', bevel=0.008)
            self.eyes[key] = {'grp': grp, 'pupil': grp.children[1], 'brow': brow, 'sx': sx}
        self.mouth = m = empty('b_mouth', (0, -0.158, 0.05), h)
        ball(MATS['b_mouth'], (0, 0, 0), (0.055, 0.02, 0.022), m, 'b_mouth_in', lo=True)
        self.mouth_teeth = box(MATS['t_white'], (0, -0.012, 0.008), (0.07, 0.014, 0.016), m, 'b_teeth', bevel=0.004)
        # top hat (group on the head)
        self.hat = ht = empty('baz_hat', (0, 0.015, 0.295), h)
        disc(MATS['b_hat'], (0, 0, 0.0), 0.25, 0.03, ht, 'hat_brim')
        tube(MATS['b_hat'], (0, 0, 0.155), 0.165, 0.30, ht, 'hat_crown')
        tube(MATS['gold'], (0, 0, 0.035), 0.168, 0.04, ht, 'hat_band')
        box(MATS['gold'], (0, -0.168, 0.04), (0.075, 0.025, 0.06), ht, 'hat_buckle', bevel=0.01)
        disc(MATS['b_hat'], (0, 0, 0.308), 0.172, 0.02, ht, 'hat_top')
        # arms
        self.armL = Limb('b_armL', MATS['b_coat'], MATS['b_coat'], MATS['b_coat'], MATS['b_glove'], 0.058, 0.048, 0.30, 0.30, end_scale=(0.068, 0.055, 0.078), end_mat=MATS['b_glove'])
        self.armR = Limb('b_armR', MATS['b_coat'], MATS['b_coat'], MATS['b_coat'], MATS['b_glove'], 0.058, 0.048, 0.30, 0.30, end_scale=(0.068, 0.055, 0.078), end_mat=MATS['b_glove'])
        self.cuffL = tube(MATS['gold'], (0, 0, 0), 0.06, 0.045, None, 'b_cuffL', lo=True)
        self.cuffR = tube(MATS['gold'], (0, 0, 0), 0.06, 0.045, None, 'b_cuffR', lo=True)
        self.pos = V((0, 0, 0)); self.yaw = 0.0; self.bob = 0.0; self.lean = 0.0

    def shoulders(self):
        R = rz(self.yaw); base = self.pos
        return {k: base + R(V((sx * 0.235, -self.lean, 1.34 + self.bob))) for k, sx in (('L', -1), ('R', 1))}

    def pose(self, x, y, yaw, bob=0.0, lean=0.0, look=(0.0, 0.0), mood='smug', hands=None, head_tilt=0.0, head_nod=0.0, blink=0.0, hat_tilt=0.0, hand_gesture=None):
        self.pos = V((x, y, 0)); self.yaw = yaw; self.bob = bob; self.lean = lean
        self.root.location = self.pos; self.root.rotation_euler = (0, 0, yaw)
        self.head.rotation_euler = (head_nod, head_tilt + lean * 0.25, 0)
        self.hat.rotation_euler = (0, hat_tilt, 0)
        sp = {
            'smug': dict(ey=0.72, bz=0.228, brot=0.0, m=(0.06, 0.02, 0.02), teeth=1.0, brow_z=0.232),
            'beam': dict(ey=0.7, bz=0.238, brot=-0.14, m=(0.09, 0.022, 0.032), teeth=1.0, brow_z=0.24),
            'grin': dict(ey=1.0, bz=0.238, brot=-0.1, m=(0.105, 0.022, 0.06), teeth=1.0, brow_z=0.238),
            'awe': dict(ey=1.2, bz=0.262, brot=-0.2, m=(0.05, 0.022, 0.05), teeth=0.6, brow_z=0.262),
            'proud': dict(ey=0.85, bz=0.244, brot=-0.12, m=(0.085, 0.022, 0.034), teeth=1.0, brow_z=0.244),
            'bow': dict(ey=0.3, bz=0.23, brot=0.1, m=(0.05, 0.02, 0.02), teeth=0.0, brow_z=0.232),
        }.get(mood, {})
        lx, ly = look
        for key, e in self.eyes.items():
            sx = e['sx']
            e['pupil'].location = (lx * 0.02, -0.02, ly * 0.02)
            e['grp'].scale = (1.0, 1.0, sp['ey'] * (0.12 if blink > 0.5 else 1.0))
            e['brow'].location = (sx * 0.08, -0.168, sp['brow_z'])
            e['brow'].rotation_euler = (0, -sx * sp['brot'], 0)
        self.mouth.scale = sp['m']; self.mouth_teeth.scale = (min(1.0, sp['m'][0] / 0.07), 1, sp['teeth'])
        sh = self.shoulders()
        for key, limb, cuff in (('L', self.armL, self.cuffL), ('R', self.armR, self.cuffR)):
            tgt = V(hands[key]) if hands and hands.get(key) is not None else (sh[key] + V((0, 0, -0.42)))
            hint = V((0.55 if key == 'L' else -0.55, 0.75, -0.3))
            limb.pose(sh[key], tgt, hint)
            mid = sh[key].lerp(tgt, 0.86)
            orient(cuff, mid, mid + (V(tgt) - sh[key]).normalized() * 0.05, 0.06)
        return sh


# ============================================================================= the theatre cat
CAT_S = 0.62          # the theatre cat is a small real-scale cat (the shadow does the towering)


class Cat:
    def __init__(self):
        self.body = body = empty('Cat', (0, 2.5, 0.42))
        b_ = body
        self.torso = ball(MATS['c_fur'], (0, 0.02, 0), (0.155, 0.30, 0.172), b_, 'cat_torso')
        ball(MATS['c_cream'], (0, -0.235, -0.030), (0.080, 0.050, 0.095), b_, 'cat_chest')
        ball(MATS['c_cream'], (0, 0.050, -0.075), (0.088, 0.150, 0.055), b_, 'cat_belly')
        ball(MATS['c_fur'], (0, 0.0, 0.03), (0.15, 0.29, 0.16), b_, 'cat_back')
        for i, yy in enumerate((-0.13, -0.03, 0.09, 0.2, 0.285)):
            ball(MATS['c_stripe'], (0, yy, 0.155 - abs(yy) * 0.05), (0.105 - i * 0.008, 0.032, 0.036), b_, 'cat_stripe', lo=True)
        for sx in (-1, 1):   # haunches
            ball(MATS['c_fur'], (sx * 0.118, 0.215, -0.055), (0.082, 0.13, 0.125), b_, 'cat_haunch')
        ball(MATS['c_fur'], (0, -0.27, 0.09), (0.098, 0.095, 0.095), b_, 'cat_neck')
        # head group
        self.head = h = empty('cat_head', (0, -0.345, 0.175), b_)
        ball(MATS['c_fur'], (0, -0.02, 0.02), (0.158, 0.145, 0.142), h, 'cat_skull')
        ball(MATS['c_cream'], (0, -0.125, -0.05), (0.078, 0.062, 0.055), h, 'cat_muzzle')
        for sx in (-1, 1):
            ball(MATS['c_cream'], (sx * 0.052, -0.135, -0.04), (0.058, 0.055, 0.05), h, 'cat_muzzle_pad')
            ball(MATS['c_stripe'], (sx * 0.075, 0.0, 0.12), (0.045, 0.07, 0.028), h, 'cat_head_stripe', lo=True)
            ball(MATS['c_cream'], (sx * 0.08, -0.09, 0.115), (0.05, 0.05, 0.03), h, 'cat_head_patch', lo=True)
        ball(MATS['c_pink'], (0, -0.196, -0.026), (0.027, 0.018, 0.019), h, 'cat_nose')
        # mouth: tiny dark "w" made of two rods + optional tongue
        for sx in (-1, 1):
            rod(MATS['c_pupil'], (0, -0.182, -0.05), (sx * 0.038, -0.164, -0.068), 0.007, h, 'cat_mouth_line')
            rod(MATS['c_pupil'], (sx * 0.038, -0.164, -0.068), (sx * 0.055, -0.15, -0.052), 0.006, h, 'cat_mouth_line2')
        self.tongue = ball(MATS['c_tongue'], (0.0, -0.172, -0.088), (0.03, 0.024, 0.012), h, 'cat_tongue')
        self.mouth_open = ball(MATS['c_pupil'], (0, -0.155, -0.078), (0.036, 0.03, 0.03), h, 'cat_mouth_open')   # scaled when meowing/gasping
        self.whiskers = []
        for sx in (-1, 1):
            for k in (-1, 0, 1):
                w = rod(MATS['c_whisker'], (sx * 0.07, -0.15, -0.03), (sx * 0.185, -0.155, -0.03 + k * 0.038), 0.0045, h, 'cat_whisker')
                self.whiskers.append(w)
        # eyes
        self.eyes = {}
        for key, sx in (('L', -1), ('R', 1)):
            grp = empty(f'cat_eye_{key}', (sx * 0.072, -0.122, 0.052), h)
            ball(MATS['c_eye_rim'], (0, 0.006, 0), (0.056, 0.03, 0.062), grp, 'cat_eye_rim', lo=True)
            ball(MATS['c_eye'], (0, 0, 0), (0.05, 0.03, 0.056), grp, 'cat_eye_ball', lo=True)
            pupil = ball(MATS['c_pupil'], (0, -0.018, 0), (0.02, 0.018, 0.04), grp, 'cat_pupil', lo=True)
            glint = ball(MATS['c_white'], (0.012, -0.034, 0.02), (0.01, 0.008, 0.012), grp, 'cat_glint', lo=True)
            self.eyes[key] = {'grp': grp, 'pupil': pupil, 'glint': glint}
        # ears (groups pivot at the skull top)
        self.ears = []
        for sx in (-1, 1):
            eg = empty(f'cat_ear_{sx}', (sx * 0.092, -0.02, 0.125), h)
            eo = tube(MATS['c_fur'], (0, 0, 0.085), 0.078, 0.17, eg, 'cat_ear_outer', cone=True)
            eo.scale = (0.078 * 0.82, 0.078 * 0.5, 0.17)
            ei = tube(MATS['c_ear_in'], (0, -0.022, 0.072), 0.048, 0.115, eg, 'cat_ear_inner', cone=True)
            ei.scale = (0.048 * 0.8, 0.048 * 0.5, 0.115)
            self.ears.append((eg, sx))
        # legs: 4 world-space limbs (upper+fore+paw)
        self.FL = Limb('cat_FL', MATS['c_fur'], MATS['c_cream'], MATS['c_fur'], MATS['c_cream'], 0.05 * CAT_S, 0.04 * CAT_S, 0.17 * CAT_S, 0.17 * CAT_S, end_scale=(0.06 * CAT_S, 0.085 * CAT_S, 0.04 * CAT_S))
        self.FR = Limb('cat_FR', MATS['c_fur'], MATS['c_cream'], MATS['c_fur'], MATS['c_cream'], 0.05 * CAT_S, 0.04 * CAT_S, 0.17 * CAT_S, 0.17 * CAT_S, end_scale=(0.06 * CAT_S, 0.085 * CAT_S, 0.04 * CAT_S))
        self.HL = Limb('cat_HL', MATS['c_fur'], MATS['c_cream'], MATS['c_fur'], MATS['c_cream'], 0.065 * CAT_S, 0.042 * CAT_S, 0.20 * CAT_S, 0.20 * CAT_S, end_scale=(0.062 * CAT_S, 0.095 * CAT_S, 0.042 * CAT_S))
        self.HR = Limb('cat_HR', MATS['c_fur'], MATS['c_cream'], MATS['c_fur'], MATS['c_cream'], 0.065 * CAT_S, 0.042 * CAT_S, 0.20 * CAT_S, 0.20 * CAT_S, end_scale=(0.062 * CAT_S, 0.095 * CAT_S, 0.042 * CAT_S))
        # tail: 9 segments (world-space tubes oriented along a local curve each frame)
        self.tail = [tube(MATS['c_fur'] if i % 2 == 0 else MATS['c_stripe'] if i == 5 else MATS['c_fur'], (0, 0, 0), (0.042 - i * 0.0026) * CAT_S, 1, None, f'cat_tail{i}', lo=True) for i in range(9)]
        self.tail_tip = ball(MATS['c_cream'], (0, 0, 0), (0.034 * CAT_S, 0.034 * CAT_S, 0.034 * CAT_S), None, 'cat_tail_tip', lo=True)
        self.M = Matrix.Identity(4)
        self.fracs = {}

    # body matrix helpers
    def set_body(self, pos, yaw=0.0, pitch=0.0, roll=0.0, squash=(1, 1, 1)):
        self.body.location = pos
        self.body.rotation_euler = (pitch, roll, yaw)
        self.body.scale = (CAT_S * squash[0], CAT_S * squash[1], CAT_S * squash[2])
        self.M = Matrix.Translation(V(pos)) @ Euler((pitch, roll, yaw), 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((CAT_S * squash[0], CAT_S * squash[1], CAT_S * squash[2], 1.0))
        self.yaw = yaw; self.pos = V(pos)

    def wp(self, local):
        return self.M @ V(local)

    def pose_features(self, head_pitch=0.0, head_yaw=0.0, head_tilt=0.0, look=(0.0, 0.0), eye_open=1.0, pupil_w=1.0, pupil_h=1.0,
                      ear_back=0.0, ear_swivel=0.0, mouth_open=0.0, tongue=0.0, whisker=0.0, head_lift=0.0):
        self.head.location = (0, -0.345, 0.175 + head_lift)
        self.head.rotation_euler = (head_pitch, head_tilt, head_yaw)
        lx, ly = look
        for key, e in self.eyes.items():
            e['pupil'].location = (lx * 0.02, -0.018, ly * 0.022)
            e['pupil'].scale = (0.02 * pupil_w, 0.018, 0.04 * pupil_h)
            e['grp'].scale = (1.0, 1.0, max(0.06, eye_open))
        for eg, sx in self.ears:
            eg.rotation_euler = (-ear_back * 1.15, sx * (-0.18 - ear_back * 0.45), sx * (ear_swivel + 0.22))
        tg = max(0.0, min(1.0, tongue))
        self.tongue.scale = (0.04, 0.018 * (0.35 + 0.65 * tg), 0.02 * (0.35 + 0.65 * tg))
        self.tongue.location = (0.0, -0.172 - 0.03 * tg, -0.088 - 0.012 * tg)
        self.tongue.hide_render = tg <= 0.03
        mo = max(0.0, min(1.0, mouth_open))
        self.mouth_open.scale = (0.036 * 0.9, 0.030, 0.030 * (0.35 + 1.15 * mo))
        self.mouth_open.hide_render = mo <= 0.02

    def pose_legs(self, FL=None, FR=None, HL=None, HR=None, hints=None):
        hints = hints or {}
        res = {}
        for key, limb, loc in (('FL', self.FL, (-0.085, -0.17, -0.035)), ('FR', self.FR, (0.085, -0.17, -0.035)), ('HL', self.HL, (-0.115, 0.21, -0.02)), ('HR', self.HR, (0.115, 0.21, -0.02))):
            a = self.wp(loc)
            tgt = {'FL': FL, 'FR': FR, 'HL': HL, 'HR': HR}[key]
            if tgt is None:
                tgt = self.wp((loc[0], loc[1], -0.35))
            hint = V(hints.get(key, (0.25 if loc[0] > 0 else -0.25, 0.9, 0.1)))
            limb.pose(a, V(tgt), hint)
            self.fracs[key] = limb.e.location.copy()
        return self.fracs

    def pose_tail(self, up=0.6, sway=0.0, curl=0.6, phase=0.0, amp=0.05, droop=0.0):
        """Tail curve in body-local space from the rump: up 0..1 raises/curls the tail, sway swings it sideways."""
        pts = [self.wp((0, 0.30, 0.06))]
        L = 0.085 * CAT_S
        ang = 0.0
        for i in range(9):
            u = i / 8.0
            # base direction: back (+Y local) turning upward by 'up'
            base = (1 - up) * radians(78) * (1 - u * 0.7) * 0 + (radians(-72) + up * radians(118)) * (0.35 + 0.65 * u)
            ang += base
            sw = sway * radians(26) * u + amp * sin(phase + i * 0.55)
            dx = sin(sw) * L
            dy = cos(sw) * cos(ang) * L
            dz = sin(ang) * L - droop * 0.006 * u
            p = V((pts[-1].x + dx * 1.0, pts[-1].y + dy, pts[-1].z + dz))
            pts.append(p)
        # to get a sideways swing we need local dx rotated by body yaw: approximate by computing local offsets then transforming
        # (recompute robustly in local space)
        loc = V((0, 0.30, 0.06)); pts = [self.wp(loc)]
        ang = 0.0
        for i in range(9):
            u = i / 8.0
            up_ang = (radians(-78) + up * radians(124) * (0.45 + 0.55 * u) + curl * radians(36) * u * u) * (1 - droop * 0.5)
            ang += up_ang * 0.42
            sw = sway * radians(30) * (0.25 + 0.75 * u) + amp * sin(phase + i * 0.55) * (0.3 + 0.7 * u)
            loc = V((loc.x + sin(sw) * cos(ang) * L, loc.y + cos(sw) * cos(ang) * L, loc.z + sin(ang) * L))
            pts.append(self.wp(loc))
        for i, seg in enumerate(self.tail):
            orient(seg, pts[i], pts[i + 1], (0.042 - i * 0.0026) * CAT_S)
        self.tail_tip.location = pts[-1]
