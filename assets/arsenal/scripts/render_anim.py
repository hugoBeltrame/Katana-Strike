"""Vidéo de contrôle des animations d'une classe : 4 skins en grille 2x2, Equip -> Idle -> Attack -> Inspect.
Usage: python render_anim.py --blend F --out DIR --class Katana [--size 1280x720] [--samples 10] [--step 1]"""
import sys, os, math
import bpy
from mathutils import Vector, Matrix
a = sys.argv
src = a[a.index("--blend") + 1]; out = a[a.index("--out") + 1]; cls = a[a.index("--class") + 1]
W, H = (int(v) for v in (a[a.index("--size") + 1] if "--size" in a else "1280x720").split("x"))
samples = int(a[a.index("--samples") + 1]) if "--samples" in a else 10
step = int(a[a.index("--step") + 1]) if "--step" in a else 1
ANIMS = ["Equip", "Idle", "Attack", "Inspect"]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.03, 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.55, 0.58, 0.65, 1)
nt.links.new(ramp.outputs[0], bg.inputs["Color"])
lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader"); bg2 = nt.nodes.new("ShaderNodeBackground")
bg2.inputs["Color"].default_value = (0.03, 0.032, 0.04, 1)
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(bg2.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs["Surface"])

rigs = sorted([o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("ClassId") == cls], key=lambda r: r["RarityRank"] if "RarityRank" in r else 0)
order = {"Rare": 0, "Epique": 1, "Legendaire": 2, "Mythique": 3}
rigs.sort(key=lambda r: order.get(r["Rarity"], 0)) if all(r["Rarity"] in order for r in rigs) else None
for o in bpy.data.objects:
    if o.type in ("MESH", "ARMATURE") and o not in rigs and o.parent not in rigs:
        o.hide_render = True
CELL = 2.0
cells = [(-1, 1), (1, 1), (-1, -1), (1, -1)]
for r, (cx, cy) in zip(rigs, cells):
    objs = [o for o in bpy.data.objects if o.parent == r]
    pts = [Vector(c) for o in objs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ext = max((mx - mn).x, (mx - mn).y, (mx - mn).z)
    k = CELL * 0.78 / ext
    ctr = (mn + mx) / 2
    rot = Matrix.Rotation(math.radians(-90), 4, "Z")
    r.matrix_world = Matrix.Translation((cx * CELL / 2 * 1.05, cy * CELL / 2 * 0.95, 0)) @ Matrix.Scale(k, 4) @ rot @ Matrix.Translation(-ctr)
    r.animation_data.action = None

def light(name, loc, energy, size=4):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("Key", (3, -4, 6), 1500, 6); light("Fill", (-5, -3, 2), 400, 6); light("Rim", (0, 6, 4), 900, 5)
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.ortho_scale = CELL * 2.25 * W / H * 0.62
d = Vector((0.0, -1.0, 1.1)).normalized()
cam.location = d * 12
cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
cd.clip_end = 100

labels = []
fi = 0
for an in ANIMS:
    acts = [bpy.data.actions.get(f"{r['ItemId']}_{an}") for r in rigs]
    n = max(int(ac.frame_range[1]) for ac in acts)
    for r, ac in zip(rigs, acts):
        r.animation_data.action = ac
        if r.animation_data.action_slot is None and len(ac.slots):
            r.animation_data.action_slot = ac.slots[0]
    for f in range(0, n + 1, step):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"f{fi:04d}.png")
        bpy.ops.render.render(write_still=True)
        labels.append(an)
        fi += 1
    print("ANIM", an, n)
with open(os.path.join(out, "labels.txt"), "w") as fh:
    fh.write("\n".join(labels) + "\n")
    fh.write("#" + "|".join(f"{r['ItemId']}={r['DisplayName']}={r['Rarity']}" for r in rigs))
print("DONE", fi)
