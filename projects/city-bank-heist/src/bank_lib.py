"""Original procedural 3D kit for the City Bank heist short (Blender 4.5 EEVEE Next).
All geometry, materials, characters and animation helpers are authored here; no external assets.
"""
import bpy, bmesh, math, random, os
from math import radians, sin, cos, pi
from mathutils import Vector, Quaternion, Euler

CUR = None                 # current Blender scene being built
ROOT = None                # project directory
FONTS = {}


def srgb(h):
    h = h.lstrip('#')
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in vals)


def link(obj, scene=None):
    (scene or CUR).collection.objects.link(obj)
    return obj


def new_scene(name, frames, samples=16, res=(1080, 1920)):
    global CUR
    s = bpy.data.scenes.new(name)
    s.frame_start = 0; s.frame_end = max(0, frames - 1); s.frame_set(0)
    s.render.engine = 'BLENDER_EEVEE_NEXT'
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = 30; s.render.fps_base = 1.0
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'; s.render.image_settings.compression = 12
    s.render.film_transparent = False
    s.render.use_file_extension = True
    s.render.use_motion_blur = False
    ee = s.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.shadow_pool_size = '1024'
    ee.shadow_resolution_scale = 1.0
    for attr, val in (('use_raytracing', True), ('use_gtao', True), ('gtao_distance', 0.35), ('gtao_quality', 0.5),
                      ('use_fast_gi', True), ('fast_gi_method', 'AMBIENT_OCCLUSION_ONLY'), ('fast_gi_distance', 0.6),
                      ('fast_gi_quality', 0.35), ('volumetric_tile_size', '8'), ('volumetric_samples', 48)):
        try: setattr(ee, attr, val)
        except Exception: pass
    try:
        rt = ee.ray_tracing_options
        rt.resolution_scale = '1'; rt.use_denoise = True; rt.screen_trace_quality = 0.6; rt.screen_trace_thickness = 0.2
        rt.trace_max_roughness = 0.5
    except Exception: pass
    vs = s.view_settings
    vs.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy', 'None'):
        try: vs.look = look; break
        except Exception: continue
    vs.exposure = 0.15; vs.gamma = 1.0
    s.world = bpy.data.worlds.new(name + '_World'); s.world.use_nodes = True
    CUR = s
    try: bpy.context.window.scene = s
    except Exception: pass
    return s


def world(color='#06101f', strength=0.35, fog=None, fog_density=0.0, anisotropy=0.3, exposure=0.15):
    w = CUR.world; nt = w.node_tree
    bg = nt.nodes.get('Background'); bg.inputs['Color'].default_value = (*srgb(color), 1); bg.inputs['Strength'].default_value = strength
    if fog is not None and fog_density > 0:
        out = nt.nodes.get('World Output')
        vol = nt.nodes.new('ShaderNodeVolumeScatter')
        vol.inputs['Color'].default_value = (*srgb(fog), 1); vol.inputs['Density'].default_value = fog_density
        vol.inputs['Anisotropy'].default_value = anisotropy
        nt.links.new(vol.outputs['Volume'], out.inputs['Volume'])
    CUR.view_settings.exposure = exposure


# ---------------- materials ----------------
MATS = {}


def principled(name, color, metallic=0.0, rough=0.5, emit=None, estr=0.0, alpha=1.0, coat=0.0, coat_rough=0.08,
               transmission=0.0, ior=1.45, sheen=0.0, aniso=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes.get('Principled BSDF')
    col = srgb(color) if isinstance(color, str) else color
    bs.inputs['Base Color'].default_value = (*col, 1)
    bs.inputs['Metallic'].default_value = metallic; bs.inputs['Roughness'].default_value = rough
    bs.inputs['IOR'].default_value = ior
    for key, val in (('Coat Weight', coat), ('Coat Roughness', coat_rough), ('Transmission Weight', transmission),
                     ('Sheen Weight', sheen), ('Anisotropic IOR Level', aniso)):
        if key in bs.inputs: bs.inputs[key].default_value = val
    if emit is not None:
        ec = srgb(emit) if isinstance(emit, str) else emit
        bs.inputs['Emission Color'].default_value = (*ec, 1); bs.inputs['Emission Strength'].default_value = estr
    if alpha < 1.0:
        bs.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        try: m.use_transparency_overlap = False
        except Exception: pass
    if transmission > 0:
        try:
            m.use_raytrace_refraction = True
            m.surface_render_method = 'DITHERED'
        except Exception: pass
    m.diffuse_color = (*col, alpha)
    MATS[name] = m
    return m


def textured(name, kind):
    """Procedural surface materials: marble, asphalt, brick, wood, cash, wall, paper, leather."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes.get('Principled BSDF'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    def ramp(colors, stops):
        n = nt.nodes.new('ShaderNodeValToRGB'); r = n.color_ramp
        while len(r.elements) > 2: r.elements.remove(r.elements[-1])
        for i, (s, c) in enumerate(zip(stops, colors)):
            el = r.elements[i] if i < 2 else r.elements.new(s)
            el.position = s; el.color = (*srgb(c), 1)
        return n
    if kind == 'marble':
        mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0)
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 3.2; noise.inputs['Detail'].default_value = 8; noise.inputs['Roughness'].default_value = 0.62; noise.inputs['Distortion'].default_value = 2.6
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#3f444d', '#b8ac9a', '#f0eadc', '#fffaf0'], [0.18, 0.38, 0.56, 0.82]); nt.links.new(noise.outputs['Fac'], cr.inputs['Fac'])
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MIX'; mix.inputs['Fac'].default_value = 0.84
        mix.inputs['Color1'].default_value = (*srgb('#d9d2c3'), 1); nt.links.new(cr.outputs['Color'], mix.inputs['Color2'])
        second = nt.nodes.new('ShaderNodeTexNoise'); second.inputs['Scale'].default_value = 9; second.inputs['Detail'].default_value = 5
        nt.links.new(mp.outputs['Vector'], second.inputs['Vector'])
        vein = ramp(['#000000', '#8a8275', '#ffffff'], [0.45, 0.65, 0.82]); nt.links.new(second.outputs['Fac'], vein.inputs['Fac'])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'; mx.inputs['Fac'].default_value = 0.45; nt.links.new(mix.outputs['Color'], mx.inputs['Color1']); nt.links.new(vein.outputs['Color'], mx.inputs['Color2'])
        # multiply veins lightly
        m2 = nt.nodes.new('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs['Fac'].default_value = 1.0
        nt.links.new(mix.outputs['Color'], m2.inputs['Color1']); nt.links.new(vein.outputs['Color'], m2.inputs['Color2'])
        mm = nt.nodes.new('ShaderNodeMixRGB'); mm.inputs['Fac'].default_value = 0.42; nt.links.new(m2.outputs['Color'], mm.inputs['Color1']); mm.inputs['Color2'].default_value = (*srgb('#fff9ed'), 1)
        nt.links.new(mm.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 0.13; bs.inputs['Coat Weight'].default_value = 0.65; bs.inputs['Coat Roughness'].default_value = 0.05
    elif kind == 'asphalt':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 14; noise.inputs['Detail'].default_value = 6; noise.inputs['Roughness'].default_value = 0.7
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#3a424f', '#151b25', '#070a10', '#020306'], [0.25, 0.42, 0.6, 0.82]); nt.links.new(noise.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        cr2 = ramp(['#000000', '#ccccc8'], [0.36, 0.66]); # use as roughness variable
        rmap = nt.nodes.new('ShaderNodeMapRange'); rmap.inputs['From Min'].default_value = 0.30; rmap.inputs['From Max'].default_value = 0.72; rmap.inputs['To Min'].default_value = 0.035; rmap.inputs['To Max'].default_value = 0.32
        nt.links.new(noise.outputs['Fac'], rmap.inputs['Value']); nt.links.new(rmap.outputs['Result'], bs.inputs['Roughness'])
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.28; bump.inputs['Distance'].default_value = 0.04
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 55; n2.inputs['Detail'].default_value = 4
        nt.links.new(mp.outputs['Vector'], n2.inputs['Vector']); nt.links.new(n2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'brick':
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value = (*srgb('#4b2e2c'), 1); br.inputs['Color2'].default_value = (*srgb('#7d5140'), 1); br.inputs['Mortar'].default_value = (*srgb('#1d1a1c'), 1)
        br.inputs['Scale'].default_value = 4.0; br.inputs['Mortar Size'].default_value = 0.025; br.inputs['Brick Width'].default_value = 0.55; br.inputs['Row Height'].default_value = 0.20
        nt.links.new(mp.outputs['Vector'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 0.82
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.03
        nt.links.new(br.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'wood':
        mp.inputs['Scale'].default_value = (1.0, 6.0, 1.0)
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 4; noise.inputs['Detail'].default_value = 5; noise.inputs['Distortion'].default_value = 1.6
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#2a140c', '#7b4725', '#c68b50', '#edbd82'], [0.22, 0.45, 0.7, 0.88]); nt.links.new(noise.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 0.32; bs.inputs['Coat Weight'].default_value = 0.25
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.16; bump.inputs['Distance'].default_value = 0.02; nt.links.new(noise.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'gold_ribbed':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 6; noise.inputs['Detail'].default_value = 5
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector']); cr = ramp(['#6b3c0a', '#d99025', '#ffe4a1'], [0.22, 0.55, 0.85]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value = 0.88; bs.inputs['Roughness'].default_value = 0.28
    elif kind == 'brass_brushed':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 38; noise.inputs['Detail'].default_value = 3
        mp.inputs['Scale'].default_value = (1.0, 12.0, 1.0)
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector']); cr = ramp(['#6a451b', '#c39039', '#ffe1a3'], [0.2, 0.52, 0.85]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value = 0.92; bs.inputs['Roughness'].default_value = 0.26
    elif kind == 'steel':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 9; noise.inputs['Detail'].default_value = 6; noise.inputs['Roughness'].default_value = 0.65
        nt.links.new(mp.outputs['Vector'], noise.inputs['Vector']); cr = ramp(['#0c1118', '#2e3b4a', '#788796', '#c7d5dd'], [0.24, 0.45, 0.68, 0.9]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value = 0.92; bs.inputs['Roughness'].default_value = 0.28
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.22; bump.inputs['Distance'].default_value = 0.02; nt.links.new(noise.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'cash':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 20; noise.inputs['Detail'].default_value = 2
        mp.inputs['Scale'].default_value = (12.0, 1.0, 1.0)
        wave = nt.nodes.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 12; wave.inputs['Distortion'].default_value = 0.1; wave.inputs['Detail'].default_value = 1
        nt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
        cr = ramp(['#082a1b', '#0d4930', '#1f7450', '#70a678'], [0.18, 0.43, 0.7, 0.9]); nt.links.new(wave.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 0.58
    elif kind == 'paper':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 22; noise.inputs['Detail'].default_value = 5; nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#b79750', '#e4c97c', '#f8e9a9'], [0.25, 0.55, 0.86]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.82
    elif kind == 'leather':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 38; noise.inputs['Detail'].default_value = 3; nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#050608', '#1a1d23', '#3a3d45'], [0.25, 0.55, 0.85]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.36
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.22; bump.inputs['Distance'].default_value = 0.015; nt.links.new(noise.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'wall':
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 5; noise.inputs['Detail'].default_value = 4; noise.inputs['Roughness'].default_value = 0.6; nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
        cr = ramp(['#1d2a3d', '#31465f', '#6e7f90'], [0.24, 0.55, 0.85]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.62
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.16; bump.inputs['Distance'].default_value = 0.04; nt.links.new(noise.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    elif kind == 'brick_facade':
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value = (*srgb('#18283c'), 1); br.inputs['Color2'].default_value = (*srgb('#2d4258'), 1); br.inputs['Mortar'].default_value = (*srgb('#0d131d'), 1)
        br.inputs['Scale'].default_value = 3.0; br.inputs['Mortar Size'].default_value = 0.018; br.inputs['Brick Width'].default_value = 0.55; br.inputs['Row Height'].default_value = 0.18
        nt.links.new(mp.outputs['Vector'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.74
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.2; bump.inputs['Distance'].default_value = 0.035; nt.links.new(br.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    MATS[name] = m
    return m


def glass(name, color='#8fc7df', alpha=0.16, rough=0.04, emit=None, estr=0, coat=0.8):
    return principled(name, color, metallic=0.0, rough=rough, alpha=alpha, coat=coat, emit=emit, estr=estr, ior=1.45)


# ---------------- geometry ----------------
def mat_assign(obj, mat):
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def cube(name, loc, size, mat=None, bevel=0.0, rot=None, parent=None, seg=2):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); ob.location = loc; ob.scale = size
    if rot: ob.rotation_euler = tuple(radians(v) for v in rot)
    if mat: mat_assign(ob, mat)
    if parent: ob.parent = parent
    if bevel > 0:
        md = ob.modifiers.new('Bevel', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = radians(40)
        try: md.harden_normals = True
        except Exception: pass
        for p in me.polygons: p.use_smooth = True
    return ob


def sphere(name, loc, scale, mat=None, parent=None, rot=None, seg=24, rings=16, smooth=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob); ob.location = loc
    ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    if rot: ob.rotation_euler = tuple(radians(v) for v in rot)
    if mat: mat_assign(ob, mat)
    if parent: ob.parent = parent
    return ob


def cylinder(name, loc, radius, depth, mat=None, rot=None, parent=None, vertices=32, smooth=True, radius2=None, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius, radius2=radius if radius2 is None else radius2, depth=depth)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            # keep flat caps, smooth fascia
            if len(p.vertices) <= 4: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob); ob.location = loc
    if rot: ob.rotation_euler = tuple(radians(v) for v in rot)
    if mat: mat_assign(ob, mat)
    if parent: ob.parent = parent
    if bevel > 0:
        md = ob.modifiers.new('Bevel', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'; md.angle_limit = radians(35)
        for p in me.polygons: p.use_smooth = True
    return ob


def torus(name, loc, R, r, mat=None, rot=None, parent=None, useg=36, vseg=12):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = []
    for i in range(useg):
        a = 2 * pi * i / useg
        ring = []
        for j in range(vseg):
            b = 2 * pi * j / vseg
            x = (R + r * cos(b)) * cos(a); y = (R + r * cos(b)) * sin(a); z = r * sin(b)
            ring.append(bm.verts.new((x, y, z)))
        vs.append(ring)
    for i in range(useg):
        for j in range(vseg):
            bm.faces.new((vs[i][j], vs[(i + 1) % useg][j], vs[(i + 1) % useg][(j + 1) % vseg], vs[i][(j + 1) % vseg]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob); ob.location = loc
    if rot: ob.rotation_euler = tuple(radians(v) for v in rot)
    if mat: mat_assign(ob, mat)
    if parent: ob.parent = parent
    return ob


def tube(name, pts, radius, mat=None, parent=None, loc=(0, 0, 0), cyclic=False, resolution=2):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = resolution; cu.resolution_u = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts): p.co = (*co, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu); link(ob); ob.location = loc
    if mat: cu.materials.append(mat)
    if parent: ob.parent = parent
    return ob


def load_font(key, path):
    if key not in FONTS: FONTS[key] = bpy.data.fonts.load(path)
    return FONTS[key]


def text(name, body, loc, size=0.3, mat=None, font='sans', extrude=0.015, bevel=0.0, align='CENTER', rot=None,
         parent=None, spacing=1.0, facing='-y', width=None):
    paths = {'sans': '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
             'serif': '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
             'times': '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',
             'script': '/System/Library/Fonts/Supplemental/Brush Script.ttf',
             'narrow': '/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'}
    if font in paths and os.path.exists(paths[font]): f = load_font(font, paths[font])
    else: f = None
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.space_character = spacing
    if f: cu.font = f
    ob = bpy.data.objects.new(name, cu); link(ob); ob.location = loc
    if rot: ob.rotation_euler = tuple(radians(v) for v in rot)
    else:
        if facing == '-y': ob.rotation_euler = (radians(90), 0, 0)
        elif facing == '+y': ob.rotation_euler = (radians(90), 0, radians(180))
        elif facing == '+x': ob.rotation_euler = (radians(90), 0, radians(90))
        elif facing == '-x': ob.rotation_euler = (radians(90), 0, radians(-90))
    if mat: cu.materials.append(mat)
    if parent: ob.parent = parent
    if width:
        bpy.context.view_layer.update()
        # scale text object horizontally to requested width (font geometry stays editable)
        try:
            dim = ob.dimensions.x
            if dim > 1e-4: ob.scale.x *= width / dim
        except Exception: pass
    return ob


def neon_tube(name, pts, color, radius=0.025, strength=7.0, parent=None):
    m = principled('neon_' + color, color, rough=0.3, emit=color, estr=strength)
    return tube(name, pts, radius, m, parent=parent, resolution=2)


def panel_wall(name, loc, size, mat, trim_mat=None, trim=0.08, bevel=0.03, rot=None):
    """Wall panel with an inset frame for architectural richness."""
    x, y, z = size; ob = cube(name, loc, size, mat, bevel=bevel, rot=rot)
    if trim_mat:
        # vertical and horizontal strips on the front face (-y side)
        depth = max(0.03, y * 0.1)
        for sx in (-1, 1):
            cube(name + '_trimV', (loc[0] + sx * (x / 2 - trim), loc[1] - y / 2 - depth * 0.3, loc[2]), (trim, depth, z + 0.02), trim_mat, bevel=trim * 0.25)
        for sz in (-1, 1):
            cube(name + '_trimH', (loc[0], loc[1] - y / 2 - depth * 0.3, loc[2] + sz * (z / 2 - trim)), (x, depth, trim), trim_mat, bevel=trim * 0.25)
    return ob


def number_label(name, body, loc, size=0.16, mat=None, facing='-y', extrude=0.008, font='serif'):
    return text(name, body, loc, size, mat, font=font, extrude=extrude, facing=facing)


# ---------------- lights & camera ----------------
def _light(name, kind, loc, color, power, target=None, size=1.0, size_y=None, spot_size=45, blend=0.4, radius=0.25, shadow=True):
    ld = bpy.data.lights.new(name, kind); ld.energy = power
    ld.color = srgb(color) if isinstance(color, str) else color
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld); link(ob); ob.location = loc
    if kind == 'AREA':
        ld.shape = 'RECTANGLE' if size_y else 'SQUARE'; ld.size = size
        if size_y: ld.size_y = size_y
    if kind == 'SPOT':
        ld.spot_size = radians(spot_size); ld.spot_blend = blend; ld.shadow_soft_size = radius
    if kind == 'POINT':
        ld.shadow_soft_size = radius
    if target is not None:
        d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def point(name, loc, color, power, radius=0.25, shadow=True):
    return _light(name, 'POINT', loc, color, power, radius=radius, shadow=shadow)


def area(name, loc, target, color, power, size=1.5, size_y=None, shadow=True):
    return _light(name, 'AREA', loc, color, power, target=target, size=size, size_y=size_y, shadow=shadow)


def spot(name, loc, target, color, power, size=40, blend=0.45, radius=0.2, shadow=True):
    return _light(name, 'SPOT', loc, color, power, target=target, spot_size=size, blend=blend, radius=radius, shadow=shadow)


def make_camera(name, sensor_h=36.0, clip=(0.03, 220.0)):
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = sensor_h
    cd.clip_start, cd.clip_end = clip; cd.lens = 35
    cam = bpy.data.objects.new(name, cd); link(cam); CUR.camera = cam
    cam.rotation_mode = 'QUATERNION'
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
    return cam


def bake_camera(cam, frames, fn, step=2):
    """fn(f,u)->dict(loc,target,lens,roll[,fstop,focus]). Baked per frame for reliable parallax."""
    cd = cam.data
    for f in range(frames):
        u = f / max(1, frames - 1)
        d = fn(f, u)
        loc = Vector(d['loc']); tgt = Vector(d['target']); dr = tgt - loc
        q = dr.to_track_quat('-Z', 'Y')
        roll = radians(d.get('roll', 0.0)); q = q @ Quaternion((0, 0, 1), roll)
        cam.location = loc; cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        cd.lens = d.get('lens', 35); cd.keyframe_insert('lens', frame=f)
        cd.dof.focus_distance = d.get('focus', max(0.3, dr.length)); cd.dof.aperture_fstop = d.get('fstop', 3.2)
        try: cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)
        except Exception: pass
    # linear between baked keys for exact path
    if cam.animation_data and cam.animation_data.action:
        try:
            for fc in cam.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except Exception: pass


def smooth(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def ease_out(u):
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


def ease_in(u):
    u = max(0.0, min(1.0, u)); return u ** 3


def smoothstep(a, b, x):
    if a == b: return 0.0 if x < a else 1.0
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
    return a + (b - a) * t


def bez(a, b, c, t):
    return tuple((1 - t) ** 2 * a[i] + 2 * (1 - t) * t * b[i] + t * t * c[i] for i in range(3))


# ---------------- people ----------------
CLOTH = {}
def cloth(color, rough=0.72, sheen=0.25, name=None):
    name = name or f'cloth_{color}_{rough}'
    return principled(name, color, rough=rough, sheen=sheen)


def capsule_mesh(name, r, length, mat, parent, loc=(0, 0, 0), rz=None):
    """UV sphere stretched along Z; length is total length including rounded ends."""
    ob = sphere(name, loc, (r, r, length / 2), mat, parent=parent, seg=16, rings=10)
    return ob


def build_person(name, outfit='leader', loc=(0, 0, 0), yaw=0.0, scale=1.0, masked=True, skin_tone='#e4ae8d',
                 build=1.0, hair='#2b1b12', apron=False, cap=False, gloves=True, glasses=False):
    """Returns a rig dict. All pivots use local character space; root faces -Y at yaw 0."""
    root = bpy.data.objects.new(name + '_root', None); link(root); root.empty_display_size = 0.15
    root.location = loc; root.rotation_euler = (0, 0, radians(yaw)); root.scale = (scale, scale, scale)
    torso = bpy.data.objects.new(name + '_torsoPivot', None); link(torso); torso.parent = root; torso.location = (0, 0, 1.02)
    # Outfit materials
    palettes = {
        'leader': ('#2a3348', '#9a2b3d', '#d7a24d', '#242b36'),
        'locksmith': ('#405a3c', '#e0ad48', '#75543d', '#232b34'),
        'muscle': ('#28455f', '#4aa2bd', '#2e323b', '#2c3848'),
        'lookout': ('#45345c', '#8a5fbf', '#c68049', '#262733'),
        'vance': ('#171b25', '#8d232d', '#c7a15a', '#1a1d26'),
        'guard': ('#16243b', '#5d84b3', '#d7b254', '#202633'),
        'teller': ('#523045', '#d7a85d', '#e2d6bf', '#2a2730'),
        'baker': ('#f2eadb', '#9b5b2e', '#b7443a', '#4a3524'),
        'baker_man': ('#f5eddf', '#7a4b2a', '#2e7d7a', '#4a3524'),
    }
    jacket_col, accent_col, brass_col, trouser_col = palettes.get(outfit, palettes['leader'])
    jacket_m = cloth(jacket_col, 0.66, 0.35)
    accent_m = cloth(accent_col, 0.58, 0.4)
    dark_m = cloth(trouser_col, 0.72, 0.2)
    brass_m = principled('brass_metal', '#c79a43', metallic=0.9, rough=0.24)
    glove_m = textured('leather_glove', 'leather') if gloves else principled('skin_' + skin_tone, skin_tone, rough=0.55)
    skin_m = principled('skin_' + skin_tone, skin_tone, rough=0.52, coat=0.05)
    mask_m = cloth('#0c0e13', 0.85, 0.15)
    hair_m = principled('hair_' + hair, hair, rough=0.52)
    eye_white = principled('eyewhite', '#f4eee5', rough=0.25)
    iris_m = principled('iris_' + outfit, '#4a7fa5' if outfit in ('leader', 'baker_man', 'vance') else '#4b6b46', rough=0.2, coat=0.6)
    pupil_m = principled('pupil', '#050607', rough=0.15)
    lip_m = principled('lip', '#7b4039', rough=0.55)
    b = build
    # torso: tailored jacket with rounded shoulders and hem
    sphere(name + '_torso', (0, 0, 0.28), (0.255 * b, 0.165 * b, 0.34), jacket_m, parent=torso)
    sphere(name + '_hem', (0, 0, -0.02), (0.225 * b, 0.17 * b, 0.19), jacket_m, parent=torso)
    sphere(name + '_pelvis', (0, 0, -0.10), (0.205 * b, 0.155 * b, 0.15), dark_m, parent=torso)
    # belt
    torus(name + '_belt', (0, 0, 0.0), 0.205 * b, 0.023, principled('belt_leather', '#18110e', rough=0.35), rot=(0, 0, 0), parent=torso)
    cube(name + '_buckle', (0, -0.162 * b, 0.0), (0.055, 0.022, 0.045), brass_m, bevel=0.008, parent=torso)
    # zipper / lapels / scarf
    if outfit in ('leader', 'locksmith', 'muscle', 'lookout'):
        # leather harness/straps and a colored scarf/collar
        tube(name + '_zip', [(0, -0.168 * b, 0.52), (0.02, -0.175 * b, 0.2), (0, -0.16 * b, -0.06)], 0.009, brass_m, parent=torso)
        torus(name + '_scarf', (0, -0.035, 0.61), 0.10, 0.036, accent_m, rot=(12, 0, 0), parent=torso)
        cube(name + '_scarf_tail', (0.10, -0.135, 0.46), (0.055, 0.03, 0.22), accent_m, bevel=0.012, rot=(-8, 10, 0), parent=torso)
        if outfit in ('locksmith', 'muscle'):
            cube(name + '_vest_panel', (-0.105, -0.14 * b, 0.32), (0.115, 0.05, 0.27), accent_m, bevel=0.02, parent=torso)
            cube(name + '_pouch', (0.165, -0.135 * b, 0.02), (0.10, 0.06, 0.12), principled('pouch', '#3a2d22', rough=0.7), bevel=0.025, parent=torso)
        else:
            cube(name + '_cross_strap', (0, -0.172 * b, 0.30), (0.035, 0.022, 0.52), brass_m, bevel=0.006, rot=(0, 24, 0), parent=torso)
            cube(name + '_bag', (0.22, 0.02, 0.05), (0.13, 0.20, 0.22), accent_m, bevel=0.035, parent=torso)
    elif outfit in ('vance', 'guard'):
        # suit lapels, shirt, tie, gold buttons
        cube(name + '_shirt', (0, -0.166 * b, 0.38), (0.11, 0.022, 0.30), principled('shirt_white', '#e9e7e2', rough=0.55), bevel=0.01, parent=torso)
        cube(name + '_tie', (0, -0.185 * b, 0.34), (0.045, 0.02, 0.27), accent_m, bevel=0.006, rot=(0, 3, 0), parent=torso)
        for sx in (-1, 1):
            cube(name + '_lapel', (sx * 0.105, -0.163 * b, 0.43), (0.085, 0.032, 0.28), jacket_m, bevel=0.015, rot=(0, sx * 21, 0), parent=torso)
        cube(name + '_pocket_sq', (0.13, -0.16 * b, 0.44), (0.07, 0.02, 0.028), accent_m, bevel=0.005, rot=(0, 0, -8), parent=torso)
        for zz in (0.10, 0.22):
            sphere(name + '_btn', (0.03, -0.17 * b, zz), 0.015, brass_m, parent=torso)
        if outfit == 'guard':
            cube(name + '_badge', (-0.13, -0.172 * b, 0.44), (0.055, 0.016, 0.065), brass_m, bevel=0.01, parent=torso)
            cube(name + '_radio', (0.15, -0.162 * b, 0.34), (0.045, 0.04, 0.095), principled('radio', '#11151c', rough=0.4), bevel=0.01, parent=torso)
    else:
        # baker jacket buttons, apron
        for zz in (0.18, 0.32, 0.45):
            sphere(name + '_btn', (0.035, -0.17 * b, zz), 0.016, brass_m, parent=torso)
        if apron:
            cube(name + '_bib', (0, -0.17 * b, 0.25), (0.26 * b, 0.03, 0.30), accent_m, bevel=0.025, parent=torso)
            cube(name + '_apron_skirt', (0, -0.162 * b, -0.08), (0.34 * b, 0.035, 0.50), accent_m, bevel=0.025, parent=torso)
            tube(name + '_apron_string', [(-0.15, -0.16 * b, 0.02), (0, -0.19 * b, 0.02), (0.15, -0.16 * b, 0.02)], 0.012, accent_m, parent=torso)
    # neck + head
    cylinder(name + '_neck', (0, 0, 0.61), 0.058, 0.13, skin_m if not masked else mask_m, parent=torso, vertices=16)
    hp = bpy.data.objects.new(name + '_headPivot', None); link(hp); hp.parent = torso; hp.location = (0, 0, 0.69)
    hz = 0.04
    sphere(name + '_head', (0, 0, hz), (0.108, 0.118, 0.132), mask_m if masked else skin_m, parent=hp)
    if masked:
        # balaclava brow/crown ridge and exposed eye band
        sphere(name + '_browridge', (0, -0.075, hz + 0.055), (0.094, 0.05, 0.034), mask_m, parent=hp)
        sphere(name + '_eyeband', (0, -0.094, hz + 0.018), (0.085, 0.030, 0.040), skin_m, parent=hp)
        for sx in (-1, 1):
            sphere(name + '_eyeW', (sx * 0.035, -0.117, hz + 0.02), (0.023, 0.012, 0.015), eye_white, parent=hp, seg=16, rings=10)
            sphere(name + '_iris', (sx * 0.035, -0.126, hz + 0.02), (0.0095, 0.006, 0.010), iris_m, parent=hp, seg=12, rings=8)
            sphere(name + '_pupil', (sx * 0.035, -0.131, hz + 0.02), (0.0045, 0.003, 0.005), pupil_m, parent=hp, seg=10, rings=6)
            cube(name + '_brow', (sx * 0.038, -0.111, hz + 0.052), (0.050, 0.012, 0.012), mask_m, bevel=0.005, rot=(0, sx * 8, 0), parent=hp)
        if outfit in ('muscle', 'locksmith'):
            # tactical goggles over the eye band
            for sx in (-1, 1):
                torus(name + '_goggle_rim', (sx * 0.040, -0.128, hz + 0.022), 0.031, 0.010, brass_m if outfit == 'locksmith' else principled('gog_frame', '#1c2027', rough=0.35), rot=(90, 0, 0), parent=hp, useg=24, vseg=8)
                sphere(name + '_goggle_lens', (sx * 0.040, -0.129, hz + 0.022), (0.028, 0.010, 0.028), glass('gog_lens', '#ffbf55', alpha=0.30, rough=0.06, emit='#ffb24a', estr=0.35), parent=hp, seg=16, rings=10)
            cube(name + '_gog_bridge', (0, -0.133, hz + 0.025), (0.03, 0.015, 0.014), brass_m, bevel=0.005, parent=hp)
        if outfit == 'locksmith':
            # flat cap
            sphere(name + '_cap', (0, 0.01, hz + 0.10), (0.128, 0.14, 0.065), cloth('#2f2a25', 0.8), parent=hp)
            cube(name + '_cap_peak', (0, -0.115, hz + 0.085), (0.15, 0.10, 0.018), cloth('#2f2a25', 0.8), bevel=0.012, rot=(-12, 0, 0), parent=hp)
        elif outfit == 'lookout':
            sphere(name + '_beanie', (0, 0.005, hz + 0.078), (0.115, 0.125, 0.075), cloth('#8b2f4a', 0.86), parent=hp)
    else:
        # full face with nose, ears, brows, eyes, mouth, hair
        sphere(name + '_jaw', (0, -0.025, hz - 0.045), (0.088, 0.088, 0.082), skin_m, parent=hp)
        sphere(name + '_nose', (0, -0.122, hz - 0.006), (0.024, 0.040, 0.028), skin_m, parent=hp, seg=16, rings=10)
        for sx in (-1, 1):
            sphere(name + '_ear', (sx * 0.107, 0.005, hz), (0.018, 0.035, 0.046), skin_m, parent=hp, seg=14, rings=8)
            sphere(name + '_eyeW', (sx * 0.037, -0.108, hz + 0.022), (0.022, 0.013, 0.014), eye_white, parent=hp, seg=16, rings=10)
            sphere(name + '_iris', (sx * 0.037, -0.118, hz + 0.022), (0.009, 0.005, 0.009), iris_m, parent=hp, seg=12, rings=8)
            sphere(name + '_pupil', (sx * 0.037, -0.123, hz + 0.022), (0.0045, 0.003, 0.005), pupil_m, parent=hp, seg=10, rings=6)
            cube(name + '_brow', (sx * 0.039, -0.111, hz + 0.054), (0.050, 0.012, 0.012), hair_m, bevel=0.005, rot=(0, sx * 6, 0), parent=hp)
        tube(name + '_mouth', [(-0.030, -0.112, hz - 0.055), (-0.012, -0.122, hz - 0.060), (0.012, -0.122, hz - 0.060), (0.030, -0.112, hz - 0.055)], 0.006, lip_m, parent=hp)
        if outfit in ('leader', 'miller', 'baker', 'baker_man') or apron:
            sphere(name + '_hair', (0, 0.026, hz + 0.060), (0.111, 0.112, 0.086), hair_m, parent=hp)
            sphere(name + '_quiff', (0.03, -0.065, hz + 0.100), (0.085, 0.065, 0.040), hair_m, parent=hp, rot=(0, 0, -8))
            if outfit in ('baker_man', 'vance'):
                sphere(name + '_stache', (0, -0.117, hz - 0.040), (0.052, 0.016, 0.014), hair_m, parent=hp, seg=16, rings=8)
        elif outfit == 'guard':
            # peaked uniform cap with badge and visor
            cylinder(name + '_capband', (0, 0.01, hz + 0.095), 0.112, 0.055, cloth('#16243b', 0.62), parent=hp, vertices=28)
            cylinder(name + '_captop', (0, 0.015, hz + 0.128), 0.132, 0.022, cloth('#16243b', 0.62), parent=hp, vertices=28)
            cube(name + '_capvisor', (0, -0.12, hz + 0.086), (0.18, 0.10, 0.014), principled('visor', '#080a0d', rough=0.15, coat=0.6), bevel=0.02, rot=(-10, 0, 0), parent=hp)
            sphere(name + '_capbadge', (0, -0.105, hz + 0.104), (0.026, 0.01, 0.030), brass_m, parent=hp)
        else:
            sphere(name + '_hair', (0, 0.025, hz + 0.060), (0.111, 0.112, 0.086), hair_m, parent=hp)
        if glasses:
            for sx in (-1, 1):
                torus(name + '_glasses', (sx * 0.038, -0.119, hz + 0.022), 0.028, 0.005, principled('glassframe', '#0f1115', rough=0.25), rot=(90, 0, 0), parent=hp, useg=20, vseg=8)
            cube(name + '_glassbridge', (0, -0.121, hz + 0.03), (0.03, 0.008, 0.007), principled('glassframe', '#0f1115', rough=0.25), parent=hp)
    # Chef/baker caps (unmasked at the ending)
    if cap:
        cylinder(name + '_chef_band', (0, 0.015, hz + 0.14), 0.098, 0.065, principled('chef_white', '#f0ede6', rough=0.72), parent=hp, vertices=28)
        sphere(name + '_chef_puff', (0, 0.0, hz + 0.215), (0.135, 0.13, 0.095), principled('chef_white', '#f0ede6', rough=0.72), parent=hp)
    # arms
    rig = {'root': root, 'torso': torso, 'head': hp, 'name': name}
    arm_r = 0.072 * b; fore_r = 0.060 * b
    sleeve_m = jacket_m; cuff_m = accent_m if outfit in ('leader', 'locksmith', 'lookout') else jacket_m
    for side, sx in (('L', -1), ('R', 1)):
        sh = bpy.data.objects.new(name + '_sh' + side, None); link(sh); sh.parent = torso; sh.location = (sx * 0.275 * b, 0, 0.47)
        capsule_mesh(name + '_upper' + side, arm_r, 0.34, sleeve_m, sh, (0, 0, -0.16))
        sphere(name + '_shoulder' + side, (0, 0, 0.0), arm_r * 1.15, sleeve_m, parent=sh)
        el = bpy.data.objects.new(name + '_el' + side, None); link(el); el.parent = sh; el.location = (0, 0, -0.32)
        capsule_mesh(name + '_fore' + side, fore_r, 0.31, sleeve_m, el, (0, 0, -0.155))
        sphere(name + '_cuff' + side, (0, 0, -0.285), (fore_r * 0.92, fore_r * 0.92, 0.045), cuff_m, parent=el)
        wr = bpy.data.objects.new(name + '_wr' + side, None); link(wr); wr.parent = el; wr.location = (0, 0, -0.32)
        sphere(name + '_hand' + side, (0, 0, -0.06), (0.060, 0.038, 0.082), glove_m, parent=wr)
        sphere(name + '_thumb' + side, (sx * -0.03, -0.022, -0.04), (0.022, 0.025, 0.045), glove_m, parent=wr, rot=(0, sx * 25, 0), seg=12, rings=8)
        rig['sh' + side] = sh; rig['el' + side] = el; rig['wr' + side] = wr
    # legs
    for side, sx in (('L', -1), ('R', 1)):
        hip = bpy.data.objects.new(name + '_hip' + side, None); link(hip); hip.parent = root; hip.location = (sx * 0.112 * b, 0, 0.93)
        capsule_mesh(name + '_thigh' + side, 0.090 * b, 0.47, dark_m, hip, (0, 0, -0.22))
        knee = bpy.data.objects.new(name + '_knee' + side, None); link(knee); knee.parent = hip; knee.location = (0, 0, -0.44)
        capsule_mesh(name + '_shin' + side, 0.074 * b, 0.45, dark_m, knee, (0, 0, -0.215))
        shoe_m = principled('shoe_leather', '#0d0c0c' if not apron else '#3d2a1b', rough=0.36, coat=0.25)
        sphere(name + '_shoe' + side, (0, -0.065, -0.435), (0.082, 0.16, 0.058), shoe_m, parent=knee)
        sphere(name + '_sole' + side, (0, -0.065, -0.468), (0.086, 0.165, 0.022), principled('sole_rubber', '#08090b', rough=0.8), parent=knee)
        rig['hip' + side] = hip; rig['knee' + side] = knee
    rig['base_scale'] = scale
    return rig


def set_pose(p, loc=None, yaw=None, lean=0.0, side_lean=0.0, twist=0.0, head=(0, 0, 0), armL=(0, 10, 8),
             armR=(0, 10, 8), legL=(0, 3), legR=(0, 3), wristL=(0, 0, 0), wristR=(0, 0, 0), bob=0.0, shoulder_shrug=0.0,
             elbow_outL=None, elbow_outR=None):
    """Pose rig. arm=(forward, out, elbow_flex); leg=(forward, knee_flex); head=(pitch,yaw,roll) degrees."""
    if loc is not None: p['root'].location = loc
    if yaw is not None: p['root'].rotation_euler = (0, 0, radians(yaw))
    p['torso'].location = (0, 0, 1.02 + bob)
    p['torso'].rotation_euler = (radians(lean), radians(side_lean), radians(twist))
    p['head'].rotation_euler = (radians(head[0]), radians(head[2]), radians(head[1]))
    for side, sx, arm, wrist, leg in (('L', -1, armL, wristL, legL), ('R', 1, armR, wristR, legR)):
        fwd, out, flex = arm
        # order XYZ: X swings forward, Y lifts outward, Z rolls shoulder
        p['sh' + side].rotation_euler = (radians(-fwd), radians(out * (1 if side == 'L' else -1)), 0)
        p['el' + side].rotation_euler = (radians(-flex), 0, 0)
        p['wr' + side].rotation_euler = tuple(radians(v) for v in wrist)
        f, k = leg
        p['hip' + side].rotation_euler = (radians(-f), 0, 0)
        p['knee' + side].rotation_euler = (radians(k), 0, 0)


def key_character(p, frame):
    p['root'].keyframe_insert('location', frame=frame); p['root'].keyframe_insert('rotation_euler', frame=frame)
    for k in ('torso', 'head', 'shL', 'shR', 'elL', 'elR', 'wrL', 'wrR', 'hipL', 'hipR', 'kneeL', 'kneeR'):
        p[k].keyframe_insert('location', frame=frame); p[k].keyframe_insert('rotation_euler', frame=frame)


def animate_character(p, frames, fn, step=1):
    """fn(p, f, u) must call set_pose; baked every `step` frames."""
    for f in list(range(0, frames, step)) + ([frames - 1] if (frames - 1) % step else []):
        fn(p, f, f / max(1, frames - 1)); key_character(p, f)


def walk_pose(p, loc, yaw, phase, stride=30.0, arm_swing=22.0, armL_fwd=None, armR_fwd=None, lean=3.0, bob=True,
              armL_out=9.0, armR_out=9.0, elbow=18.0):
    s = sin(phase); c = cos(phase)
    # Opposite arm / leg swing.
    lf, rf = s * stride, -s * stride
    lk = max(0.0, -c) * 34.0 + 5.0; rk = max(0.0, c) * 34.0 + 5.0
    al = (armL_fwd if armL_fwd is not None else -s * arm_swing)
    ar = (armR_fwd if armR_fwd is not None else s * arm_swing)
    set_pose(p, loc=(loc[0], loc[1], (sin(phase * 2) * 0.018 if bob else 0.0)), yaw=yaw, lean=lean + 1.2 * abs(s), twist=s * 5,
             head=(2, 0, -s * 2), armL=(al, armL_out, elbow + max(0, s) * 12), armR=(ar, armR_out, elbow + max(0, -s) * 12),
             legL=(lf, lk), legR=(rf, rk), bob=0.0)


# ---------------- props & set dressing ----------------
def banknote_stack(name, loc, size=(0.6, 0.32, 0.08), mat=None, band=True, rot_z=0.0, parent=None, bill_mat=None, label=True):
    """A brick of banknotes: layered edges + paper band + '$100' wrapper."""
    mat = mat or textured('cash_green', 'cash'); bill_mat = bill_mat or principled('bill_face', '#2f7752', rough=0.66)
    yaw = radians(rot_z); c, s = cos(yaw), sin(yaw)
    def put(ob, lx, ly, lz):
        ob.location = (loc[0] + lx * c - ly * s, loc[1] + lx * s + ly * c, loc[2] + lz)
        ob.rotation_euler = (0, 0, yaw)
        if parent: ob.parent = parent
    ob = cube(name, loc, size, bill_mat, bevel=0.012, parent=parent)
    ob.rotation_euler = (0, 0, yaw)
    # layered edges (several thin strips at front and side)
    for k in range(4):
        z = loc[2] + size[2] * (0.18 + 0.21 * k) - size[2] * 0.5
        e1 = cube(name + '_e', loc, (size[0] * 1.008, size[1] * 1.008, size[2] * 0.08), mat, bevel=0.002, parent=parent)
        e1.location = (loc[0], loc[1], z); e1.rotation_euler = (0, 0, yaw)
    if band:
        b = cube(name + '_band', loc, (size[0] * 0.22, size[1] * 1.04, size[2] * 1.03), principled('cash_band', '#e7dfc8', rough=0.7), bevel=0.004, parent=parent)
        b.location = loc; b.rotation_euler = (0, 0, yaw)
        if label and size[0] > 0.25:
            tx_s = min(size[1] * 0.30, 0.075)
            t = text(name + '_txt', '$100', (loc[0] + (size[0] * 0.09) * c, loc[1] + (size[0] * 0.09) * s - size[1] * 0.515, loc[2]), tx_s, principled('ink_green', '#185236', rough=0.65), font='sans', extrude=0.001, facing='-y', parent=parent, rot=None)
            t.rotation_euler = (radians(90), 0, yaw)
    return ob


def cash_pallet(name, loc, cols=3, rows=4, layers=14, rot_z=0.0, parent=None):
    """A wood pallet topped with a tall, slightly quirky grid of banknote bricks."""
    root = bpy.data.objects.new(name + '_root', None); link(root); root.location = loc; root.rotation_euler = (0, 0, radians(rot_z)); root.empty_display_size = 0.1
    if parent: root.parent = parent
    wood = textured('wood_pallet', 'wood')
    # pallet base
    for i in range(4):
        cube(name + '_slat', (0, -0.48 + i * 0.32, 0.035), (1.16, 0.18, 0.045), wood, bevel=0.015, parent=root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube(name + '_block', (sx * 0.45, sy * 0.40, -0.04), (0.16, 0.16, 0.11), wood, bevel=0.02, parent=root)
    rng = random.Random(name)
    w, d, h = 0.31, 0.19, 0.095
    for l in range(layers):
        ox = rng.uniform(-0.025, 0.025) if l > 3 else 0; oy = rng.uniform(-0.02, 0.02) if l > 3 else 0
        rz = rng.uniform(-6, 6) if l > 5 else 0
        for x in range(cols):
            for y in range(rows):
                if layers < 10 and rng.random() < 0.08: continue
                px = (x - (cols - 1) / 2) * (w + 0.025) + ox
                py = (y - (rows - 1) / 2) * (d + 0.025) + oy
                pz = 0.07 + h / 2 + l * (h * 0.92)
                banknote_stack(name + f'_b{l}_{x}_{y}', (px, py, pz), (w, d, h), rot_z=rz + rng.uniform(-3, 3), parent=root, label=False)
        if l in (5, 9): # two narrow packing straps bind the layer together
            for bx in (-0.48, 0.48):
                cube(name + '_strap', (bx, 0.0, 0.07 + h / 2 + l * h * 0.92), (0.055, rows * (d + 0.028) + 0.025, 0.022), principled('strap_paper', '#c9bda0', rough=0.8), bevel=0.006, parent=root)
    return root


def gold_bar(name, loc, size=(0.34, 0.16, 0.09), rot_z=0.0, parent=None):
    m = principled('gold_bar', '#ffc03d', metallic=1.0, rough=0.16)
    ob = cube(name, loc, size, m, bevel=0.025, seg=3, parent=parent)
    ob.rotation_euler = (0, 0, radians(rot_z))
    t = text(name + '_stamp', 'FINE GOLD 999.9', (loc[0], loc[1], loc[2] + size[2] * 0.51), size[0] * 0.095, principled('gold_stamp', '#6e4207', metallic=0.8, rough=0.35), font='sans', extrude=0.001, facing='+z', parent=parent)
    t.rotation_euler = (0, 0, radians(rot_z))
    return ob


def framed_art(name, loc, w=0.8, h=1.0, mat_art=None, mat_frame=None, facing='-y', parent=None):
    """Simple framed picture / notice on a wall."""
    frame_m = mat_frame or principled('frame_brass', '#a47832', metallic=0.75, rough=0.3)
    art_m = mat_art or principled('art_dark', '#253348', rough=0.7)
    if facing == '-y':
        cube(name + '_frame', loc, (w + 0.1, 0.05, h + 0.1), frame_m, bevel=0.02, parent=parent)
        cube(name + '_art', (loc[0], loc[1] - 0.03, loc[2]), (w, 0.025, h), art_m, bevel=0.008, parent=parent)
    else:
        cube(name + '_frame', loc, (w + 0.1, h + 0.1, 0.05), frame_m, bevel=0.02, parent=parent)
        cube(name + '_art', (loc[0], loc[1], loc[2] - 0.03), (w, h, 0.025), art_m, bevel=0.008, parent=parent)


def placard(name, loc, lines, size=0.14, mat_panel=None, mat_ink=None, w=1.2, h=0.5, facing='-y', font='serif', parent=None):
    mat_panel = mat_panel or principled('placard_panel', '#17212e', rough=0.55)
    mat_ink = mat_ink or principled('placard_ink', '#f5d78f', rough=0.45, emit='#f5d78f', estr=0.2)
    if facing == '-y':
        cube(name + '_panel', loc, (w, 0.04, h), mat_panel, bevel=0.02, parent=parent)
        n = len(lines); step = h / (n + 1)
        for i, ln in enumerate(lines):
            z = loc[2] + h / 2 - step * (i + 1)
            text(name + f'_t{i}', ln, (loc[0], loc[1] - 0.028, z), size, mat_ink, font=font, extrude=0.003, facing='-y', parent=parent, width=w * 0.86)
    return loc


def rain_system(name, xr=(-4.5, 4.5), yr=(-3.0, 7.0), count=200, frames=150, height=6.0, area_z=5.0, color='#b7d5ee', alpha=0.38, slant=0.1, seed=1, layers=8):
    """Cheap 3D rain: several meshes of slightly slanted streaks, layered falling loops."""
    rng = random.Random(seed); mat = principled('rain_' + color, color, rough=0.2, emit=color, estr=1.4, alpha=alpha)
    objs = []
    per = max(1, count // layers)
    for L in range(layers):
        bm = bmesh.new(); verts = []
        for i in range(per):
            x = rng.uniform(*xr); y = rng.uniform(*yr); z = rng.uniform(0, height); ln = rng.uniform(0.16, 0.36); wd = 0.004
            v1 = bm.verts.new((x - wd, y, z)); v2 = bm.verts.new((x + wd, y, z)); v3 = bm.verts.new((x + slant * ln + wd, y, z + ln)); v4 = bm.verts.new((x + slant * ln - wd, y, z + ln))
            bm.faces.new((v1, v2, v3, v4))
        me = bpy.data.meshes.new(name + f'_{L}'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        ob = bpy.data.objects.new(name + f'_{L}', me); link(ob); ob.visible_shadow = False
        # animate cyclic falling in 22-frame periods, phase-shifted by layer
        fall_frames = 22; offset = L * (fall_frames / layers)
        for cyc in range(-2, int(frames / fall_frames) + 3):
            f0 = cyc * fall_frames - offset; f1 = f0 + fall_frames
            if -fall_frames <= f0 <= frames + 5:
                ob.location = (0, 0, area_z + height * 0.55)
                ob.keyframe_insert('location', frame=f0)
                ob.location = (0, -slant * height, area_z - height * 0.55)
                ob.keyframe_insert('location', frame=f1)
        try:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'; kp.handle_left_type = 'VECTOR'; kp.handle_right_type = 'VECTOR'
        except Exception: pass
        objs.append(ob)
    return objs


def skyline(name, y=32.0, xr=(-22, 22), base_z=-4.0, seed=3, lit_ratio=0.45, height=(10, 28), palette=('#0b1729', '#12283e', '#1b3147', '#182334')):
    """Distant city block silhouettes with lit window grids."""
    rng = random.Random(seed); blds = []
    glass_m = glass('skyline_win', '#ffd486', alpha=0.9, rough=0.3, emit='#ffd486', estr=2.0)
    cool_m = glass('skyline_win_cool', '#8bd9ff', alpha=0.9, rough=0.3, emit='#7bcfff', estr=1.5)
    off_m = principled('skyline_win_off', '#050b12', rough=0.3)
    x = xr[0]
    while x < xr[1]:
        w = rng.uniform(2.0, 4.2); d = rng.uniform(2.0, 3.0); h = rng.uniform(*height)
        col = rng.choice(palette); mat = principled('bld_' + col, col, rough=0.72)
        cx = x + w / 2; cz = base_z + h / 2
        cube(name + '_body', (cx, y + rng.uniform(-2, 2), cz), (w, d, h), mat, bevel=0.04)
        # roof caps and antenna
        cube(name + '_cornice', (cx, y, base_z + h + 0.1), (w + 0.25, d + 0.25, 0.22), mat, bevel=0.04)
        if rng.random() < 0.4:
            tube(name + '_antenna', [(cx + rng.uniform(-0.5, 0.5), y, base_z + h + 0.2), (cx, y, base_z + h + h * 0.17)], 0.035, principled('antenna', '#202b3a', rough=0.4))
            sphere(name + '_beacon', (cx, y, base_z + h + h * 0.17), 0.075, principled('beacon', '#ff4937', emit='#ff3a2a', estr=12, rough=0.2))
        # window strips: a few columns and rows (instanced cubes, cheap)
        cols = max(2, int(w / 0.5)); rows_n = max(3, int(h / 0.65))
        for c in range(cols):
            for r in range(rows_n):
                if rng.random() > 0.52: continue
                matw = rng.choice([glass_m, glass_m, cool_m, off_m])
                cube(name + '_w', (x + 0.28 + c * (w - 0.5) / max(1, cols - 1), y - d / 2 - 0.015, base_z + 0.6 + r * 0.62), (0.23, 0.03, 0.32), matw)
        x += w + rng.uniform(0.1, 0.7)
    return blds


def streetlamp(name, loc, height=4.6, color='#ffc36a', power=420, arm=0.9, rot_z=0.0):
    m = principled('streetlamp_metal', '#131923', metallic=0.8, rough=0.35)
    root = bpy.data.objects.new(name + '_root', None); link(root); root.location = loc; root.rotation_euler = (0, 0, radians(rot_z))
    cylinder(name + '_pole', (0, 0, height / 2), 0.065, height, m, parent=root, vertices=16, radius2=0.045, bevel=0.01)
    cylinder(name + '_base', (0, 0, 0.14), 0.16, 0.28, m, parent=root, vertices=10, radius2=0.11, bevel=0.02)
    tube(name + '_arm', [(0, 0, height - 0.05), (arm * 0.25, 0, height + 0.22), (arm * 0.7, 0, height + 0.30), (arm, 0, height + 0.22)], 0.045, m, parent=root)
    lamp_head = sphere(name + '_head', (arm, 0, height + 0.15), (0.20, 0.12, 0.09), principled('lamp_glow_' + color, color, rough=0.2, emit=color, estr=9), parent=root)
    point(name + '_pt', (loc[0] + arm * cos(radians(rot_z)), loc[1] + arm * sin(radians(rot_z)), loc[2] + height + 0.05), color, power, radius=0.25)
    return root


def window_wall(name, loc, w, h, nx, ny, mat_win_on, mat_win_off, seed=1, facing='-y', lit=0.45, frame_mat=None, gap=0.12):
    """Large architectural facade with a grid of inset window panels + deep frames."""
    rng = random.Random(seed); x, y, z = loc; frame_mat = frame_mat or principled('win_frame', '#0c1420', metallic=0.4, rough=0.45)
    if facing == '-y':
        for ix in range(nx):
            for iy in range(ny):
                wx = x - w / 2 + (ix + 0.5) * w / nx; wz = z - h / 2 + (iy + 0.5) * h / ny
                ww = w / nx - gap; wh = h / ny - gap * 1.3
                cube(name + '_f', (wx, y - 0.03, wz), (ww + 0.07, 0.08, wh + 0.07), frame_mat, bevel=0.025)
                m = mat_win_on if rng.random() < lit else mat_win_off
                cube(name + '_g', (wx, y - 0.08, wz), (ww, 0.03, wh), m, bevel=0.008)
                # mullions
                cube(name + '_mv', (wx, y - 0.105, wz), (0.035, 0.025, wh), frame_mat, bevel=0.006)
                cube(name + '_mh', (wx, y - 0.105, wz), (ww, 0.025, 0.035), frame_mat, bevel=0.006)
