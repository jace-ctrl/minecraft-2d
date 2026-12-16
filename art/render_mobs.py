# Renders the animations keyed by art/build_mobs.py into sprite sheets:
# public/textures/mobs/<mob>/<anim>_right.png (one row, facing right) + anims.json
# Run inside Blender: exec(open(".../art/render_mobs.py").read())
import bpy, json, os, tempfile
import numpy as np

ROOT = "/Users/jacemougne/Developer/minecraft_final_collab/"
tmp = tempfile.mkdtemp()

for scene_name, mob in [("Pig", "pig"), ("Zombie", "zombie"), ("ZombieKing", "zombieking")]:
    sc = bpy.data.scenes[scene_name]
    w, h = sc.render.resolution_x, sc.render.resolution_y
    out_dir = ROOT + f"public/textures/mobs/{mob}/"
    info = {}
    for name, a in json.loads(sc["anims"]).items():
        sheet = np.zeros((h, w * a["frames"], 4), dtype=np.float32)
        for i in range(a["frames"]):
            sc.frame_set(a["start"] + i)
            sc.render.filepath = os.path.join(tmp, f"{mob}_{name}_{i}.png")
            with bpy.context.temp_override(scene=sc):
                bpy.ops.render.render(write_still=True, scene=scene_name)
            img = bpy.data.images.load(sc.render.filepath)
            px = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            sheet[:, i * w:(i + 1) * w] = px.reshape(h, w, 4)   # rows are bottom-up in both
            bpy.data.images.remove(img)
        out = bpy.data.images.new(f"{mob}_{name}_sheet", w * a["frames"], h, alpha=True)
        out.pixels.foreach_set(sheet.ravel())
        out.filepath_raw = out_dir + f"{name}_right.png"
        out.file_format = "PNG"
        out.save()
        bpy.data.images.remove(out)
        info[name] = {"frames": a["frames"], "fps": a["fps"], "loop": a["loop"],
                      "frame_width": w, "frame_height": h}
    with open(out_dir + "anims.json", "w") as f:
        json.dump(info, f, indent=2)
