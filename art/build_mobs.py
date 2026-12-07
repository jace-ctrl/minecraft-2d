# Builds the pig and zombie as flat cut-out rigs in Blender and keys their
# animations. Run inside Blender: exec(open(".../art/build_mobs.py").read())
# Every animation sits on the timeline after a marker with its name;
# art/render_mobs.py renders those ranges into the game's sprite sheets.
import bpy, math, json, os

ROOT = "/Users/jacemougne/Developer/minecraft_final_collab/"
PX = 0.1          # one sprite pixel in Blender units
GAP = 20          # timeline frames between animations


def make_scene(name, w, h):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    for o in list(sc.collection.all_objects):
        bpy.data.objects.remove(o)
    sc.timeline_markers.clear()
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "TEXTURE"
    sc.display.render_aa = "OFF"
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.objects.new(name + "_cam", bpy.data.cameras.new(name + "_cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(w, h) * PX
    cam.location = (0, -20, h / 2 * PX)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc


def material(img_name):
    mat = bpy.data.materials.get(img_name)
    if mat:
        return mat
    img = bpy.data.images.load(ROOT + "art/mob_parts/" + img_name + ".png", check_existing=True)
    img.pack()
    mat = bpy.data.materials.new(img_name)
    mat.use_nodes = True
    mat.blend_method = "CLIP"
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = img, "Closest"
    bsdf = nt.nodes["Principled BSDF"]
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.nodes.active = tex
    return mat


def part(sc, name, img_name, pivot, at, parent=None, depth=0.0):
    """A flat textured plane. pivot = (x, y) pixel in the part image (y down);
    at = where that pivot sits, in pixels relative to the parent's pivot
    (x right, z up)."""
    w, h = material(img_name).node_tree.nodes["Image Texture"].image.size
    px, py = pivot
    verts = [((x - px) * PX, 0, (py - y) * PX) for x, y in [(0, h), (w, h), (w, 0), (0, 0)]]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new()
    for loop, (u, v) in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = (u, v)
    mesh.materials.append(material(img_name))
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (at[0] * PX, depth, at[1] * PX)
    return ob


def empty(sc, name, at):
    ob = bpy.data.objects.new(name, None)
    sc.collection.objects.link(ob)
    ob.location = (at[0] * PX, 0, at[1] * PX)
    return ob


def key_anims(sc, parts, anims):
    """anims: list of (name, frames, fps, loop, pose(i, n) -> {part: (dx, dz, deg)}).
    deg is counter-clockwise as seen by the camera."""
    rest = {k: ob.location.copy() for k, ob in parts.items()}
    meta = {}
    start = 1
    for name, n, fps, loop, pose in anims:
        sc.timeline_markers.new(name, frame=start)
        meta[name] = {"start": start, "frames": n, "fps": fps, "loop": loop}
        for i in range(n):
            p = pose(i, n)
            for k, ob in parts.items():
                dx, dz, deg = p.get(k, (0, 0, 0))
                ob.location = rest[k] + type(rest[k])((dx * PX, 0, dz * PX))
                ob.rotation_euler = (0, -math.radians(deg), 0)
                ob.keyframe_insert("location", frame=start + i)
                ob.keyframe_insert("rotation_euler", frame=start + i)
        start += n + GAP
    sc.frame_start, sc.frame_end = 1, start
    sc["anims"] = json.dumps(meta)


S = math.sin
TAU = 2 * math.pi


# ---------------- PIG (sprite coords: 54x32, facing right) ----------------
def build_pig():
    sc = make_scene("Pig", 64, 64)
    # world pixel of a sprite pixel: x - 27, 32 - y (centered, feet on ground)
    w = lambda sx, sy: (sx - 27, 32 - sy)
    rel = lambda a, b: (a[0] - b[0], a[1] - b[1])
    hip = w(3, 24)
    root = empty(sc, "pig_root", hip)
    body_piv = w(22, 14)
    body = part(sc, "pig_body", "pig_body", (22, 9), rel(body_piv, hip), root)
    head = part(sc, "pig_head", "pig_head", (5, 10), rel(w(42, 10), body_piv), body, -0.2)
    legs = {}
    for side, d in [("near", -0.1), ("far", 0.1)]:
        tail = "" if side == "near" else "_far"
        legs["back_" + side] = part(sc, f"pig_leg_back_{side}", "pig_leg_back" + tail, (3, 0), rel(w(3, 24), body_piv), body, d)
        legs["front_" + side] = part(sc, f"pig_leg_front_{side}", "pig_leg_front" + tail, (3, 0), rel(w(39, 24), body_piv), body, d)
    parts = {"root": root, "body": body, "head": head, **legs}

    def idle(i, n):
        sniff = -1 if i in (2, 3, 6) else 0
        return {"head": (0, sniff, 0), "body": (0, 1 if i in (4, 5) else 0, 0)}

    def walk(i, n):
        s = S(TAU * i / n)
        a = 35 * s
        return {"back_near": (0, 0, a), "front_far": (0, 0, a),
                "front_near": (0, 0, -a), "back_far": (0, 0, -a),
                "root": (0, round(abs(s)), 0), "head": (0, -round(abs(s)), 0)}

    def idle_goofy(i, n):
        # owl pig: head spins all the way round while the body wiggles
        s = S(TAU * i / n)
        return {"head": (0, 0, -360 * i / n), "body": (0, 0, 4 * s),
                "front_near": (0, 0, 30 * max(0, s)), "front_far": (0, 0, 30 * max(0, -s))}

    def walk_goofy(i, n):
        # struts upright on its back legs, doggy-paddling the air
        s = S(TAU * i / n)
        lean = 45 + 5 * s
        return {"root": (20, 2 * abs(s), lean),
                "back_near": (0, 0, -lean + 25 * s), "back_far": (0, 0, -lean - 25 * s),
                "front_near": (0, 0, -360 * i / n), "front_far": (0, 0, -360 * i / n + 180),
                "head": (0, 0, -35 + 10 * S(2 * TAU * i / n))}

    key_anims(sc, parts, [("idle", 8, 6, True, idle), ("walk", 8, 10, True, walk),
                          ("idle_goofy", 8, 8, True, idle_goofy), ("walk_goofy", 8, 12, True, walk_goofy)])
    return sc


# ---------------- ZOMBIE (side view, facing right, 60 tall) ----------------
def build_zombie():
    sc = make_scene("Zombie", 72, 72)
    root = empty(sc, "zombie_root", (0, 0))
    body = part(sc, "zombie_body", "zombie_body", (4, 22), (0, 23), root)
    head = part(sc, "zombie_head", "zombie_head", (8, 15), (0, 22), body)
    arms, legs = {}, {}
    for side, d in [("near", -0.3), ("far", 0.3)]:
        tail = "" if side == "near" else "_far"
        arms["arm_" + side] = part(sc, f"zombie_arm_{side}", "zombie_arm" + tail, (4, 2), (0, 20), body, d)
        legs["leg_" + side] = part(sc, f"zombie_leg_{side}", "zombie_leg" + tail, (4, 0), (0, 23), root, d / 3)
    parts = {"root": root, "body": body, "head": head, **arms, **legs}

    def idle(i, n):
        s = S(TAU * i / n)
        return {"arm_near": (0, 0, 90 + 5 * s), "arm_far": (0, 0, 90 - 5 * s),
                "head": (0, -1 if i in (3, 4) else 0, 0)}

    def walk(i, n):
        s = S(TAU * i / n)
        return {"leg_near": (0, 0, 28 * s), "leg_far": (0, 0, -28 * s),
                "arm_near": (0, 0, 90 - 8 * s), "arm_far": (0, 0, 90 + 8 * s),
                "root": (0, round(abs(s)), 0)}

    def idle_goofy(i, n):
        # disco zombie: points up, points down, swaps every beat
        up = (i // 2) % 2 == 0
        sway = 1 if up else -1
        return {"arm_near": (0, 0, 135 if up else -25), "arm_far": (0, 0, -25 if up else 135),
                "body": (0, 0, 6 * sway), "root": (2 * sway, 0, 0),
                "leg_near": (0, 0, -8 * sway), "leg_far": (0, 0, 8 * sway),
                "head": (0, -1 if i % 2 else 0, -10 * sway)}

    def walk_goofy(i, n):
        # windmill arms and high kicks
        s = S(TAU * i / n)
        return {"arm_near": (0, 0, 360 * i / n), "arm_far": (0, 0, 360 * i / n + 180),
                "leg_near": (0, 0, 50 * s), "leg_far": (0, 0, -50 * s),
                "body": (0, 0, 8 + 4 * S(2 * TAU * i / n)),
                "head": (0, 0, 15 * S(2 * TAU * i / n)), "root": (0, 2 * abs(s), 0)}

    key_anims(sc, parts, [("idle", 8, 6, True, idle), ("walk", 8, 10, True, walk),
                          ("idle_goofy", 8, 8, True, idle_goofy), ("walk_goofy", 8, 12, True, walk_goofy)])
    return sc


build_pig()
build_zombie()
