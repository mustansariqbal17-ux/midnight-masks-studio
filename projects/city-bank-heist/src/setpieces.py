"""Large original set pieces: vault door, deposit boxes, CCTV, vehicles and the City Bank exterior."""
import bpy, bmesh, math, random
from math import radians, sin, cos, pi
from mathutils import Vector, Quaternion
import bank_lib as L


def vault_door(center, radius=1.62, name='vaultDoor'):
    """Massive round steel door on a left-hand hinge. Returns dict(pivot, center, radius)."""
    cx, cy, cz = center
    pivot = bpy.data.objects.new(name + '_hinge', None); L.link(pivot)
    pivot.location = (cx - radius, cy, cz); pivot.empty_display_size = 0.25
    steel = L.textured('vault_steel', 'steel'); dark = L.principled('vault_steel_dark', '#1b2735', metallic=0.88, rough=0.30)
    brass = L.textured('brass_brushed', 'brass_brushed'); red = L.principled('vault_red', '#7d2026', metallic=0.45, rough=0.34, coat=0.3)
    r = radius
    # disc body, layered outer rings, rivets
    L.cylinder(name + '_disc', (r, 0, 0), r, 0.30, steel, rot=(90, 0, 0), parent=pivot, vertices=64, bevel=0.05)
    L.torus(name + '_rim', (r, -0.17, 0), r - 0.09, 0.085, dark, rot=(90, 0, 0), parent=pivot, useg=64, vseg=12)
    L.torus(name + '_rim2', (r, -0.19, 0), r - 0.30, 0.035, brass, rot=(90, 0, 0), parent=pivot, useg=64, vseg=10)
    L.cylinder(name + '_inner', (r, -0.175, 0), r - 0.42, 0.05, steel, rot=(90, 0, 0), parent=pivot, vertices=48)
    L.torus(name + '_ringInner', (r, -0.215, 0), r - 0.48, 0.04, red, rot=(90, 0, 0), parent=pivot, useg=56, vseg=10)
    for i in range(18):
        a = 2 * pi * i / 18
        L.cylinder(name + f'_bolt{i}', (r + (r - 0.19) * cos(a), -0.225, (r - 0.19) * sin(a)), 0.060, 0.09, brass, rot=(90, 0, 0), parent=pivot, vertices=8)
        a2 = a + pi / 18
        L.sphere(name + f'_rivet{i}', (r + (r - 0.62) * cos(a2), -0.205, (r - 0.62) * sin(a2)), 0.038, dark, parent=pivot, seg=10, rings=6)
    # diagonal locking bars
    for rz in (38, -38):
        L.cube(name + '_bar', (r, -0.235, 0), (0.20, 0.07, 2 * (r - 0.28)), dark, bevel=0.025, rot=(0, rz, 0), parent=pivot)
    # porthole
    L.cylinder(name + '_portFrame', (r, -0.22, r * 0.43), 0.22, 0.09, brass, rot=(90, 0, 0), parent=pivot, vertices=32, bevel=0.02)
    L.cylinder(name + '_portGlass', (r, -0.275, r * 0.43), 0.165, 0.025, L.glass('vault_port_glass', '#ffc56e', alpha=0.75, rough=0.05, emit='#ffbd58', estr=2.2), rot=(90, 0, 0), parent=pivot, vertices=32)
    L.tube(name + '_portCrossH', [(r - 0.16, -0.29, r * 0.43), (r + 0.16, -0.29, r * 0.43)], 0.018, dark, parent=pivot)
    L.tube(name + '_portCrossV', [(r, -0.29, r * 0.43 - 0.16), (r, -0.29, r * 0.43 + 0.16)], 0.018, dark, parent=pivot)
    # central brass wheel
    L.cylinder(name + '_hub', (r, -0.33, 0), 0.16, 0.18, brass, rot=(90, 0, 0), parent=pivot, vertices=24, bevel=0.025)
    L.torus(name + '_wheel', (r, -0.44, 0), 0.55, 0.052, brass, rot=(90, 0, 0), parent=pivot, useg=40, vseg=10)
    for i in range(6):
        a = 2 * pi * i / 6 + pi / 12
        L.tube(name + f'_spoke{i}', [(r + 0.13 * cos(a), -0.42, 0.13 * sin(a)), (r + 0.55 * cos(a), -0.44, 0.55 * sin(a))], 0.035, brass, parent=pivot, resolution=3)
        L.sphere(name + f'_knob{i}', (r + 0.58 * cos(a), -0.45, 0.58 * sin(a)), 0.055, red, parent=pivot, seg=12, rings=8)
    L.sphere(name + '_hubCap', (r, -0.44, 0), 0.085, red, parent=pivot, seg=20, rings=12)
    # signage plates on the steel ring
    L.cube(name + '_plate', (r, -0.235, -r * 0.67), (r * 1.05, 0.045, 0.25), dark, bevel=0.025, parent=pivot)
    L.text(name + '_txt', 'CITY TRUST  •  VAULT 01', (r, -0.265, -r * 0.67), 0.115, brass, font='serif', extrude=0.008, facing='-y', parent=pivot, width=r * 0.90)
    # hinge arms and heavy vertical pin
    L.cylinder(name + '_pin', (-0.04, -0.08, 0), 0.15, 2.0, dark, rot=(0, 0, 0), parent=pivot, vertices=18, bevel=0.02)
    for zz in (-0.62, 0.62):
        L.cube(name + '_arm', (-0.04, 0.02, zz), (0.42, 0.32, 0.36), dark, bevel=0.06, parent=pivot)
    return {'pivot': pivot, 'center': (cx, cy, cz), 'radius': radius}


def opening_frame(name, center, width, height, frame=0.28, mat=None):
    """Rectangular heavy steel doorway frame around an opening at world center (x,y,z) facing -Y."""
    mat = mat or L.textured('vault_steel', 'steel')
    cx, cy, cz = center
    for sx in (-1, 1):
        L.cube(name + '_jamb', (cx + sx * (width / 2 + frame / 2), cy, cz), (frame, 0.42, height + frame * 2), mat, bevel=0.045)
        L.cube(name + '_jambTrim', (cx + sx * (width / 2 - 0.03), cy - 0.20, cz), (0.07, 0.12, height + frame * 2), L.principled('brass_bright', '#f0bd62', metallic=0.92, rough=0.2), bevel=0.02)
    for sz in (-1, 1):
        L.cube(name + '_head', (cx, cy, cz + sz * (height / 2 + frame / 2)), (width + frame * 2, 0.42, frame), mat, bevel=0.045)
        L.cube(name + '_headTrim', (cx, cy - 0.20, cz + sz * (height / 2 - 0.025)), (width, 0.10, 0.07), L.principled('brass_bright', '#f0bd62', metallic=0.92, rough=0.2), bevel=0.02)


def deposit_wall(center, cols=6, rows=5, box_w=0.46, box_h=0.25, gap=0.045, focus_num=7, name='boxes', seed=5):
    """Wall of brass safe-deposit boxes. Numbering runs left-to-right, top-to-bottom. Returns dict."""
    cx, cy, cz = center
    rng = random.Random(seed)
    pitch_x = box_w + gap; pitch_z = box_h + gap; W = cols * pitch_x - gap; Hh = rows * pitch_z - gap
    frame_m = L.principled('deposit_frame', '#2a2118', metallic=0.75, rough=0.35)
    door_m = L.textured('brass_brushed', 'brass_brushed'); bright = L.principled('brass_bright', '#f0bd62', metallic=0.92, rough=0.2)
    dark = L.principled('box_dark', '#18140e', rough=0.6); steel = L.textured('vault_steel', 'steel')
    L.cube(name + '_back', (cx, cy + 0.10, cz), (W + 0.34, 0.22, Hh + 0.34), dark, bevel=0.02)
    # outer frame bars
    for sx in (-1, 1):
        L.cube(name + '_outerV', (cx + sx * (W / 2 + 0.15), cy, cz), (0.20, 0.22, Hh + 0.32), frame_m, bevel=0.04)
    for sz in (-1, 1):
        L.cube(name + '_outerH', (cx, cy, cz + sz * (Hh / 2 + 0.15)), (W + 0.5, 0.24, 0.20), frame_m, bevel=0.04)
    boxes = {}; focus = None
    for i in range(cols * rows):
        num = i + 1
        c = i % cols; r = i // cols
        x = cx - W / 2 + box_w / 2 + c * pitch_x
        z = cz + Hh / 2 - box_h / 2 - r * pitch_z
        L.cube(name + f'_f{num}', (x, cy - 0.025, z), (box_w + 0.034, 0.10, box_h + 0.028), frame_m, bevel=0.018)
        is_focus = (num == focus_num)
        if not is_focus:
            L.cube(name + f'_d{num}', (x, cy - 0.072, z), (box_w, 0.036, box_h), door_m if rng.random() < 0.72 else steel, bevel=0.014)
            L.cube(name + f'_tag{num}', (x, cy - 0.096, z + 0.008), (box_w * 0.36, 0.014, box_h * 0.42), bright if rng.random() < 0.55 else dark, bevel=0.008)
            L.text(name + f'_num{num}', str(num), (x, cy - 0.108, z + 0.006), box_h * 0.29, dark if num % 2 else bright, font='serif', extrude=0.002, facing='-y')
            L.cylinder(name + f'_key{num}', (x + box_w * 0.32, cy - 0.098, z - 0.005), 0.017, 0.014, dark, rot=(90, 0, 0), vertices=10)
            L.sphere(name + f'_pull{num}', (x - box_w * 0.34, cy - 0.102, z), (0.025, 0.018, 0.025), bright, seg=12, rings=8)
        else:
            # recess + stack of yellow deed paper inside
            L.cube(name + '_recess', (x, cy - 0.005, z), (box_w * 0.90, 0.055, box_h * 0.90), dark, bevel=0.01)
            paper = L.cube(name + '_paper', (x, cy - 0.041, z), (box_w * 0.66, 0.012, box_h * 0.70), L.principled('deed_yellow', '#f6d983', rough=0.66, emit='#ffd15a', estr=0.55), bevel=0.006, rot=(0, rng.uniform(-7, 7), 0))
            L.cube(name + '_paperBand', (x, cy - 0.050, z - 0.012), (box_w * 0.68, 0.010, 0.032), L.principled('deed_ribbon', '#a22f27', rough=0.5), bevel=0.004)
            piv = bpy.data.objects.new(name + '_hinge', None); L.link(piv); piv.location = (x - box_w / 2, cy - 0.092, z)
            L.cube(name + '_door', (box_w / 2, 0, 0), (box_w * 0.97, 0.036, box_h * 0.96), L.principled('focus_brass', '#d9a44e', metallic=0.9, rough=0.22, emit='#f2a52e', estr=0.12), bevel=0.015, parent=piv)
            L.cube(name + '_tagF', (box_w / 2, -0.022, box_h * 0.15), (box_w * 0.45, 0.01, box_h * 0.30), dark, bevel=0.007, parent=piv)
            L.text(name + '_numF', '7', (box_w / 2, -0.031, box_h * 0.15), box_h * 0.31, bright, font='serif', extrude=0.002, facing='-y', parent=piv)
            L.sphere(name + '_pullF', (box_w / 2 - box_w * 0.29, -0.035, 0), (0.033, 0.022, 0.033), bright, parent=piv, seg=14, rings=8)
            # glow lamp above the hero box
            L.cube(name + '_lamp', (x, cy - 0.16, z + box_h * 0.75), (box_w * 0.62, 0.05, 0.035), L.principled('box_lamp', '#ffe3a0', emit='#ffc55e', estr=8, rough=0.25), bevel=0.012)
            focus = {'pivot': piv, 'paper': paper, 'pos': (x, cy - 0.07, z), 'width': box_w, 'height': box_h}
        boxes[num] = {'pos': (x, cy - 0.10, z), 'w': box_w, 'h': box_h}
    return {'boxes': boxes, 'focus': focus, 'center': center, 'width': W, 'height': Hh}


def cctv(name, loc, target, color='#ff3a2c', lens_color='#16202e'):
    """Security camera pointing along local -Z. root can be re-aimed with aim_camera()."""
    root = bpy.data.objects.new(name, None); L.link(root); root.location = loc; root.empty_display_size = 0.1
    body = L.principled('cctv_body', '#d7dbe0', rough=0.45); dark = L.principled('cctv_dark', '#10141b', rough=0.3)
    L.cube(name + '_housing', (0, 0, 0), (0.16, 0.16, 0.30), body, bevel=0.035, parent=root)
    L.cube(name + '_hood', (0, 0.01, 0.08), (0.19, 0.19, 0.05), dark, bevel=0.02, parent=root)
    L.cylinder(name + '_lensBarrel', (0, 0, -0.17), 0.065, 0.10, dark, parent=root, vertices=24)
    L.cylinder(name + '_lens', (0, 0, -0.225), 0.050, 0.02, L.glass('cctv_lens', lens_color, alpha=0.85, rough=0.02, emit='#4e9fcb', estr=0.4), parent=root, vertices=24)
    L.sphere(name + '_led', (0.056, -0.083, -0.05), 0.018, L.principled('cctv_led', color, emit=color, estr=14), parent=root, seg=10, rings=6)
    aim(root, loc, target)
    return root


def aim(obj, loc, target, pan=0.0, roll=0.0):
    d = Vector(target) - Vector(loc); q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), radians(pan)) @ Quaternion((1, 0, 0), radians(roll))
    obj.location = loc; obj.rotation_mode = 'QUATERNION'; obj.rotation_quaternion = q


def vehicle(name, loc, rot_z=0.0, kind='van', color='#111721', lights_on=True, taxi=False):
    root = bpy.data.objects.new(name + '_root', None); L.link(root); root.location = loc; root.rotation_euler = (0, 0, radians(rot_z))
    paint = L.principled(name + '_paint', color, metallic=0.55, rough=0.22, coat=0.8)
    dark = L.principled('vehicle_black', '#07090d', rough=0.32, coat=0.4)
    glass_m = L.glass('vehicle_glass', '#0e2236', alpha=0.78, rough=0.04, coat=0.8, emit='#143555', estr=0.35)
    tire = L.principled('rubber_tire', '#07080a', rough=0.78); rim = L.principled('wheel_rim', '#aeb7c0', metallic=0.85, rough=0.24)
    head = L.principled('headlight_on', '#fff1c5', emit='#ffe6a8', estr=10 if lights_on else 0.1, rough=0.15)
    tail = L.principled('taillight_on', '#ff2b20', emit='#ff2015', estr=8 if lights_on else 0.2, rough=0.18)
    length = 4.3 if kind == 'van' else 4.2; width = 1.9 if kind == 'van' else 1.8; height = 1.08 if kind == 'van' else 0.72
    base_z = 0.42 + height / 2
    # chassis / body with rounded bevel
    L.cube(name + '_body', (0, 0, base_z), (width, length, height), paint, bevel=0.16, seg=3, parent=root)
    if kind == 'van':
        L.cube(name + '_cargo', (0, -0.45, 1.48), (width * 0.95, length * 0.70, 1.16), paint, bevel=0.16, seg=3, parent=root)
        L.cube(name + '_roof', (0, -0.45, 2.07), (width * 0.78, length * 0.64, 0.09), paint, bevel=0.04, parent=root)
        # windshield and side windows
        L.cube(name + '_wind', (0, 1.05, 1.62), (width * 0.82, 0.08, 0.62), glass_m, bevel=0.035, rot=(15, 0, 0), parent=root)
        for sx in (-1, 1):
            L.cube(name + '_sidewin', (sx * (width * 0.955 / 2), 0.85, 1.64), (0.06, 0.95, 0.54), glass_m, bevel=0.03, parent=root)
            L.cube(name + '_reardoor', (sx * 0.45, -length * 0.5 - 0.015, 1.42), (0.78, 0.04, 1.28), paint, bevel=0.03, parent=root)
            L.cube(name + '_rearwin', (sx * 0.45, -length * 0.5 - 0.04, 1.86), (0.56, 0.025, 0.32), glass_m, bevel=0.03, parent=root)
            L.cube(name + '_rearhandle', (sx * 0.1, -length * 0.5 - 0.05, 1.42), (0.05, 0.04, 0.22), dark, bevel=0.015, parent=root)
            L.cube(name + '_taillight', (sx * 0.74, -length * 0.5 - 0.02, 1.02), (0.20, 0.045, 0.34), tail, bevel=0.03, parent=root)
        L.cube(name + '_plate', (0, -length * 0.5 - 0.055, 1.06), (0.52, 0.025, 0.16), L.principled('license_plate', '#e7e3cf', rough=0.4, emit='#e7e3cf', estr=0.15), bevel=0.012, parent=root)
        L.text(name + '_plateTxt', 'CB-0707', (0, -length * 0.5 - 0.070, 1.06), 0.10, dark, font='sans', extrude=0.002, facing='-y', parent=root)
        # roof rack + ladder
        for sx in (-0.55, 0.55):
            L.tube(name + '_rack', [(sx, -1.65, 2.17), (sx, -1.65, 2.28), (sx, 0.45, 2.28), (sx, 0.45, 2.17)], 0.025, dark, parent=root)
        for yy in (-1.4, -0.8, -0.2, 0.3):
            L.tube(name + '_rackX', [(-0.6, yy, 2.28), (0.6, yy, 2.28)], 0.022, dark, parent=root)
    else:
        L.cube(name + '_cabin', (0, -0.15, 1.22), (width * 0.83, 2.25, 0.74), paint, bevel=0.22, seg=3, parent=root)
        L.cube(name + '_windF', (0, 0.88, 1.26), (width * 0.75, 0.07, 0.48), glass_m, bevel=0.03, rot=(24, 0, 0), parent=root)
        L.cube(name + '_windR', (0, -1.23, 1.26), (width * 0.75, 0.07, 0.44), glass_m, bevel=0.03, rot=(-22, 0, 0), parent=root)
        for sx in (-1, 1):
            L.cube(name + '_sidewin', (sx * width * 0.425, -0.15, 1.25), (0.03, 1.68, 0.42), glass_m, bevel=0.03, parent=root)
            L.cube(name + '_taillight', (sx * 0.66, -length * 0.5 - 0.015, 0.84), (0.25, 0.045, 0.15), tail, bevel=0.03, parent=root)
        if taxi:
            L.cube(name + '_taxitop', (0, -0.15, 1.68), (0.62, 0.26, 0.18), L.principled('taxi_sign', '#ffd57c', emit='#ffc04a', estr=7, rough=0.3), bevel=0.04, parent=root)
            L.text(name + '_taxitxt', 'TAXI', (0, -0.29, 1.68), 0.12, dark, font='sans', extrude=0.006, facing='-y', parent=root)
    # headlights
    for sx in (-1, 1):
        L.cube(name + '_headlight', (sx * width * 0.34, length * 0.5 + 0.01, 0.82), (0.33, 0.05, 0.22), head, bevel=0.04, parent=root)
        L.cube(name + '_bumper', (0, length * 0.5 + 0.02, 0.55), (width * 0.92, 0.12, 0.14), dark, bevel=0.04, parent=root)
        L.cube(name + '_rearBumper', (0, -length * 0.5 - 0.03, 0.55), (width * 0.92, 0.12, 0.14), dark, bevel=0.04, parent=root)
    # wheels
    wy = 1.32 if kind == 'van' else 1.28
    for sx in (-1, 1):
        for sy in (-1, 1):
            wx = sx * (width * 0.5 - 0.03); wyy = sy * wy
            L.cylinder(name + '_tire', (wx, wyy, 0.40), 0.40, 0.27, tire, rot=(0, 90, 0), parent=root, vertices=28, bevel=0.07)
            L.cylinder(name + '_rim', (wx + sx * 0.02, wyy, 0.40), 0.24, 0.285, rim, rot=(0, 90, 0), parent=root, vertices=24, bevel=0.02)
    if lights_on:
        # actual light pools in front and tail glow; parented transforms manually via root rotation
        wl = root.matrix_world @ Vector((0, length * 0.5 + 0.15, 0.82))
        # root matrix may not be updated yet; compute from loc/rot directly
        yaw = radians(rot_z); fx = sin(yaw) * (length * 0.5 + 0.15); fy = cos(yaw) * (length * 0.5 + 0.15)
        for sx in (-0.5, 0.5):
            lx = loc[0] + sx * width * 0.5 * cos(yaw) + fx; ly = loc[1] - sx * width * 0.5 * sin(yaw) + fy
            L.spot(name + '_beam', (lx, ly, 0.92), (lx + sin(yaw) * 6, ly + cos(yaw) * 6, 0.15), '#ffe4ae', 110, size=52, blend=0.55, radius=0.1)
    return root


def build_exterior(bakery=False, sunrise=False, with_climbers=True, seed=4, frames=1):
    """Night (or sunrise) City Bank corner with real street layers. Returns geometry lookup."""
    rng = random.Random(seed)
    asphalt = L.textured('asphalt_wet', 'asphalt')
    sidewalk = L.principled('sidewalk_stone', '#68717d', rough=0.30)
    curb_m = L.principled('curb_stone', '#8a8d92', rough=0.38)
    stone = L.principled('bank_limestone', '#b8aa90' if not bakery else '#d8c7a4', rough=0.55)
    stone_d = L.principled('bank_stone_dark', '#63594a', rough=0.5)
    gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    gold_glow = L.principled('bank_gold_sign', '#ffd780', metallic=0.55, rough=0.22, emit='#ffc860', estr=1.5)
    brick = L.textured('brick_facade', 'brick_facade')
    info = {}
    # ---- ground, sidewalk, puddles
    L.cube('street', (0, -1.8, -0.07), (34, 20, 0.12), asphalt)
    L.cube('walk', (0, 8.4, 0.015), (22, 3.0, 0.14), sidewalk, bevel=0.02)
    L.cube('curb', (0, 6.82, 0.025), (22, 0.26, 0.18), curb_m, bevel=0.025)
    for ix in range(-7, 8):
        L.cube('walkSeam', (ix * 1.5, 8.4, 0.087), (0.025, 3.0, 0.006), L.principled('walk_seam', '#333a42', rough=0.6))
    # double yellow centre lines
    for sx in (-0.22, 0.22):
        L.cube('lane', (sx, -1.2, -0.005), (0.09, 13.5, 0.012), L.principled('lane_yellow', '#c99a32', rough=0.55, emit='#c99a32', estr=0.05))
    for i in range(8):
        L.cube('dash', (-4.5 + i * 2.2, 4.8, -0.004), (0.95, 0.10, 0.013), L.principled('lane_white', '#bcc3c6', rough=0.5))
    wet = L.principled('puddle_water', '#09131f', metallic=0.35, rough=0.035, coat=0.8)
    for i, (x, y, sx, sy, z) in enumerate([(-1.9, 2.4, 1.5, 0.55, 0.0), (0.7, 3.6, 1.0, 0.38, 0.0), (2.4, 1.2, 0.72, 0.45, 0.0), (-0.6, -2.4, 1.6, 0.6, 0.0),
                                             (0.9, 8.25, 0.85, 0.35, 0.09), (-1.8, 8.9, 0.65, 0.24, 0.09), (2.7, 4.9, 1.2, 0.42, 0.0)]):
        L.sphere('puddle', (x, y, z + 0.004), (sx, sy, 0.006), wet, seg=28, rings=8)
    # ---- bank building
    L.cube('bankLower', (0, 12.8, 3.2), (13.0, 6.4, 6.4), stone, bevel=0.06)
    L.cube('bankPlinth', (0, 9.48, 0.45), (13.25, 0.36, 0.90), stone_d, bevel=0.045)
    for zz, hh in ((6.05, 0.42), (4.12, 0.18), (0.92, 0.14)):
        L.cube('bankBand', (0, 9.45, zz), (13.35, 0.48, hh), stone_d if zz != 0.92 else gold, bevel=0.025)
    for i in range(23):
        L.cube('dentil', (-6.15 + i * 0.56, 9.20, 5.82), (0.27, 0.20, 0.19), stone, bevel=0.03)
    # upper tower + roof
    L.cube('bankTower', (0, 12.95, 9.85), (9.6, 6.0, 6.9), brick, bevel=0.06)
    L.cube('towerCornice', (0, 12.95, 13.34), (10.3, 6.55, 0.42), stone_d, bevel=0.06)
    L.cube('towerCrown', (0, 12.95, 13.68), (6.6, 4.2, 0.32), brick, bevel=0.05)
    L.window_wall('towerWindows', (0, 9.92, 9.78), 8.0, 4.35, 4, 3, L.glass('tower_win_warm', '#ffd486', alpha=0.9, rough=0.3, emit='#f5c273', estr=1.15),
                  L.principled('tower_win_off', '#0a1725', rough=0.18, coat=0.7), seed=17, lit=0.36 if not sunrise else 0.20, frame_mat=stone_d)
    # side wings / neighbours
    for sx in (-1, 1):
        h = 9.4 if sx < 0 else 11.0
        L.cube('neighbor', (sx * 9.45, 13.0, h / 2), (5.4, 6.4, h), L.textured('brick_facade', 'brick_facade') if sx > 0 else L.principled('neighbor_stone', '#33445a', rough=0.68), bevel=0.05)
        L.cube('neighborCornice', (sx * 9.45, 12.95, h + 0.15), (5.8, 6.8, 0.3), stone_d, bevel=0.05)
        L.window_wall('neighborWin', (sx * 9.45, 9.83, h * 0.62), 4.2, h * 0.55, 2, 3, L.glass('neigh_win', '#ffd897', alpha=0.9, rough=0.3, emit='#ffcc7c', estr=1.9),
                      L.principled('neigh_off', '#07131f', rough=0.2), seed=20 + int(sx), lit=0.55, frame_mat=stone_d, gap=0.18)
    # neighbouring vertical neon signs
    for sx, word, col, x in ((-1, 'DINER', '#52d9ff', -4.25), (1, 'HOTEL', '#ff4fab', 4.25)):
        if bakery:
            word, col = ('BREAD', '#ffd36a') if sx < 0 else ('OPEN', '#5fe3b0')
        L.cube('neonBoard', (x, 9.36, 4.62), (1.12, 0.14, 1.32), L.principled('neon_board', '#0a111b', rough=0.5), bevel=0.04)
        L.text('neonWord', word, (x, 9.265, 4.67), 0.28, L.principled('neon_' + col, col, emit=col, estr=9, rough=0.25), font='sans', extrude=0.012, facing='-y', width=0.94)
        pts = [(x - 0.48 * cos(t), 9.25, 4.62 + 0.55 * sin(t)) for t in [i * 2 * pi / 24 for i in range(25)]]
        L.neon_tube('neonBorder', [(x - 0.48, 9.25, 4.02), (x + 0.48, 9.25, 4.02), (x + 0.48, 9.25, 5.22), (x - 0.48, 9.25, 5.22), (x - 0.48, 9.25, 4.02)], col, radius=0.018, strength=9)
        L.point('neonSpill', (x, 8.8, 4.6), col, 130 if not sunrise else 70, radius=0.3, shadow=False)
    # entrance doorway: warm depth + glass doors + brass frames
    glow_col = '#ffcf86' if not bakery else '#ffe3aa'
    L.cube('doorBackGlow', (0, 9.55, 2.05), (3.15, 0.10, 3.65), L.principled('bank_interior_glow', glow_col, rough=0.4, emit=glow_col, estr=1.45 if not bakery else 2.25), bevel=0.03)
    L.cube('doorLintel', (0, 9.25, 3.92), (3.8, 0.55, 0.34), stone_d, bevel=0.05)
    for sx in (-1, 1):
        L.cube('doorSideCol', (sx * 1.82, 9.24, 2.08), (0.40, 0.48, 3.95), stone, bevel=0.05)
        L.cube('doorSideColBase', (sx * 1.82, 9.24, 0.26), (0.56, 0.58, 0.36), stone_d, bevel=0.045)
        L.cube('doorSideColCap', (sx * 1.82, 9.24, 3.96), (0.58, 0.60, 0.24), gold, bevel=0.045)
    # glass door leaves and brass mullions
    for x, w in ((0, 0.06), (-0.78, 0.07), (0.78, 0.07), (-1.56, 0.10), (1.56, 0.10)):
        L.cube('doorMullion', (x, 9.35, 2.03), (w, 0.11, 3.55), gold, bevel=0.025)
    for zz in (0.27, 2.08, 3.36, 3.78):
        L.cube('doorRail', (0, 9.35, zz), (3.18, 0.11, 0.065 if zz not in (0.27, 3.78) else 0.12), gold, bevel=0.02)
    for sx in (-1, 1):
        L.cube('doorGlass', (sx * 0.39, 9.36, 1.82), (0.69, 0.035, 3.0), L.glass('door_glass', '#8cc1dc', alpha=0.20, rough=0.03, coat=0.85), bevel=0.015)
        L.cube('doorGlassSide', (sx * 1.17, 9.36, 1.82), (0.68, 0.035, 3.0), L.glass('door_glass', '#8cc1dc', alpha=0.20, rough=0.03, coat=0.85), bevel=0.015)
        L.tube('doorHandle', [(sx * 0.09, 9.24, 1.42), (sx * 0.09, 9.24, 2.18)], 0.032, gold, resolution=3)
        L.tube('doorHandle2', [(sx * 0.64, 9.24, 1.42), (sx * 0.64, 9.24, 2.18)], 0.032, gold, resolution=3)
    L.text('doorHours', 'OPEN 24 HOURS' if not bakery else 'FRESH FROM THE VAULT', (0, 9.23, 3.55), 0.16, gold, font='sans', extrude=0.008, facing='-y', width=2.2)
    # engaged columns flanking entrance + lower windows
    for sx in (-1, 1):
        L.cylinder('column', (sx * 2.55, 9.17, 2.45), 0.32, 4.5, L.textured('marble_bank', 'marble'), vertices=28, radius2=0.28, bevel=0.025)
        L.cube('columnBase', (sx * 2.55, 9.17, 0.26), (0.86, 0.72, 0.36), stone_d, bevel=0.045)
        L.cube('columnCap', (sx * 2.55, 9.17, 4.76), (0.94, 0.80, 0.30), gold, bevel=0.05)
        for k in range(8):
            a = k * 2 * pi / 8
            L.tube('colFlute', [(sx * 2.55 + 0.30 * cos(a), 9.17 + 0.30 * sin(a), 0.52), (sx * 2.55 + 0.28 * cos(a), 9.17 + 0.28 * sin(a), 4.55)], 0.013, stone_d, resolution=1)
        # warm sconce on facade
        L.sphere('sconce', (sx * 3.42, 9.40, 3.3), (0.12, 0.10, 0.24), L.principled('sconce_glow', '#ffd48a', emit='#ffc56e', estr=6, rough=0.3), seg=14, rings=10)
        L.point('sconceLight', (sx * 3.42, 9.05, 3.3), '#ffc272', 55 if not sunrise else 25, radius=0.3, shadow=False)
        # flanking tall windows
        wx = sx * 4.72
        L.cube('lowerWinFrame', (wx, 9.45, 2.48), (1.42, 0.20, 2.65), stone_d, bevel=0.06)
        L.cube('lowerWinGlass', (wx, 9.32, 2.48), (1.10, 0.05, 2.30), L.glass('lower_win_warm', '#ffd48b' if not bakery else '#ffe7b3', alpha=0.92, rough=0.3, emit='#ffbf6a', estr=2.2), bevel=0.03)
        L.cube('lowerWinMull', (wx, 9.275, 2.48), (0.055, 0.045, 2.34), gold, bevel=0.015)
        L.cube('lowerWinMullH', (wx, 9.275, 2.52), (1.12, 0.045, 0.055), gold, bevel=0.015)
    # main sign board
    sign_cx = -0.42; sign_w = 6.35
    sign_board = L.cube('signBoard', (sign_cx, 9.35, 5.08), (sign_w, 0.22, 1.40), L.principled('sign_board', '#0d1a26' if not bakery else '#173e38', rough=0.38, metallic=0.25), bevel=0.07)
    for zz in (4.34, 5.82):
        L.cube('signTrim', (sign_cx, 9.20, zz), (sign_w + 0.11, 0.14, 0.08), gold, bevel=0.025)
    for sx in (-1, 1):
        L.cube('signTrimV', (sign_cx + sx * (sign_w / 2 + 0.025), 9.20, 5.08), (0.08, 0.14, 1.50), gold, bevel=0.025)
    if not bakery:
        L.text('bankSign', 'CITY BANK', (sign_cx, 9.18, 5.12), 0.94, gold_glow, font='serif', extrude=0.085, bevel=0.012, facing='-y', width=5.55)
        L.text('bankSub', 'TRUST  •  SAFE DEPOSIT  •  EST. 1892', (sign_cx, 9.19, 4.44), 0.165, gold, font='serif', extrude=0.014, facing='-y', width=4.9)
    else:
        L.text('bakerySign', "MARA'S BAKERY", (sign_cx, 9.18, 5.12), 0.94, gold_glow, font='serif', extrude=0.085, bevel=0.012, facing='-y', width=5.60)
        L.text('bakerySub', 'FRESH BREAD  •  CINNAMON ROLLS  •  FORMERLY CITY BANK', (sign_cx, 9.19, 4.44), 0.15, L.principled('bakery_sub', '#ffe8b5', emit='#ffdd9e', estr=0.7, rough=0.45), font='serif', extrude=0.012, facing='-y', width=5.2)
    L.area('signWash', (sign_cx, 8.6, 6.4), (sign_cx, 9.3, 5.0), '#ffcc7d' if not bakery else '#ffe0a3', 260, size=5.4, size_y=0.8, shadow=False)
    # striped bakery awning above the door
    if bakery:
        for i in range(14):
            x = -1.95 + i * 0.30
            col = '#b7322d' if i % 2 == 0 else '#f4e4c1'
            L.cube('awning', (x, 9.02, 3.72), (0.29, 0.82, 0.085), L.cloth(col, 0.8, 0.25, 'awning_' + col), bevel=0.018, rot=(-22, 0, 0))
        L.cube('awningFront', (0, 8.64, 3.54), (4.25, 0.07, 0.22), L.cloth('#7f201e', 0.8, 0.25, 'awning_trim'), bevel=0.025)
    # ---- fire escape on the right bay (functional stairs, used by the hook)
    dark_metal = L.principled('fire_escape_metal', '#131b25', metallic=0.78, rough=0.42)
    path = [(3.42, 8.92, 1.20), (2.12, 8.92, 2.85), (3.42, 8.92, 4.45), (2.12, 8.92, 6.05), (2.86, 8.92, 7.30)]
    def landing(xc, z, w=1.55):
        L.cube('landing', (xc, 8.84, z - 0.045), (w, 0.82, 0.075), dark_metal, bevel=0.02)
        for sx in (-1, 1):
            L.tube('landPost', [(xc + sx * (w / 2 - 0.03), 8.48, z), (xc + sx * (w / 2 - 0.03), 8.48, z + 0.98)], 0.028, dark_metal)
            L.tube('landPostB', [(xc + sx * (w / 2 - 0.03), 9.20, z), (xc + sx * (w / 2 - 0.03), 9.20, z + 0.98)], 0.028, dark_metal)
        L.tube('landRailTop', [(xc - w / 2 + 0.03, 8.48, z + 0.98), (xc + w / 2 - 0.03, 8.48, z + 0.98)], 0.03, dark_metal)
        L.tube('landRailMid', [(xc - w / 2 + 0.03, 8.48, z + 0.50), (xc + w / 2 - 0.03, 8.48, z + 0.50)], 0.022, dark_metal)
        L.tube('landRailSideL', [(xc - w / 2 + 0.03, 8.48, z + 0.98), (xc - w / 2 + 0.03, 9.2, z + 0.98)], 0.03, dark_metal)
        L.tube('landRailSideR', [(xc + w / 2 - 0.03, 8.48, z + 0.98), (xc + w / 2 - 0.03, 9.2, z + 0.98)], 0.03, dark_metal)
        for bx in (-0.45, 0.45):
            L.tube('brace', [(xc + bx, 9.15, z - 0.1), (xc + bx, 8.95, z - 0.50), (xc + bx, 8.92, z - 0.95)], 0.028, dark_metal)
    landing(2.78, 1.20, 1.75); landing(2.77, 2.85, 1.55); landing(2.78, 4.45, 1.55); landing(2.45, 6.05, 1.55)
    L.cube('topLanding', (2.52, 8.85, 7.27), (1.25, 0.8, 0.075), dark_metal, bevel=0.02)
    for seg in range(4):
        a, b = path[seg], path[seg + 1]
        n = 11
        for k in range(n):
            t = (k + 0.5) / n; x = a[0] + (b[0] - a[0]) * t; z = a[2] + (b[2] - a[2]) * t
            L.cube('stair', (x, 8.86, z), (0.15, 0.72, 0.032), dark_metal, bevel=0.008, rot=(0, 0, 0))
        for yy in (8.47, 9.23):
            L.tube('stringer', [(a[0], yy, a[2] + 0.04), (b[0], yy, b[2] + 0.04)], 0.030, dark_metal)
            L.tube('handrail', [(a[0], yy, a[2] + 1.0), (b[0], yy, b[2] + 1.0)], 0.032, dark_metal)
            for k in (0.25, 0.5, 0.75):
                t = k; x = a[0] + (b[0] - a[0]) * t; z = a[2] + (b[2] - a[2]) * t
                L.tube('railPost', [(x, yy, z), (x, yy, z + 1.0)], 0.022, dark_metal)
    # drop ladder at the bottom
    for sx in (-0.23, 0.23):
        L.tube('ladderRail', [(3.95 + sx, 8.6, 0.10), (3.95 + sx, 8.98, 1.22)], 0.028, dark_metal)
    for k in range(5):
        t = (k + 0.5) / 5; z = 0.12 + 1.08 * t
        L.tube('ladderRung', [(3.72, 8.58 + 0.38 * t, z), (4.18, 8.58 + 0.38 * t, z)], 0.022, dark_metal)
        L.tube('ladderRung', [(3.72, 8.95 + 0.03 * t, z), (4.18, 8.95 + 0.03 * t, z)], 0.02, dark_metal)
    info['path'] = path
    # ---- skyline, fog, stars, sun
    if not sunrise:
        L.world('#081425', 0.46, fog='#395470', fog_density=0.010, anisotropy=0.35, exposure=0.22)
        L.skyline('skyline', y=34.0, xr=(-26, 26), base_z=-3.5, seed=31, lit_ratio=0.45, height=(11, 29))
        for i in range(18):
            L.sphere('star', (-15 + i * 1.72, 33.5, 14 + (i * 7 % 9) * 0.9), 0.035 + (i % 3) * 0.012, L.principled('star', '#dcecff', emit='#d7e9ff', estr=6), seg=8, rings=6)
    else:
        L.world('#e8a27f', 0.72, fog='#d9a07a', fog_density=0.007, anisotropy=0.4, exposure=0.0)
        # rosy sunrise sky panel behind skyline, sun disc, clouds, birds
        L.cube('skyBack', (0, 43, 12), (80, 0.2, 42), L.principled('sunrise_grad', '#ffd09c', emit='#ffb477', estr=2.6, rough=0.9))
        for k, (x, y, z, sx, sy, col, op) in enumerate([(-7, 41, 19, 7, 1.1, '#ffce9c', 0.9), (7, 41.2, 22, 8, 1.3, '#ffd9b0', 0.85), (1, 41.5, 11.8, 9, 0.9, '#ff9d78', 0.88), (-8, 41.8, 10.4, 5.5, 0.8, '#ffd8b2', 0.8), (8, 41.8, 12.2, 5.0, 0.75, '#ffd8b2', 0.8)]):
            L.sphere('sunCloud', (x, y, z), (sx, 0.25, sy), L.principled('cloud_' + col + str(k), col, emit=col, estr=.7, alpha=op, rough=1.0), seg=24, rings=10)
        L.sphere('sun', (-8.8, 20.0, 13.2), 1.85, L.principled('sun_disc', '#fff2c8', emit='#ffd88e', estr=7, rough=0.5), seg=36, rings=20)
        L.area('sunGlow', (-1, 31, 11), (0, 0, 1), '#ffb66b', 350, size=6, shadow=False)
        L.skyline('skyline', y=37.0, xr=(-28, 28), base_z=-3.5, seed=31, lit_ratio=0.14, height=(9, 26),
                  palette=('#3e3345', '#4a3645', '#332d40', '#553b45'))
        # birds
        bird_m = L.principled('bird_silhouette', '#2e2632', rough=0.8)
        for k, (x, z, sz) in enumerate([(-2.6, 9.3, 0.15), (-1.9, 10.0, 0.11), (-3.0, 10.4, 0.1), (2.7, 8.6, 0.12), (3.1, 9.2, 0.09), (1.7, 10.7, 0.08)]):
            L.tube('birdL', [(x, 7.8, z), (x - sz, 7.78, z + sz * 0.55), (x - sz * 1.5, 7.76, z + sz * 0.25)], 0.022, bird_m, resolution=1)
            L.tube('birdR', [(x, 7.8, z), (x + sz, 7.78, z + sz * 0.55), (x + sz * 1.5, 7.76, z + sz * 0.25)], 0.022, bird_m, resolution=1)
    # ---- street furniture
    info['lamps'] = [L.streetlamp('lampL', (-2.9, 5.7, 0), height=4.7, color='#ffc06a', power=220 if not sunrise else 30, arm=0.85, rot_z=0),
                     L.streetlamp('lampR', (3.45, 5.95, 0), height=4.4, color='#ffc678', power=190 if not sunrise else 20, arm=0.8, rot_z=180)]
    cab = vehicle('cab', (-4.6, 1.7, 0), rot_z=0, kind='sedan', color='#e3a51e', lights_on=True, taxi=True)
    if with_climbers and not sunrise:
        van = vehicle('van', (2.08, 2.3, 0), rot_z=0, kind='van', color='#111a28', lights_on=True)
        L.point('vanTailGlow', (2.08, 0.1, 1.0), '#ff2a1c', 22, radius=0.3, shadow=False)
    else:
        cab = None
    if not sunrise:
        # night key lighting: facade gold + cool blue rim + street scatter
        L.area('bankKey', (-2.8, 5.6, 7.0), (0, 9.5, 4.0), '#ffd18a', 880, size=4.5, size_y=3.2)
        L.area('bankFill', (3.5, 4.6, 4.2), (0, 9.4, 3.0), '#6fb9ff', 560, size=4.0)
        L.area('streetCool', (-4.0, -3.0, 5.5), (0.5, 2.0, 1.6), '#3d7cff', 420, size=5.0, size_y=3.0, shadow=False)
        L.area('streetWarm', (3.5, 5.0, 5.6), (0.5, 4.2, 0.0), '#ffb35e', 520, size=4.5, shadow=False)
        L.point('porticoLight', (0, 8.55, 3.65), '#ffca7c', 160, radius=0.4, shadow=True)
        # dedicated cool rim so the dark outfits stay saturated but edges read on the stair silhouettes
        L.area('climbRim', (0.6, 7.25, 6.4), (2.75, 8.8, 4.1), '#9bcfff', 150, size=2.2, size_y=2.2, shadow=False)
        L.area('climbKey', (-0.7, 4.6, 5.4), (2.85, 8.82, 4.2), '#ffd195', 65, size=1.8, size_y=1.8, shadow=False)
        if with_climbers:
            L.rain_system('rainNear', xr=(-5.5, 5.5), yr=(-3.2, 6.0), count=92, frames=frames, height=6.0, area_z=4.5, color='#aecdea', alpha=0.19, seed=3, slant=0.11, layers=7)
            # longer animation for the full shot is added by shot builder by spanning frames: easiest rebuild here using frames param
    else:
        L.area('sunKey', (-6.5, 3.0, 9.0), (0.0, 9.0, 4.0), '#ffbf80', 950, size=8.0, size_y=5.0)
        L.area('sunFront', (1.5, 1.5, 5.5), (0.0, 4.0, 1.5), '#ffd6b0', 190, size=6.0, shadow=False)
        L.area('coolSky', (4.5, 5.0, 7.5), (1.5, 6.0, 2.0), '#bfe4ff', 150, size=4.0, shadow=False)
    info['bank_sign'] = sign_board
    return info


def build_lobby(bakery=False, frames=120, seed=7):
    """Marble City Bank lobby; optionally transformed into Mara's Bakery for the finale."""
    rng = random.Random(seed); info = {}
    marble = L.textured('marble', 'marble')
    wall_col = '#243348' if not bakery else '#d9c39a'
    wall_m = L.principled('lobby_wall', wall_col, rough=0.55)
    dark_wood = L.textured('wood_pallet', 'wood') if not bakery else L.textured('wood_pallet', 'wood')
    gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    brass = L.textured('brass_brushed', 'brass_brushed')
    navy = L.cloth('#182840', 0.66)
    cream = L.principled('lobby_cream', '#e8dcc2', rough=0.52)
    # floor, rugs, ceiling
    L.cube('lobbyFloor', (0, 1.7, -0.06), (8.8, 10.6, 0.12), marble, bevel=0.02)
    # inlaid floor border stripes
    for sx in (-1, 1):
        L.cube('floorInlay', (sx * 2.15, 1.6, 0.006), (0.11, 7.8, 0.012), gold)
        L.cube('floorInlay2', (sx * 2.35, 1.6, 0.006), (0.035, 7.8, 0.012), L.principled('floor_inlay_dark', '#3a2d22', rough=0.28))
    for yy in (1.4, 3.25, 5.1):
        L.cube('floorCross', (0, yy, 0.006), (4.45, 0.075, 0.012), gold)
    L.cube('lobbyCeil', (0, 1.7, 5.25), (8.8, 10.6, 0.18), wall_m, bevel=0.03)
    for sx in (-1, 1):
        L.cube('sideWall', (sx * 4.35, 1.7, 2.6), (0.25, 10.6, 5.2), wall_m, bevel=0.04)
        # wainscot and pilasters along side walls
        L.cube('wainscot', (sx * 4.19, 1.7, 0.62), (0.10, 10.2, 1.2), dark_wood, bevel=0.02)
        L.cube('wainTrim', (sx * 4.15, 1.7, 1.26), (0.13, 10.2, 0.10), gold, bevel=0.02)
        for yy in (-1.9, 0.2, 2.3, 4.4, 6.5):
            L.cube('pilaster', (sx * 4.14, yy, 2.6), (0.26, 0.34, 5.2), cream, bevel=0.04)
            L.cube('pilasterCap', (sx * 4.10, yy, 4.92), (0.40, 0.44, 0.22), gold, bevel=0.04)
    # back wall with central glass entrance at y=6.9
    L.cube('backWallL', (-3.05, 7.05, 2.6), (2.6, 0.35, 5.2), wall_m, bevel=0.04)
    L.cube('backWallR', (3.05, 7.05, 2.6), (2.6, 0.35, 5.2), wall_m, bevel=0.04)
    L.cube('backWallTop', (0, 7.05, 4.60), (3.7, 0.35, 1.32), wall_m, bevel=0.04)
    L.cube('backBaseL', (0, 7.02, 0.20), (7.1, 0.38, 0.40), dark_wood, bevel=0.04)
    for sx in (-1, 1):
        L.cube('backWain', (sx * 3.05, 6.86, 0.65), (2.5, 0.08, 1.1), dark_wood, bevel=0.025)
        L.cube('backTrim', (sx * 3.05, 6.82, 1.25), (2.6, 0.10, 0.09), gold, bevel=0.02)
    # outside-the-doors night backdrop / sunrise
    if not bakery:
        L.cube('doorOutside', (0, 8.15, 2.5), (3.3, 0.15, 4.4), L.principled('lobby_door_night', '#081c33', emit='#0a2442', estr=0.9, rough=0.5))
        for k, (x, z, col, sx, sz) in enumerate([(-0.9, 2.7, '#ff52a8', 0.45, 0.85), (0.85, 3.2, '#55d8ff', 0.55, 0.36), (0.4, 0.6, '#ffc16a', 0.6, 0.14)]):
            L.cube('outsideNeon', (x, 8.0, z), (sx, 0.06, sz), L.principled('outside_' + col, col, emit=col, estr=4.5, rough=0.4), bevel=0.03)
        L.text('lobbyCrest', 'CITY TRUST', (0, 6.84, 4.58), 0.32, gold, font='serif', extrude=0.028, bevel=0.005, facing='-y', width=2.7)
        L.text('lobbyCrestSub', 'SAFE DEPOSIT  •  COMMERCIAL BANK', (0, 6.84, 4.17), 0.085, L.principled('logo_sub', '#b8c9d8', rough=0.5), font='sans', extrude=0.007, facing='-y', width=2.2)
    else:
        L.cube('doorOutside', (0, 8.15, 2.5), (3.4, 0.15, 4.4), L.principled('morning_glow', '#ffd39a', emit='#ffc27a', estr=2.4, rough=0.5))
        # golden morning silhouette rooftops
        for k, (x, z, sx, sz) in enumerate([(-0.95, 1.3, 0.9, 2.6), (0.75, 1.0, 0.8, 2.0), (0.0, 0.8, 0.6, 1.6)]):
            L.cube('morningBld', (x, 8.04, z), (sx, 0.05, sz), L.principled('morning_bld', '#a56e52', rough=0.8))
        L.sphere('morningSun', (0.1, 7.98, 2.6), 0.5, L.principled('morning_sun', '#fff0c0', emit='#ffe2a0', estr=12), seg=20, rings=12)
    # glass double doors + brass frames
    for sx in (-1, 1):
        L.cube('lobbyDoorGlass', (sx * 0.69, 6.82, 2.02), (1.28, 0.045, 3.45), L.glass('lobby_door_glass', '#8bc6df', alpha=0.17, rough=0.03, coat=0.85), bevel=0.02)
        L.tube('lobbyDoorHandle', [(sx * 0.13, 6.68, 1.48), (sx * 0.13, 6.68, 2.28)], 0.032, gold, resolution=3)
        L.cube('lobbyDoorRail', (sx * 0.68, 6.8, 0.32), (1.38, 0.10, 0.16), gold, bevel=0.025)
    for x, w in ((0, 0.10), (-1.40, 0.14), (1.40, 0.14), (-.70, 0.08), (.70, 0.08)):
        L.cube('lobbyDoorMull', (x, 6.80, 2.04), (w, 0.13, 3.62), gold, bevel=0.03)
    for zz, hh in ((0.30, 0.16), (3.80, 0.20), (2.92, 0.075)):
        L.cube('lobbyDoorH', (0, 6.80, zz), (2.92, 0.13, hh), gold, bevel=0.025)
    L.cube('lobbyDoorTransomGlass', (0, 6.82, 4.02), (2.75, 0.04, 0.34), L.glass('lobby_transom', '#8bc6df', alpha=0.2, rough=0.03, coat=0.8))
    # marble columns framing the corridor (two rows, deep perspective)
    for yy in (3.95, 6.25):
        for sx in (-1, 1):
            cx = sx * 2.72
            L.cylinder('lobbyColumn', (cx, yy, 2.58), 0.34, 5.16, marble, vertices=32, radius2=0.30, bevel=0.025)
            L.cube('lobbyColBase', (cx, yy, 0.20), (0.92, 0.92, 0.40), cream, bevel=0.06)
            L.cube('lobbyColCap', (cx, yy, 5.02), (1.02, 1.02, 0.28), gold, bevel=0.05)
            for k in range(8):
                a = k * 2 * pi / 8
                L.tube('lobbyColFlute', [(cx + 0.325 * cos(a), yy + 0.325 * sin(a), 0.46), (cx + 0.292 * cos(a), yy + 0.292 * sin(a), 4.80)], 0.013, L.principled('col_flute', '#6f6558', rough=0.45), resolution=1)
    # ceiling beams + pendant lights
    for yy in (1.0, 2.9, 4.8, 6.7):
        L.cube('ceilBeam', (0, yy, 5.08), (8.5, 0.24, 0.28), cream, bevel=0.04)
    for yy in (2.2, 4.4):
        for sx in (-1, 1):
            x = sx * 1.62
            L.cylinder('pendRod', (x, yy, 4.63), 0.025, 0.95, gold, vertices=12)
            L.sphere('pendShade', (x, yy, 4.09), (0.25, 0.25, 0.16), L.principled('pend_glow', '#ffe0a4', emit='#ffc675', estr=8 if not bakery else 11, rough=0.3), seg=20, rings=12)
            L.torus('pendRim', (x, yy, 3.99), 0.22, 0.022, gold, useg=24, vseg=8)
            L.point('pendLight', (x, yy, 3.92), '#ffcc84', 140 if not bakery else 85, radius=0.3)
    # teller cages / counters left and right background, guard desk & clipped-back security
    if not bakery:
        for sx in (-1, 1):
            bx = sx * 3.35; by = 5.9
            L.cube('tellerCounter', (bx, by, 0.55), (1.65, 0.72, 1.10), dark_wood, bevel=0.045)
            L.cube('tellerTop', (bx, by - 0.03, 1.13), (1.80, 0.86, 0.10), marble, bevel=0.03)
            for k in range(4):
                L.tube('tellerBar', [(bx - 0.66 + k * 0.44, by - 0.44, 1.18), (bx - 0.66 + k * 0.44, by - 0.44, 3.0)], 0.025, gold, resolution=3)
            L.cube('tellerGlass', (bx, by - 0.40, 2.05), (1.62, 0.035, 1.75), L.glass('teller_glass', '#9ed8ef', alpha=0.12, rough=0.03, coat=0.8))
            L.cube('tellerTopBar', (bx, by - 0.44, 3.0), (1.75, 0.12, 0.12), gold, bevel=0.03)
            for zz in (1.2, 2.25, 3.0):
                L.cube('tellerHBar', (bx, by - 0.45, zz), (1.68, 0.07, 0.055), gold, bevel=0.02)
            L.cube('tellerSign', (bx, by - 0.48, 3.42), (1.75, 0.08, 0.44), L.principled('teller_sign', '#132236', rough=0.45), bevel=0.03)
            L.text('tellerTxt', 'TELLER ' + ('I' if sx < 0 else 'II'), (bx, by - 0.53, 3.42), 0.20, gold, font='serif', extrude=0.012, facing='-y', width=1.4)
        # red velvet rope stanchions down the aisle edges
        for sx in (-1, 1):
            for yy in (1.5, 2.75, 4.0, 5.25):
                x = sx * 1.78 if yy < 3 else sx * 1.92
                L.cylinder('stanPost', (x, yy, 0.52), 0.035, 0.98, gold, vertices=16)
                L.sphere('stanBase', (x, yy, 0.06), (0.18, 0.18, 0.07), gold, seg=20, rings=8)
                L.sphere('stanTop', (x, yy, 1.03), 0.065, gold, seg=16, rings=10)
            L.tube('velvetRope', [(sx * 1.78, 1.5, 0.97), (sx * 1.78, 2.12, 0.80), (sx * 1.78, 2.75, 0.97), (sx * 1.86, 3.37, 0.80), (sx * 1.92, 4.0, 0.97), (sx * 1.92, 4.62, 0.80), (sx * 1.92, 5.25, 0.97)], 0.035, L.cloth('#8a1d2c', 0.82, 0.45, 'velvet_rope'), resolution=3)
        # wall logo panels
        L.cube('lobbyLogoPanel', (-3.04, 6.84, 2.76), (1.55, 0.08, 1.1), L.principled('lobby_logo_panel', '#0e1e30', rough=0.4), bevel=0.04)
        L.text('lobbyLogo', 'CITY TRUST', (-3.04, 6.78, 2.94), 0.19, gold, font='serif', extrude=0.01, facing='-y', width=1.32)
        L.text('lobbyLogoSub', 'MEMBER  FDIC', (-3.04, 6.78, 2.57), 0.095, L.principled('logo_sub', '#b8c9d8', rough=0.5), font='sans', extrude=0.006, facing='-y', width=1.05)
    else:
        # bakery interior: back-wall sign, pastry counter foreground, shelves, vault-as-freezer on right
        L.cube('bakerySignBoard', (0.0, 6.80, 4.60), (4.22, 0.18, 0.94), L.principled('bakery_board', '#113f39', rough=0.42, metallic=0.15), bevel=0.06)
        L.cube('bakerySignTrimT', (0.0, 6.68, 5.07), (4.35, 0.12, 0.065), gold, bevel=0.02)
        L.cube('bakerySignTrimB', (0.0, 6.68, 4.13), (4.35, 0.12, 0.065), gold, bevel=0.02)
        L.text('bakerySignInt', "MARA'S BAKERY", (0.0, 6.66, 4.64), 0.56, L.principled('bakery_sign_emit', '#ffe4a6', emit='#ffcc78', estr=2.4, metallic=0.3, rough=0.3), font='serif', extrude=0.04, bevel=0.008, facing='-y', width=3.78)
        L.text('bakerySignSub', 'FRESH FROM THE FORMER VAULT', (0.0, 6.66, 4.27), 0.105, L.principled('bakery_sign_sub', '#ffd998', emit='#ffd08b', estr=.8, rough=0.45), font='sans', extrude=0.007, facing='-y', width=2.72)
        # OPEN neon sign on left column/panel
        info['open_board'] = L.cube('openBoard', (-1.92, 6.80, 3.55), (1.30, 0.10, 0.64), L.principled('open_board', '#1a1317', rough=0.5), bevel=0.05)
        info['open_text'] = L.text('openNeon', 'OPEN', (-1.92, 6.72, 3.55), 0.40, L.principled('open_neon', '#ff6a64', emit='#ff4c48', estr=12, rough=0.3), font='script', extrude=0.022, facing='-y', width=0.94)
        info['open_border'] = L.neon_tube('openBorder', [(-2.53, 6.72, 3.27), (-1.31, 6.72, 3.27), (-1.31, 6.72, 3.83), (-2.53, 6.72, 3.83), (-2.53, 6.72, 3.27)], '#59e6c3', radius=0.017, strength=8)
        # Vault-turned-walk-in-freezer at rear-right
        vd = vault_door((1.96, 6.72, 1.68), radius=0.87, name='freezerDoor')
        vd['pivot'].rotation_euler = (0, 0, radians(-12))
        L.cube('freezerPlaque', (1.58, 6.64, 2.78), (1.36, 0.10, 0.30), L.principled('freezer_plaque', '#102b45', rough=0.4), bevel=0.035)
        L.text('freezerTxt', 'WALK-IN FREEZER', (1.58, 6.56, 2.78), 0.155, L.principled('freezer_txt', '#c9efff', emit='#9bdfff', estr=1.5, rough=0.35), font='sans', extrude=0.010, facing='-y', width=1.20)
        L.cylinder('freezerFrost', (1.96, 6.74, 1.68), 0.64, 0.03, L.principled('freezer_frost_glass', '#bfefff', alpha=0.34, emit='#9ad9ef', estr=0.9, rough=0.35), rot=(90, 0, 0), vertices=32)
        # shelving + bread on left wall and back-left
        for sx in (-1, 1):
            for zz in (1.9, 2.65, 3.4, 4.15):
                L.cube('breadShelf', (sx * 3.38, 5.92, zz), (1.25, 0.52, 0.065), dark_wood, bevel=0.025)
            L.cube('shelfUpright', (sx * 3.98, 5.92, 2.72), (0.10, 0.54, 3.2), dark_wood, bevel=0.02)
        info['shelf_bread_spots'] = [(-3.3, 5.84, 1.99), (-3.05, 5.86, 1.99), (-3.7, 5.86, 2.73), (-2.98, 5.88, 2.73), (-3.45, 5.84, 3.48), (-3.1, 5.85, 3.48), (3.35, 5.84, 1.99), (3.6, 5.86, 2.73), (3.1, 5.86, 3.48)]
        # menu board on right wall
        L.cube('menuBoard', (3.55, 6.81, 4.02), (1.30, 0.08, 1.55), L.principled('menu_dark', '#1e1814', rough=0.5), bevel=0.04)
        L.text('menuTitle', 'TODAY', (3.55, 6.75, 4.62), 0.16, L.principled('menu_chalk', '#f7e4bd', emit='#f7e4bd', estr=0.4, rough=0.6), font='serif', extrude=0.005, facing='-y', width=0.8)
        for k, (txt, zz) in enumerate([('CROISSANT  $3', 4.36), ('CINNAMON ROLL  $4', 4.12), ('VAULT COLD BREW  $5', 3.88), ('FORMERLY CITY BANK', 3.56)]):
            L.text('menuLine', txt, (3.55, 6.75, zz), 0.080 if k < 3 else 0.065, L.principled('menu_chalk', '#f7e4bd', emit='#f7e4bd', estr=0.4, rough=0.6), font='sans', extrude=0.003, facing='-y', width=1.08)
    # security cameras (lobby shots): left & right, physically mounted near ceiling
    info['cctv'] = []
    for name, loc, tgt in (('camL', (-2.1, 5.35, 4.52), (-0.4, 3.0, 1.5)), ('camR', (2.15, 4.68, 4.50), (0.4, 2.5, 1.5))):
        if not bakery or name == 'camR':
            root = cctv(name, loc, tgt)
            # mount bracket back up to ceiling
            L.tube(name + '_bracket', [(loc[0], loc[1], loc[2]), (loc[0] + 0.25, loc[1], 5.12)], 0.032, L.principled('bracket_metal', '#18202a', metallic=0.6, rough=0.4))
            L.cube(name + '_ceilingPlate', (loc[0] + 0.25, loc[1], 5.13), (0.20, 0.20, 0.06), L.principled('bracket_metal', '#18202a', metallic=0.6, rough=0.4), bevel=0.015)
            info['cctv'].append({'root': root, 'loc': loc, 'target': tgt})
    # generic warm/cool lights for the lobby not in bakery
    if not bakery:
        L.area('lobbyDoorCool', (0, 6.1, 2.9), (0.0, 0.8, 1.3), '#5aa9ff', 300, size=3.0, size_y=4.0)
        L.area('lobbyFrontWarm', (-1.6, -1.5, 4.6), (0, 2.0, 1.2), '#ffcf90', 130, size=4.0, shadow=False)
        L.area('lobbyBounce', (2.5, 1.5, 3.8), (0.0, 3.0, 1.3), '#ffd9b0', 100, size=3.0, shadow=False)
        L.area('tellerWash', (-3.2, 4.6, 3.3), (-3.2, 6.0, 2.0), '#ffbd72', 90, size=1.4, shadow=False)
    else:
        L.area('bakeryWarmKey', (-1.6, 0.0, 4.4), (0.25, 3.0, 1.3), '#ffd091', 360, size=4.2, size_y=3.4)
        L.area('bakeryDoorFill', (0, 6.0, 3.3), (0.45, 2.0, 1.5), '#ffe0ac', 240, size=2.8, size_y=3.2, shadow=False)
        L.area('bakeryCoolRim', (3.2, 4.0, 4.4), (1.8, 2.4, 1.4), '#9ee7ff', 125, size=2.2, shadow=False)
        info['open_spill'] = L.point('openSpill', (-1.92, 6.3, 3.5), '#ff5f58', 85, radius=0.3, shadow=False)
    info['columns'] = [(-2.72, 3.95), (2.72, 3.95), (-2.72, 6.25), (2.72, 6.25)]
    return info


def build_pastry_counter():
    """Low glass bakery display case (top about 1.53 m) so the owners behind it stay readable."""
    wood = L.textured('wood_pallet', 'wood'); gold = L.principled('bank_gold', '#e6b45a', metallic=0.86, rough=0.24)
    glass_m = L.glass('pastry_glass', '#c9e8f5', alpha=0.16, rough=0.03, coat=0.85)
    bx, by = -0.15, 1.05
    L.cube('counterBase', (bx, by, 0.47), (2.85, 1.0, 0.94), wood, bevel=0.055)
    L.cube('counterTop', (bx, by, 0.975), (3.05, 1.18, 0.075), L.textured('marble', 'marble'), bevel=0.03)
    L.cube('counterTrim', (bx, by - 0.51, 0.14), (2.95, 0.05, 0.15), gold, bevel=0.025)
    for k in range(5):
        L.cube('counterPanel', (bx - 1.16 + k * 0.58, by - 0.512, 0.52), (0.48, 0.03, 0.54), wood, bevel=0.03)
    # low glass case
    L.cube('caseBottom', (bx, by + 0.04, 1.065), (2.56, 0.72, 0.06), gold, bevel=0.022)
    for sx in (-1, 1):
        for yy in (-0.30, 0.36):
            L.tube('casePost', [(bx + sx * 1.24, by + 0.04 + yy, 1.08), (bx + sx * 1.24, by + 0.04 + yy, 1.53)], 0.022, gold, resolution=2)
    L.cube('caseGlassFront', (bx, by - 0.31, 1.31), (2.50, 0.025, 0.43), glass_m, bevel=0.01)
    L.cube('caseGlassTop', (bx, by + 0.04, 1.545), (2.55, 0.78, 0.022), glass_m, bevel=0.01)
    for sx in (-1, 1):
        L.cube('caseGlassSide', (bx + sx * 1.265, by + 0.04, 1.31), (0.025, 0.72, 0.43), glass_m, bevel=0.01)
    L.cube('caseBack', (bx, by + 0.385, 1.31), (2.56, 0.04, 0.45), L.principled('case_back_wood', '#5b3620', rough=0.42), bevel=0.02)
    # gold rails along glass edges
    for sx in (-1, 1): L.tube('caseTopRail', [(bx + sx * 1.25, by - 0.30, 1.54), (bx + sx * 1.25, by + 0.39, 1.54)], 0.017, gold, resolution=2)
    for zz in (1.09, 1.315, 1.54): L.tube('caseRail', [(bx - 1.25, by - 0.31, zz), (bx + 1.25, by - 0.31, zz)], 0.017, gold, resolution=2)
    L.cube('caseLamp', (bx, by + 0.33, 1.495), (2.18, 0.05, 0.032), L.principled('case_lamp', '#fff0c4', emit='#ffe0a0', estr=7, rough=0.3), bevel=0.012)
    L.point('caseLight', (bx, by - 0.02, 1.43), '#ffd48f', 42, radius=0.35, shadow=False)
    crust = L.principled('pastry_crust', '#c98234', rough=0.48, coat=0.25); crust_light = L.principled('pastry_light', '#e5ae63', rough=0.5)
    choc = L.principled('choc_glaze', '#3a1b10', rough=0.22, coat=0.6); pink = L.principled('pink_glaze', '#e98c9e', rough=0.24, coat=0.5)
    cream = L.principled('cream_filling', '#f3e5c8', rough=0.45); berry = L.principled('berry_red', '#a91c2b', rough=0.3, coat=0.5)
    def croissant(nm, x, y, z, s=1.0, rz=0):
        for i in range(5):
            a = radians(-55 + i * 27)
            L.sphere(nm + f'_l{i}', (x + 0.075 * s * cos(a), y + 0.060 * s * sin(a), z + 0.010 * s * (1 - abs(i - 2) * 0.18)),
                     (0.045 * s, 0.034 * s, 0.030 * s), crust if i % 2 else crust_light, seg=12, rings=8, rot=(0, 0, rz + i * 8))
    for i, (x, y, s) in enumerate([(-1.05, 0.0, 1.22), (-0.63, 0.03, 1.18), (-0.20, 0.0, 1.22), (0.40, 0.02, 1.2), (0.86, 0.0, 1.22)]):
        croissant(f'croissant{i}', bx + x, by + y, 1.145, s, rz=15 * (i % 3 - 1))
    for i, (x, y) in enumerate([(-0.84, 0.11), (-0.42, 0.12), (0.04, 0.11), (0.62, 0.12), (1.02, 0.1)]):
        L.cylinder(f'roll{i}', (bx + x, by + y, 1.135), 0.095, 0.05, crust_light, vertices=24, bevel=0.025)
        L.torus(f'rollTop{i}', (bx + x, by + y, 1.164), 0.060, 0.017, L.principled('roll_cinnamon', '#7e4324', rough=0.5), useg=24, vseg=8)
        L.torus(f'rollIcing{i}', (bx + x, by + y, 1.173), 0.073, 0.012, cream, useg=24, vseg=8)
        L.sphere(f'rollSwirl{i}', (bx + x, by + y, 1.176), (0.034, 0.034, 0.01), L.principled('roll_cinnamon', '#7e4324', rough=0.5), seg=12, rings=8)
    for i, (x, y, m) in enumerate([(-1.08, -0.10, choc), (0.24, -0.10, pink), (0.76, -0.09, choc), (-0.25, -0.10, pink)]):
        L.torus(f'donut{i}', (bx + x, by + y, 1.14), 0.078, 0.035, crust, useg=28, vseg=10)
        L.torus(f'donutGlaze{i}', (bx + x, by + y, 1.16), 0.079, 0.027, m, useg=28, vseg=10)
        for k in range(5):
            a = k * 1.3; L.sphere(f'sprinkle{i}_{k}', (bx + x + 0.07 * cos(a), by + y + 0.07 * sin(a), 1.188), 0.011, [cream, berry, pink][k % 3], seg=8, rings=6)
    # small layered cake on a stand at the right end
    L.cylinder('cakeStand', (bx + 1.04, by - 0.02, 1.11), 0.14, 0.035, gold, vertices=24, bevel=0.015)
    L.cylinder('cakeStandStem', (bx + 1.04, by - 0.02, 1.15), 0.032, 0.08, gold, vertices=16)
    L.cylinder('cake', (bx + 1.04, by - 0.02, 1.225), 0.14, 0.105, cream, vertices=28, bevel=0.025)
    L.torus('cakeIcing', (bx + 1.04, by - 0.02, 1.278), 0.135, 0.027, pink, useg=28, vseg=10)
    for k in range(6):
        a = k * 2 * pi / 6; L.sphere('cakeBerry', (bx + 1.04 + 0.09 * cos(a), by - 0.02 + 0.09 * sin(a), 1.30), 0.03, berry, seg=12, rings=8)
    # little price cards
    for i, txt in enumerate(['CROISSANT', 'CINNAMON ROLL', "TODAY'S CAKE"]):
        x = -1.04 + i * 0.88 if i < 2 else 0.90
        if i == 2: x = 0.90
        L.cube(f'priceCard{i}', (bx + x, by - 0.39, 1.105), (0.40, 0.022, 0.10), cream, bevel=0.014, rot=(-18, 0, 0))
        L.text(f'priceTxt{i}', txt, (bx + x, by - 0.405, 1.105), 0.032, choc, font='sans', extrude=0.002, facing='-y', width=0.35)
    return {'bx': bx, 'by': by}


def bread_prop(name, loc, kind='loaf', scale=1.0, rot_z=0):
    crust = L.principled('bread_crust', '#b8732c', rough=0.56, coat=0.12); light = L.principled('bread_light', '#dfad62', rough=0.58)
    x, y, z = loc
    if kind == 'baguette':
        ob = L.cylinder(name, loc, 0.055 * scale, 0.72 * scale, crust, rot=(78, 0, rot_z), vertices=16, bevel=0.02)
        for k in range(4):
            t = (k - 1.5) / 4.5
            L.sphere(name + '_cut', (x + 0.0, y - 0.30 * scale * cos(radians(12)) + 0.0, z + t * 0.62 * scale), (0.030 * scale, 0.048 * scale, 0.012 * scale), light, rot=(78, 0, rot_z + 18), seg=10, rings=6)
    elif kind == 'loaf':
        L.sphere(name + '_top', (x, y, z + 0.085 * scale), (0.19 * scale, 0.14 * scale, 0.095 * scale), crust, rot=(0, 0, rot_z), seg=20, rings=12)
        L.cube(name + '_base', (x, y, z), (0.34 * scale, 0.23 * scale, 0.09 * scale), crust, bevel=0.035, rot=(0, 0, rot_z))
        for k in (-1, 0, 1):
            L.sphere(name + '_score', (x + k * 0.08 * scale * cos(radians(rot_z)), y + k * 0.08 * scale * sin(radians(rot_z)), z + 0.17 * scale), (0.018 * scale, 0.038 * scale, 0.012 * scale), light, rot=(0, 0, rot_z + 22), seg=8, rings=6)
    else:  # bun
        L.sphere(name, (x, y, z + 0.05 * scale), (0.10 * scale, 0.09 * scale, 0.065 * scale), crust, seg=16, rings=10)
    return None
