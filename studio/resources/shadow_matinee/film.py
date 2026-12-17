"""The Mouse That Filled the Theater — scene assembly, shot direction and master pose(t) (30 fps).

Run with Blender:
  blender -b -t 6 --python-exit-code 1 -P film.py -- START END            render frames [START, END) to frames/
  film.py -- pick F1 F2 ...        render those frames to preview/pick_XXXX.png
  film.py -- test                  render one frame per shot to preview/
  film.py -- proof                 render the 6-8 s silent shadow proof (side view + audience view) to proof/renders/
  film.py -- proofpick F...        render selected proof frames
Environment: SIZE=50 renders at 50% (540x960), SAMPLES=8..16 EEVEE samples.
"""
import sys, os, json, math
from pathlib import Path
from math import sin, cos, pi, sqrt, radians
import bpy as b
from mathutils import Vector as V, Matrix, Euler
HERE = Path(__file__).resolve().parent
os.chdir(HERE)
sys.path.insert(0, str(HERE))
import stage_build as S
from stage_build import MATS, M_SET, M_CHAR, empty, ball, box, tube, disc, rod, orient, card, ell, text
import players
from players import Tilly, Baz, Cat

FPS = 30
TOTAL_S = 47.4
TOTAL = int(round(TOTAL_S * FPS))          # 1422 frames, half-open [0, 1422)

# ----------------------------------------------------------------------------- master timeline (seconds)
SHOTS = [
    (0.00, 4.86, 'S01', 'Paper mouse'),
    (4.86, 7.98, 'S02', 'The Great Baz'),
    (7.98, 10.66, 'S03', 'Crowd leans, lamp clicks'),
    (10.66, 14.50, 'S04', 'Side view push'),
    (14.50, 18.10, 'S05', 'Shadow climbs'),
    (18.10, 21.10, 'S06', 'Along the beam'),
    (21.10, 23.30, 'S07', 'Nobody noticed the cat'),
    (23.30, 26.30, 'S08', 'Cat close-up'),
    (26.30, 28.86, 'S09', 'Crouch, weight, spring'),
    (28.86, 31.20, 'S10', 'Holder tips, mouse falls'),
    (31.20, 36.10, 'S11', 'Monster with whiskers'),
    (36.10, 41.80, 'S12', 'Bow, applause, lick'),
    (41.80, 47.40, 'S13', 'The small cat'),
]
T_LAMP = 9.98
PUSH_SEGS = [(10.90, 12.10, 0.0, 0.17), (12.28, 13.35, 0.17, 0.345), (13.52, 14.42, 0.345, 0.50),
             (14.58, 15.60, 0.50, 0.71), (15.74, 16.76, 0.71, 0.90), (16.92, 17.72, 0.90, 1.0)]
T_RELEASE = 29.30          # paper mouse slips off the tipping holder
T_MOUSE_LAND = 30.72
T_HIT = 28.86              # cat's paw swats the holder post
T_TIP_END = 29.44
T_CAT_LAND = 29.52
T_SQUARE = 31.42           # the cat lands square in the beam (little settle hop)
BOW0, BOW1, BOW_UP0, BOW_UP1 = 36.80, 37.70, 38.05, 38.60
LICK0 = 38.95
APPLAUSE0, APPLAUSE1, APPLAUSE2 = 38.15, 39.3, 44.6

Y_NEAR, Y_FAR = 1.30, 3.05
CAT0 = V((-2.72, 1.30, 0.0))      # the props crate where the theatre cat dozes (stage left front, out of the beam)


def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def q(t, a, z):
    return smooth((t - a) / (z - a)) if z > a else (1.0 if t >= z else 0.0)

def lerp(a, z, k):
    return V(a).lerp(V(z), k)

def mix(a, z, k):
    return a + (z - a) * k

def arc(t, a, z):
    return sin(pi * max(0.0, min(1.0, (t - a) / (z - a)))) if z > a else 0.0

def keys(t, ks, s=smooth):
    if t <= ks[0][0]:
        return V(ks[0][1])
    for (a, p), (z, r) in zip(ks, ks[1:]):
        if t < z:
            return lerp(p, r, s((t - a) / (z - a)))
    return V(ks[-1][1])

def slide_u(t):
    u = 0.0
    for a, z, u0, u1 in PUSH_SEGS:
        if t >= z:
            u = u1
        elif t > a:
            v = (t - a) / (z - a)
            u = u0 + (u1 - u0) * (0.55 * smooth(v) + 0.45 * v)
            break
        else:
            break
    return u

def carriage_y(t):
    return Y_FAR - (Y_FAR - Y_NEAR) * slide_u(t)


# ----------------------------------------------------------------------------- scene setup
b.ops.wm.read_factory_settings(use_empty=True)
sc = b.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.render.resolution_percentage = int(os.environ.get('SIZE', '100'))
sc.render.fps = 30
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 20
sc.render.film_transparent = False
for vt in ('Khronos PBR Neutral', 'AgX', 'Standard'):
    try:
        sc.view_settings.view_transform = vt; break
    except Exception:
        continue
sc.view_settings.exposure = 0.0
try: sc.view_settings.look = 'None'
except Exception: pass
try:
    sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', '12'))
except Exception:
    pass
for attr, val in (('use_shadows', True), ('use_raytracing', True), ('shadow_ray_count', 2), ('shadow_step_count', 8), ('shadow_resolution_scale', 1.0)):
    try: setattr(sc.eevee, attr, val)
    except Exception: pass

# world: very dark midnight backstage
sc.world = b.data.worlds.new('Backstage'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.012, 0.018, 0.055, 1.0); bg.inputs['Strength'].default_value = 0.55

TH = S.Theatre()
TILLY = Tilly(); BAZ = Baz(); CAT = Cat()
cam_data = b.data.cameras.new('Lens'); CAM = b.data.objects.new('Lens', cam_data); sc.collection.objects.link(CAM); sc.camera = CAM
CAM.rotation_mode = 'XYZ'
cam_data.sensor_fit = 'HORIZONTAL'; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.02; cam_data.clip_end = 80.0
cam_data.dof.use_dof = False


# ----------------------------------------------------------------------------- lights
def _light(name, typ, loc, target, energy, color, size=1.0, shadow=False, spot_size=None, blend=0.3, radius=0.05):
    ld = b.data.lights.new(name, typ); lo = b.data.objects.new(name, ld); sc.collection.objects.link(lo)
    lo.location = loc
    if target is not None:
        lo.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    ld.energy = energy; ld.color = color
    try: ld.use_shadow = shadow
    except Exception: pass
    if typ == 'SPOT':
        ld.spot_size = spot_size or 1.0; ld.spot_blend = blend; ld.shadow_soft_size = radius
    elif typ == 'AREA':
        ld.shape = 'DISK'; ld.size = size
    elif typ == 'POINT':
        ld.shadow_soft_size = radius
    elif typ == 'SUN':
        ld.angle = size
    return lo

SCR_CENTRE = V((0.0, 4.30, 2.05))
LAMP_L = TH.L
LAMP_AXIS = (SCR_CENTRE - LAMP_L)
lamp_light = _light('lamp_spot', 'SPOT', LAMP_L, SCR_CENTRE, 0.0, (1.0, 0.80, 0.52), shadow=True, spot_size=radians(64.4), blend=0.22, radius=0.012)
try:
    lamp_light.data.shadow_maximum_resolution = 0.0004
    lamp_light.data.use_shadow_jitter = False
    lamp_light.data.shadow_filter_radius = 0.6
except Exception as e:
    print('shadow opts', e)
key_cool = _light('key_cool', 'AREA', (-4.2, -3.0, 4.6), (-0.2, 1.1, 0.7), 230.0, (0.50, 0.63, 1.0), size=4.0)
fill_warm = _light('fill_warm', 'AREA', (4.2, -2.6, 3.4), (0.4, 1.0, 0.8), 85.0, (1.0, 0.72, 0.50), size=3.0)
poster_light = _light('poster_light', 'AREA', (-3.9, -0.6, 3.3), (-2.75, 2.72, 1.95), 110.0, (1.0, 0.86, 0.66), size=1.6)
foot_lights = [_light(f'foot_light{i}', 'POINT', (x, -2.12, 0.34), None, 0.8, (1.0, 0.60, 0.24), radius=0.26) for i, x in enumerate((-2.2, 0.0, 2.2))]
aud_rim = _light('aud_rim', 'AREA', (0.0, -2.3, 0.9), (0.0, -4.4, 0.1), 26.0, (0.55, 0.62, 1.0), size=2.6)
wing_work = _light('wing_work', 'AREA', (4.9, 3.30, 2.35), (0.15, 2.05, 1.00), 105.0, (1.0, 0.78, 0.55), size=1.15)
cat_key = _light('cat_key', 'AREA', (-1.45, 0.30, 1.60), (-2.45, 1.72, 0.92), 42.0, (1.0, 0.82, 0.62), size=1.30)
house_fill = _light('house_fill', 'AREA', (0.45, -1.25, 1.95), (0.0, 1.35, 1.10), 26.0, (1.0, 0.86, 0.68), size=1.70)

# dust motes drifting in the lamp light (only visible while the lamp is on); the beam itself is implied by light, dust and shadow
beam = None
dust_mat = S._mat('dust_mat', 'ffe6b8', rough=1.0, emit='ffdca0', emit_strength=2.2, alpha=0.55)
DUST = [ball(dust_mat, (0, 1, 1), (0.012, 0.012, 0.012), None, 'dust', lo=True) for _ in range(16)]
for i, d in enumerate(DUST):
    try: d.visible_shadow = False
    except Exception: pass


# ----------------------------------------------------------------------------- cameras
def cam_pose(idx, t):
    S_ = SHOTS[idx]
    a, z = S_[0], S_[1]
    u = max(0.0, min(1.0, (t - a) / (z - a)))
    if S_[2] == 'S01':
        return lerp((1.10, -2.70, 1.54), (0.92, -2.05, 1.46), smooth(u)), V((0.44, 1.58, 1.18)), 48.0, 2.6
    if S_[2] == 'S02':
        return lerp((-0.15, -4.95, 1.70), (-0.62, -4.45, 1.64), smooth(u)), lerp((-0.80, 2.25, 1.55), (-0.98, 2.35, 1.55), smooth(u)), 44.0, 4.0
    if S_[2] == 'S03':
        return lerp((0.60, -5.85, 1.38), (0.52, -5.70, 1.46), smooth(u)), V((0.0, 2.6, 2.06)), 34.0, None
    if S_[2] == 'S04':
        return lerp((6.25, 1.62, 1.52), (6.12, 1.70, 1.48), smooth(u)), lerp((-0.05, 2.86, 1.02), (-0.05, 2.76, 0.98), smooth(u)), 44.0, 4.0
    if S_[2] == 'S05':
        return V((0.75, -6.05, 1.66)), V((-0.05, 2.35, 1.92)), 36.0, 5.6
    if S_[2] == 'S06':
        return lerp((1.42, 0.42, 1.58), (1.10, 0.30, 1.50), smooth(u)), V((-0.02, 3.35, 1.82)), 26.0, None
    if S_[2] == 'S07':
        k = smooth(u)
        return lerp((0.75, -6.0, 1.66), (0.05, -1.95, 1.20), k), lerp((-0.05, 2.35, 1.92), (-2.55, 1.22, 0.72), k), 42.0, None
    if S_[2] == 'S08':
        return lerp((-2.08, 0.52, 1.16), (-1.94, 0.70, 1.09), smooth(u)), V((-2.66, 1.30, 0.86)), 48.0, 2.8
    if S_[2] == 'S09':
        return V((0.62, -1.62, 1.16)), lerp((-2.52, 1.34, 0.74), (-0.20, 1.50, 1.08), smooth(u)), 38.0, None
    if S_[2] == 'S10':
        return lerp((1.30, -1.15, 1.42), (1.16, -1.02, 1.34), smooth(u)), V((-0.02, 1.42, 1.08)), 40.0, None
    if S_[2] == 'S11':
        return lerp((0.70, -5.95, 1.66), (0.56, -4.55, 1.60), smooth(u)), V((-0.05, 2.55, 1.98)), 36.0, None
    if S_[2] == 'S12':
        return lerp((0.50, -5.80, 1.86), (0.44, -5.30, 1.82), smooth(u)), V((-0.05, 2.5, 1.92)), 34.0, None
    # S13
    k = q(t, SHOTS[-2][1] + 0.05, SHOTS[-2][1] + 2.35)
    return lerp((1.10, -1.15, 1.52), (0.88, -0.52, 1.38), k), lerp((-0.10, 1.40, 1.12), (0.0, 1.40, 1.16), k), 48.0, None


# ----------------------------------------------------------------------------- performance helpers
def lamp_ramp(t):
    if t < T_LAMP:
        return 0.0
    return q(t, T_LAMP, T_LAMP + 0.14)


def cat_tail_wave(t):
    return 0.5 + 0.5 * sin(2 * pi * 1.15 * t)


def mouse_offset(t):
    """World transform of the paper mouse when it is NOT on the holder (held by Tilly, or tumbling)."""
    if t < 4.86:
        # Tilly holds it between her hands (handled by caller position)
        return None
    return None


def pose(t):
    """Master pose function at absolute seconds t.  Returns the shot index."""
    idx = max(i for i, s in enumerate(SHOTS) if t >= s[0])
    sid = SHOTS[idx][2]
    # ---------------- camera
    pos, tgt, lens, fstop = cam_pose(idx, t)
    CAM.location = pos
    CAM.rotation_euler = (V(tgt) - V(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    cam_data.dof.use_dof = fstop is not None
    if fstop is not None:
        cam_data.dof.focus_distance = (V(tgt) - V(pos)).length
        cam_data.dof.aperture_fstop = fstop
    # ---------------- lamp & light state
    on = lamp_ramp(t)
    lamp_light.data.energy = 640.0 * on
    lens_mat = MATS['glow_lamp'] if on > 0.02 else MATS['glow_lamp_off']
    TH.lens.material_slots[0].material = lens_mat
    TH.lamp_tail.material_slots[0].material = lens_mat
    for i, d in enumerate(DUST):
        d.hide_render = on < 0.05
        if on >= 0.05:
            ph = (i * 0.137 + t * 0.021) % 1.0
            ax = (i % 5) / 4.0
            ang = i * 2.399 + t * 0.05
            rr = 0.10 + ax * 0.85
            base = LAMP_L + LAMP_AXIS * (0.14 + 0.80 * ax)
            side1 = V((1, 0, 0)); side2 = V((0, 0, 1))
            d.location = base + side1 * (cos(ang) * rr * 0.9 + 0.18 * (ph - 0.5)) + side2 * (sin(ang) * rr * 0.75 + 0.10 * sin(t * 0.7 + i))
            d.scale = (0.009 + 0.007 * (i % 3),) * 3
    # footlight flicker + cool key breathing (subtle; scene alive)
    for i, fl in enumerate(foot_lights):
        fl.data.energy = 1.5 * (0.92 + 0.08 * sin(t * 2.3 + i * 1.7))
    key_cool.data.energy = 230.0 + 12.0 * sin(t * 0.31)
    # ---------------- carriage, wheels, holder, paper mouse, track-side state
    Yp = carriage_y(t)
    TH.carriage.location = (0, Yp, 0)
    spin = -(Y_FAR - Yp) / 0.045
    for w, base in TH.wheels:
        w.location = base
        w.rotation_euler = (Matrix.Rotation(spin, 3, 'X') @ Matrix.Rotation(pi / 2, 3, 'Y')).to_euler()
    # holder tips after the cat's paw hits it
    tip = 0.0
    if t >= T_HIT:
        k = q(t, T_HIT, T_TIP_END)
        tip = 1.60 * k
        if t >= T_TIP_END:                       # small rattle as it hits the deck / rests
            tip += 0.07 * sin((t - T_TIP_END) * 34) * math.exp(-(t - T_TIP_END) * 7.0)
    TH.holder_post.rotation_euler = (-tip, 0, 0)
    # paper mouse attachment / free flight
    pm = TH.mouse
    if t >= T_RELEASE:
        # it slips off the tipped saddle, flutters like paper and settles on the floor upstage of the carriage
        dt = t - T_RELEASE
        # position on the saddle at the release instant
        k_rel = q(T_RELEASE, T_HIT, T_TIP_END); tip_rel = 1.60 * k_rel
        s0 = V((0.0, Yp + 0.02 + 0.02 * sin(tip_rel), 0.98 + 0.02 * cos(tip_rel)))
        end = V((0.55, Yp + 0.56, 0.058))     # lies flat on the boards (card half-thickness clears the floor)
        D = T_MOUSE_LAND - T_RELEASE
        u = max(0.0, min(1.0, dt / D))
        g = smooth(u) ** 0.9
        flut = sin(2 * pi * 1.35 * dt)
        flut2 = sin(2 * pi * 1.35 * dt + 1.9)
        pm.parent = None
        px = s0.x + (end.x - s0.x) * g + 0.10 * flut * (1 - u) * min(1.0, dt * 4)
        py = s0.y + (end.y - s0.y) * g + 0.03 * flut2 * (1 - u) * min(1.0, dt * 4)
        pz = s0.z + (end.z - s0.z) * (u ** 1.35) + 0.055 * flut * (1 - u) * min(1.0, dt * 5)
        if t > T_MOUSE_LAND:                     # settle on the floor with a tiny paper bounce
            dt2 = t - T_MOUSE_LAND
            pz = end.z + 0.030 * abs(sin(dt2 * 17.0)) * math.exp(-dt2 * 11.0)
        pm.location = (px, py, pz)
        # orientation: tumbling paper, ending flat on the floor (lying on its side)
        rx = -pi / 2 * 1.0 * smooth(u) + 0.0 + 0.55 * sin(2 * pi * 1.1 * dt) * (1 - u) * min(1.0, dt * 5)
        ry = 0.5 * sin(2 * pi * 0.9 * dt + 0.6) * (1 - u) + (1.45 if u >= 1 else 0.0)
        rz_ = 2.4 * g + 0.3 * sin(2 * pi * 0.8 * dt) * (1 - u) + pi / 2 * 0.0
        pm.rotation_euler = (rx, 0.0, rz_ + 1.15 * smooth((u - 0.82) / 0.18))      # ends at rx = -pi/2: flat on its side, ears upstage, resting on the floor
        pm.rotation_euler = (pm.rotation_euler.x, ry * smooth((u - 0.82) / 0.18) * 0.0, pm.rotation_euler.z)
        pm.rotation_mode = 'XYZ'
    else:
        pm.parent = TH.holder_post
        pm.location = (0, 0, TH.holder_mouse_local_z)
        pm.rotation_euler = (0, 0, 0)
    # tail wiggle on the paper mouse (always alive; excites when Tilly holds it or the cat watches it)
    tail_amp = 0.30 + 0.15 * sin(t * 9.0)
    tail_freq = 2.4 if t < 21.0 else 3.1
    tail_up = 0.72
    # ---------------- Tilly
    tilt_l = smooth(0.5 + 0.5 * sin(2 * pi * 0.6 * t))
    if t < 4.86:                                # S01: holds the paper mouse; glances, lifts it, hides it behind a palm
        bob = 0.015 * sin(2 * pi * 0.5 * t)
        look_x = keys(t, [(0.3, (-0.5, 0.0, 0)), (0.9, (0.6, 0.0, 0)), (1.6, (-0.2, 0.0, 0)), (2.2, (0.0, 0.15, 0)), (3.4, (0.05, 0.1, 0)), (3.95, (-0.65, 0.0, 0)), (4.86, (-0.7, 0.0, 0))], s=smooth)
        lx, ly, _ = look_x
        lift = q(t, 1.95, 2.45) * (1 - q(t, 3.55, 4.0))
        hide = q(t, 4.05, 4.55)
        hL = V((0.20, 1.36, 1.06 + 0.15 * lift))
        hR = V((0.40, 1.36, 1.06 + 0.15 * lift))
        # hiding: right palm slides in front of the mouse, both hands pull to the chest
        hR = lerp(hR, V((0.26, 1.30, 1.13)), hide)
        hL = lerp(hL, V((0.40, 1.44, 1.02)), hide)
        head_tilt = 0.06 * sin(t * 1.3) + (-0.10 * (1 - lift) + 0.12 * lift) * 0.5
        mood = 'calm' if t < 3.9 else 'shush'
        TILLY.pose(0.30, 1.58, 0.0, bob=bob, lean=0.05, look=(lx, ly), mood=mood, hands={'L': hL, 'R': hR}, head_tilt=head_tilt, head_nod=0.06 + 0.10 * lift, blink=1.0 if (t % 3.1) < 0.11 else 0.0)
        # paper mouse is held between her hands
        pm.parent = None
        mid = (hL + hR) * 0.5 + V((-0.005, -0.035, 0.045 + 0.02 * sin(t * 5.0)))
        pm.location = mid
        pm.rotation_euler = (0.10 * sin(t * 3.0), 0.14 * sin(t * 2.1 + 0.5), 0.35 + 0.22 * sin(t * 1.7))
        tail_up = 0.55; tail_amp = 0.42
    elif t < 7.98:                              # S02: Tilly backs off, hides the mouse behind her back, watches Baz
        hidek = q(t, 4.86, 5.45)
        hL = lerp(TILLY.shoulders()['L'] + V((0.02, -0.2, -0.3)), V((0.78, 2.16, 0.96)), hidek)
        hR = lerp(TILLY.shoulders()['R'] + V((-0.02, -0.2, -0.3)), V((0.28, 2.17, 0.98)), hidek)
        k = q(t, 4.86, 5.2)
        _p = lerp((0.30, 1.58, 0), (0.50, 1.96, 0), k)
        TILLY.pose(_p.x, _p.y, 0.0, bob=0.01 * sin(t * 2), lean=-0.04 * k, sway=-0.03 * k, look=(-0.75, 0.05), mood='worry', hands={'L': hL, 'R': hR}, head_tilt=-0.10 * k, head_nod=0.10)
        TILLY.root.location = (mix(0.30, 0.52, k), mix(1.58, 1.98, k), 0)
        pm.parent = None
        pm.location = (mix(0.30, 0.53, k), mix(1.40, 2.17, k), mix(1.10, 0.98, k))
        pm.rotation_euler = (0.1, 0.12 * sin(t * 2.2), 0.4 + 0.2 * sin(t * 1.9))
        tail_amp = 0.3
    elif t < 10.66:                             # S03: Tilly edges further right, clutching the mouse, watches Baz / the lamp
        on = lamp_ramp(t)
        hL = V((0.86, 2.30, 1.02)); hR = V((0.64, 2.32, 1.05))
        TILLY.pose(1.12, 2.62, 0.0, bob=0.012 * sin(t * 2), lean=0.02, look=(-0.55, 0.08), mood='worry' if on < 0.5 else 'awe', hands={'L': hL, 'R': hR}, head_tilt=-0.06 + 0.08 * on, head_nod=0.06)
        pm.parent = None
        pm.location = (0.75, 2.26, 1.09 + 0.01 * sin(t * 4)); pm.rotation_euler = (0.05, 0.1 * sin(t * 2), 0.3 + 0.2 * sin(t * 1.8))
        tail_amp = 0.22
    elif t < 18.30:                             # S04 + S05: both hands on the handle bar, pushing in heaves with small sidesteps
        u = slide_u(t)
        # sidesteps: her feet re-plant in step with the heaves; she moves sideways (her local +X) as Yp decreases
        cy = Yp + 0.10
        moved = (Y_FAR - Yp)
        # step cycle: each 0.40 m of travel = one left+right step pair
        cyc = moved / 0.36
        ph = cyc * 2 * pi
        strideL = 0.075 * sin(ph); liftL = max(0.0, cos(ph)) * 0.055
        strideR = -0.075 * sin(ph); liftR = max(0.0, -cos(ph)) * 0.055
        pushing = 0.0
        for a, z, u0, u1 in PUSH_SEGS:
            pushing = max(pushing, arc(t, a, z))
        hL = V((2.02, Yp + 0.78, 0.86)); hR = V((2.28, Yp + 0.78, 0.86))
        TILLY.pose(2.40, Yp + 0.85, 0.0, bob=-0.08 + 0.015 * sin(t * 3.0), lean=0.06 + 0.05 * pushing, sway=0.01 * sin(t * 4), look=(0.10, -0.30), mood='shush' if 10.66 < t < 11.6 else 'calm', hands={'L': hL, 'R': hR}, head_tilt=0.04, head_nod=0.10 + 0.06 * pushing, steps=(strideL, liftL, strideR, liftR))
        pm.parent = TH.holder_post; pm.location = (0, 0, TH.holder_mouse_local_z); pm.rotation_euler = (0, 0, 0)
    elif t < 21.10:                             # S06: after pushing, she lets go and steps back in awe (off to the right)
        rel = q(t, 17.78, 18.25)
        back = q(t, 18.2, 19.2)
        hL = lerp(V((2.02, Yp + 0.78, 0.86)), V((2.30, Yp + 0.72, 1.22)), rel)
        hR = lerp(V((2.28, Yp + 0.78, 0.86)), V((2.50, Yp + 0.74, 1.10)), rel)
        hL = lerp(hL, V((2.36, 1.86, 1.30)), back); hR = lerp(hR, V((2.54, 1.76, 1.16)), back)
        TILLY.pose(2.40 + 0.12 * back, Yp + 0.85 + 0.40 * back, 0.0 + 0.45 * back, bob=0.012 * sin(t * 2), lean=0.0, look=(-0.15, 0.05), mood='awe', hands={'L': hL, 'R': hR}, head_tilt=-0.05, head_nod=-0.05)
        pm.parent = TH.holder_post; pm.location = (0, 0, TH.holder_mouse_local_z); pm.rotation_euler = (0, 0, 0)
        tail_amp = 0.34
    else:                                       # S07..S13: Tilly watches from stage right, hands clasped, then claps at the applause
        clap = 0.0
        if t >= APPLAUSE0:
            clap = q(t, APPLAUSE0, APPLAUSE0 + 0.5) * (1 - q(t, APPLAUSE2, APPLAUSE2 + 1.6))
        cph = 2 * pi * 3.6 * t
        hA = V((2.48, 2.12, 1.16 + 0.04 * sin(cph) * clap))
        hB = V((2.36, 2.12, 1.16 + 0.04 * sin(cph + pi) * clap))
        hL = lerp(V((2.30, 2.06, 1.06)), hA, clap) if clap < 0.5 else hA
        hR = lerp(V((2.42, 2.18, 1.10)), hB, clap) if clap < 0.5 else hB
        gape = q(t, 28.9, 29.4) * (1 - q(t, 33.2, 34.2))
        TILLY.pose(2.55, 2.30, 0.55, bob=0.012 * sin(t * 1.8), lean=0.0, look=(-0.35, -0.05), mood='awe' if t < 33.0 else ('happy' if clap > 0.4 else 'smile'), hands={'L': hL, 'R': hR}, head_tilt=-0.04 + 0.05 * clap, head_nod=-0.04 + 0.05 * sin(cph * 0.5) * clap, blink=1.0 if (t % 2.7) < 0.1 else 0.0)
        # during the tilt in S07 the camera passes close to her; keep her out of the close cat shot (she is far right)
        tail_amp = 0.34
    # ---------------- Baz
    if t < 4.86:
        # waiting off-stage left, mostly hidden: he enters right after
        BAZ.pose(-3.95, 1.30, pi / 2 * 0.0, lean=0.0, mood='smug', hands=None)
    elif t < 7.98:                              # S02: sweeps in from stage-left, three wide strides, then flourishes toward the poster
        u = q(t, 4.95, 6.95)
        bx = -3.85 + 1.48 * u
        stepf = (t - 4.95) * 2.3
        bob = 0.045 * abs(sin(pi * stepf)) * (1 - q(t, 6.95, 7.3)) + 0.012 * sin(t * 2.0)
        lean = 0.10 * sin(pi * u) + 0.05
        show = q(t, 6.75, 7.25)
        hR = lerp((-3.55 + 1.48 * u, 1.45, 1.10 + 0.25 * sin(pi * stepf) * 0.4), (-2.42, 2.62, 2.05), show)   # sweeps up toward the poster
        hL = lerp((-4.05 + 1.48 * u, 2.15, 1.02), (-2.72, 1.75, 1.12), show)
        if show > 0.02:
            hR = hR + V((0.04 * sin(t * 13) * (1 - q(t, 7.3, 7.8)), 0, 0))
        look = (mix(0.5, 0.55, show), mix(0.0, 0.45, show))
        BAZ.pose(bx, 2.05, mix(-pi / 2 + 0.25, 0.35, q(t, 5.6, 7.0)), bob=bob, lean=lean, look=look, mood='beam' if show < 0.5 else 'grin', hands={'L': hL, 'R': hR}, head_tilt=0.06 * sin(pi * u) - 0.08 * show, head_nod=-0.10 * show, hat_tilt=0.10 * show)
    elif t < 10.66:                             # S03: centre-left, arms wide to the house, then points up at the lamp click
        on = lamp_ramp(t)
        pt = q(t, 8.3, 8.9) * (1 - q(t, 9.4, 9.8))
        sweep = q(t, 9.35, 9.9)
        hL = lerp((-1.62, 1.95, 1.28), (-2.28, 1.62, 1.38), sweep)
        hR = lerp((-0.86, 2.02, 1.95), (-1.28, 1.72, 1.55), sweep)
        hR = lerp(hR, (-0.55, 0.95, 1.72), q(t, 9.9, 10.06))          # gestures toward the lamp as it clicks on
        BAZ.pose(-1.28, 2.02, 0.28, bob=0.012 * sin(t * 2.2), lean=0.06 * sweep, look=(0.25 - 0.2 * sweep + 0.3 * on, 0.05 + 0.15 * on), mood='grin' if t < 10.05 else 'awe', hands={'L': hL, 'R': hR}, head_tilt=0.05 - 0.1 * pt, head_nod=-0.06 + 0.06 * sweep, hat_tilt=0.06)
    elif t < 18.10:                             # S04/S05: Baz stands left watching the rail & shadow, hands on hips / gesturing
        chk = q(t, 14.6, 15.4)
        hL = lerp((-2.0, 1.95, 1.02), (-2.02, 1.95, 1.06), chk); hR = lerp((-1.42, 1.96, 1.06), (-1.46, 1.0, 1.72), 1.0)
        hR = V((-1.42, 1.95, 1.05 + 0.02 * sin(t * 2)))
        BAZ.pose(-2.05, 2.10, 0.55, bob=0.01 * sin(t * 2), lean=0.03, look=(0.55, 0.05 + 0.12 * chk), mood='smug' if t < 15.4 else 'grin', hands={'L': hL, 'R': hR}, head_tilt=0.05 + 0.08 * chk, head_nod=-0.04 + 0.06 * chk, hat_tilt=0.05 + 0.05 * chk)
    elif t < 26.30:                             # S06-S08: Baz stares at the towering shadow, hand to brow then jaw drops
        awe = q(t, 18.4, 19.3)
        hL = lerp((-2.1, 1.9, 1.12), (-2.16, 1.92, 1.20), awe)
        hR = lerp((-1.62, 1.88, 1.60), (-1.98, 1.78, 1.86), awe)
        BAZ.pose(-2.1, 2.12, 0.42, bob=0.010 * sin(t * 2), lean=-0.03 * awe, look=(0.55, 0.30 * awe), mood='grin' if t < 18.3 else 'awe', hands={'L': hL, 'R': hR}, head_tilt=0.05 - 0.10 * awe, head_nod=-0.10 * awe, hat_tilt=0.10 * awe)
    elif t < 36.10:                             # S09-S11: Baz recoils in surprise, then slowly grins at the cat
        shock = q(t, 28.95, 29.35) * (1 - q(t, 32.4, 33.4))
        grin = q(t, 32.9, 33.8)
        hL = lerp(lerp((-2.16, 1.92, 1.20), (-2.45, 1.75, 1.55), shock), (-2.16, 1.9, 1.16), grin)
        hR = lerp(lerp((-1.98, 1.78, 1.86), (-1.42, 1.55, 1.72), shock), (-1.90, 1.9, 1.42), grin)
        BAZ.pose(-2.1 - 0.10 * shock, 2.12 + 0.10 * shock, 0.42 - 0.30 * shock, bob=0.012 * sin(t * 2) - 0.05 * shock, lean=-0.06 * shock, look=(0.55, 0.0 - 0.1 * shock), mood='awe' if shock > 0.45 else ('proud' if grin > 0.5 else 'grin'), hands={'L': hL, 'R': hR}, head_tilt=0.05 - 0.12 * shock, head_nod=-0.12 * shock + 0.05 * grin, hat_tilt=0.10 * shock + 0.06)
    else:                                       # S12/S13: Baz applauds the cat and the trick
        clap = q(t, APPLAUSE0, APPLAUSE0 + 0.4) * (1 - q(t, APPLAUSE2, APPLAUSE2 + 1.8))
        cph = 2 * pi * 3.3 * t
        bow = q(t, BOW0 + 0.15, BOW1) * (1 - q(t, BOW_UP0 + 0.3, BOW_UP1 + 0.1))
        hA = V((-1.58, 2.02, 1.18 + 0.045 * sin(cph) * clap))
        hB = V((-1.50, 2.02, 1.18 + 0.045 * sin(cph + pi) * clap))
        hL = lerp(V((-1.86, 2.0, 1.02)), hA, clap); hR = lerp(V((-1.60, 2.06, 1.30)), hB, clap)
        BAZ.pose(-2.08, 2.12, 0.45, bob=0.012 * sin(t * 2) + 0.03 * abs(sin(cph)) * clap, lean=0.16 * bow, look=(0.55, -0.02), mood='bow' if bow > 0.55 else 'proud', hands={'L': hL, 'R': hR}, head_tilt=0.04, head_nod=0.16 * bow + 0.03 * sin(cph) * clap, hat_tilt=0.05 + 0.22 * bow, blink=1.0 if (t % 2.9) < 0.1 else 0.0)
    # ---------------- cat performance
    cat_perform(t)
    # ---------------- audience (lean forward in S03; clap from APPLAUSE0; sway subtly)
    lean_all = q(t, 8.15, 9.05) * (1 - q(t, 10.2, 10.9))
    applauding = q(t, APPLAUSE0, APPLAUSE0 + 0.55) * (1 - q(t, APPLAUSE2, APPLAUSE2 + 1.8))
    for i, a in enumerate(TH.aud):
        ph = a['ph']; row = a['row']
        stag = q(t, 8.15 + row * 0.07, 9.05 + row * 0.07) * (1 - q(t, 10.2 + row * 0.05, 10.9 + row * 0.05))
        sway = 0.018 * sin(t * 0.9 + ph); bob = 0.02 * sin(t * 1.7 + ph * 1.3)
        clap_ph = 2 * pi * (3.4 + 0.25 * (i % 3)) * t + ph
        c = applauding * (0.65 + 0.35 * sin(ph * 2.0))
        a['root'].location = (a['base'].x + sway, a['base'].y + 0.11 * stag - 0.02 * c, a['base'].z + 0.05 * stag + bob * (0.4 + 0.6 * c) + 0.05 * abs(sin(clap_ph)) * c)
        a['root'].rotation_euler = (-0.16 * stag + 0.05 * sin(clap_ph) * c, 0.0, 0.0)
        for k, hnd in enumerate(a['hands']):
            sx = -1 if k == 0 else 1
            open_ = 0.035 + 0.055 * abs(sin(clap_ph + (0 if k == 0 else 0.35)))
            hnd.location = (sx * open_ + 0.015 * sx * c, -0.14 - 0.02 * c, a['hz'] - 0.06 + (0.16 + 0.05 * sin(clap_ph)) * c)
            hnd.scale = (0.05, 0.022, 0.075)
    # ---------------- curtain / screen deflection when the cat lands (impact thump 29.52) and when the holder drops
    defl = 0.0
    if t >= T_CAT_LAND:
        dt = t - T_CAT_LAND
        defl = 0.035 * sin(dt * 21.0) * math.exp(-dt * 4.2)
    if t >= T_TIP_END:
        dt = t - T_TIP_END
        defl += 0.012 * sin(dt * 26.0 + 0.6) * math.exp(-dt * 6.0)
    TH.screen.location.x = defl * 0.6
    TH.screen.rotation_euler = (0.0, defl * 0.22, 0.0)
    TH.curtain.rotation_euler = (defl * 0.10, 0.0, 0.0)
    TH.curtain.location.x = defl * 0.8
    # ropes swing slightly in response to the thump + slow drift
    for i, r_ in enumerate(TH.ropes):
        r_.rotation_euler = (0.0, 0.018 * sin(t * 0.8 + i * 1.3) + (0.06 * sin((t - T_CAT_LAND) * 7.0) * math.exp(-(t - T_CAT_LAND) * 2.4) if t >= T_CAT_LAND else 0.0) * (1 + 0.3 * i), 0.0)
    TH.poster_root.rotation_euler = (0.0, 0.0, radians(14) + 0.012 * sin(t * 0.9))
    return idx


def cat_perform(t):
    """The theatre cat: dozes on the props crate, notices the twitching tail, crouches, springs onto the
    trolley table and stands in the beam — her small body throws the monster shadow; then the bow and paw-lick."""
    C = CAT
    S = players.CAT_S
    Yp = Y_NEAR                       # the trolley has finished sliding before the cat acts
    yaw0 = pi / 2                     # faces +X: a clean side profile for the cast shadow
    CR = TH.crate_top                 # crate top the cat sits on
    TB = 0.98                         # trolley table top
    def paw(cx, cy, lx, ly, z, yaw=yaw0):
        return V((cx + (lx * cos(yaw) - ly * sin(yaw)) * S, cy + (lx * sin(yaw) + ly * cos(yaw)) * S, z))
    def sit_paws(cx, cy, z):
        # forelegs planted straight under the shoulders (reachable: 0.18 m < 0.21 m limb length)
        return dict(FL=paw(cx, cy, -0.0855, -0.1226, z), FR=paw(cx, cy, 0.0855, -0.1226, z),
                    HL=paw(cx, cy, -0.105, 0.185, z), HR=paw(cx, cy, 0.105, 0.185, z))
    def stand_paws(cx, cy, z):
        return dict(FL=paw(cx, cy, -0.060, -0.175, z), FR=paw(cx, cy, 0.060, -0.175, z),
                    HL=paw(cx, cy, -0.105, 0.200, z), HR=paw(cx, cy, 0.105, 0.200, z))

    # ---------------- shared defaults
    bp = V((CAT0.x - 0.02 * S, CAT0.y, CR + 0.265 * S)); pitch = -0.80; roll = 0.0; squash = (1.0, 1.0, 1.0)
    look = (0.0, 0.0); head_yaw = 0.0; head_pitch = 0.0; head_tilt = 0.0
    ear_back = 0.0; ear_sw = 0.0; eye_open = 1.0; pupil_w = 1.0; pupil_h = 1.0
    mouth_open = 0.0; tongue = 0.0
    tail_up = 0.78; tail_sway = 0.12; tail_amp = 0.05; tail_curl = 0.5
    paws = sit_paws(CAT0.x, CAT0.y, CR + 0.026)
    hints = {'HL': (-0.4, 0.7, 0.3), 'HR': (0.4, 0.7, 0.3), 'FL': (-0.3, 0.4, 0.6), 'FR': (0.3, 0.4, 0.6)}
    TAIL_PHASE = 2 * pi * 1.15 * t     # same beat as the paper mouse's tail
    if t < 21.10:                      # dozing on the crate, away from the house
        bp = V((CAT0.x - 0.02 * S, CAT0.y, CR + 0.265 * S)); pitch = -0.78
        look = (0.30, 0.10); head_yaw = 0.22 * sin(t * 0.35); head_pitch = 0.10 + 0.05 * sin(t * 0.5)
        head_tilt = 0.06 * sin(t * 0.3); eye_open = 0.55 + 0.25 * (0.5 + 0.5 * sin(t * 0.45))
        tail_up = 0.52; tail_sway = 0.10 + 0.05 * sin(t * 0.7); tail_amp = 0.05
        ear_sw = 0.03 * sin(t * 0.9)
    elif t < 26.30:                    # notices the twitching paper tail: head tracks it, ears prick, pupils widen
        track = 0.5 + 0.5 * sin(TAIL_PHASE)
        look = (0.35 + 0.45 * track, 0.20 + 0.20 * track)
        head_yaw = 0.42 * q(t, 21.1, 22.0) + 0.10 * sin(t * 0.57)
        head_pitch = -0.18 * q(t, 22.4, 23.4) + 0.05 * sin(t * 0.8)
        head_tilt = 0.10 * sin(t * 0.42 + 0.4)
        ear_back = -0.10 * q(t, 22.6, 23.4); ear_sw = 0.10 * sin(t * 1.3)
        pupil_w = 0.72 + 0.35 * track; pupil_h = 1.05
        eye_open = 0.1 if (24.0 < t < 24.09 or 25.4 < t < 25.49) else 1.0
        tail_up = 0.72; tail_sway = 0.20 + 0.08 * sin(t * 1.4); tail_amp = 0.07
        ck = q(t, 25.85, 26.30)                         # crouch begins
        if ck > 0:
            bp = lerp(bp, V((CAT0.x - 0.02 * S, CAT0.y, CR + 0.205 * S)), ck)
            pitch = pitch + 0.80 * ck
            paws = {k: lerp(paws[k], stand_paws(CAT0.x, CAT0.y, CR + 0.026)[k], ck) for k in paws}
            tail_up += 0.10 * ck
    elif t < 27.78:                    # crouch, hind-leg compression, weight-shift wiggle before the spring
        wig = q(t, 26.70, 27.05) * (1 - q(t, 27.55, 27.70))
        sh = sin(2 * pi * 2.6 * (t - 26.7)) * wig
        comp = q(t, 26.95, 27.72)
        bp = V((CAT0.x - 0.02 * S - 0.004 * sh, CAT0.y - 0.02 * comp, CR + (0.205 - 0.030 * comp) * S + 0.004 * sh))
        pitch = 0.06 - 0.10 * comp
        roll = 0.10 * sh
        paws = stand_paws(CAT0.x, CAT0.y, CR + 0.026)
        paws['HL'] = paws['HL'] + V((0.004 * sh, 0.012 * comp, 0.0)); paws['HR'] = paws['HR'] + V((0.004 * sh, 0.012 * comp, 0.0))
        look = (0.55, 0.30); head_yaw = 0.16; head_pitch = -0.30 * (1 - 0.4 * comp); head_tilt = 0.04 * sh
        pupil_w = 0.45 + 0.1 * sh; pupil_h = 1.10
        ear_back = 0.55 + 0.25 * comp
        tail_amp = 0.10 + 0.16 * wig; tail_sway = 0.18 * sh; tail_up = 0.90
        eye_open = 1.05
        squash = (1.0 + 0.03 * comp, 1.0 + 0.05 * comp, 1.0 - 0.08 * comp)
        hints = {'HL': (-0.5, 0.6, 0.45), 'HR': (0.5, 0.6, 0.45)}
    elif t < T_HIT:                    # the spring: up off the crate and across onto the trolley table
        u = (t - 27.78) / (T_HIT - 27.78)
        P0 = V((CAT0.x - 0.02 * S, CAT0.y, CR + 0.20 * S))
        P1 = V((-1.10, 1.52, 1.42))
        P2 = V((0.0, Yp + 0.14, TB + 0.16))
        bp = P0 * (1 - u) ** 2 + P1 * (2 * u * (1 - u)) + P2 * (u * u)
        pitch = 0.10 - 0.55 * smooth(u)
        roll = 0.0
        squash = (0.94, 1.10, 0.94)
        air_f = dict(FL=bp + V((0.13, 0.02, -0.02)), FR=bp + V((0.13, -0.04, -0.02)))
        air_h = dict(HL=bp + V((-0.15, 0.05, -0.05)), HR=bp + V((-0.15, -0.01, -0.05)))
        tgt = dict(FL=V((0.020, Yp + 0.045, TB + 0.080)), FR=V((0.020, Yp - 0.005, TB + 0.074)))
        k = smooth(u) ** 1.5
        paws = dict(FL=lerp(air_f['FL'], tgt['FL'], k), FR=lerp(air_f['FR'], tgt['FR'], k),
                    HL=lerp(air_h['HL'], V((-0.14, Yp + 0.16, TB + 0.24)), k), HR=lerp(air_h['HR'], V((-0.14, Yp + 0.08, TB + 0.24)), k))
        look = (0.55, -0.55); head_pitch = 0.18; head_yaw = 0.10
        eye_open = 1.18; pupil_w = 1.15; pupil_h = 1.0
        ear_back = 0.75; mouth_open = 0.5 + 0.3 * u
        tail_up = 0.10; tail_amp = 0.05; tail_sway = 0.04
        hints = {'FL': (-0.3, 0.4, 0.8), 'FR': (0.3, 0.4, 0.8), 'HL': (-0.2, -0.8, 0.4), 'HR': (0.2, -0.8, 0.4)}
    elif t < T_CAT_LAND:               # off the tipped cradle: dropping onto the tabletop by the lamp
        u = (t - T_HIT) / (T_CAT_LAND - T_HIT)
        bp = lerp((0.0, Yp + 0.14, TB + 0.16), (0.0, Yp + 0.10, TB + 0.150), smooth(u))
        pitch = -0.10 + 0.20 * u
        paws = dict(FL=keys(t, [(T_HIT, (0.03, Yp + 0.06, TB + 0.04)), (T_HIT + 0.18, (0.06, Yp + 0.08, TB + 0.12)), (T_CAT_LAND, (0.095, Yp + 0.14, TB + 0.028))], s=smooth),
                    FR=keys(t, [(T_HIT, (0.03, Yp - 0.02, TB + 0.04)), (T_HIT + 0.18, (0.06, Yp + 0.02, TB + 0.12)), (T_CAT_LAND, (0.095, Yp + 0.06, TB + 0.028))], s=smooth),
                    HL=keys(t, [(T_HIT, (-0.14, Yp + 0.16, TB + 0.24)), (T_CAT_LAND, (-0.085, Yp + 0.16, TB + 0.028))], s=smooth),
                    HR=keys(t, [(T_HIT, (-0.14, Yp + 0.08, TB + 0.24)), (T_CAT_LAND, (-0.085, Yp + 0.08, TB + 0.028))], s=smooth))
        look = (0.4, -0.3); head_pitch = 0.20; eye_open = 1.1; pupil_w = 1.1
        ear_back = 0.55; mouth_open = 0.35; tail_up = 0.25; tail_amp = 0.06; tail_sway = 0.05
        squash = (0.96, 1.06, 0.96)
        hints = {'FL': (-0.3, 0.5, 0.7), 'FR': (0.3, 0.5, 0.7)}
    elif t < 31.10:                    # landed square on the table: squash, settle, watch the paper mouse flutter down
        dt = t - T_CAT_LAND
        sq = math.exp(-dt * 9.0)
        bp = V((0.0, Yp + 0.10, TB + 0.170 - 0.018 * sq + 0.005 * sin(dt * 30) * sq))
        pitch = 0.02 - 0.05 * q(t, 29.75, 30.3)
        mu = q(t, 29.55, 30.85)
        look = (0.25 + 0.25 * mu, -0.10 - 0.30 * mu)
        head_yaw = 0.20 * mu; head_pitch = 0.10 + 0.25 * mu * (1 - 0.5 * q(t, 30.85, 31.1))
        eye_open = 1.02; pupil_w = 1.0 + 0.25 * mu
        ear_back = 0.10 - 0.15 * (1 - mu); ear_sw = 0.10 * sin(t * 6.0) * mu
        tail_up = 0.78 + 0.10 * q(t, 29.8, 30.5); tail_amp = 0.06; tail_sway = 0.16 * sin(2 * pi * 0.9 * t)
        mouth_open = 0.20 * q(t, 30.0, 30.2) * (1 - q(t, 30.8, 31.0))
        paws = dict(FL=V((0.095, Yp + 0.14, TB + 0.028)), FR=V((0.095, Yp + 0.06, TB + 0.028)),
                    HL=V((-0.085, Yp + 0.16, TB + 0.028)), HR=V((-0.085, Yp + 0.08, TB + 0.028)))
        squash = (1.0 + 0.12 * sq, 1.0, 1.0 - 0.14 * sq)
        hints = {'FL': (-0.35, 0.6, 0.5), 'FR': (0.35, 0.6, 0.5), 'HL': (-0.4, 0.7, 0.3), 'HR': (0.4, 0.7, 0.3)}
    elif t < 31.45:                    # square-up hop and landing ("landed square in the beam" at 31.42)
        hop = arc(t, 31.10, T_SQUARE)
        land = q(t, T_SQUARE - 0.03, T_SQUARE + 0.12) * (1 - q(t, T_SQUARE + 0.12, T_SQUARE + 0.45))
        bp = V((0.0 + 0.012 * smooth((t - 31.10) / 0.32), Yp + 0.10 - 0.03 * smooth((t - 31.10) / 0.32), TB + 0.170 + 0.045 * hop - 0.020 * land))
        pitch = 0.02 - 0.20 * hop
        paws = dict(FL=V((0.095 + 0.02 * hop, Yp + 0.14, TB + 0.028 + 0.05 * hop)), FR=V((0.095 + 0.02 * hop, Yp + 0.06, TB + 0.028 + 0.05 * hop)),
                    HL=V((-0.085, Yp + 0.16, TB + 0.028 + 0.03 * hop)), HR=V((-0.085, Yp + 0.08, TB + 0.028 + 0.03 * hop)))
        look = (0.15, 0.05); eye_open = 1.05
        tail_up = 0.88; tail_sway = 0.2 * sin(2 * pi * 1.1 * t); tail_amp = 0.06
        squash = (1.0 + 0.10 * land, 1.0, 1.0 - 0.12 * land)
        hints = {'HL': (-0.4, 0.7, 0.3), 'HR': (0.4, 0.7, 0.3)}
    elif t < 38.95:                    # stands on the table in the beam: looks around, then bows to the house
        cx, cy = 0.0, Yp + 0.10
        bp = V((cx, cy, TB + 0.200)); pitch = 0.02
        paws = stand_paws(cx, cy, TB + 0.028)
        look = keys(t, [(31.6, (0.15, 0.05)), (32.5, (0.45, 0.38)), (33.35, (0.45, 0.38)), (33.9, (-0.20, 0.30)), (34.9, (0.50, 0.12)), (35.8, (0.20, 0.15)), (36.8, (0.35, 0.05))])
        head_yaw = keys(t, [(31.6, (0.0, 0, 0)), (32.5, (0.42, 0, 0)), (33.4, (0.42, 0, 0)), (33.95, (-0.30, 0, 0)), (34.95, (0.28, 0, 0)), (35.8, (0.05, 0, 0)), (36.8, (0.0, 0, 0))])[0]
        head_pitch = keys(t, [(31.6, (-0.05, 0, 0)), (32.5, (-0.32, 0, 0)), (33.5, (-0.32, 0, 0)), (33.95, (-0.18, 0, 0)), (34.95, (-0.10, 0, 0)), (36.8, (-0.05, 0, 0))])[0]
        head_tilt = 0.10 * sin(t * 1.9)
        eye_open = 1.0 if not (34.35 < t < 34.47 or 36.0 < t < 36.12) else 0.08
        pupil_w = 0.9; pupil_h = 1.0
        ear_back = -0.12; ear_sw = 0.08 * sin(t * 1.4)
        tail_up = 0.92; tail_sway = 0.26 * sin(2 * pi * 0.8 * t); tail_amp = 0.06
        bow = q(t, BOW0, BOW1) * (1 - q(t, BOW_UP0, BOW_UP1))
        if bow > 0:
            bp = lerp(bp, V((cx + 0.02, cy + 0.02, TB + 0.150)), bow)
            paws_bow = stand_paws(cx, cy, TB + 0.028)
            paws_bow['FL'] = paw(cx + 0.02, cy + 0.02, -0.060, -0.260, TB + 0.028)
            paws_bow['FR'] = paw(cx + 0.02, cy + 0.02, 0.060, -0.260, TB + 0.028)
            paws = {k: lerp(paws[k], paws_bow[k], bow) for k in paws}
            pitch = pitch + 0.62 * bow
            head_pitch += 0.42 * bow; head_yaw *= (1 - 0.6 * bow)
            look = (look[0] * (1 - bow), look[1] * (1 - bow) - 0.2 * bow)
            tail_up = 0.92 + 0.06 * bow; tail_sway = 0.26 * sin(2 * pi * 0.8 * t) * (1 - bow) + 0.22 * sin(t * 3.1) * bow
            if bow > 0.5: eye_open = 0.5
    else:                              # S12b + S13: sits on the table and licks her paw while the shadow does the same
        cx, cy = 0.0, Yp + 0.10
        bp = V((cx - 0.02 * S, cy, TB + 0.265 * S)); pitch = -0.80
        paws = sit_paws(cx, cy, TB + 0.026)
        lp = max(0.0, t - LICK0)
        cyc = 0.55
        pulse = 0.5 + 0.5 * sin(2 * pi * lp / cyc - 0.4)
        pause = q(t, 43.55, 43.85) * (1 - q(t, 44.75, 45.05))
        lickk = (1.0 if t >= LICK0 else 0.0) * (1 - 0.85 * pause)
        c_, s_ = cos(pitch), sin(pitch)
        ly_, lz_ = -0.470 * S, 0.115 * S
        mouth = bp + V((-(ly_ * c_ - lz_ * s_), 0.0, ly_ * s_ + lz_ * c_))
        paw_raised = mouth + V((-0.050, 0.020, -0.090 + 0.012 * sin(2 * pi * lp / cyc)))
        paws['FL'] = lerp(paws['FL'], paw_raised, lickk)
        head_pitch = -0.10 * lickk + 0.14 * pulse * lickk + 0.22 * pause
        head_yaw = 0.10 * pause + 0.05 * sin(t * 0.8) * (1 - lickk)
        head_tilt = 0.16 * lickk + 0.10 * sin(t * 0.7) * pause
        look = (0.25 * pulse * lickk + 0.1, -0.28 * lickk + 0.05 * pause)
        eye_open = (1.0 - 0.55 * lickk * (0.5 + 0.5 * pulse)) + 0.15 * pause
        pupil_w = 0.95 + 0.35 * pause; pupil_h = 1.0
        tongue = 0.75 * lickk * (0.35 + 0.65 * pulse)
        ear_back = -0.10 + 0.08 * lickk; ear_sw = 0.06 * sin(t * 1.6)
        tail_up = 0.96; tail_sway = 0.32 * sin(2 * pi * 0.55 * t + 0.6); tail_amp = 0.07 + 0.04 * sin(t * 1.7)
        hints = {'HL': (-0.4, 0.7, 0.3), 'HR': (0.4, 0.7, 0.3), 'FR': (0.5, -0.5, 0.4), 'FL': (-0.4, 0.2, 0.7)}
    C.set_body(bp, yaw0, pitch, roll, squash=squash)
    C.pose_legs(**paws, hints=hints)
    C.pose_features(head_pitch=head_pitch, head_yaw=head_yaw, head_tilt=head_tilt, look=look, eye_open=eye_open, pupil_w=pupil_w, pupil_h=pupil_h,
                    ear_back=ear_back, ear_swivel=ear_sw, mouth_open=mouth_open, tongue=(tongue if t >= LICK0 else 0.0), head_lift=0.0)
    C.pose_tail(up=tail_up, sway=tail_sway, curl=tail_curl, phase=t * 2.4, amp=tail_amp)
    # paper mouse tail wiggle (stops once the mouse lies flat on the floor, so the paper tail stays on the boards)
    tail_life = 1.0 - q(t, T_MOUSE_LAND, T_MOUSE_LAND + 0.35)
    for i, seg in enumerate(TH.tail_segs):
        seg.rotation_euler = (0.0, 0.0, tail_life * (0.30 + 0.16 * sin(t * 9.0 * (0.8 + 0.04 * i) - i * 0.7)) * (0.55 + 0.25 * sin(t * 1.3 + i * 0.4)))
    return


def shot_idx(t):
    return max(i for i, s in enumerate(SHOTS) if t >= s[0])


# ----------------------------------------------------------------------------- proof mode (independent transfer proof)
PROOF_SIDE_END = 3.0
PROOF_END = 7.0

def proof_pose(t):
    """6-8 s silent proof: a cardboard mouse slides toward the lamp; its shadow grows on the screen.
    0-3 s: fixed SIDE view; 3-7 s: fixed AUDIENCE view.  The carriage position is driven by proof_slide(t) in
    both views (the same 3D scene, same transforms)."""
    u = proof_slide(t)
    Yp = Y_FAR - (Y_FAR - Y_NEAR) * u
    SIDE = t < PROOF_SIDE_END
    if SIDE:
        CAM.location = (6.60, 1.46, 1.40); CAM.rotation_euler = (V((0.0, 2.34, 1.04)) - V(CAM.location)).to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = 45.0; cam_data.dof.use_dof = False
    else:
        CAM.location = (0.75, -6.05, 1.66); CAM.rotation_euler = (V((-0.05, 2.45, 1.86)) - V(CAM.location)).to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = 39.0; cam_data.dof.use_dof = False
    lamp_light.data.energy = 640.0
    TH.lens.material_slots[0].material = MATS['glow_lamp']
    TH.lamp_tail.material_slots[0].material = MATS['glow_lamp']
    for d in DUST: d.hide_render = True
    TH.carriage.location = (0, Yp, 0)
    spin = -(Y_FAR - Yp) / 0.045
    for w, base in TH.wheels:
        w.location = base; w.rotation_euler = (Matrix.Rotation(spin, 3, 'X') @ Matrix.Rotation(pi / 2, 3, 'Y')).to_euler()
    TH.holder_post.rotation_euler = (0, 0, 0)
    TH.mouse.parent = TH.holder_post; TH.mouse.location = (0, 0, TH.holder_mouse_local_z); TH.mouse.rotation_euler = (0, 0, 0)
    # Tilly pushes with both hands on the handle bar, planted in small sidesteps
    moved = (Y_FAR - Yp)
    cyc = moved / 0.36; ph = cyc * 2 * pi
    strideL = 0.075 * sin(ph); liftL = max(0.0, cos(ph)) * 0.055
    strideR = -0.075 * sin(ph); liftR = max(0.0, -cos(ph)) * 0.055
    pushing = proof_push(t)
    hL = V((2.02, Yp + 0.78, 0.86)); hR = V((2.28, Yp + 0.78, 0.86))
    TILLY.pose(2.40, Yp + 0.85, 0.0, bob=-0.08 + 0.015 * sin(t * 3.0), lean=0.06 + 0.05 * pushing, look=(0.10, -0.30), mood='calm', hands={'L': hL, 'R': hR}, head_tilt=0.04, head_nod=0.10 + 0.06 * pushing, steps=(strideL, liftL, strideR, liftR))
    # Baz & cat are parked out of the proof spotlight (same actors, not performing in the proof)
    BAZ.pose(-4.6, 2.4, 0.4, mood='smug')
    S_ = players.CAT_S
    bp, pitch, _ = V((CAT0.x - 0.02 * S_, CAT0.y, TH.crate_top + 0.265 * S_)), -0.78, None
    CAT.set_body(bp, pi / 2, pitch, 0.0)
    paws = dict(FL=V((CAT0.x + 0.165 * S_, CAT0.y - 0.055 * S_, TH.crate_top + 0.026)), FR=V((CAT0.x + 0.165 * S_, CAT0.y + 0.055 * S_, TH.crate_top + 0.026)),
                HL=V((CAT0.x - 0.185 * S_, CAT0.y - 0.105 * S_, TH.crate_top + 0.026)), HR=V((CAT0.x - 0.185 * S_, CAT0.y + 0.105 * S_, TH.crate_top + 0.026)))
    CAT.pose_legs(**paws, hints={'HL': (-0.4, 0.7, 0.3), 'HR': (0.4, 0.7, 0.3)})
    CAT.pose_features(head_yaw=0.35, head_pitch=-0.12, look=(0.5, 0.3), ear_back=-0.1, ear_swivel=0.05)
    CAT.pose_tail(up=0.85, sway=0.2 + 0.1 * sin(t * 1.4), curl=0.5, phase=t * 2.4, amp=0.06)
    for i, seg in enumerate(TH.tail_segs):
        seg.rotation_euler = (0.0, 0.0, (0.30 + 0.16 * sin(t * 9.0 * (0.8 + 0.04 * i) - i * 0.7)) * (0.55 + 0.25 * sin(t * 1.3 + i * 0.4)))
    for fl in foot_lights: fl.data.energy = 1.5
    for a in TH.aud:
        a['root'].location = a['base']
        for hnd in a['hands']:
            hnd.location = (hnd.location.x, -0.14, a['hz'] - 0.06)
    return u

def proof_slide(t):
    return smooth((t - 0.35) / 2.1) if t < PROOF_SIDE_END else smooth((t - PROOF_SIDE_END - 0.15) / 3.55)

def proof_push(t):
    if t < PROOF_SIDE_END:
        return arc(t, 0.35, 2.45)
    return arc(t, PROOF_SIDE_END + 0.15, PROOF_SIDE_END + 3.7)


# ----------------------------------------------------------------------------- render entry
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['test']
    for d in ('frames', 'preview', 'proof/renders'):
        (HERE / d).mkdir(parents=True, exist_ok=True)
    mode = args[0]
    if mode == 'proof' or mode == 'proofpick':
        if mode == 'proofpick':
            frames = [int(x) for x in args[1:]]
        else:
            frames = list(range(int(round(PROOF_END * FPS))))
        for f in frames:
            proof_pose(f / FPS)
            sc.render.filepath = str(HERE / 'proof' / 'renders' / f'p{f:04d}.png')
            b.ops.render.render(write_still=True)
        sys.exit(0)
    if mode == 'pick':
        frames = [int(x) for x in args[1:]]
        for f in frames:
            pose(f / FPS)
            sc.render.filepath = str(HERE / 'preview' / f'pick_{f:04d}.png')
            b.ops.render.render(write_still=True)
        sys.exit(0)
    if mode == 'test':
        frames = [min(TOTAL - 1, int(round(((a + z) / 2) * FPS))) for a, z, *_ in SHOTS]
        for f in frames:
            pose(f / FPS)
            sc.render.filepath = str(HERE / 'preview' / f'test_{f:04d}.png')
            b.ops.render.render(write_still=True)
        sys.exit(0)
    start, end = int(args[0]), int(args[1])
    for f in range(start, end):
        dst = HERE / 'frames' / f'{f:04d}.png'
        if dst.exists() and not os.environ.get('UPDATE'):
            continue
        pose(f / FPS)
        sc.render.filepath = str(dst)
        b.ops.render.render(write_still=True)
