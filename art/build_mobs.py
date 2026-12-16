# Builds the pig, zombie and zombie king as flat cut-out rigs in Blender and keys their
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


def key_anims(sc, parts, anims, hidden=()):
    """anims: list of (name, frames, fps, loop, pose(i, n) -> {part: (dx, dz, deg[, scale])}).
    deg is counter-clockwise as seen by the camera. Parts in `hidden` have
    scale 0 unless a pose shows them."""
    rest = {k: ob.location.copy() for k, ob in parts.items()}
    meta = {}
    start = 1
    for name, n, fps, loop, pose in anims:
        sc.timeline_markers.new(name, frame=start)
        meta[name] = {"start": start, "frames": n, "fps": fps, "loop": loop}
        for i in range(n):
            p = pose(i, n)
            for k, ob in parts.items():
                dx, dz, deg, *scale = p.get(k, (0, 0, 0, 0) if k in hidden else (0, 0, 0))
                ob.location = rest[k] + type(rest[k])((dx * PX, 0, dz * PX))
                ob.rotation_euler = (0, -math.radians(deg), 0)
                ob.scale = [scale[0] if scale else 1] * 3
                ob.keyframe_insert("location", frame=start + i)
                ob.keyframe_insert("rotation_euler", frame=start + i)
                ob.keyframe_insert("scale", frame=start + i)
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


# ---------------- ZOMBIE KING (side view, facing right, 60 tall) ----------------
def build_zombieking():
    sc = make_scene("ZombieKing", 72, 80)     # extra headroom for the flying crown
    root = empty(sc, "king_root", (0, 0))
    body = part(sc, "king_body", "king_body", (4, 23), (0, 22), root)
    head = part(sc, "king_head", "king_head", (8, 10), (0, 23), body)
    crown = part(sc, "king_crown", "king_crown", (8, 5), (0, 10), head, -0.05)
    arms, legs = {}, {}
    for side, d in [("near", -0.3), ("far", 0.3)]:
        tail = "" if side == "near" else "_far"
        arms["arm_" + side] = part(sc, f"king_arm_{side}", "king_arm" + tail, (4, 2), (0, 21), body, d)
        legs["leg_" + side] = part(sc, f"king_leg_{side}", "king_leg" + tail, (4, 0), (0, 22), root, d / 3)
    # fireball sits in the near hand during the cast, hidden the rest of the time
    fireball = part(sc, "king_fireball", "king_fireball", (5, 5), (0, -20), arms["arm_near"], -0.05)
    parts = {"root": root, "body": body, "head": head, "crown": crown, "fireball": fireball, **arms, **legs}

    def idle(i, n):
        # stands tall, chin up, puffs out his chest now and then
        s = S(TAU * i / n)
        puff = 1 if i in (3, 4, 5) else 0
        return {"arm_near": (0, 0, 4 * s), "arm_far": (0, 0, -4 * s),
                "body": (0, puff, -3 * puff), "head": (0, 0, 6 * puff)}

    def walk(i, n):
        # royal march: stiff legs, big arm swing, nose in the air
        s = S(TAU * i / n)
        return {"leg_near": (0, 0, 22 * s), "leg_far": (0, 0, -22 * s),
                "arm_near": (0, 0, -30 * s), "arm_far": (0, 0, 30 * s),
                "head": (0, 0, 5), "root": (0, round(abs(s)), 0)}

    def idle_goofy(i, n):
        # the crown pops off, does a flip, and lands back on his head
        up = [0, 4, 9, 12, 12, 9, 4, 0][i]
        return {"crown": (0, up, -360 * i / n), "head": (0, 0, 15 * up / 12),
                "arm_near": (0, 0, 150 * up / 12), "arm_far": (0, 0, 140 * up / 12),
                "body": (0, -1 if i in (0, 7) else 0, 0)}

    def walk_goofy(i, n):
        # tantrum stomp: raise-the-roof arms, crown hopping on every step
        s = S(TAU * i / n)
        pump = 160 if i % 2 == 0 else 120
        return {"leg_near": (0, 0, 40 * max(0, s)), "leg_far": (0, 0, 40 * max(0, -s)),
                "arm_near": (0, 0, pump), "arm_far": (0, 0, pump - 15),
                "body": (0, 0, -6 * S(2 * TAU * i / n)),
                "head": (0, 0, 12 * S(2 * TAU * i / n)),
                "crown": (0, 3 * abs(S(2 * TAU * i / n + 1)), -20 * S(2 * TAU * i / n)),
                "root": (0, 3 * abs(s), 0)}

    # ---- boss moves (play once unless noted) ----
    def cast(i, n):
        # winds back, a fireball grows in his hand, hurls it forward
        arm = [0, -40, -90, -130, -140, 40, 95, 80][i]
        lean = [0, 3, 6, 9, 10, -8, -12, -6][i]
        ball = [0, 0.4, 0.7, 1, 1.2, 0, 0, 0][i]
        return {"arm_near": (0, 0, arm), "arm_far": (0, 0, 60 if i < 5 else -20),
                "body": (0, 0, lean), "head": (0, 0, -lean / 2),
                "leg_near": (0, 0, -lean), "fireball": (0, 0, 0, ball)}

    def slam(i, n):
        # jumps with both fists up and smashes the ground
        up = [0, -2, 4, 9, 6, -2, -3, -1][i]
        arms = [0, 120, 170, 175, 150, 70, 60, 40][i]
        lean = [0, 4, 8, 6, -6, -14, -12, -6][i]
        tuck = [0, 15, 30, 30, 15, 0, 0, 0][i]
        return {"root": (0, up, 0), "arm_near": (0, 0, arms), "arm_far": (0, 0, arms - 10),
                "body": (0, 0, lean), "head": (0, 0, -lean), "leg_near": (0, 0, tuck),
                "leg_far": (0, 0, -tuck / 2), "crown": (0, 2 if i in (3, 4) else 0, 0)}

    def summon(i, n):
        # loops: arms up to the sky, shaking, calling his minions
        s = S(TAU * i / n)
        shake = 1 if i % 2 else -1
        return {"arm_near": (0, 0, 150 + 8 * s), "arm_far": (0, 0, 170 - 8 * s),
                "head": (0, 0, 20), "body": (shake, 0, 4), "crown": (0, 1 if i % 4 == 0 else 0, 0)}

    def roar(i, n):
        # boss intro / enrage: arms spread, head back, whole body shaking
        t = min(i, 3) / 3
        shake = (1 if i % 2 else -1) if i >= 3 else 0
        return {"arm_near": (0, 0, 70 * t), "arm_far": (0, 0, -70 * t),
                "head": (0, 0, 25 * t), "body": (shake, 0, 8 * t),
                "crown": (0, 2 if i in (4, 6) else 0, 0)}

    def death(i, n):
        # staggers, topples over backwards, crown rolls off
        fall = [0, 0, 5, 18, 40, 65, 85, 90][i]
        return {"root": (33 * min(fall, 60) / 60, 0, fall), "head": (0, 0, [0, -15, 10, 0, 0, 0, 0, 0][i]),
                "arm_near": (0, 0, [0, 40, 80, 110, 90, 60, 30, 20][i]),
                "arm_far": (0, 0, [0, 30, 60, 90, 70, 40, 20, 10][i]),
                "crown": ([0, 0, 0, 0, -1, -3, -5, -5][i], [0, 2, 4, 6, 7, 6, 5, 5][i],
                          [0, 10, 30, 0, -40, -70, -90, -90][i])}

    # ---- goofy boss moves ----
    def cast_goofy(i, n):
        # big pitcher's wind-up... then the fireball burns his hand, ow ow ow
        p = cast(i, n)
        p["leg_near"] = (0, 0, [0, 30, 70, 80, 40, 0, 0, 0][i])
        if i >= 6:
            p["arm_near"] = (0, 0, 160 if i == 6 else 120)
            p["head"] = (0, 0, -20)
            p["root"] = (0, 2, 0)
        return p

    def slam_goofy(i, n):
        # jumps up... and lands on his butt
        up = [0, -2, 5, 10, 4, -16, -17, -16][i]
        legs = [0, 20, 45, 60, 80, 90, 95, 90][i]
        arms = [0, 120, 170, 175, 160, 130, 150, 130][i]
        return {"root": (0, up, 0), "leg_near": (0, 0, legs), "leg_far": (0, 0, legs - 10),
                "arm_near": (0, 0, arms), "arm_far": (0, 0, arms + 10),
                "body": (0, 0, [0, 0, 5, 8, 10, 12, 14, 12][i]),
                "crown": (0, [0, 0, 1, 3, 6, 10, 6, 1][i], [0, 0, 0, 0, 30, 90, 150, 180][i])}

    def summon_goofy(i, n):
        # loops: summons his minions by dabbing, left, right, left, right
        left = (i // 2) % 2 == 0
        return {"arm_near": (0, 0, 135 if left else 45), "arm_far": (0, 0, 45 if left else 135),
                "head": (0, -1, -30 if left else 20), "body": (0, 0, 6 if left else -6),
                "crown": (0, 1 if i % 2 else 0, -10 if left else 10)}

    def roar_goofy(i, n):
        # tries to roar, flexes instead; the crown can't take it
        flex = [0, 90, 150, 90, 150, 90, 150, 90][i]
        return {"arm_near": (0, 0, flex), "arm_far": (0, 0, flex - 20),
                "body": (0, 1 if flex == 150 else 0, -4 if flex == 150 else 0),
                "head": (0, 0, 10 * (i % 2)),
                "crown": (0, [0, 2, 6, 3, 8, 4, 10, 0][i], [0, 0, 20, -10, 40, -20, 60, 0][i])}

    def death_goofy(i, n):
        # way too dramatic: clutches his heart, spins, faceplants, legs twitch
        fall = [0, 0, 0, 0, -20, -55, -85, -90][i]
        twitch = 25 if i == 7 else 0
        return {"root": ([0, 2, -2, 2, -8, -21, -29, -31][i], 0, fall),
                "body": (0, 0, [0, -10, 10, -10, 0, 0, 0, 0][i]),
                "arm_near": (0, 0, [0, 110, 120, 110, 90, 50, 20, 10][i]),
                "arm_far": (0, 0, [0, 60, -60, 60, 70, 40, 20, 10][i]),
                "head": (0, 0, [0, 20, -20, 30, 0, 0, 0, 0][i]),
                "leg_near": (0, 0, -twitch), "leg_far": (0, 0, twitch // 2),
                "crown": (0, [0, 0, 2, 0, 4, 6, 3, 1][i], [0, 0, 0, 0, 40, 90, 120, 90][i])}

    key_anims(sc, parts, [("idle", 8, 6, True, idle), ("walk", 8, 10, True, walk),
                          ("idle_goofy", 8, 8, True, idle_goofy), ("walk_goofy", 8, 12, True, walk_goofy),
                          ("cast", 8, 12, False, cast), ("slam", 8, 7, False, slam),
                          ("summon", 8, 8, True, summon), ("roar", 8, 10, False, roar),
                          ("death", 8, 8, False, death),
                          ("cast_goofy", 8, 12, False, cast_goofy), ("slam_goofy", 8, 7, False, slam_goofy),
                          ("summon_goofy", 8, 8, True, summon_goofy), ("roar_goofy", 8, 10, False, roar_goofy),
                          ("death_goofy", 8, 8, False, death_goofy)],
              hidden=("fireball",))
    return sc


build_pig()
build_zombie()
build_zombieking()
