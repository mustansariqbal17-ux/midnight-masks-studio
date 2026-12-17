"""Shot builders for Midnight Masks (12 original Blender scenes/beats)."""
import bpy, os, sys, json, random, math
from math import radians, degrees, sin, cos, pi, atan2
from mathutils import Vector, Quaternion
import bank_lib as L
import setpieces as SP

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMELINE = json.loads(open(os.path.join(P, 'timeline.json')).read())
BY_SHOT = {r['shot']: r for r in TIMELINE['shots']}


def word_frames(shot):
    ln = BY_SHOT[shot]['index']
    return {w['text'].lower().strip('.,?!;:'): w['frame'] - BY_SHOT[shot]['start'] for w in TIMELINE['words'] if w['line'] == ln}


def poly_sample(path, s):
    s = max(0.0, min(1.0, s)); segs = []
    for a, b in zip(path, path[1:]):
        va = Vector(a); vb = Vector(b); segs.append((va, vb, (vb - va).length))
    total = sum(x[2] for x in segs); d = s * total
    for va, vb, ln in segs:
        if d <= ln or (va, vb, ln) == segs[-1]:
            t = 0.0 if ln == 0 else max(0.0, min(1.0, d / ln)); return tuple(va.lerp(vb, t))
        d -= ln
    return tuple(path[-1])


def path_yaw(path, s, eps=0.006):
    a = Vector(poly_sample(path, max(0.0, s - eps))); b = Vector(poly_sample(path, min(1.0, s + eps)))
    v = b - a
    if v.length < 1e-5: return 180.0
    return degrees(atan2(v.x, -v.y))


def key_obj(ob, f, loc=None, rot=None, scale=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert('location', frame=f)
    if rot is not None:
        ob.rotation_mode = 'XYZ'; ob.rotation_euler = tuple(radians(v) for v in rot); ob.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale; ob.keyframe_insert('scale', frame=f)


def walk_along(rig, path, f, f0, f1, cycles, stride=26, swing=20, lean=4.5, armL_fwd=None, armR_fwd=None, out=9, elbow=16, stop_pose=None, turn_t=0.15):
    """Walk along path (polyline) from f0 to f1; ease in/out; returns progress 0..1."""
    raw = max(0.0, min(1.0, (f - f0) / max(1, f1 - f0)))
    if raw <= 0: s = 0.0
    elif raw >= 1: s = 1.0
    else:
        # gentle acceleration/deceleration on position, steady cadence
        s = raw
    pos = poly_sample(path, s) if 0 < s < 1 else (path[0] if s == 0 else path[-1])
    p = len(path) - 1
    pos = poly_sample(path, s)
    yaw = path_yaw(path, min(0.999, max(0.001, s)))
    amp = 1.0 if raw > 0.0 and raw < 1.0 else 0.0
    # fade limb amplitude near ends so stops do not pop
    taper = min(1.0, raw / 0.08, (1.0 - raw) / 0.10) if 0 < raw < 1 else 0.0
    phase = 2 * pi * cycles * raw
    if stop_pose is not None and raw >= 1.0:
        return 1.0
    L.walk_pose(rig, (pos[0], pos[1], pos[2]), yaw, phase, stride=stride * (0.35 + 0.65 * taper), arm_swing=swing * taper,
                armL_fwd=armL_fwd, armR_fwd=armR_fwd, lean=lean, armL_out=out, armR_out=out, elbow=elbow)
    if raw >= 1.0:
        return 1.0
    return s


def flat_path(a, b, z=0.0):
    return [(a[0], a[1], z), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (b[0], b[1], z)]


def bez_walk(rig, p0, p1, p2, f, f0, f1, cycles, stride=25, swing=20, lean=4.0, armL_fwd=None, armR_fwd=None, out=9, elbow=16, z=None):
    """Quadratic Bezier walk; p0,p1,p2 are 2D (x,y) or 3D."""
    if len(p0) == 2: p0 = (*p0, 0.0); p1 = (*p1, 0.0); p2 = (*p2, 0.0)
    raw = max(0.0, min(1.0, (f - f0) / max(1, f1 - f0)))
    cur = L.bez(p0, p1, p2, raw); nxt = L.bez(p0, p1, p2, min(1.0, raw + 0.01)); prv = L.bez(p0, p1, p2, max(0.0, raw - 0.01))
    d = (Vector(nxt) - Vector(prv)); yaw = degrees(atan2(d.x, -d.y)) if d.length > 1e-5 else 180.0
    phase = 2 * pi * cycles * raw
    if raw <= 0.0:
        # start pose, tiny anticipation
        L.set_pose(rig, loc=(p0[0], p0[1], p0[2]), yaw=yaw, lean=lean + 1.5, armL=(armL_fwd if armL_fwd is not None else 4, out, elbow), armR=(armR_fwd if armR_fwd is not None else 4, out, elbow), legL=(3, 5), legR=(-3, 5))
        return 0.0
    if raw >= 1.0:
        L.set_pose(rig, loc=(p2[0], p2[1], p2[2]), yaw=yaw, lean=lean * .45, twist=0, head=(-2, 0, 0),
                   armL=(armL_fwd if armL_fwd is not None else 4, out, elbow), armR=(armR_fwd if armR_fwd is not None else 4, out, elbow),
                   legL=(3, 5), legR=(-3, 5), bob=0.0)
        return 1.0
    taper = min(1.0, raw / 0.10, (1.0 - raw) / 0.12)
    L.walk_pose(rig, (pos := (cur[0], cur[1], cur[2])), yaw, phase, stride=stride * (0.3 + 0.7 * taper), arm_swing=swing * taper,
                armL_fwd=armL_fwd, armR_fwd=armR_fwd, lean=lean, armL_out=out, armR_out=out, elbow=elbow)
    return raw


def make_document(name, root_loc, w, h, title='ORIGINAL DEED', subtitle="MARA'S BAKERY  •  14 OAK STREET", seal=True, forged=True, stamp_target=False, rot_z=0.0):
    """Flat/portrait deed sheet in the XY plane (top normal +Z) with readable original typography.
    root_loc = (x,y,z_surface); text faces +Z (reads upright when camera is on -Y, looking +Y/down)."""
    x, y, z = root_loc
    root = bpy.data.objects.new(name + '_root', None); L.link(root); root.location = root_loc; root.rotation_euler = (0, 0, radians(rot_z)); root.empty_display_size = .1
    paper = L.textured('deed_paper', 'paper'); ink = L.principled('deed_ink', '#2a1a10', rough=0.72); red = L.principled('deed_red', '#a22522', rough=0.55); blue = L.principled('deed_blue', '#18516f', rough=0.5)
    gold = L.principled('deed_gold', '#b48831', metallic=0.7, rough=0.32)
    def T(n, body, lx, ly, size, mat=ink, font='serif', align='CENTER', rot=0, width=None, extrude=.0012):
        ob = L.text(name + '_' + n, body, (lx, ly, 0.009), size, mat, font=font, extrude=extrude, align=align, rot=None, facing='+z', parent=root, width=width)
        ob.location.z = 0.009; ob.rotation_euler = (0, 0, radians(rot)); return ob
    def line(n, pts, mat=ink, r=.003):
        ob = L.tube(name + '_' + n, [(px, py, 0.010) for px, py in pts], r, mat, parent=root, resolution=1); return ob
    # sheet + stacked paper edge
    L.cube(name + '_sheet', (0, 0, 0), (w, h, 0.012), paper, bevel=0.006, parent=root)
    L.cube(name + '_under', (0.018, -0.018, -0.009), (w, h, 0.008), L.principled('deed_paper_edge', '#b89a58', rough=0.8), bevel=0.004, parent=root, rot=(0, 0, 1.5))
    # ornamental border
    for sx in (-1, 1):
        line('borderV', [(sx * (w / 2 - .035), -h / 2 + .045), (sx * (w / 2 - .035), h / 2 - .045)], gold, .0025)
    for sy in (-1, 1):
        line('borderH', [(-w / 2 + .045, sy * (h / 2 - .038)), (w / 2 - .045, sy * (h / 2 - .038))], gold, .0025)
    ytop = h / 2 - .085
    T('title', title, 0, ytop, min(.090, w * .118), ink, 'serif', width=w * .82, extrude=.002)
    line('rule1', [(-w * .33, ytop - .060), (w * .33, ytop - .060)], ink, .003)
    T('sub', subtitle, 0, ytop - .105, min(.050, w * .064), red, 'serif', width=w * .78)
    T('sub2', 'STATE OF NEW YORK  •  COUNTY OF MIDNIGHT  •  RECORDED INSTRUMENT', 0, ytop - .145, min(.020, w * .026), ink, 'sans', width=w * .80)
    body_y = ytop - .205
    lines = ['ALL THAT CERTAIN LOT AND BUILDING KNOWN AS', 'MARA\'S BAKERY, 14 OAK STREET, MIDNIGHT CITY,', 'TOGETHER WITH ALL OVENS, FIXTURES AND APPURTENANCES', 'FOREVER, FREE AND CLEAR OF ALL ENCUMBRANCES.']
    for i, ln in enumerate(lines):
        T('body' + str(i), ln, 0, body_y - i * .040, min(.026, w * .034), ink, 'serif', width=w * .82)
    ysig = body_y - .205
    line('sigline', [(-w * .34, ysig - .035), (w * .34, ysig - .035)], ink, .0025)
    sig = T('signature', 'E. Vance', -w * .31, ysig + .008, min(.112, w * .145), red if forged else ink, 'script', align='LEFT', rot=-4)
    T('siglabel', 'AUTHORIZED SIGNATURE — PRESIDENT', 0, ysig - .068, min(.021, w * .028), ink, 'sans', width=w * .8)
    if forged:
        T('forged', 'FORGED', w * .16, ysig + .012, min(.072, w * .095), red, 'sans', rot=-8, extrude=.002)
        ring = L.torus(name + '_redring', (w * .06, ysig + .005, 0.011), w * .27, .0055, red, parent=root, useg=44, vseg=8); ring.scale = (1.0, .55, .25)
    if seal:
        sy = -h / 2 + .17
        # bank vault seal: concentric teal rings, emblem, lettering (flat on sheet)
        sealm = L.principled('seal_teal', '#1b6b7a', metallic=0.35, rough=0.32, emit='#1c91a6', estr=stamp_target and 0.0 or 0.45)
        r1 = L.torus(name + '_sealR1', (0, sy, 0.011), w * .20, .009, sealm, parent=root, useg=44, vseg=8); r1.scale = (1, 1, .25)
        r2 = L.torus(name + '_sealR2', (0, sy, 0.011), w * .165, .004, sealm, parent=root, useg=44, vseg=8); r2.scale = (1, 1, .25)
        T('sealTop', 'CITY BANK', 0, sy + w * .085, w * .072, sealm, 'serif', width=w * .24)
        T('sealMid', 'VAULT SEAL', 0, sy + .012, w * .060, sealm, 'sans', width=w * .26)
        T('sealBot', 'OFFICIAL', 0, sy - w * .075, w * .066, sealm, 'serif', width=w * .22)
        # small star ornaments
        for sx in (-1, 1): T('sealStar', '★', sx * w * .115, sy + .003, w * .050, sealm, 'sans')
        L.sphere(name + '_sealRivet', (0, sy - w * .007, 0.011), (w * .020, w * .020, .006), sealm, parent=root, seg=14, rings=8)
    return {'root': root, 'sig': sig}


def print_location(msg):
    print('BUILT', msg, flush=True)


def shot_01_skyline(frames, samples, res):
    row = BY_SHOT['skyline']
    L.new_scene('01_skyline', frames, samples, res)
    info = SP.build_exterior(bakery=False, sunrise=False, with_climbers=True, frames=frames)
    path = info['path']
    specs = [('leader', 'crewLead', 0.24, 0.070, 1.0, '#e6b292', 1.00),
             ('lookout', 'crewLook', 0.355, 0.075, 0.94, '#d69a77', 0.93),
             ('locksmith', 'crewLock', 0.47, 0.066, 0.97, '#c48a67', 0.96),
             ('muscle', 'crewMuscle', 0.585, 0.064, 1.08, '#9c6d52', 1.07)]
    rigs = []
    for outfit, nm, base, speed, sk, skt, bld in specs:
        p = L.build_person(nm, outfit, loc=(0, 9, 2), yaw=0, masked=True, skin_tone=skt, build=bld)
        rigs.append((p, outfit, base, speed, sk))
    for f in range(frames):
        u = f / max(1, frames - 1)
        for i, (p, outfit, base, speed, sk) in enumerate(rigs):
            s = min(0.985, base + speed * u + 0.012 * sin(f * 0.07 + i))
            pos = poly_sample(path, s); yaw = path_yaw(path, s)
            phase = f * 0.19 + i * 1.55 + s * 15
            sn, cs = sin(phase), cos(phase)
            L.set_pose(p, loc=(pos[0], pos[1] - 0.02, pos[2] + 0.035 + 0.035 * abs(sn)), yaw=yaw,
                       lean=15 + 3 * abs(sn), side_lean=-5 * sn, twist=5 * sn, head=(-12, 4 * sin(f * .06 + i), 2 * sn),
                       armL=(27 + 20 * sn, 9, 52 + 22 * max(0, cs)), armR=(37 - 19 * sn, 11, 58 + 24 * max(0, -cs)),
                       legL=(26 + 28 * sn, 32 + 34 * max(0, -cs)), legR=(26 - 28 * sn, 32 + 34 * max(0, cs)))
            L.key_character(p, f)
    cam = L.make_camera('cam1')
    def camfn(f, u):
        e = L.smooth(u)
        base = L.lerp((-1.75, -3.45, 1.08), (-0.22, -0.10, 2.10), e)
        tgt = L.lerp((0.20, 9.0, 3.80), (1.28, 8.95, 4.46), e)
        return {'loc': (base[0] + .040 * sin(f * .047), base[1], base[2] + .022 * sin(f * .06 + .4)),
                'target': (tgt[0] + .02 * sin(f * .05 + 1.2), tgt[1], tgt[2] + .025 * cos(f * .041)),
                'lens': 24.0 + 3.0 * e, 'focus': 9.2, 'fstop': 4.8, 'roll': -2.0 + 3.0 * e + .25 * sin(f * .036)}
    L.bake_camera(cam, frames, camfn)
    print_location('01_skyline')


def shot_02_approach(frames, samples, res):
    L.new_scene('02_approach', frames, samples, res)
    L.world('#040b17', 0.18, fog='#405a79', fog_density=0.005, anisotropy=.3, exposure=.25)
    info = SP.build_lobby(bakery=False, frames=frames)
    for ob in list(bpy.data.objects):
        if ob.name.startswith('lobbyDoorGlass'): bpy.data.objects.remove(ob, do_unlink=True)
    # staff at the two teller cages (root partly inside counters, legs hidden)
    staff = []
    t1 = L.build_person('tellerL', 'teller', loc=(-3.25, 6.45, -0.14), yaw=8, masked=False, skin_tone='#d9a07f', hair='#3b261b', build=.92, glasses=True)
    t2 = L.build_person('tellerR', 'teller', loc=(3.25, 6.45, -0.14), yaw=-8, masked=False, skin_tone='#8b5a42', hair='#1c1512', build=.96)
    g1 = L.build_person('guardL', 'guard', loc=(2.62, 6.35, -0.14), yaw=-4, masked=False, skin_tone='#c6906d', hair='#8b8b88', build=1.04)
    staff = [(t1, 0.0), (t2, 1.7), (g1, .7)]
    for f in range(frames):
        u = f / max(1, frames - 1); up = L.smooth(max(0.0, min(1.0, (u - 0.12) / 0.45)))
        for p, off in staff:
            # gradually raise hands and lean away as the four masks pass
            L.set_pose(p, loc=p['root'].location.copy(), yaw=p['root'].rotation_euler.z and 0 or 0, lean=-4 * up, side_lean=3 * sin(f * .03 + off) * up,
                       head=(4 - 5 * up, 16 * up * (1 if off else -1), -3 * up), armL=(6 + 92 * up, 10 + 8 * up, 20 + 38 * up),
                       armR=(8 + 88 * up, 10 + 8 * up, 22 + 38 * up), bob=.006 * sin(f * .08 + off))
            # keep intended yaws (set_pose reset yaw if passed 0, so restore explicit yaw)
        t1['root'].location = (-3.25, 6.45, -0.14); t1['root'].rotation_euler = (0, 0, radians(8))
        t2['root'].location = (3.25, 6.45, -0.14); t2['root'].rotation_euler = (0, 0, radians(-8))
        g1['root'].location = (2.62, 6.35, -0.14); g1['root'].rotation_euler = (0, 0, radians(-4))
        for p, off in staff: L.key_character(p, f)
    # four masked owners stride in through the open glass doors
    crew = [('crewLead', 'leader', 1.00, '#e6b292', (-0.18, 7.18, 0), (-0.22, 5.0, 0), (-0.22, 2.04, 0), 0, frames - 8, 4.15, 25, 23),
            ('crewLock', 'locksmith', .96, '#c48a67', (0.40, 7.36, 0), (0.60, 5.2, 0), (0.47, 2.46, 0), 2, frames - 5, 3.95, 24, 20),
            ('crewMuscle', 'muscle', 1.08, '#9c6d52', (-0.72, 7.46, 0), (-0.92, 5.35, 0), (-0.78, 2.75, 0), 4, frames - 3, 3.8, 24, 18),
            ('crewLook', 'lookout', .93, '#d69a77', (0.02, 7.56, 0), (0.18, 5.7, 0), (0.02, 3.22, 0), 6, frames - 1, 3.6, 23, 17)]
    rigs = []
    for nm, outfit, bld, skt, p0, p1, p2, f0, f1, cyc, stride, swing in crew:
        rigs.append((L.build_person(nm, outfit, masked=True, skin_tone=skt, build=bld), p0, p1, p2, f0, f1, cyc, stride, swing, nm))
    for f in range(frames):
        u = f / max(1, frames - 1)
        for p, p0, p1, p2, f0, f1, cyc, stride, swing, nm in rigs:
            raw = bez_walk(p, p0, p1, p2, f, f0, f1, cyc, stride=stride, swing=swing, lean=5.0, elbow=15, out=8)
            if nm == 'crewLook' and 0.28 < raw < 0.88:
                # glance up at the tracking security camera while everyone else stares ahead
                k = sin(pi * (raw - 0.28) / 0.60)
                p['head'].rotation_euler = (radians(-13 * k + 2), radians(5 * k), radians(24 * k))
            L.key_character(p, f)
    # animated CCTV cameras pan to follow the crew as they pass
    for i, c in enumerate(info['cctv']):
        root = c['root']
        for f in range(frames):
            u = f / max(1, frames - 1); e = L.smooth(u)
            pan = (-28 + 48 * e) if i == 0 else (26 - 50 * e)
            SP.aim(root, c['loc'], (c['loc'][0] * .45, c['loc'][1] - 2.2, 1.5), pan=pan, roll=0)
            root.keyframe_insert('rotation_quaternion', frame=f)
    cam = L.make_camera('cam2')
    def camfn(f, u):
        e = L.smooth(u)
        base = L.lerp((0.10, -3.05, 1.58), (0.0, -4.35, 1.70), e)
        tgt = L.lerp((0.0, 4.65, 2.04), (-0.05, 3.55, 1.78), e)
        return {'loc': (base[0] + .025 * sin(f * .045), base[1], base[2] + .015 * sin(f * .063 + .5)),
                'target': (tgt[0] + .02 * sin(f * .039 + 1), tgt[1], tgt[2] + .02 * sin(f * .05)),
                'lens': 24.5, 'focus': 5.2, 'fstop': 4.2, 'roll': -1.0 + 1.7 * e + 0.18 * sin(f * .03)}
    L.bake_camera(cam, frames, camfn)
    print_location('02_approach')


def shot_03_vault_door(frames, samples, res):
    L.new_scene('03_vault_door', frames, samples, res)
    L.world('#040d18', 0.25, fog='#4b6e8c', fog_density=0.014, anisotropy=.35, exposure=.3)
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    floor_m = L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06)
    amber = L.principled('amber_glow', '#ffbd68', emit='#ffad4f', estr=7, rough=0.3)
    # corridor shell
    L.cube('corrFloor', (0, -0.45, -0.06), (6.7, 9.6, 0.12), floor_m, bevel=0.02)
    L.cube('corrCeil', (0, -0.30, 5.20), (6.6, 9.7, 0.26), L.principled('corr_ceil', '#111c28', metallic=.3, rough=.5))
    for sx in (-1, 1):
        L.cube('corrWall', (sx * 3.12, -0.3, 2.55), (0.30, 9.6, 5.1), dark, bevel=0.03)
        for yy in [-3.6, -2.3, -1.0, 0.3, 1.9, 3.2]:
            L.cube('wallRib', (sx * 2.90, yy, 2.55), (0.15, 0.26, 5.0), steel, bevel=0.035)
            L.cube('wallRibTrim', (sx * 2.83, yy, 2.55), (0.035, 0.08, 4.5), dark, bevel=0.015)
        for zz, rr in ((4.58, .07), (4.34, .035), (.64, .09)):
            L.tube('corrPipe', [(sx * 2.78, -4.9, zz), (sx * 2.78, 4.55, zz)], rr, steel, resolution=3)
        for yy in (-2.8, -0.1, 2.7):
            L.sphere('corrSconce', (sx * 2.78, yy, 3.45), (0.07, 0.12, 0.19), amber, seg=14, rings=8)
            L.point('corrSconceLight', (sx * 2.55, yy, 3.45), '#ffae58', 38, radius=.25, shadow=False)
    for yy in (-2.4, .2, 2.9):
        L.cube('ceilBeam', (0, yy, 5.0), (6.3, 0.24, 0.30), steel, bevel=0.035)
    # back wall around the vault portal + steel bezel/frame
    for sx in (-1, 1):
        L.cube('backWallSide', (sx * (1.35 + 0.925), 4.64, 2.55), (1.85, 0.36, 5.1), dark, bevel=0.025)
    L.cube('backWallTop', (0, 4.64, 4.325), (2.7, 0.36, 1.55), dark, bevel=0.025)
    L.torus('portalBezelRing', (0, 4.38, 1.85), 1.82, 0.13, steel, rot=(90, 0, 0), useg=64, vseg=12)
    L.torus('portalRing', (0, 4.25, 1.85), 1.64, 0.085, L.textured('brass_brushed', 'brass_brushed'), rot=(90, 0, 0), useg=64, vseg=12)
    SP.opening_frame('portalFrame', (0, 4.52, 1.85), 2.70, 3.38, frame=.28, mat=dark)
    # interior vault space behind the door
    L.cube('vaultFloor', (0, 7.5, -0.06), (5.4, 6.2, 0.12), floor_m, bevel=0.02)
    L.cube('vaultCeil', (0, 7.5, 5.12), (5.4, 6.2, 0.24), L.principled('corr_ceil', '#111c28', metallic=.3, rough=.5))
    for sx in (-1, 1):
        L.cube('vaultWall', (sx * 2.72, 7.5, 2.52), (0.28, 6.2, 5.1), dark, bevel=0.03)
    L.cube('vaultBack', (0, 10.25, 2.5), (5.8, 0.35, 5.2), dark)
    SP.deposit_wall((0.05, 9.98, 2.45), cols=6, rows=5, box_w=.50, box_h=.27, gap=.045, focus_num=7, name='vDeposit')
    L.cash_pallet('cashInA', (-1.05, 7.05, 0.04), cols=4, rows=4, layers=13, rot_z=9)
    L.cash_pallet('cashInB', (1.02, 8.25, 0.04), cols=4, rows=4, layers=15, rot_z=-8)
    L.cash_pallet('cashInC', (1.90, 6.55, 0.04), cols=3, rows=4, layers=11, rot_z=12)
    L.cash_pallet('cashInD', (-1.85, 8.75, 0.04), cols=3, rows=3, layers=10, rot_z=-12)
    # gold shelf inside right wall
    L.cube('goldTable', (2.35, 7.5, 1.0), (0.55, 2.4, 0.08), steel, bevel=0.02)
    for k in range(5):
        L.gold_bar('goldBar', (2.35, 6.6 + k * 0.42, 1.09), (0.36, 0.17, 0.09), rot_z=15 if k % 2 else -8)
    L.spot('vaultGoldSpot', (0, 6.3, 4.45), (0.15, 7.8, 0.8), '#ffe3a6', 1500, size=62, blend=0.55, radius=.2)
    L.spot('vaultBackTeal', (0, 5.9, 4.0), (0.05, 9.9, 2.4), '#6cdbcf', 560, size=58, blend=0.6, radius=.25)
    L.point('vaultGlowFill', (0, 7.2, 2.6), '#ffd07a', 180, radius=.6, shadow=False)
    # hazard strip floor dressing
    for i in range(9):
        L.cube('hazard', (-1.6 + i * 0.40, 2.55, 0.006), (0.24, 0.72, 0.012), L.principled('hazard_yellow', '#d6a025' if i % 2 == 0 else '#0b0e12', rough=.45, emit='#d6a025', estr=.04 if i % 2 == 0 else 0.0))
    # giant round vault door and its open animation
    vd = SP.vault_door((0, 4.18, 1.85), radius=1.68, name='mainVaultDoor')
    door = vd['pivot']; door.rotation_mode = 'XYZ'
    for f in range(frames):
        t = L.ease_out(max(0.0, min(1.0, (f - 10) / 54)))
        ang = -106.0 * t
        if f > 64:
            ang += 3.0 * math.exp(-(f - 64) / 9.0) * sin((f - 64) * 0.85)
        door.rotation_euler = (0, 0, radians(ang)); door.keyframe_insert('rotation_euler', frame=f)
    L.point('beaconLight', (-1.55, 4.15, 3.78), '#ff3d30', 52, radius=.3, shadow=False)
    L.sphere('beacon', (-1.55, 4.22, 3.78), (0.09, 0.09, 0.12), L.principled('beacon_red', '#ff3b2c', emit='#ff2c20', estr=12, rough=.25), seg=14, rings=8)
    # lights: cool camera-side fill, warm sconces, moving red bounce
    L.area('corrFill', (0.2, -3.3, 4.3), (0.2, 3.0, 1.7), '#79b7ff', 520, size=4.0, size_y=3.0)
    L.area('corrWarmBounce', (-2.2, 1.2, 2.2), (0.4, 3.2, 1.3), '#ffb368', 260, size=2.0, shadow=False)
    for f in range(frames):
        u = f / max(1, frames - 1)
        L.point  # lights keyed below
    # crew enters past the opening door into the vault
    crew = [('crewLead', 'leader', 1.00, '#e6b292', (1.72, 1.65, 0), (0.66, 3.20, 0), (0.28, 6.35, 0), 22, frames - 12, 3.55, 25, 22),
            ('crewLock', 'locksmith', .96, '#c48a67', (1.96, 0.92, 0), (0.92, 2.80, 0), (0.95, 5.95, 0), 31, frames - 8, 3.25, 24, 20),
            ('crewMuscle', 'muscle', 1.08, '#9c6d52', (1.92, 0.20, 0), (1.10, 2.35, 0), (1.58, 5.62, 0), 41, frames - 4, 3.1, 24, 18),
            ('crewLook', 'lookout', .93, '#d69a77', (2.12, -0.55, 0), (1.34, 1.85, 0), (1.88, 5.12, 0), 52, frames - 1, 2.9, 23, 17)]
    rigs = []
    for nm, outfit, bld, skt, p0, p1, p2, f0, f1, cyc, stride, swing in crew:
        rigs.append((L.build_person(nm, outfit, masked=True, skin_tone=skt, build=bld), p0, p1, p2, f0, f1, cyc, stride, swing, nm))
    for f in range(frames):
        for p, p0, p1, p2, f0, f1, cyc, stride, swing, nm in rigs:
            bez_walk(p, p0, p1, p2, f, f0, f1, cyc, stride=stride, swing=swing, lean=4.5, elbow=15, out=8)
            L.key_character(p, f)
    cam = L.make_camera('cam3')
    def camfn(f, u):
        e = L.smooth(u)
        base = L.lerp((0.06, -3.55, 1.72), (0.0, -2.25, 1.72), e)
        tgt = L.lerp((0.0, 4.50, 1.86), (-0.05, 4.72, 1.82), e)
        return {'loc': (base[0] + .022 * sin(f * .05), base[1], base[2] + .015 * sin(f * .062)),
                'target': (tgt[0] + .018 * sin(f * .042 + .8), tgt[1], tgt[2] + .015 * sin(f * .051)),
                'lens': 24.5 + 1.5 * e, 'focus': 6.0, 'fstop': 4.6, 'roll': -1.5 + 2.4 * e + .2 * sin(f * .03)}
    L.bake_camera(cam, frames, camfn)
    print_location('03_vault_door')


def shot_04_vault_cash(frames, samples, res):
    L.new_scene('04_vault_cash', frames, samples, res)
    L.world('#040d18', 0.24, fog='#496781', fog_density=0.011, anisotropy=.3, exposure=.3)
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    floor_m = L.principled('vault_floor', '#16212d', metallic=0.62, rough=0.14, coat=0.45)
    L.cube('vFloor', (0, 2.8, -0.06), (7.0, 7.6, 0.12), floor_m, bevel=0.02)
    L.cube('vCeil', (0, 2.8, 5.08), (7.0, 7.6, 0.24), L.principled('corr_ceil', '#111c28', metallic=.3, rough=.5))
    for sx in (-1, 1):
        L.cube('vSide', (sx * 3.55, 2.8, 2.5), (0.30, 7.6, 5.1), dark, bevel=0.03)
        for yy in (0.4, 1.8, 3.2, 4.6):
            L.cube('vSideRib', (sx * 3.33, yy, 2.5), (0.16, 0.26, 4.9), steel, bevel=0.03)
    L.cube('vBack', (0, 6.50, 2.5), (7.3, 0.34, 5.15), dark, bevel=0.03)
    for yy in (0.3, 2.6, 4.9):
        L.cube('vBeam', (0, yy, 4.96), (7.0, 0.24, 0.28), steel, bevel=0.03)
    # right: safe-deposit wall; left: cash pallets
    wall = SP.deposit_wall((1.38, 6.23, 2.10), cols=4, rows=5, box_w=.46, box_h=.26, gap=.045, focus_num=7, name='boxes4')
    L.cash_pallet('cashA', (-1.95, 4.35, 0.04), cols=3, rows=4, layers=14, rot_z=8)
    L.cash_pallet('cashB', (-0.85, 5.45, 0.04), cols=3, rows=3, layers=11, rot_z=-8)
    L.cash_pallet('cashC', (-1.35, 2.40, 0.04), cols=3, rows=3, layers=8, rot_z=17)
    L.cash_pallet('cashD', (2.85, 1.80, 0.04), cols=2, rows=3, layers=9, rot_z=-13)
    # steel trolley with gold bars (left mid)
    L.cube('trolleyTop', (-2.75, 5.80, 1.02), (0.62, 1.4, 0.07), steel, bevel=0.02)
    for k in range(5):
        L.gold_bar('goldBar4', (-2.75, 5.28 + k * 0.26, 1.115), (0.35, 0.16, 0.09), rot_z=8 if k % 2 else -6)
    # lighting
    L.area('cashKey', (-2.6, 2.2, 4.2), (-1.6, 4.4, 1.2), '#ffd898', 520, size=3.0, size_y=2.5)
    L.spot('cashWarm', (-1.2, 3.0, 4.6), (-1.4, 4.3, 1.0), '#ffd085', 900, size=55, blend=.55, radius=.2)
    L.spot('boxTeal', (1.15, 3.7, 4.5), (1.35, 6.2, 2.4), '#6ad9d0', 520, size=54, blend=.55, radius=.2)
    L.point('boxGoldFill', (1.5, 5.9, 2.6), '#ffce7c', 90, radius=.4, shadow=False)
    L.area('warmFrontKey', (-0.6, 0.4, 3.4), (0.35, 4.6, 1.35), '#ffd2a0', 430, size=3.0, size_y=2.6, shadow=False)
    L.area('backwash', (0, 2.0, 3.0), (0.2, 5.0, 1.2), '#4d8dc9', 130, size=3.0, size_y=3.0, shadow=False)
    # crew (diagonal formation with the leader peeling toward box seven)
    crew = [('crewLead', 'leader', 1.00, '#e6b292', (-0.95, 2.00, 0), (-0.75, 4.30, 0), (0.76, 5.74, 0), 0, 92, 3.3, 24, 22, 134.0),
            ('crewLock', 'locksmith', .96, '#c48a67', (-0.15, 1.75, 0), (-0.05, 4.40, 0), (1.22, 5.86, 0), 5, 100, 3.0, 23, 20, 168.0),
            ('crewMuscle', 'muscle', 1.08, '#9c6d52', (0.55, 1.15, 0), (0.70, 4.10, 0), (1.92, 5.36, 0), 10, 106, 2.9, 23, 18, 158.0),
            ('crewLook', 'lookout', .93, '#d69a77', (-1.95, 1.05, 0), (-1.55, 1.72, 0), (-1.10, 2.12, 0), 0, 56, 1.5, 21, 15, -22.0)]
    rigs = []
    for nm, outfit, bld, skt, p0, p1, p2, f0, f1, cyc, stride, swing, yend in crew:
        rigs.append((L.build_person(nm, outfit, masked=True, skin_tone=skt, build=bld), p0, p1, p2, f0, f1, cyc, stride, swing, nm, yend))
    for f in range(frames):
        u = f / max(1, frames - 1)
        for p, p0, p1, p2, f0, f1, cyc, stride, swing, nm, yend in rigs:
            raw = bez_walk(p, p0, p1, p2, f, f0, f1, cyc, stride=stride, swing=swing, lean=4.2, elbow=14, out=8)
            if raw >= 1.0:
                # final poses: leader points clearly at box seven; others look toward the deposit wall
                if nm == 'crewLead':
                    L.set_pose(p, loc=p['root'].location.copy(), yaw=yend, lean=5, twist=-8, head=(-10, 8, -2),
                               armL=(96, 20, 8), armR=(8, 11, 28), legL=(5, 4), legR=(-4, 6), bob=.005 * sin(f * .06))
                elif nm == 'crewLock':
                    L.set_pose(p, loc=p['root'].location.copy(), yaw=yend, lean=2, twist=6, head=(-9, -10, 2),
                               armL=(12, 9, 25), armR=(58, 10, 42), legL=(3, 4), legR=(-2, 5), bob=.006 * sin(f * .06 + 1))
                elif nm == 'crewMuscle':
                    L.set_pose(p, loc=p['root'].location.copy(), yaw=yend, lean=3, twist=0, head=(-8, 0, 2),
                               armL=(34, 12, 42), armR=(12, 10, 32), legL=(5, 4), legR=(-4, 5), bob=.007 * sin(f * .055 + 2))
                else:
                    L.set_pose(p, loc=(-1.10, 2.15, 0), yaw=-22, lean=6, side_lean=-4, twist=-8, head=(8, -25 + 6 * sin(f * .04), 0),
                               armL=(10, 10, 28), armR=(26 + 8 * sin(f * .05), 10, 38), legL=(8, 5), legR=(-6, 7), bob=.005 * sin(f * .07))
            L.key_character(p, f)
    cam = L.make_camera('cam4')
    def camfn(f, u):
        e = L.smooth(min(1.0, max(0.0, (u - 0.12) / 0.78)))
        base = L.lerp((-0.55, -1.15, 1.58), (-0.08, -0.68, 1.72), e)
        tgt = L.lerp((-1.35, 4.4, 1.72), (1.20, 6.08, 2.10), e)
        return {'loc': (base[0] + .03 * sin(f * .045), base[1], base[2] + .02 * sin(f * .06 + .5)),
                'target': (tgt[0] + .025 * sin(f * .04 + .7), tgt[1], tgt[2] + .02 * sin(f * .047)),
                'lens': 24.5 + 2.5 * e, 'focus': 4.6 + 1.6 * e, 'fstop': 3.6, 'roll': -1.8 + 2.6 * e + .2 * sin(f * .033)}
    L.bake_camera(cam, frames, camfn)
    print_location('04_vault_cash')


def shot_05_cash_skip(frames, samples, res):
    L.new_scene('05_cash_skip', frames, samples, res)
    L.world('#040d17', 0.22, fog='#476380', fog_density=0.011, anisotropy=.3, exposure=.3)
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    floor_m = L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06)
    L.cube('vFloor', (0, 2.3, -0.06), (7.0, 8.4, 0.12), floor_m, bevel=0.02)
    L.cube('vCeil', (0, 2.3, 5.05), (7.0, 8.4, 0.24), L.principled('corr_ceil', '#111c28', metallic=.3, rough=.5))
    for sx in (-1, 1): L.cube('vSide', (sx * 3.50, 2.3, 2.5), (0.30, 8.4, 5.1), dark, bevel=0.03)
    L.cube('vBack', (0, 5.95, 2.5), (7.2, 0.34, 5.15), dark, bevel=0.03)
    for yy in (0.6, 2.8, 5.0): L.cube('vBeam', (0, yy, 4.94), (7.0, 0.24, 0.28), steel, bevel=0.03)
    SP.deposit_wall((1.25, 5.62, 2.10), cols=4, rows=5, box_w=.46, box_h=.27, gap=.045, focus_num=7, name='boxes5')
    # stainless cash table, stacks of hundred-dollar bricks, touchable in the foreground
    L.cube('cashTable', (-1.16, 2.02, 0.39), (1.76, 1.02, 0.76), L.principled('table_base', '#43525f', metallic=.45, rough=.38), bevel=.04)
    L.cube('cashTableTop', (-1.16, 2.02, 0.80), (1.88, 1.12, 0.06), steel, bevel=.025)
    L.cube('cashTableTrim', (-1.16, 1.505, 0.70), (1.80, 0.035, 0.055), L.principled('table_trim_gold', '#c2933f', metallic=.8, rough=.3), bevel=0.015)
    stack_plan = [(-1.56, 1.72, 3), (-1.03, 1.72, 4), (-1.56, 2.06, 2), (-1.03, 2.06, 5), (-1.56, 2.40, 4), (-1.03, 2.40, 3)]
    for si, (sx0, sy0, nn) in enumerate(stack_plan):
        for k in range(nn):
            L.banknote_stack(f'cashBrick{si}_{k}', (sx0 + .005 * sin(k * 2.1 + si), sy0, 0.83 + 0.052 + k * 0.099), (0.47, 0.28, 0.098), rot_z=(-3 + 1.5 * sin(k + si)), label=(k == nn - 1))
    # a few loose bills that drift on the air but stay on the stacks
    floating = []
    for i, (bx, by, bz, rz) in enumerate([(-1.03, 2.06, 1.36, 18), (-1.56, 2.40, 1.27, -24), (-1.20, 1.88, 1.42, 44)]):
        ob = L.cube(f'looseBill{i}', (bx, by, bz), (0.24, 0.115, 0.006), L.textured('cash_green', 'cash'), bevel=0.002, rot=(0, 0, rz))
        floating.append((ob, (bx, by, bz), rz, i))
    L.cash_pallet('cashBack5', (-2.15, 4.35, 0.04), cols=3, rows=3, layers=12, rot_z=10)
    # lights
    L.spot('cashKey5', (-0.7, 1.2, 4.35), (-1.25, 2.0, 0.95), '#ffd48e', 880, size=56, blend=.55, radius=.2)
    L.spot('boxTeal5', (1.25, 3.4, 4.4), (1.25, 5.62, 2.2), '#57cfc9', 520, size=52, blend=.55, radius=.2)
    L.point('boxLamp5', (1.55, 5.35, 2.62), '#ffcc78', 45, radius=.3, shadow=False)
    L.area('crewFill5', (0.2, 0.1, 3.1), (0.25, 3.35, 1.3), '#ffd4a6', 120, size=2.6, size_y=2.2, shadow=False)
    L.area('cashSoft5', (-1.8, 2.6, 3.0), (-1.1, 2.2, 1.1), '#ffe1ae', 160, size=2.4, shadow=False)
    L.area('rimCool5', (2.2, 1.4, 2.9), (0.25, 3.25, 1.35), '#7abfff', 230, size=2.0, size_y=2.0)
    # two crew: the muscle reaches for cash, the leader stops him and redirects to box seven
    lead = L.build_person('lead5', 'leader', loc=(-0.04, 3.22, 0), yaw=0, masked=True, skin_tone='#e6b292', build=1.0)
    musc = L.build_person('musc5', 'muscle', loc=(-0.62, 3.22, 0), yaw=0, masked=True, skin_tone='#9c6d52', build=1.08)
    for f in range(frames):
        u = f / max(1, frames - 1)
        for ob, b, rz, i in floating:
            lift = (0.055 + 0.035 * sin(f * .085 + i * 1.7)) * (0.4 + 0.6 * L.smoothstep(0, .4, u))
            ob.location = (b[0] + .035 * sin(f * .05 + i), b[1] + .02 * cos(f * .04 + i * 2), b[2] + lift)
            ob.rotation_euler = (radians(8 + 7 * sin(f * .07 + i)), radians(10 * sin(f * .06 + i * 1.5)), radians(rz + 9 * sin(f * .045 + i)))
            ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)
        reach = L.smoothstep(8, 42, f) * (1 - L.smoothstep(64, 86, f))
        catch = L.smoothstep(44, 62, f) * (1 - L.smoothstep(76, 94, f))
        shame = L.smoothstep(58, 74, f) * (1 - L.smoothstep(88, 100, f))
        look_lead = L.smoothstep(40, 56, f) * (1 - L.smoothstep(84, 98, f))
        look_musc = L.smoothstep(56, 68, f) * (1 - L.smoothstep(84, 96, f))
        shake = sin((f - 66) * .34) * 11 * L.smoothstep(64, 72, f) * (1 - L.smoothstep(80, 90, f))
        hover = .5 + .5 * sin(f * .12)
        if f < 96:
            # muscle's hand hovers just over the top stack, tempted; leader's arm bars him from the cash
            L.set_pose(lead, loc=(-0.04, 2.96, 0), yaw=0, lean=2 + 9 * catch, side_lean=-4 * catch, twist=-9 * catch,
                       head=(2, -24 * look_lead + shake, -2 * look_lead), armL=(6 + 40 * catch, 10 + 38 * catch, 20 + 22 * catch + 4 * sin(f * .08)),
                       armR=(5, 9, 24), legL=(2, 4), legR=(-2, 5), bob=.005 * sin(f * .07))
            L.set_pose(musc, loc=(-0.66, 3.28, 0), yaw=0, lean=2 + 14 * reach - 7 * shame, side_lean=-4 * reach, twist=-8 * reach,
                       head=(8 * reach, -19 * look_musc - 3 * shame, 0), armL=(6 + 45 * reach - 12 * shame + 2 * hover * reach, 10 + 44 * reach - 16 * shame + 4 * hover * reach, 20 + 2 * reach + 4 * hover * reach - 6 * shame),
                       armR=(4, 10, 24), legL=(3, 4), legR=(-3, 5), bob=.006 * sin(f * .07 + 1))
        else:
            raw_l = bez_walk(lead, (-0.04, 2.96, 0), (0.38, 4.10, 0), (1.28, 5.36, 0), f, 96, 150, 2.25, stride=25, swing=19, lean=4.5, elbow=15, out=8)
            raw_m = bez_walk(musc, (-0.66, 3.28, 0), (0.22, 4.55, 0), (1.72, 5.20, 0), f, 100, 153, 2.05, stride=24, swing=17, lean=4.2, elbow=15, out=8)
            if raw_l >= 1.0:
                L.set_pose(lead, loc=(1.28, 5.36, 0), yaw=162, lean=6, twist=-5, head=(-12, 8, 0), armL=(96, 20, 7), armR=(6, 10, 24), legL=(4, 4), legR=(-3, 6), bob=.005 * sin(f * .07))
            if raw_m >= 1.0:
                L.set_pose(musc, loc=(1.72, 5.20, 0), yaw=152, lean=4, twist=-3, head=(-8, 0, 2), armL=(12, 11, 28), armR=(8, 11, 32), legL=(4, 4), legR=(-3, 6), bob=.006 * sin(f * .07 + 1))
        L.key_character(lead, f); L.key_character(musc, f)
    cam = L.make_camera('cam5')
    def camfn(f, u):
        e = L.smooth(max(0.0, min(1.0, (f - 24) / (frames - 34))))
        base = L.lerp((0.20, -1.62, 1.39), (0.64, -1.20, 1.66), e)
        tgt = L.lerp((-0.52, 2.55, 1.29), (0.94, 5.18, 1.96), e)
        return {'loc': (base[0] + .022 * sin(f * .045), base[1], base[2] + .015 * sin(f * .06 + .4)),
                'target': (tgt[0] + .018 * sin(f * .04 + 1), tgt[1], tgt[2] + .016 * sin(f * .05)),
                'lens': 27.0 + 2.5 * e, 'focus': 3.8, 'fstop': 3.4, 'roll': -1.2 + 2.0 * e + .18 * sin(f * .032)}
    L.bake_camera(cam, frames, camfn)
    print_location('05_cash_skip')


def shot_06_box7(frames, samples, res):
    L.new_scene('06_box7', frames, samples, res)
    L.world('#030b14', 0.20, fog='#405a72', fog_density=0.015, anisotropy=.35, exposure=.32)
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    L.cube('b7Wall', (0, 2.62, 2.2), (5.4, 0.36, 4.8), dark, bevel=0.04)
    L.cube('b7Floor', (0, 1.2, -0.06), (5.4, 3.6, 0.12), L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06), bevel=0.02)
    for sx in (-1, 1):
        L.cube('b7Side', (sx * 2.55, 1.3, 2.4), (0.3, 3.4, 4.9), steel, bevel=0.04)
    wall = SP.deposit_wall((0.28, 2.42, 1.94), cols=4, rows=5, box_w=.52, box_h=.285, gap=.05, focus_num=7, name='heroBoxes')
    fx = wall['focus']; focus = fx['pos']; door = fx['pivot']; paper = fx['paper']
    # dress the revealed paper as a legible yellow deed (children inherit its slide-out animation)
    paper_mat = L.principled('hero_deed_yellow', '#f4d37c', rough=.68, emit='#ffcb55', estr=.28)
    paper.data.materials.clear(); paper.data.materials.append(paper_mat)
    dink = L.principled('hero_deed_ink', '#2a1a10', rough=.72); dred = L.principled('hero_deed_red', '#9f2321', rough=.52)
    L.text('b7DeedTop', 'ORIGINAL', (0, -0.010, 0.073), .026, dink, font='sans', extrude=.002, facing='-y', parent=paper, width=.25)
    L.text('b7DeedMain', 'DEED', (0, -0.011, 0.022), .095, dred, font='serif', extrude=.004, facing='-y', parent=paper, width=.27)
    L.text('b7DeedSub', "MARA'S BAKERY", (0, -0.010, -0.036), .027, dink, font='serif', extrude=.002, facing='-y', parent=paper, width=.25)
    L.text('b7DeedBot', 'SAFE DEPOSIT BOX 7', (0, -0.010, -0.066), .017, dink, font='sans', extrude=.0015, facing='-y', parent=paper, width=.23)
    L.sphere('b7DeedSeal', (0.105, -0.008, -0.052), (.031, .010, .031), L.principled('wax_red', '#a51e23', rough=.35, coat=.4), parent=paper, seg=18, rings=10)
    L.tube('b7DeedRibbon', [(0.082, -0.011, -0.060), (0.068, -0.013, -0.084), (0.054, -0.009, -0.100)], .008, L.principled('ribbon_red', '#8f1b20', rough=.55), parent=paper, resolution=2)
    # small steel step (the leader climbs up to reach box seven)
    L.cube('step', (0.67, 1.92, 0.05), (0.72, 0.62, 0.10), steel, bevel=0.025)
    # warm-dust motes drifting in the spotlight
    rng = random.Random(6); motes = []
    for i in range(18):
        m = L.sphere(f'mote{i}', (focus[0] + rng.uniform(-.65, .65), 2.0 + rng.uniform(-.3, .5), 1.75 + rng.uniform(-.15, .9)), rng.uniform(.006, .014), L.principled('mote_gold', '#ffe2a0', emit='#ffd58b', estr=6, rough=0.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    # hero lighting: cool vault spill, tight warm pool on box seven, soft edge on the leader
    L.area('boxCoolWash', (0.3, 0.6, 3.9), (0.3, 2.42, 2.0), '#5ebacb', 75, size=2.8, size_y=2.4)
    L.spot('boxSpot', (focus[0] - .15, 0.8, 3.3), (focus[0], 2.35, focus[2]), '#ffe4ab', 320, size=34, blend=.55, radius=.13)
    L.point('boxGlint', (focus[0], 2.05, focus[2] + .05), '#ffbd5a', 14, radius=.18, shadow=False)
    L.area('leadRim6', (2.3, 0.8, 3.2), (0.8, 1.9, 1.55), '#ffd0a0', 135, size=1.8, shadow=False)
    L.area('leadCool6', (-1.8, 0.8, 2.8), (0.6, 1.9, 1.7), '#84c8ff', 160, size=2.0, size_y=1.8)
    print('FOCUS', fx['pos'], flush=True)
    lead = L.build_person('lead6', 'leader', loc=(0.68, 1.92, 0.10), yaw=180, masked=True, skin_tone='#e6b292', build=1.0)
    door.rotation_mode = 'XYZ'
    paper0 = paper.location.copy()
    for f in range(frames):
        u = f / max(1, frames - 1)
        # box swings open on its own hinge
        ot = L.smoothstep(22, 62, f)
        door.rotation_euler = (0, 0, radians(-106 * ot + (3.0 * math.exp(-(f - 62) / 9) * sin((f - 62) * .9) if f > 62 else 0)))
        door.keyframe_insert('rotation_euler', frame=f)
        # the yellow deed slides out toward the robber's glove
        out = L.smoothstep(92, 150, f)
        paper.location = (paper0[0] + .015 * out, paper0[1] - .24 * out, paper0[2] + .035 * out + .006 * sin(f * .14) * out)
        paper.rotation_euler = (radians(2 * sin(f * .11) * out), radians(-8 * out), radians(5 * sin(f * .09) * out))
        paper.keyframe_insert('location', frame=f); paper.keyframe_insert('rotation_euler', frame=f)
        # light on the deed counter (slightly pulses when revealed)
        glint = 11 + 10 * ot * (.75 + .25 * sin(f * .16))
        gl = bpy.data.objects.get('boxGlint')
        if gl: gl.data.energy = glint; gl.data.keyframe_insert('energy', frame=f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .05 * sin(f * .03 + ph), pos[1] + .03 * cos(f * .027 + ph), pos[2] + .04 * sin(f * .04 + ph * 1.4))
            m.keyframe_insert('location', frame=f)
        # leader reaches up, pulls the box, draws the deed toward himself
        raise_t = L.smoothstep(0, 28, f)
        pull = L.smoothstep(96, 146, f)
        L.set_pose(lead, loc=(0.68, 1.92, 0.10), yaw=180, lean=5 + 5 * raise_t - 3 * pull, side_lean=-5 - 2 * raise_t, twist=-10 * raise_t + 6 * pull,
                   head=(-13 - 4 * raise_t + 2 * sin(f * .05), -12 + 6 * pull, 2),
                   armL=(14 + 6 * pull, 11, 36 + 10 * pull),
                   armR=(114 - 20 * pull + 2 * sin(f * .08), -4 - 6 * pull, 44 - 18 * pull + 3 * sin(f * .07)),
                   legL=(4, 4), legR=(-3, 5), bob=.006 * sin(f * .065))
        L.key_character(lead, f)
    cam = L.make_camera('cam6')
    def camfn(f, u):
        e = L.smooth(u)
        mid = L.smoothstep(.18, .68, u)
        base = L.lerp((-0.18, -1.55, 1.90), (0.36, -0.92, 2.03), mid)
        base = L.lerp(base, (0.48, -0.30, 2.15), e)
        tgt = L.lerp((0.42, 2.38, 2.04), (0.55, 2.40, 2.16), mid)
        tgt = L.lerp(tgt, (0.555, 2.35, 2.235), e)
        return {'loc': (base[0] + .02 * sin(f * .045), base[1], base[2] + .012 * sin(f * .06 + .5)),
                'target': (tgt[0] + .015 * sin(f * .041 + 1), tgt[1], tgt[2] + .012 * sin(f * .05)),
                'lens': 34.0 + 6.0 * mid + 5.0 * e, 'focus': L.lerp(4.0, 2.65, e), 'fstop': L.lerp(3.2, 2.1, e), 'roll': -1.4 + 2.6 * e + .16 * sin(f * .033)}
    L.bake_camera(cam, frames, camfn)
    print_location('06_box7')


def shot_07_deed(frames, samples, res):
    L.new_scene('07_deed', frames, samples, res)
    L.world('#050e18', 0.22, fog='#4a647c', fog_density=0.014, anisotropy=.35, exposure=.32)
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    floor_m = L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06)
    L.cube('dFloor', (0, 2.8, -0.06), (7, 8.5, .12), floor_m, bevel=.02)
    L.cube('dBack', (0, 5.5, 2.6), (7.5, .4, 5.3), dark)
    for sx in (-1, 1): L.cube('dSide', (sx * 3.4, 2.4, 2.6), (.3, 6.4, 5.2), dark)
    L.cube('dCeil', (0, 2.4, 5.15), (7.2, 6.6, .24), L.principled('corr_ceil', '#111c28', metallic=.3, rough=.5))
    SP.deposit_wall((0.2, 5.28, 2.30), cols=6, rows=5, box_w=.48, box_h=.27, gap=.045, focus_num=7, name='deedBackBoxes')
    L.cash_pallet('deedCashL', (-2.35, 3.4, .04), cols=3, rows=4, layers=13, rot_z=12)
    L.cash_pallet('deedCashR', (2.35, 3.8, .04), cols=3, rows=4, layers=11, rot_z=-13)
    L.gold_bar('dGold', (1.9, 2.2, 0.95), (0.5, .2, .11), rot_z=25) if False else None
    # background bokeh lights
    L.spot('deedBackWarm', (-2, 3.2, 4.5), (-1.4, 4.0, 1.0), '#ffd28a', 900, size=60, blend=.6, radius=.25)
    L.spot('deedBackTeal', (1.2, 3.2, 4.5), (1.1, 5.3, 2.3), '#59cfc4', 620, size=55, blend=.6, radius=.25)
    L.point('deedBackGold', (.9, 4.8, 2.5), '#ffbe62', 85, radius=.35, shadow=False)
    # the glowing yellow deed held in both hands in front of the masked leader
    paper_root = bpy.data.objects.new('deedRoot', None); L.link(paper_root); paper_root.location = (0, 0.22, 1.355); paper_root.empty_display_size = .08
    paper_root.rotation_euler = (radians(-7), radians(2), radians(-2))
    sheet = L.textured('deed_paper', 'paper'); ink = L.principled('deed_ink', '#2a1a10', rough=0.7); red = L.principled('deed_red', '#a22522', rough=0.5); gold = L.principled('deed_gold', '#b48831', metallic=.7, rough=.3)
    L.cube('deedSheet', (0, 0, 0), (0.50, 0.014, 0.62), sheet, bevel=0.006, parent=paper_root)
    L.cube('deedEdge', (0.012, 0.004, -0.012), (0.50, 0.010, 0.62), L.principled('deed_paper_edge', '#b89a58', rough=.8), bevel=0.004, parent=paper_root, rot=(0, 0, 1.4))
    def PT(n, body, lx, lz, size, mat=ink, font='serif', width=None, align='CENTER', rz=0):
        ob = L.text('d_' + n, body, (lx, -0.010, lz), size, mat, font=font, extrude=.0012, align=align, facing='-y', parent=paper_root, width=width)
        ob.rotation_euler = (radians(90), 0, radians(rz)); return ob
    for sx in (-1, 1): L.tube('d_bv', [(sx * .225, -.010, -.283), (sx * .225, -.010, .283)], .0028, gold, parent=paper_root, resolution=1)
    for sz in (-1, 1): L.tube('d_bh', [(-.225, -.010, sz * .283), (.225, -.010, sz * .283)], .0028, gold, parent=paper_root, resolution=1)
    PT('title', 'ORIGINAL DEED', 0, .238, .055, ink, 'serif', width=.42)
    L.tube('d_rule', [(-.17, -.011, .196), (.17, -.011, .196)], .0025, ink, parent=paper_root, resolution=1)
    PT('sub', "MARA'S BAKERY", 0, .155, .052, red, 'script', width=.37)
    PT('addr', '14 OAK STREET  •  MIDNIGHT CITY', 0, .116, .025, ink, 'serif', width=.39)
    for i, txt in enumerate(['ALL THAT CERTAIN LOT AND BUILDING', 'KNOWN AS MARA\'S BAKERY, WITH ALL', 'OVENS, FIXTURES AND APPURTENANCES,', 'TO HAVE AND TO HOLD FOREVER.']):
        PT('line' + str(i), txt, 0, .066 - i * .031, .020, ink, 'serif', width=.40)
    PT('siglabel', 'AUTHORIZED SIGNATURE', -.015, -.068, .020, ink, 'sans', width=.25)
    L.tube('d_sigline', [(-.18, -.011, -.083), (.12, -.011, -.083)], .0025, ink, parent=paper_root, resolution=1)
    PT('sig', 'E. Vance', -.16, -.106, .083, ink, 'script', align='LEFT', rz=-4)
    PT('boxline', 'ORIGINAL INSTRUMENT  •  SAFE DEPOSIT BOX 7', 0, -.255, .019, ink, 'sans', width=.42)
    # red wax seal and ribbon
    L.sphere('deedSeal', (0.155, -.012, -.098), (.046, .013, .046), L.principled('wax_red', '#a51e23', rough=.35, coat=.4, emit='#a51e23', estr=.12), parent=paper_root, seg=20, rings=12)
    L.torus('deedSealRim', (0.155, -.026, -.098), .034, .006, red, rot=(90, 0, 0), parent=paper_root, useg=24, vseg=8)
    for k, (dx, dz) in enumerate([(-.018, -.015), (-.028, -.022), (-.008, -.027)]):
        L.tube(f'ribbon{k}', [(0.155 + dx * .4, -.012, -.13), (0.155 + dx * 1.2, -.018, -.19 - k * .035), (0.155 + dx * 1.8 + .015 * (k - 1), -.010, -.30 - k * .018)], .011 - k * .0015, L.principled('ribbon_red', '#8f1b20', rough=.55), parent=paper_root, resolution=2)
    # masked leader behind the deed, arms extended to its edges
    lead = L.build_person('lead7', 'leader', loc=(0, 0.86, 0), yaw=0, masked=True, skin_tone='#e6b292', build=1.0)
    # front key and cool rim, paper glow, floating dust
    L.area('deedKey', (-1.3, -1.0, 2.5), (0.0, 0.25, 1.48), '#ffd39c', 380, size=2.0, size_y=1.6)
    L.area('deedRim', (1.3, 1.6, 2.6), (0.0, 0.35, 1.55), '#86caff', 430, size=2.0, size_y=1.8)
    L.point('deedFill', (0.1, -0.5, 1.8), '#ffd8ae', 55, radius=.3, shadow=False)
    L.spot('deedPaperGlow', (-0.2, 0.6, 2.8), (0.0, 0.22, 1.38), '#ffe2a4', 360, size=32, blend=.6, radius=.12)
    rng = random.Random(7); motes = []
    for i in range(14):
        m = L.sphere(f'deedMote{i}', (rng.uniform(-.55, .55), 0.3 + rng.uniform(-.2, .55), 1.15 + rng.uniform(0, .95)), rng.uniform(.004, .009), L.principled('mote_gold', '#ffe2a0', emit='#ffd58b', estr=6, rough=.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    for f in range(frames):
        u = f / max(1, frames - 1)
        sway = sin(f * .055); sway2 = cos(f * .045)
        paper_root.rotation_euler = (radians(-7 + 2.2 * sway), radians(2 + 2.6 * sway2), radians(-2 + 2.5 * sway))
        paper_root.location = (0.008 * sway2, 0.22 + .012 * sway, 1.355 + .007 * sway2)
        paper_root.keyframe_insert('rotation_euler', frame=f); paper_root.keyframe_insert('location', frame=f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .04 * sin(f * .035 + ph), pos[1] + .03 * cos(f * .03 + ph), pos[2] + .035 * sin(f * .04 + ph * 1.3))
            m.keyframe_insert('location', frame=f)
        look_up = L.smoothstep(82, 116, f)
        L.set_pose(lead, loc=(0.0, 0.86, 0), yaw=0, lean=3 + .8 * sway, side_lean=.8 * sway2, twist=1.5 * sway,
                   head=(12 - 13 * look_up + 1.5 * sin(f * .045), 3 * sway - 6 * look_up, -3 + 2 * sway2 + 3 * look_up),
                   armL=(70 + 1.2 * sway, -7, 27 + 1.5 * sway2), armR=(70 - 1.2 * sway, -7, 27 - 1.5 * sway2),
                   legL=(2, 4), legR=(-2, 5), bob=.004 * sin(f * .07))
        L.key_character(lead, f)
    cam = L.make_camera('cam7')
    def camfn(f, u):
        e = L.smooth(u)
        base = L.lerp((0.01, -0.82, 1.43), (0.20, -1.15, 1.49), e)
        base = L.lerp(base, (0.34, -1.82, 1.58), L.smoothstep(.35, 1, u))
        tgt = L.lerp((0.0, 0.22, 1.44), (0.0, 0.25, 1.49), e)
        tgt = L.lerp(tgt, (0.0, 0.34, 1.505), L.smoothstep(.35, 1, u))
        return {'loc': (base[0] + .012 * sin(f * .05), base[1], base[2] + .009 * sin(f * .065 + .4)),
                'target': (tgt[0] + .009 * sin(f * .04 + 1), tgt[1], tgt[2] + .009 * sin(f * .05)),
                'lens': 44.0 - 2.0 * e, 'focus': L.lerp(.98, 1.95, L.smoothstep(.1, 1, u)), 'fstop': 2.0 + .4 * e, 'roll': -3.6 + 5.2 * e + .22 * sin(f * .036)}
    L.bake_camera(cam, frames, camfn)
    print_location('07_deed')


def shot_08_flashback(frames, samples, res):
    L.new_scene('08_flashback', frames, samples, res)
    L.world('#24140b', 0.30, fog='#b98050', fog_density=0.006, anisotropy=.3, exposure=0.0)
    wood = L.textured('wood_pallet', 'wood'); gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24); brass = L.textured('brass_brushed', 'brass_brushed')
    panel = L.principled('fb_wallpanel', '#3a2416', rough=.64, coat=.12)
    # warm wood-panelled study / office
    L.cube('fbFloor', (0, 1.2, -0.06), (7.4, 8.0, .12), L.principled('fb_floorwood', '#2d1c12', rough=.48), bevel=.02)
    L.cube('fbBack', (0, 4.62, 2.7), (7.6, .34, 5.4), panel, bevel=.04)
    for sx in (-1, 1): L.cube('fbSide', (sx * 3.65, 1.3, 2.65), (.3, 6.8, 5.3), panel, bevel=.04)
    L.cube('fbCeil', (0, 1.3, 5.25), (7.4, 7.0, .22), L.principled('fb_ceil', '#352216', rough=.72), bevel=.03)
    for x in (-0.8, 0.75, 2.02):
        L.cube('fbWallStile', (x, 4.43, 2.52), (.10, .05, 3.9), wood, bevel=.02)
    for zz in (1.58, 3.45, 4.45):
        L.cube('fbWallRail', (0.15, 4.41, zz), (5.2, .06, .10), gold if zz == 1.58 else wood, bevel=.022)
    for sx in (-1, 1):
        L.cube('fbWainscot', (sx * 3.47, 1.2, 0.66), (.10, 6.5, 1.25), wood, bevel=.025)
        L.cube('fbWainTrim', (sx * 3.42, 1.2, 1.32), (.14, 6.5, .10), gold, bevel=.02)
    # framed certificates on the left wall
    for k, (x, z, w, h) in enumerate([(-2.15, 2.8, .75, .95), (-1.15, 3.0, .56, .74), (-2.75, 1.95, .5, .64)]):
        L.cube('fbFrame', (x, 4.42, z), (w + .09, .06, h + .09), gold, bevel=.025)
        L.cube('fbArt', (x, 4.38, z), (w, .03, h), L.principled('fb_paper', '#d9bd8a', rough=.75), bevel=.01)
        for j in range(4):
            L.cube('fbArtLine', (x, 4.36, z + h * .3 - j * h * .17), (w * (.55 - .07 * (j % 2)), .015, .026), L.principled('fb_inkline', '#5a3a22', rough=.75))
    # bookshelf silhouette far left back
    for zz in (1.30, 1.85, 2.40, 2.95, 3.50):
        L.cube('fbShelf', (-2.85, 4.15, zz), (1.15, .48, .07), wood, bevel=.02)
    cols = ['#7e2a2a', '#234a52', '#a0782c', '#40331f', '#5e3521', '#2b3f55']
    for iz, zz in enumerate((1.38, 1.93, 2.48, 3.03, 3.58)):
        for k in range(7):
            hh = .26 + .06 * ((k + iz) % 3); L.cube('book', (-3.30 + k * .115, 4.13, zz + hh / 2), (.085, .31, hh), L.principled('book_' + cols[(k + iz) % len(cols)], cols[(k + iz) % len(cols)], rough=.72), bevel=.012)
    # secure vault boxes set into the back wall on the right
    fbw = SP.deposit_wall((2.02, 4.36, 2.46), cols=3, rows=3, box_w=.36, box_h=.22, gap=.035, focus_num=7, name='fbVault')
    fbx = fbw['focus']; fbx['pivot'].rotation_euler = (0, 0, radians(-78))
    fbx['paper'].location = (fbx['paper'].location.x, fbx['paper'].location.y - .09, fbx['paper'].location.z)
    fbx['paper'].rotation_euler = (radians(2), radians(-6), radians(4))
    L.point('fbVaultGlow', (fbx['pos'][0], 4.05, fbx['pos'][2] + .02), '#ffbe63', 12, radius=.2, shadow=False)
    L.cube('fbVaultPlaque', (2.02, 4.48, 3.42), (1.7, .08, .24), L.principled('fb_plaque', '#1d1a16', rough=.45), bevel=.03)
    L.text('fbVaultTxt', 'SAFE DEPOSIT  •  BOX 7', (2.02, 4.42, 3.42), .085, gold, font='serif', extrude=.008, facing='-y', width=1.45)
    # heavy mahogany desk
    L.cube('fbDesk', (0, 1.46, 0.965), (3.95, 1.28, .11), wood, bevel=.05)
    L.cube('fbDeskApron', (0, 0.86, 0.74), (3.8, .12, .40), wood, bevel=.035)
    L.cube('fbDeskInset', (0, 0.80, 0.75), (3.55, .04, .24), L.principled('desk_inset', '#3e2516', rough=.5), bevel=.02)
    for sx in (-1, 1):
        L.cube('fbDeskPedestal', (sx * 1.55, 1.4, 0.40), (.55, 1.0, .80), wood, bevel=.035)
        for zz in (.28, .56): L.cube('fbDrawerHandle', (sx * 1.55, .885, zz), (.24, .05, .035), gold, bevel=.012)
        L.tube('fbDrawerPull', [(sx * 1.55 - .08, .87, zz), (sx * 1.55 - .08, .82, zz - .03), (sx * 1.55 + .08, .82, zz - .03), (sx * 1.55 + .08, .87, zz)], .018, gold, resolution=2)
    L.cube('deskBlotter', (-0.42, 1.50, 1.026), (1.06, .70, .012), L.textured('leather_blotter', 'leather'), bevel=.016)
    # foreclosure paper on the blotter, signature grows as Vance forges it
    L.cube('foreclosePaper', (-0.42, 1.52, 1.038), (1.03, .66, .012), L.principled('fb_docpaper', '#eadcb8', rough=.72), bevel=.006, rot=(0, 0, -3))
    def DT(n, body, x, y, size, mat, font='sans', width=None, align='CENTER', rz=0, z=1.045):
        ob = L.text('fb_' + n, body, (x, y, z), size, mat, font=font, extrude=.0014, align=align, facing='+z', width=width)
        if rz: ob.rotation_euler = (0, 0, radians(rz))
        return ob
    dink = L.principled('fb_docink', '#241811', rough=.7); dred = L.principled('fb_docred', '#962021', rough=.55)
    DT('title', 'FORECLOSURE NOTICE', -.42, 1.778, .062, dink, 'sans', width=.92)
    DT('sub', 'COUNTY OF MIDNIGHT  •  SUPREME COURT', -.42, 1.712, .030, dink, 'sans', width=.84)
    L.tube('fb_docRule', [(-.895, 1.682, 1.046), (0.055, 1.682, 1.046)], .003, dink, resolution=1)
    DT('bakery', "MARA'S BAKERY", -.42, 1.606, .073, dred, 'serif', width=.72)
    DT('addr', '14 OAK STREET, MIDNIGHT CITY', -.42, 1.545, .033, dink, 'sans', width=.72)
    for i, txt in enumerate(['Notice is hereby given that the above property is', 'claimed by City Trust under default of mortgage.', 'Possession is demanded within seven days.']):
        DT('body' + str(i), txt, -.42, 1.497 - i * .036, .025, dink, 'serif', width=.86)
    DT('siglabel', 'SIGNATURE OF BANK PRESIDENT:', -.885, 1.346, .029, dink, 'sans', width=.47, align='LEFT')
    L.tube('fb_sigRule', [(-.90, 1.287, 1.046), (0.02, 1.287, 1.046)], .0028, dink, resolution=1)
    sig = L.text('fb_forgedSig', 'E. Vance', (-.885, 1.315, 1.047), .112, dred, font='script', extrude=.0014, align='LEFT', facing='+z')
    sig.scale.x = 0.02
    # mini Mara's Bakery memory diorama on the desk
    droot = bpy.data.objects.new('dioramaRoot', None); L.link(droot); droot.location = (0.66, 1.60, 1.025); droot.rotation_euler = (0, 0, radians(-7)); droot.empty_display_size=.1
    L.cube('diBase', (0, 0, .025), (.84, .32, .05), wood, bevel=.02, parent=droot)
    L.cube('diBody', (0, .01, .255), (.72, .20, .42), L.principled('di_cream', '#e8d4a8', rough=.6), bevel=.035, parent=droot)
    L.cube('diTrimBase', (0, -.10, .065), (.75, .03, .06), L.principled('di_wooddark', '#5a3018', rough=.55), bevel=.015, parent=droot)
    L.cube('diRoof', (0, .0, .49), (.80, .26, .065), L.principled('di_roof', '#6b2221', rough=.5), bevel=.035, parent=droot)
    L.cube('diSignBoard', (0, -.108, .41), (.61, .026, .105), L.principled('di_board', '#123c36', rough=.45), bevel=.02, parent=droot)
    L.text('diSignTxt', "MARA'S BAKERY", (0, -.125, .41), .062, L.principled('di_gold', '#ffd27a', emit='#ffc96a', estr=.8, metallic=.4, rough=.3), font='serif', extrude=.005, facing='-y', parent=droot, width=.55)
    # striped awning
    for k in range(9):
        col = '#9d2926' if k % 2 == 0 else '#f6e7c5'
        L.cube('diAwning', (-.32 + k * .08, -.147, .335), (.079, .12, .025), L.principled('di_awn_' + col, col, rough=.72), bevel=.01, rot=(-26, 0, 0), parent=droot)
    L.cube('diWindow', (-.17, -.095, .215), (.27, .028, .19), L.principled('di_win', '#ffdb8e', emit='#ffc463', estr=4.2, rough=.3), bevel=.018, parent=droot)
    L.cube('diWindowMullV', (-.17, -.112, .215), (.022, .018, .20), L.principled('di_wooddark', '#5a3018', rough=.55), parent=droot)
    L.cube('diWindowMullH', (-.17, -.112, .215), (.28, .018, .02), L.principled('di_wooddark', '#5a3018', rough=.55), parent=droot)
    L.cube('diDoor', (.215, -.097, .19), (.15, .03, .30), L.principled('di_door', '#3f642f', rough=.5), bevel=.018, parent=droot)
    L.sphere('diKnob', (.167, -.118, .195), .017, gold, parent=droot, seg=10, rings=6)
    L.torus('diPretzel', (.215, -.118, .415), .038, .011, L.principled('di_pretzel', '#d99535', rough=.45, coat=.2), rot=(90, 0, 0), parent=droot, useg=18, vseg=8)
    for sx in (-1, 1):
        L.sphere('diShrub', (sx * .37, -.08, .12), (.055, .05, .07), L.principled('di_shrub', '#31583a', rough=.65), parent=droot, seg=12, rings=8)
    # desk lamp
    L.cylinder('lampBase', (1.42, 2.10, 1.045), .12, .035, gold, vertices=24)
    L.tube('lampArm', [(1.42, 2.10, 1.06), (1.42, 2.12, 1.72), (1.28, 1.90, 1.82)], .022, gold, resolution=3)
    L.sphere('lampShade', (1.16, 1.78, 1.80), (.165, .165, .09), L.principled('lamp_shade_glow', '#ffe2a6', emit='#ffc470', estr=7, rough=.3), seg=24, rings=12)
    L.point('lampLight', (1.12, 1.72, 1.68), '#ffbe72', 50, radius=.25)
    # Vance, seated, forging the signature with a fountain pen
    vance = L.build_person('vance8', 'vance', loc=(-0.38, 1.98, -0.27), yaw=0, masked=False, skin_tone='#e0ae8f', hair='#c8c4ba', build=1.05, glasses=True)
    pen = bpy.data.objects.new('fountainPen', None); L.link(pen); pen.parent = vance['wrL']; pen.location = (0, -0.035, -0.135); pen.rotation_euler = (radians(72), 0, radians(-8))
    L.cylinder('penBarrel', (0, 0, 0), .010, .14, L.principled('pen_lacquer', '#120e0e', rough=.18, coat=.7), parent=pen, vertices=12)
    L.cylinder('penBand', (0, 0, -.058), .0115, .016, gold, parent=pen, vertices=12)
    L.cylinder('penGrip', (0.022, 0, 0), .004, .045, gold, parent=pen, vertices=8, rot=(0, 90, 0))
    # lights
    L.area('fbKey', (-1.8, -0.4, 3.7), (-0.2, 1.65, 1.0), '#ffd09a', 240, size=3.2, size_y=2.4)
    L.area('fbWarm', (1.8, 0.1, 3.3), (0.8, 1.7, 1.1), '#ffc47e', 160, size=2.6, size_y=2.2)
    L.area('fbCoolRim', (-2.6, 3.2, 3.0), (-.4, 2.0, 1.3), '#7ab7de', 95, size=2.2, shadow=False)
    L.spot('fbDioramaSpot', (.35, 0.2, 3.6), (.72, 1.64, 1.24), '#ffe2a6', 150, size=36, blend=.55, radius=.12)
    L.spot('fbVaultSpot', (1.75, 2.0, 3.7), (1.62, 4.3, 2.2), '#ffbd6a', 120, size=34, blend=.55, radius=.14)
    rng = random.Random(8); motes = []
    for i in range(16):
        m = L.sphere(f'fbMote{i}', (rng.uniform(-1.2, 1.8), 1.1 + rng.uniform(-.4, 1.0), 1.15 + rng.uniform(0, 1.15)), rng.uniform(.004, .009), L.principled('mote_gold', '#ffe2a0', emit='#ffd58b', estr=6, rough=.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    for f in range(frames):
        u = f / max(1, frames - 1)
        writing = L.smoothstep(4, 58, f); stop = L.smoothstep(56, 76, f)
        sign_prog = L.smoothstep(8, 60, f)
        sig.scale.x = max(.02, sign_prog); sig.keyframe_insert('scale', frame=f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .04 * sin(f * .03 + ph), pos[1] + .03 * cos(f * .027 + ph), pos[2] + .035 * sin(f * .04 + ph * 1.4))
            m.keyframe_insert('location', frame=f)
        # pen hand scratches the forged signature, then stops; gaze moves to bakery, then to the vault box
        scratch_y = .022 * sin(f * .65) * (1 - stop)
        scratch_x = .028 * sin(f * .92) * (1 - stop)
        lift = stop * .075
        look_bakery = L.smoothstep(46, 76, f) * (1 - L.smoothstep(112, 136, f))
        look_vault = L.smoothstep(112, 138, f)
        L.set_pose(vance, loc=(-0.38, 1.98, -0.27), yaw=0, lean=24 - 4 * stop + .7 * sin(f * .045), side_lean=-5 + 2 * look_bakery + 4 * look_vault, twist=-7 + 9 * look_bakery + 12 * look_vault,
                   head=(27 - 12 * look_bakery - 16 * look_vault, 3 + 22 * look_bakery + 28 * look_vault, -2 + 2 * look_bakery),
                   armL=(56 + scratch_y * 60, -15 + scratch_x * 30, 40 + scratch_y * 70 + 10 * stop + 16 * lift), armR=(51, 19, 40), legL=(4, 4), legR=(-3, 6), bob=.004 * sin(f * .07))
        L.key_character(vance, f)
    cam = L.make_camera('cam8')
    def camfn(f, u):
        e = L.smoothstep(.05, .62, u); e2 = L.smoothstep(.55, 1, u)
        base = L.lerp((-0.22, -0.64, 2.04), (0.22, -1.14, 2.08), e)
        base = L.lerp(base, (1.0, -0.9, 2.04), e2)
        tgt = L.lerp((-0.43, 1.50, 1.05), (0.22, 1.70, 1.14), e)
        tgt = L.lerp(tgt, (1.55, 3.35, 2.02), e2)
        return {'loc': (base[0] + .018 * sin(f * .045), base[1], base[2] + .012 * sin(f * .06 + .5)),
                'target': (tgt[0] + .015 * sin(f * .04 + 1), tgt[1], tgt[2] + .012 * sin(f * .052)),
                'lens': 46.0 - 6.0 * e - 6.0 * e2, 'focus': L.lerp(1.33, 1.70, e) + 1.55 * e2, 'fstop': 2.3 + .8 * e2, 'roll': -1.2 + 2.0 * e + .8 * e2 + .15 * sin(f * .034)}
    L.bake_camera(cam, frames, camfn)
    print_location('08_flashback')


def shot_09_forged_mark(frames, samples, res):
    L.new_scene('09_forged_mark', frames, samples, res)
    L.world('#050c15', 0.28, fog='#496378', fog_density=0.013, anisotropy=.35, exposure=.35)
    wood = L.textured('wood_pallet', 'wood'); dark = L.principled('desk_charcoal', '#141b24', rough=.45); gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    # tabletop and a hinted vault beyond it
    L.cube('desk9', (0, 0.25, 0.76), (5.2, 4.4, 0.10), dark, bevel=.04)
    L.cube('desk9Edge', (0, -1.96, 0.72), (5.3, .08, .14), wood, bevel=.025)
    L.cube('vaultFloor9', (0, 4.0, -0.06), (7.5, 5.4, .12), L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06))
    L.cube('vaultBack9', (0, 6.5, 2.2), (7.5, .3, 4.6), L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30))
    L.cash_pallet('markCashL', (-1.6, 3.5, .04), cols=3, rows=4, layers=12, rot_z=10)
    L.cash_pallet('markCashR', (1.5, 4.0, .04), cols=3, rows=4, layers=11, rot_z=-12)
    SP.deposit_wall((0.4, 6.20, 2.1), cols=5, rows=4, box_w=.46, box_h=.26, gap=.045, focus_num=7, name='markBoxes')
    L.spot('markBgWarm', (-1.6, 3.4, 4.3), (-1.3, 3.7, .9), '#ffd18a', 420, size=58, blend=.6, radius=.22)
    L.spot('markBgTeal', (1.4, 4.3, 4.2), (1.2, 6.1, 2.2), '#5acfc8', 280, size=54, blend=.6, radius=.22)
    # the deed under inspection, with forged signature left and bank vault seal low right
    doc = make_document('markDoc', (0.0, 0.10, 0.824), 0.76, 1.18, title='ORIGINAL DEED', subtitle="MARA'S BAKERY  •  14 OAK STREET", seal=True, forged=True, rot_z=0.8)
    root = doc['root']
    # desk props: bank seal tin, coins, envelope, ribbon spool, magnifier
    L.cylinder('inkTin', (0.62, 0.06, 0.842), 0.10, 0.035, gold, vertices=28, bevel=.008)
    L.cylinder('inkPad', (0.62, 0.06, 0.861), 0.078, 0.008, L.principled('ink_pad_teal', '#1c6370', rough=.5, emit='#1ea8b8', estr=.25), vertices=28)
    L.cylinder('inkTinLid', (0.76, 0.20, 0.856), 0.10, 0.018, gold, vertices=28, rot=(8, 4, 0), bevel=.006)
    for k, (x, y, rz) in enumerate([(-0.58, 0.30, 5), (-0.62, 0.23, -12), (-0.55, 0.18, 18)]):
        L.cylinder(f'coin9_{k}', (x, y, 0.831 + k * .009), 0.052, 0.012, gold, rot=(0, 0, rz), vertices=28, bevel=.005)
    env = L.cube('envelope9', (-0.62, -0.24, 0.831), (0.36, 0.24, 0.010), L.principled('env_cream', '#e5d8b7', rough=.72), bevel=.005, rot=(0, 0, 14))
    L.text('envText', 'CITY TRUST', (-0.62, -0.24, 0.839), .044, L.principled('env_ink', '#283e54', rough=.65), font='serif', extrude=.001, facing='+z', width=.23, rot=(0, 0, 14))
    L.sphere('envWax', (-0.68, -0.25, 0.841), (.035, .035, .010), L.principled('wax_red', '#a51e23', rough=.35, coat=.4), seg=18, rings=10)
    L.cylinder('ribbonSpool', (0.58, -0.28, 0.848), 0.075, 0.04, wood, vertices=24, bevel=.008)
    L.cylinder('ribbonCoil', (0.58, -0.28, 0.843), 0.067, 0.036, L.principled('ribbon_red', '#8f1b20', rough=.55), vertices=24)
    L.tube('ribbonTail', [(0.58, -0.28, 0.858), (0.49, -0.35, 0.848), (0.38, -0.37, 0.848), (0.32, -0.31, 0.848)], .013, L.principled('ribbon_red', '#8f1b20', rough=.55), resolution=2)
    L.torus('magnifierRing', (-0.58, -0.04, 0.842), 0.085, 0.010, gold, useg=32, vseg=8)
    L.cylinder('magnifierGlass', (-0.58, -0.04, 0.837), 0.08, 0.008, L.glass('magnifier_glass', '#bfe9f1', alpha=0.30, rough=.02), vertices=32)
    L.tube('magnifierHandle', [(-0.50, -0.12, 0.842), (-0.42, -0.22, 0.842)], .016, wood, resolution=3)
    # lighting and drifting motes
    L.spot('docKey9', (-1.3, -0.7, 2.9), (-0.12, 0.06, 0.84), '#ffd9a8', 470, size=54, blend=.6, radius=.18)
    L.area('docCool9', (1.5, 0.7, 2.5), (0.05, -0.12, 0.84), '#61b3db', 125, size=2.2, shadow=False)
    L.area('docSoft9', (0.0, -1.6, 2.4), (0.0, 0.0, 0.84), '#ffe0bb', 95, size=2.2, shadow=False)
    L.spot('sealAccent', (0.25, -0.35, 1.9), (0.02, -0.26, 0.84), '#6fe3e8', 55, size=25, blend=.65, radius=.14, shadow=False)
    rng = random.Random(9); motes = []
    for i in range(16):
        m = L.sphere(f'markMote{i}', (rng.uniform(-.55, .55), rng.uniform(-.35, .55), .92 + rng.uniform(0, .55)), rng.uniform(.004, .009), L.principled('mote_gold', '#ffe2a0', emit='#ffd58b', estr=6, rough=.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    glow_light = bpy.data.objects.get('sealAccent')
    for f in range(frames):
        u = f / max(1, frames - 1)
        root.rotation_euler = (0, 0, radians(.8 + .55 * sin(f * .045)))
        root.location = (0.004 * sin(f * .055), 0.10 + .003 * cos(f * .04), 0.824 + .002 * sin(f * .07))
        root.keyframe_insert('rotation_euler', frame=f); root.keyframe_insert('location', frame=f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .035 * sin(f * .035 + ph), pos[1] + .03 * cos(f * .03 + ph), pos[2] + .025 * sin(f * .045 + ph * 1.2))
            m.keyframe_insert('location', frame=f)
        if glow_light:
            glow_light.data.energy = 28 + 78 * L.smoothstep(34, 88, f) + 8 * sin(f * .18); glow_light.data.keyframe_insert('energy', frame=f)
    cam = L.make_camera('cam9')
    def camfn(f, u):
        e = L.smoothstep(.24, .86, u)
        base = L.lerp((-0.13, -1.34, 2.08), (0.06, -1.42, 1.98), e)
        tgt = L.lerp((-0.10, 0.13, 0.845), (0.02, -0.26, 0.845), e)
        return {'loc': (base[0] + .008 * sin(f * .045), base[1], base[2] + .007 * sin(f * .061 + .4)),
                'target': (tgt[0] + .007 * sin(f * .04 + 1), tgt[1], tgt[2] + .006 * sin(f * .052)),
                'lens': 45.0 + 3.0 * e, 'focus': 1.92 - .14 * e, 'fstop': 2.9 - .5 * e, 'roll': -1.8 + 3.0 * e + .16 * sin(f * .035)}
    L.bake_camera(cam, frames, camfn)
    print_location('09_forged_mark')


def shot_10_stamp(frames, samples, res):
    L.new_scene('10_stamp', frames, samples, res)
    L.world('#050c15', 0.26, fog='#496378', fog_density=0.012, anisotropy=.35, exposure=.35)
    dark = L.principled('desk_charcoal', '#141b24', rough=.45); wood = L.textured('wood_pallet', 'wood'); gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    steel = L.textured('vault_steel', 'steel'); brass = L.textured('brass_brushed', 'brass_brushed'); bright = L.principled('brass_bright', '#f0bd62', metallic=0.92, rough=0.2)
    # counter foreground, vault room beyond
    L.cube('desk10', (0, 0.10, 0.76), (5.2, 3.5, 0.10), dark, bevel=.04)
    L.cube('desk10Edge', (0, -1.68, 0.72), (5.3, .08, .14), wood, bevel=.025)
    L.cube('vaultFloor10', (0, 3.3, -0.06), (7.5, 6.0, .12), L.principled('vault_floor', '#16212d', metallic=0.25, rough=0.36, coat=0.06))
    L.cube('vaultBack10', (0, 6.4, 2.2), (7.5, .3, 4.6), L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30))
    L.cash_pallet('stampCashL', (-1.45, 3.25, .04), cols=3, rows=4, layers=13, rot_z=10)
    L.cash_pallet('stampCashR', (1.50, 3.55, .04), cols=3, rows=4, layers=12, rot_z=-10)
    SP.deposit_wall((0.25, 6.15, 2.15), cols=5, rows=4, box_w=.46, box_h=.26, gap=.045, focus_num=7, name='stampBoxes')
    L.spot('stampBgWarm', (-1.4, 3.2, 4.3), (-1.3, 3.4, .9), '#ffd18a', 440, size=58, blend=.6, radius=.22)
    L.spot('stampBgTeal', (1.3, 4.2, 4.2), (1.2, 6.0, 2.1), '#5acfc8', 300, size=54, blend=.6, radius=.22)
    # deed with forged signature, no seal yet
    doc = make_document('stampDoc', (0.0, 0.05, 0.824), 0.76, 1.02, title='ORIGINAL DEED', subtitle="MARA'S BAKERY  •  14 OAK STREET", seal=False, forged=True, rot_z=0.8)
    root = doc['root']; sig = doc['sig']
    # light body text is shortened to fit the lower seal
    # the seal appears under the stamp at contact (scale + emission animated)
    seal_pos = (0.0, -0.205, 0.840)
    seal_root = bpy.data.objects.new('stampedSealRoot', None); L.link(seal_root); seal_root.location = seal_pos; seal_root.empty_display_size = .05
    seal_m = L.principled('seal_stamp_teal', '#146c7a', metallic=0.45, rough=0.26, emit='#1fbfcc', estr=0.3)
    r1 = L.torus('stR1', (0, 0, .006), .148, .011, seal_m, parent=seal_root, useg=44, vseg=10); r1.scale = (1, 1, .35)
    r2 = L.torus('stR2', (0, 0, .006), .122, .0045, seal_m, parent=seal_root, useg=44, vseg=10); r2.scale = (1, 1, .35)
    def ST(nm, body, x, y, size, font='serif', width=None):
        return L.text('st_' + nm, body, (x, y, .008), size, seal_m, font=font, extrude=.0014, facing='+z', parent=seal_root, width=width)
    ST('top', 'CITY BANK', 0, .072, .034, 'serif', width=.19)
    ST('valid', 'VAULT SEAL', 0, .004, .041, 'serif', width=.175)
    ST('bot', 'OFFICIAL', 0, -.062, .032, 'serif', width=.155)
    for sx in (-1, 1): ST('star', '★', sx * .088, .030, .030, 'sans')
    L.sphere('stDot', (0, -.072, .008), (.012, .012, .004), seal_m, parent=seal_root, seg=14, rings=8)
    seal_root.scale = (0.01, 0.01, 0.01)   # hide until impact (set AFTER sizing width-scaled text children)
    # hand-held brass stamp assembly (root origin at base bottom)
    stamp = bpy.data.objects.new('stampRoot', None); L.link(stamp); stamp.empty_display_size = .12
    L.cylinder('stampBase', (0, 0, .034), 0.118, 0.068, brass, parent=stamp, vertices=36, bevel=.012)
    L.torus('stampRim', (0, 0, .069), 0.106, .013, bright, parent=stamp, useg=36, vseg=10)
    L.cylinder('stampInk', (0, 0, .004), 0.086, 0.012, L.principled('stamp_ink', '#0f5f73', rough=.45, emit='#17809a', estr=.35), parent=stamp, vertices=32)
    L.cylinder('stampNeck', (0, 0, .142), .040, .16, brass, parent=stamp, vertices=24, bevel=.01)
    L.torus('stampCollar', (0, 0, .083), .052, .014, bright, parent=stamp, useg=28, vseg=9)
    L.sphere('stampKnob', (0, 0, .245), (.064, .064, .074), bright, parent=stamp, seg=24, rings=14)
    L.text('stampLabel', 'CITY BANK', (0, -.119, .037), .029, bright, font='serif', extrude=.002, facing='-y', parent=stamp, width=.17)
    # gloved fingers wrapped around the knob, burgundy sleeve entering frame from above right
    glove = L.textured('leather_glove', 'leather'); sleeve = L.cloth('#1f2938', 0.68, 0.25, 'stamp_sleeve'); cuff = L.principled('shirt_cuff', '#ded5c6', rough=.62)
    for k, (gx, gy, gz, sx, sy, sz) in enumerate([(-.032, -.044, .240, .021, .029, .043), (.0, -.052, .238, .022, .030, .045), (.032, -.044, .240, .021, .029, .043), (.048, -.010, .242, .020, .031, .043)]):
        L.sphere(f'stampFinger{k}', (gx, gy, gz), (sx, sy, sz), glove, parent=stamp, seg=14, rings=9, rot=(-22 + k * 7, 0, 0))
    L.sphere('stampThumb', (-.055, -.030, .214), (.025, .029, .048), glove, parent=stamp, seg=14, rings=9, rot=(20, 30, 0))
    def limb_between(nm, a, b, r, mat, parent, r_end=None):
        va = Vector(a); vb = Vector(b); v = vb - va; mid = (va + vb) / 2
        ob = L.sphere(nm, mid, (r, r, v.length / 2), mat, parent=parent, seg=18, rings=12)
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = v.to_track_quat('Z', 'Y'); return ob
    limb_between('stampWrist', (0.0, -0.005, .282), (0.062, -0.016, .305), .046, glove, stamp)
    limb_between('stampCuff', (0.060, -0.016, .305), (0.088, -0.022, .318), .050, cuff, stamp)
    limb_between('stampSleeve', (0.084, -0.020, .316), (0.42, -0.14, .66), .056, sleeve, stamp)
    limb_between('stampSleeve2', (0.40, -0.135, .64), (0.64, -0.24, .98), .053, sleeve, stamp)
    # desk props: ink tin, ribbon spool, envelope
    L.cylinder('inkTin10', (0.60, 0.15, 0.842), 0.10, 0.035, gold, vertices=28, bevel=.008)
    L.cylinder('inkPad10', (0.60, 0.15, 0.861), 0.078, 0.008, L.principled('ink_pad_teal', '#1c6370', rough=.5, emit='#1ea8b8', estr=.25), vertices=28)
    L.cube('env10', (-0.58, 0.26, 0.832), (0.36, 0.24, 0.010), L.principled('env_cream', '#e5d8b7', rough=.72), bevel=.005, rot=(0, 0, 12))
    L.text('env10Txt', 'CITY TRUST', (-0.58, 0.26, 0.840), .044, L.principled('env_ink', '#283e54', rough=.65), font='serif', extrude=.001, facing='+z', width=.23, rot=(0, 0, 12))
    L.cylinder('ribbonSpool10', (0.57, -0.24, 0.848), 0.075, 0.04, wood, vertices=24, bevel=.008)
    L.cylinder('ribbonCoil10', (0.57, -0.24, 0.843), 0.067, 0.036, L.principled('ribbon_red', '#8f1b20', rough=.55), vertices=24)
    # lights
    L.spot('stampKey', (-1.25, -0.65, 2.9), (-0.08, -0.02, 0.84), '#ffd9a8', 500, size=55, blend=.6, radius=.18)
    L.area('stampCool', (1.45, 0.75, 2.5), (0.05, -0.1, 0.84), '#62b4dc', 135, size=2.2, shadow=False)
    L.area('stampSoft', (0.0, -1.65, 2.35), (0.0, -0.05, 0.84), '#ffe0bb', 85, size=2.2, shadow=False)
    L.spot('sealGlow10', (0.1, -0.28, 1.9), (0.0, -0.205, 0.84), '#74e8ef', 20, size=25, blend=.65, radius=.13, shadow=False)
    rng = random.Random(10); motes = []
    for i in range(16):
        m = L.sphere(f'stampMote{i}', (rng.uniform(-.55, .55), rng.uniform(-.35, .55), .92 + rng.uniform(0, .55)), rng.uniform(.004, .009), L.principled('mote_gold', '#ffe2a0', emit='#ffd58b', estr=6, rough=.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    contact = 46
    bs_seal = seal_m.node_tree.nodes.get('Principled BSDF')
    glow = bpy.data.objects.get('sealGlow10')
    stamp.rotation_mode = 'XYZ'; seal_root.rotation_mode = 'XYZ'
    for f in range(frames):
        # stamp choreography: readiness -> hover -> drive -> press -> hold -> lift -> leave
        if f < 12:
            loc = (0.55 + .01 * sin(f * .22), -0.36, 1.42 + .012 * sin(f * .2)); rot = (18 + 1.5 * sin(f * .2), -22, -20)
        elif f < 32:
            k = L.smooth((f - 12) / 20); loc = L.lerp((0.55, -0.36, 1.42), (0.0, -0.205, 1.19), k); rot = L.lerp((18, -22, -20), (8, -7, -5), k)
        elif f < contact:
            k = (f - 32) / (contact - 32); k = k * k * (2 - k); loc = L.lerp((0.0, -0.205, 1.19), (0.0, -0.205, 0.849), k); rot = L.lerp((8, -7, -5), (0, 0, 0), k)
        elif f < 58:
            d = f - contact; loc = (0.0, -0.205, 0.842 - .003 * math.exp(-d / 2.2) * cos(d * 1.3)); rot = (0, 0, 0)
        elif f < 82:
            k = L.smooth((f - 58) / 24); loc = L.lerp((0.0, -0.205, 0.844), (0.24, -0.24, 1.28), k); rot = L.lerp((0, 0, 0), (6, 10, 12), k)
        else:
            k = L.smooth((f - 82) / 30); loc = L.lerp((0.24, -0.24, 1.28), (0.74, -0.30, 1.72), k); rot = L.lerp((6, 10, 12), (16, 24, 26), k)
        stamp.location = loc; stamp.rotation_euler = tuple(radians(v) for v in rot); stamp.keyframe_insert('location', frame=f); stamp.keyframe_insert('rotation_euler', frame=f)
        # stamped seal appears precisely at impact, with overshoot and glow decay
        d = f - contact
        if d < 0: sc = 0.01; sv = 0.0
        elif d == 0: sc = 1.10; sv = 1.6
        elif d < 5: sc = 1.10 - .04 * (d / 5); sv = 0.9
        else: sc = 1.0 + .035 * math.exp(-(d - 5) / 6) * cos((d - 5) * 1.0); sv = 0.95
        seal_root.scale = (max(.01, sc), max(.01, sc * (0.86 if d >= 0 else 1)), 1); seal_root.keyframe_insert('scale', frame=f)
        seal_root.rotation_euler = (0, 0, radians(-11 + (d >= 0) * (2.5 * math.exp(-max(0, d) / 22))))
        seal_root.keyframe_insert('rotation_euler', frame=f)
        estr = .22 if d < 0 else (.65 + 2.1 * math.exp(-max(0, d) / 14) + .20 * L.smoothstep(56, 82, f))
        bs_seal.inputs['Emission Strength'].default_value = estr; bs_seal.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        if glow:
            glow.data.energy = 8 + (58 * math.exp(-max(0, d) / 11) if d >= 0 else 0) + 18 * L.smoothstep(58, 86, f)
            glow.data.keyframe_insert('energy', frame=f)
        # paper and dust react subtly
        root.rotation_euler = (0, 0, radians(.8 + .4 * sin(f * .045) + (1.0 * math.exp(-max(0, d) / 7) if d >= 0 else 0)))
        root.location = (0.003 * sin(f * .05), .05, .824); root.keyframe_insert('rotation_euler', frame=f); root.keyframe_insert('location', frame=f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .035 * sin(f * .035 + ph), pos[1] + .03 * cos(f * .03 + ph), pos[2] + .025 * sin(f * .045 + ph * 1.2)); m.keyframe_insert('location', frame=f)
    cam = L.make_camera('cam10')
    def camfn(f, u):
        e = L.smoothstep(.28, .92, u); e2 = L.smoothstep(.58, 1.0, u)
        base = L.lerp((0.07, -1.27, 2.06), (-0.01, -1.34, 1.98), e)
        base = L.lerp(base, (-0.03, -1.50, 2.0), e2)
        tgt = L.lerp((-0.02, 0.02, 0.849), (0.0, -0.175, 0.844), e)
        tgt = L.lerp(tgt, (0.02, -0.03, 0.845), e2)
        d = f - contact
        if 0 <= d < 22:
            a = .045 * math.exp(-d / 5.0); base = (base[0] + a * .35 * sin(d * 5.1), base[1], base[2] + a * math.sin(d * 6.3 + .4)); tgt = (tgt[0] + a * .5 * sin(d * 4.7 + 1.1), tgt[1], tgt[2] + a * .8 * cos(d * 5.6))
        return {'loc': base, 'target': tgt, 'lens': 44.0 + 3.5 * e - 3.0 * e2, 'focus': 1.97 - .13 * e, 'fstop': 2.9 - .6 * e,
                'roll': -1.4 + 2.2 * e + .05 * sin(f * .04) + ((.9 * math.exp(-d / 6) * sin(d * 4.3)) if 0 <= d < 22 else 0)}
    L.bake_camera(cam, frames, camfn)
    print_location('10_stamp')


def shot_11_sunrise(frames, samples, res):
    L.new_scene('11_sunrise', frames, samples, res)
    info = SP.build_exterior(bakery=True, sunrise=True, with_climbers=False, frames=frames)
    # hero bakery owner, holding the validated original deed
    hero = L.build_person('mara11', 'leader', loc=(0.30, -1.95, 0), yaw=0, masked=False, apron=True, cap=True, gloves=False, skin_tone='#e9b99a', hair='#64442d', build=1.0)
    paper_root = bpy.data.objects.new('sunDeedRoot', None); L.link(paper_root); paper_root.location = (0.30, -2.32, 1.385); paper_root.empty_display_size = .08
    paper_root.rotation_euler = (radians(-5), radians(2), radians(-1.5))
    sheet = L.textured('deed_paper', 'paper'); ink = L.principled('deed_ink', '#2a1a10', rough=.7); red = L.principled('deed_red', '#a22522', rough=.5); gold = L.principled('deed_gold', '#b48831', metallic=.7, rough=.3)
    L.cube('sunDeedSheet', (0, 0, 0), (0.50, 0.014, 0.62), sheet, bevel=0.006, parent=paper_root)
    L.cube('sunDeedEdge', (0.012, 0.004, -0.012), (0.50, 0.010, 0.62), L.principled('deed_paper_edge', '#b89a58', rough=.8), bevel=0.004, parent=paper_root, rot=(0, 0, 1.4))
    def ST(n, body, lx, lz, size, mat=ink, font='serif', width=None, align='CENTER', rz=0):
        ob = L.text('s11_' + n, body, (lx, -0.010, lz), size, mat, font=font, extrude=.0012, align=align, facing='-y', parent=paper_root, width=width)
        ob.rotation_euler = (radians(90), 0, radians(rz)); return ob
    for sx in (-1, 1): L.tube('s11_bv', [(sx * .225, -.010, -.283), (sx * .225, -.010, .283)], .0028, gold, parent=paper_root, resolution=1)
    for sz in (-1, 1): L.tube('s11_bh', [(-.225, -.010, sz * .283), (.225, -.010, sz * .283)], .0028, gold, parent=paper_root, resolution=1)
    ST('title', 'DEED OF OWNERSHIP', 0, .243, .043, ink, 'serif', width=.43)
    L.tube('s11_rule', [(-.18, -.011, .213), (.18, -.011, .213)], .0025, ink, parent=paper_root, resolution=1)
    ST('sub', "MARA'S BAKERY  •  14 OAK STREET", 0, .183, .038, red, 'script', width=.42)
    ST('sub2', 'RECORDED  •  COUNTY OF MIDNIGHT', 0, .150, .017, ink, 'sans', width=.37)
    for i, txt in enumerate(['ALL THAT CERTAIN LOT AND BUILDING KNOWN AS', 'MARA\'S BAKERY, WITH ALL OVENS, FIXTURES', 'AND APPURTENANCES, TO HAVE AND TO HOLD', 'FOREVER, FREE AND CLEAR OF ALL CLAIMS.']):
        ST('line' + str(i), txt, 0, .100 - i * .026, .0165, ink, 'serif', width=.415)
    # validated bank seal (bright teal, readable at phone size)
    teal = L.principled('sun_seal_teal', '#1c8e9d', metallic=.35, rough=.28, emit='#2bd2da', estr=1.7)
    sx0, sz0 = 0.0, -.168
    rr = L.torus('s11_sealR1', (sx0, -.012, sz0), .106, .008, teal, rot=(90, 0, 0), parent=paper_root, useg=40, vseg=8)
    r2 = L.torus('s11_sealR2', (sx0, -.012, sz0), .086, .0035, teal, rot=(90, 0, 0), parent=paper_root, useg=40, vseg=8)
    ST('sealTop', 'COUNTY CLERK', 0, sz0 + .046, .020, teal, 'sans', width=.145)
    ST('sealValid', 'VALID', 0, sz0 + .004, .041, teal, 'serif', width=.145)
    ST('sealBot', 'RECORDED', 0, sz0 - .047, .020, teal, 'sans', width=.145)
    for sx in (-1, 1): ST('sealStar', '★', sx * .064, sz0 - .002, .025, teal, 'sans')
    ST('validStamp', 'VALID', .112, .082, .041, L.principled('sun_valid_green', '#1f8a64', rough=.45, emit='#2fc38e', estr=1.2), 'sans', rz=-13)
    L.tube('s11_validUnder', [(.035, -.011, .064), (.193, -.011, .026)], .003, L.principled('sun_valid_green', '#1f8a64', rough=.45, emit='#2fc38e', estr=1.2), parent=paper_root, resolution=1)
    ST('siglabel', 'RECORDING OFFICER', .03, -.245, .016, ink, 'sans', width=.24)
    L.tube('s11_sigline', [(.02, -.011, -.258), (.27, -.011, -.258)], .002, ink, parent=paper_root, resolution=1)
    L.sphere('s11Seal', (0.172, -.012, -.088), (.040, .012, .040), L.principled('wax_red', '#a51e23', rough=.35, coat=.4, emit='#a51e23', estr=.12), parent=paper_root, seg=20, rings=12)
    L.torus('s11SealRim', (0.172, -.026, -.088), .029, .005, red, rot=(90, 0, 0), parent=paper_root, useg=24, vseg=8)
    for k, dx in enumerate((-.015, -.028, -.006)):
        L.tube(f's11_ribbon{k}', [(0.172 + dx * .4, -.012, -.113), (0.172 + dx * 1.2, -.018, -.165 - k * .035), (0.172 + dx * 1.8 + .01 * (k - 1), -.010, -.255 - k * .018)], .010 - k * .0015, L.principled('ribbon_red', '#8f1b20', rough=.55), parent=paper_root, resolution=2)
    # sidewalk bakery delivery crates + two welcoming former crew on the step
    wood = L.textured('wood_pallet', 'wood'); gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    for k, (cx, cy, cz) in enumerate([(1.38, -1.96, 0.22), (1.98, -2.04, 0.20), (1.62, -1.90, 0.64)]):
        L.cube(f'breadCrate{k}', (cx, cy, cz), (.62, .42, .40), wood, bevel=.035, rot=(0, 0, 8 if k != 1 else -5))
        L.cube(f'breadCrateBand{k}', (cx, cy, cz + .12), (.64, .44, .035), L.principled('crate_band', '#3a2619', rough=.6), bevel=.012, rot=(0, 0, 8 if k != 1 else -5))
    bread_spots = [(1.33, -1.98, .43, 'loaf'), (1.55, -1.92, .43, 'loaf'), (1.46, -1.96, .66, 'bun'), (1.63, -1.94, .66, 'bun'), (1.94, -2.05, .41, 'baguette'), (2.08, -2.0, .41, 'baguette'), (1.85, -1.98, .43, 'loaf')]
    for i, (bx, by, bz, kind) in enumerate(bread_spots):
        SP.bread_prop(f'bakerLoaf{i}', (bx, by, bz), kind, scale=.72 if kind != 'baguette' else .62, rot_z=30 + 25 * i)
    owners = []
    for i, (nm, outfit, x, y, sk, bld, hair) in enumerate([('ownerL','locksmith',-1.35,8.2,'#c48a67',.96,'#35261b'), ('ownerM','muscle',1.45,8.45,'#9c6d52',1.06,'#1e1713')]):
        owners.append((L.build_person(nm, outfit, loc=(x, y, 0.09), yaw=0, masked=False, apron=True, cap=(i == 0), gloves=False, skin_tone=sk, hair=hair, build=bld), i, x, y))
    # warm hero key + bakery glow, interlaced steam and dust
    L.area('heroWarm11', (-1.6, -3.9, 3.0), (0.3, -2.1, 1.25), '#ffd4ad', 170, size=2.0, size_y=1.8)
    L.area('heroRim11', (1.8, -3.3, 2.6), (0.3, -2.1, 1.3), '#ffbe86', 120, size=1.6)
    rng = random.Random(11); motes = []
    for i in range(20):
        m = L.sphere(f'sunMote{i}', (rng.uniform(-.75, 1.3), rng.uniform(-3.1, -1.8), rng.uniform(.9, 2.3)), rng.uniform(.005, .012), L.principled('mote_gold', '#fff0ba', emit='#ffd98a', estr=7, rough=.4), seg=7, rings=5)
        motes.append((m, m.location.copy(), rng.uniform(0, 6)))
    steam = []
    for i in range(5):
        s = L.sphere(f'steam11_{i}', (0.12 + i * 0.16 - .3, 8.6, 4.0 + i * .28), (.45, .25, .18), L.principled('steam_warm', '#ffe6c8', emit='#ffd8ae', estr=.9, alpha=.12, rough=1.0), seg=14, rings=8)
        steam.append((s, i))
    for f in range(frames):
        u = f / max(1, frames - 1)
        sway = sin(f * .055); sway2 = cos(f * .047)
        paper_root.rotation_euler = (radians(-5 + 1.8 * sway), radians(2 + 2.2 * sway2), radians(-1.5 + 2.0 * sway))
        paper_root.location = (0.30 + .006 * sway2, -2.32 + .008 * sway, 1.385 + .006 * sway2)
        paper_root.keyframe_insert('rotation_euler', frame=f); paper_root.keyframe_insert('location', frame=f)
        look_up = L.smoothstep(56, 112, f)
        L.set_pose(hero, loc=(0.30, -1.95, 0), yaw=0, lean=1.5 + .7 * sway, side_lean=.7 * sway2, twist=.8 * sway,
                   head=(10 - 15 * look_up + 1.5 * sin(f * .05), 3 * sway + 6 * look_up, -2 * look_up + 2 * sway2),
                   armL=(22 + 1.0 * sway, 8, 105 + 1.4 * sway2), armR=(22 - 1.0 * sway, 8, 105 - 1.4 * sway2),
                   legL=(2, 4), legR=(-2, 5), bob=.004 * sin(f * .07))
        L.key_character(hero, f)
        for p, i, x, y in owners:
            wav = .5 + .5 * sin(f * .19 + i * 1.8)
            L.set_pose(p, loc=(x, y, 0.09), yaw=0, lean=2, side_lean=3 * sin(f * .05 + i), head=(-4, 8 * sin(f * .04 + i), 2 * sin(f * .07 + i)),
                       armL=(20 + 15 * wav if i == 0 else 18, 38 + 8 * wav, 58 + 22 * wav if i == 0 else 62), armR=(20, 36, 56), legL=(2, 4), legR=(-2, 5), bob=.007 * sin(f * .075 + i))
            L.key_character(p, f)
        for m, pos, ph in motes:
            m.location = (pos[0] + .06 * sin(f * .035 + ph), pos[1] + .04 * cos(f * .03 + ph), pos[2] + .05 * sin(f * .04 + ph * 1.2) + .002 * f * .08)
            m.keyframe_insert('location', frame=f)
        for s, i in steam:
            s.location = (0.12 + i * 0.16 - .3 + .15 * sin(f * .04 + i * 1.7), 8.6, 4.0 + i * .26 + .05 * sin(f * .05 + i))
            s.keyframe_insert('location', frame=f)
    cam = L.make_camera('cam11')
    def camfn(f, u):
        e = L.smoothstep(24, 118, f)
        base = L.lerp((0.31, -3.34, 1.49), (0.12, -6.25, 1.78), e)
        tgt = L.lerp((0.30, -2.32, 1.43), (0.20, 7.0, 4.35), e)
        return {'loc': (base[0] + .010 * sin(f * .05), base[1], base[2] + .008 * sin(f * .063 + .4)),
                'target': (tgt[0] + .009 * sin(f * .04 + 1), tgt[1], tgt[2] + .009 * sin(f * .051)),
                'lens': L.lerp(46.0, 22.8, e), 'focus': L.lerp(.98, 13.6, e), 'fstop': L.lerp(2.5, 7.1, e), 'roll': -2.0 + 3.2 * e + .16 * sin(f * .035)}
    L.bake_camera(cam, frames, camfn)
    print_location('11_sunrise')


def shot_12_bakery(frames, samples, res):
    L.new_scene('12_bakery', frames, samples, res)
    L.world('#2a1b12', 0.16, fog='#a98663', fog_density=0.0025, anisotropy=.3, exposure=.05)
    info = SP.build_lobby(bakery=True, frames=frames)
    for ob in list(bpy.data.objects):
        nm = ob.name
        if nm.startswith('lobbyDoorGlass') or nm in ('pendShade.002', 'pendShade.003', 'pendRod.002', 'pendRod.003', 'pendRim.002', 'pendRim.003', 'pendLight.002', 'pendLight.003'):
            bpy.data.objects.remove(ob, do_unlink=True)
    # pastry case sits compactly on the left so the owners own the right two-thirds of the stage
    before = set(bpy.data.objects)
    pc = SP.build_pastry_counter()
    new_objs = [o for o in bpy.data.objects if o not in before]
    croot = bpy.data.objects.new('counterRoot', None); L.link(croot); croot.location = (-1.25, 0.06, 0.0); croot.scale = (.86, .80, .86); croot.empty_display_size = .1
    for o in new_objs:
        if o is not croot and o.parent is None: o.parent = croot
    # bread on the shelves
    for i, (x, y, z) in enumerate(info.get('shelf_bread_spots', [])):
        SP.bread_prop(f'shelfLoaf{i}', (x, y, z), 'loaf' if i % 3 else 'baguette', scale=.58, rot_z=12 * i)
    # festive bakery bunting near the ceiling, kept above the sign
    flag_cols = ['#ad2d2b', '#f2e2bd', '#2e877f', '#e2ad45', '#6c4b96']
    def flag(name, x, y, z, col):
        me = bpy.data.meshes.new(name); me.from_pydata([(-.075, 0, .02), (.075, 0, .02), (0, 0, -.115)], [], [(0, 1, 2)]); me.update()
        mat = L.principled('bunting_' + col, col, rough=.72); me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); L.link(ob); ob.location = (x, y, z); ob.rotation_euler = (radians(4), radians(8 * sin(x * 3)), radians(6 * sin(x * 5)))
        return ob
    for row, (yy, zz) in enumerate([(1.65, 5.02), (3.15, 5.02), (4.65, 5.04)]):
        pts = [(x, yy, zz + .10 * (1 - (x / 3.25) ** 2)) for x in [-3.25 + k * .13 for k in range(51)]]
        L.tube(f'buntingString{row}', pts, .009, L.principled('bunting_string', '#d9c69f', rough=.7), resolution=1)
        for k in range(15):
            x = -2.95 + k * .42; z = zz + .10 * (1 - (x / 3.25) ** 2) - .008
            flag(f'flag{row}_{k}', x, yy - .01, z, flag_cols[(k + row * 2) % len(flag_cols)])
    # four former masks, now unmasked owners in baker whites and aprons
    specs = [('ownerLead', 'leader', 1.00, '#e9b99a', '#64442d', True, (0.25, 7.18, 0), (0.55, 5.25, 0), (0.64, 2.31, 0), 0, 92, 4.15, 24, 22),
             ('ownerLock', 'locksmith', .96, '#c58e6b', '#3a281d', False, (-0.08, 7.44, 0), (0.16, 5.22, 0), (0.02, 2.52, 0), 4, 96, 4.1, 24, 20),
             ('ownerLook', 'lookout', .94, '#dda986', '#4a2e20', False, (0.58, 7.66, 0), (0.88, 5.20, 0), (1.25, 2.60, 0), 7, 100, 4.1, 23, 20),
             ('ownerMuscle', 'muscle', 1.08, '#9c6d52', '#1e1713', True, (1.02, 7.54, 0), (1.30, 5.26, 0), (1.84, 2.46, 0), 5, 100, 4.0, 24, 18)]
    rigs = []
    for nm, outfit, bld, skt, hair, cap, p0, p1, p2, f0, f1, cyc, stride, swing in specs:
        rig = L.build_person(nm, outfit, masked=False, apron=True, cap=cap, gloves=False, skin_tone=skt, hair=hair, build=bld)
        rigs.append((rig, nm, p0, p1, p2, f0, f1, cyc, stride, swing))
    f_open = word_frames('bakery').get('opens', 74)
    for f in range(frames):
        u = f / max(1, frames - 1)
        tada = L.smoothstep(f_open - 15, f_open + 8, f)
        settle = L.smoothstep(max(1, frames - 45), frames - 8, f)
        for rig, nm, p0, p1, p2, f0, f1, cyc, stride, swing in rigs:
            raw = bez_walk(rig, p0, p1, p2, f, f0, f1, cyc, stride=stride, swing=swing, lean=4.0, elbow=15, out=9)
            if raw >= 1.0:
                sway = sin(f * .06 + len(nm)); ph = nm[-1]
                if nm == 'ownerLead':
                    L.set_pose(rig, loc=p2, yaw=0, lean=2 - 2 * tada + .8 * sway, side_lean=2.5 * sin(f * .045 + 1), twist=4 * sin(f * .05) * tada,
                               head=(-3 - 4 * tada, 6 * sin(f * .04) * tada, 3 * sin(f * .05 + .5)),
                               armL=(6 + 38 * tada + 4 * sin(f * .1) * tada, 10 + 36 * tada, 22 + 28 * tada), armR=(6 + 36 * tada - 4 * sin(f * .1) * tada, 10 + 35 * tada, 22 + 29 * tada),
                               legL=(2, 4), legR=(-2, 5), bob=.006 * sin(f * .075))
                elif nm == 'ownerLock':
                    wv = .5 + .5 * sin(f * .24)
                    L.set_pose(rig, loc=p2, yaw=0, lean=2 + .8 * sway, side_lean=-2.5 * tada, twist=-3 * tada, head=(-4, -6 * tada, -5 * tada + 2 * sin(f * .05)),
                               armL=(8 + 14 * tada, 10 + 22 * tada, 24 + 26 * tada), armR=(14 + 30 * tada, 36 + 18 * tada, 52 + 38 * wv * tada),
                               legL=(2, 4), legR=(-2, 5), bob=.006 * sin(f * .08 + 1))
                elif nm == 'ownerLook':
                    L.set_pose(rig, loc=p2, yaw=0, lean=2 + .8 * sway, side_lean=3 * sin(f * .05 + 2), twist=-3 * sin(f * .045),
                               head=(-4, 7 * sin(f * .045 + .7), 4 * sin(f * .06)),
                               armL=(8 + 16 * tada + 4 * sin(f * .09), 10 + 24 * tada, 26 + 26 * tada), armR=(8 + 17 * tada, 10 + 25 * tada, 26 + 24 * tada + 4 * sin(f * .09 + 1)),
                               legL=(2, 4), legR=(-2, 5), bob=.007 * sin(f * .075 + 2))
                else:
                    L.set_pose(rig, loc=p2, yaw=0, lean=2 - 2 * tada + .7 * sway, side_lean=2 * sin(f * .05 + 3), twist=2 * sin(f * .04),
                               head=(-3 - 3 * tada + 2 * sin(f * .06), 5 * sin(f * .045), 2 * sin(f * .05)),
                               armL=(6 + 38 * tada, 10 - 26 * tada, 22 + 72 * tada + 3 * sin(f * .08)), armR=(6 + 38 * tada, 10 - 26 * tada, 22 + 76 * tada - 3 * sin(f * .08 + 1)),
                               legL=(3, 4), legR=(-3, 5), bob=.006 * sin(f * .07 + 3))
            L.key_character(rig, f)
    # the OPEN sign wakes up exactly as the bakery 'opens for business', with a tiny neon flicker
    ot = info.get('open_text')
    if ot:
        m = ot.data.materials[0]; inp = m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
        for f, val in [(0, .18), (max(0, f_open - 9), .18), (f_open - 4, .18), (f_open, 11.5), (f_open + 2, 4.0), (f_open + 5, 12.0), (f_open + 9, 9.5), (frames - 1, 9.5)]:
            inp.default_value = val; inp.keyframe_insert('default_value', frame=f)
        # object pop guarantees a readable switch-on even if a material curve is skipped
        ot.rotation_mode = 'XYZ'
        for f, sv in [(0, .02), (max(0, f_open - 5), .02), (f_open, 1.22), (f_open + 2, .94), (f_open + 4, 1.06), (f_open + 7, 1.0), (frames - 1, 1.0)]:
            ot.scale = (sv, sv, sv); ot.keyframe_insert('scale', frame=f)
    osp = info.get('open_spill')
    if osp:
        for f, val in [(0, 4), (max(0, f_open - 8), 4), (f_open - 5, 65), (f_open - 3, 10), (f_open, 130), (f_open + 4, 105), (frames - 1, 112)]:
            osp.data.energy = val; osp.data.keyframe_insert('energy', frame=f)
    cam = L.make_camera('cam12')
    def camfn(f, u):
        e = L.smooth(u)
        base = L.lerp((0.28, -3.18, 1.86), (0.14, -3.30, 1.80), e)
        tgt = L.lerp((0.36, 4.10, 1.92), (0.62, 3.05, 1.66), e)
        return {'loc': (base[0] + .018 * sin(f * .047), base[1], base[2] + .012 * sin(f * .061 + .4)),
                'target': (tgt[0] + .014 * sin(f * .04 + 1), tgt[1], tgt[2] + .012 * sin(f * .052)),
                'lens': 28.5 + 2.0 * e, 'focus': 6.5 - .8 * e, 'fstop': 4.4, 'roll': -1.2 + 2.2 * e + .16 * sin(f * .034)}
    L.bake_camera(cam, frames, camfn)
    print_location('12_bakery')
