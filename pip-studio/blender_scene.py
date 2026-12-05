"""Headless Blender: renders each story scene of Pip to PNG frames with a burned-in 3D caption.
Run by make.py:  blender -b --factory-startup -P blender_scene.py -- render.json outdir
"""
import json, math, random, sys, textwrap
import bpy

scenes_path, out, fmt = (sys.argv[sys.argv.index("--") + 1:] + ["short"])[:3]
RES = {"short": (540, 960), "long": (960, 540), "book": (2588, 2625),  # book: 8.5in square page + bleed @300dpi
       "line": (2100, 2100), "sticker": (4000, 4000)}  # coloring-page art, die-cut sticker art
STILL = fmt in ("book", "line", "sticker")  # one image per scene instead of an animation
SCENES = json.load(open(scenes_path))
FPS = 24
MOOD = {  # sky, sun color, sun energy, sun elevation (deg)
    "dawn": ((1.0, 0.62, 0.55), (1.0, 0.75, 0.6), 3.0, 15),
    "day": ((0.45, 0.70, 1.00), (1.0, 0.98, 0.92), 4.0, 55),
    "dusk": ((0.85, 0.40, 0.55), (1.0, 0.50, 0.30), 2.5, 10),
    "night": ((0.04, 0.06, 0.18), (0.5, 0.60, 1.00), 0.8, 40),
}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = RES[fmt]  # video formats are upscaled 2x by make.py
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Khronos PBR Neutral"  # keeps cartoon colors saturated (AgX washes them out)


def mat(color, rough=0.5, emit=0.0):
    m = bpy.data.materials.new("m")
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def add(prim, loc, scale=(1, 1, 1), color=(1, 1, 1), parent=None, smooth=True, **kw):
    getattr(bpy.ops.mesh, f"primitive_{prim}_add")(location=loc, **kw)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(mat(color))
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if parent:
        o.parent = parent
    return o


# world + lights
world = bpy.data.worlds.new("sky")
sc.world = world
bg = world.node_tree.nodes["Background"]
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.angle = math.radians(8)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
fill.data.energy, fill.data.size = 300, 6
fill.location, fill.rotation_euler = (-4, -5, 4), (math.radians(60), 0, math.radians(-40))
for o in (sun, fill):
    sc.collection.objects.link(o)

# set: ground, trees, rocks (fixed seed => same world every episode, i.e. a consistent "show")
add("plane", (0, 0, 0), (40, 40, 1), (0.35, 0.62, 0.30), smooth=False)
rnd = random.Random(7)
for _ in range(14):
    x, y = rnd.uniform(-9, 9), rnd.uniform(3, 18)
    s = rnd.uniform(0.7, 1.4)
    add("cylinder", (x, y, 0.5 * s), (0.15 * s, 0.15 * s, 0.5 * s), (0.4, 0.25, 0.15), vertices=12)
    add("cone", (x, y, 1.6 * s), (0.8 * s, 0.8 * s, 1.1 * s), (0.18, 0.45, 0.25), vertices=10, smooth=False)
for _ in range(8):
    add("ico_sphere", (rnd.uniform(-4, 4), rnd.uniform(-1, 4), 0), (rnd.uniform(.2, .45),) * 3, (0.55, 0.55, 0.6),
        subdivisions=1, smooth=False)
set_objs = [o for o in sc.objects if o.type == "MESH"]

# Pip: round body, big eyes, rosy cheeks — parented to an empty that we animate
pip = bpy.data.objects.new("pip", None)
sc.collection.objects.link(pip)
add("uv_sphere", (0, 0, 1), (1, 1, 0.92), (1.0, 0.42, 0.10), pip, segments=48, ring_count=24)
eyes = []
for side in (-1, 1):
    eye = add("uv_sphere", (0.36 * side, -0.92, 1.25), (0.26, 0.10, 0.32), (0.98, 0.98, 0.98), pip, segments=24, ring_count=12)
    add("uv_sphere", (0.38 * side, -1.02, 1.22), (0.13, 0.05, 0.17), (0.02, 0.02, 0.03), pip, segments=16, ring_count=8)
    add("uv_sphere", (0.62 * side, -0.72, 0.95), (0.14, 0.05, 0.08), (1.0, 0.35, 0.40), pip, segments=16, ring_count=8)
    eyes.append((eye, eye.scale.copy()))

# camera with caption parented to it (camera looks down its local -Z)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit, cam.data.sensor_height, cam.data.lens = "VERTICAL", 36, 35
cam.rotation_euler = (math.radians(84), 0, 0)
caps = []
# caption sits 1.5 units from the lens so long captions never sink below the ground plane
for z, color, off in ((-1.5, (1, 1, 1), 0.0), (-1.51, (0, 0, 0), 0.0094)):  # white text over a black outline
    t = bpy.data.objects.new("cap", bpy.data.curves.new("cap", "FONT"))
    sc.collection.objects.link(t)
    t.data.align_x, t.data.align_y, t.data.size, t.data.offset = "CENTER", "TOP", 0.056, off
    t.visible_shadow = False
    t.data.materials.append(mat(color, emit=1.0))
    t.parent, t.location = cam, (0, -0.39, z)
    caps.append(t)

if fmt == "line":  # coloring page: everything flat white except pupils, black Freestyle outlines
    for m in bpy.data.materials:
        b = m.node_tree.nodes["Principled BSDF"].inputs
        c = (0, 0, 0, 1) if b["Base Color"].default_value[0] < 0.1 else (1, 1, 1, 1)
        b["Base Color"].default_value = b["Emission Color"].default_value = c
        b["Emission Strength"].default_value = 1.0
    sc.view_settings.view_transform = "Standard"
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode, sc.render.line_thickness = "ABSOLUTE", 5
    for o in set_objs:  # the ground cuts rocks into open, uncolorable shapes
        o.hide_render = o.name.startswith("Ico")
elif fmt == "sticker":  # Pip alone on transparency; sticker.py adds the die-cut border
    sc.render.film_transparent = True
    for o in set_objs:
        o.hide_render = True


def key(o, frame, **props):
    for k, v in props.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=frame)


for i, s in enumerate(SCENES):
    sky, sun_col, sun_e, elev = MOOD["day" if fmt == "sticker" else s["mood"]]  # stickers need bright, even color
    bg.inputs["Color"].default_value = (*sky, 1)
    bg.inputs["Strength"].default_value = 0.45
    sun.data.color, sun.data.energy = sun_col, sun_e
    sun.rotation_euler = (math.radians(90 - elev), 0, math.radians(30))
    if fmt == "line":  # no light, white world: flat shapes so only the outlines show
        bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (1, 1, 1, 1), 1.0
        sun.data.energy = fill.data.energy = 0
    for c in caps:
        c.data.body = "\n".join(textwrap.wrap(s["narration"], 40 if fmt == "long" else 20))
        c.hide_render = STILL  # stills carry their text outside the image

    n = math.ceil(s["seconds"] * FPS)
    sc.frame_start, sc.frame_end = 1, n
    for o in (pip, cam, *(e for e, _ in eyes)):
        o.animation_data_clear()
    if fmt in ("line", "sticker"):
        a = math.radians(0.6 * ((i * 37) % 100 - 50))  # varied views within +-30 deg: wider and the eyes poke out of the silhouette
        d = 6.5 if fmt == "line" else 4.5  # sticker: still fits a full jump; stickers.py crops to Pip
        cam.location, cam.rotation_euler = (d * math.sin(a), -d * math.cos(a), 1.9), (math.radians(84), 0, a)
    else:
        key(cam, 1, location=(0, -8.6, 2.0))
        key(cam, n, location=(0, -7.6, 1.9))  # slow push-in keeps shots alive
    for f in range(1, n + 1, 2):
        t = f / FPS
        x, z, rz, squash = 0.0, 0.0, 0.0, 1 + 0.04 * math.sin(t * 4)
        if s["action"] == "jump":
            h = abs(math.sin(t * 3.2))
            z, squash = 1.1 * h, 0.85 + 0.25 * h
        elif s["action"] == "walk":
            x, z = -1.3 + 2.6 * f / n, 0.12 * abs(math.sin(t * 8))
            rz = 0.12 * math.sin(t * 8)
        elif s["action"] == "spin":
            rz, z = 4 * math.pi * f / n, 0.3 * math.sin(math.pi * f / n)
        key(pip, f, location=(x, 0, z), rotation_euler=(0, 0, rz), scale=(1 / squash ** .5, 1 / squash ** .5, squash))
    b = max(2, n * 2 // 3)  # one blink per shot (not at n//2: that is the book still)
    for e, sy in eyes:
        key(e, b - 2, scale=sy)
        key(e, b, scale=(sy.x, sy.y, 0.03))
        key(e, b + 2, scale=sy)
    sc.render.filepath = f"{out}/s{i}/####"
    if STILL:  # one still at n//2: spin has come full circle (Pip faces us), jump is near its peak
        sc.frame_start = sc.frame_end = max(1, n // 2)
    bpy.ops.render.render(animation=True)
    print(f"scene {i + 1}/{len(SCENES)} rendered ({n} frames)", flush=True)
