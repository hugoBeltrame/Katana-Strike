"""Rendus fixes par skin. Usage: python render_stills.py --blend F --out DIR [--only id1,id2] [--size 900x600] [--samples 32]"""
import sys, os, math
import bpy
from mathutils import Vector
a = sys.argv
src = a[a.index("--blend") + 1]; out = a[a.index("--out") + 1]
only = a[a.index("--only") + 1].split(",") if "--only" in a else None
W, H = (int(v) for v in (a[a.index("--size") + 1] if "--size" in a else "900x600").split("x"))
samples = int(a[a.index("--samples") + 1]) if "--samples" in a else 32
views = a[a.index("--views") + 1].split(",") if "--views" in a else ["34"]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]; bg.inputs["Strength"].default_value = 1
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.03, 1)
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.55, 0.58, 0.65, 1)
nt.links.new(ramp.outputs[0], bg.inputs["Color"])
# fond visible uni (le dégradé ne sert qu'aux reflets)
lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader"); bg2 = nt.nodes.new("ShaderNodeBackground")
bg2.inputs["Color"].default_value = (0.03, 0.032, 0.04, 1)
out_n = nt.nodes["World Output"]
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(bg2.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out_n.inputs["Surface"])
def light(name, loc, energy, size=3):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 1.0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
L = [light("Key", (5, -1, 5), 900, 5), light("Fill", (-5, -2, 1), 250, 5), light("Rim", (-2, 6, 4), 700, 4), light("Low", (2, 2, -4), 150, 5)]
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
def skin_objs(rig):
    return [o for o in bpy.data.objects if o.parent == rig]
for r in rigs:
    r.hide_render = True
    for o in skin_objs(r): o.hide_render = True
for r in rigs:
    sid = r["ItemId"]
    if only and sid not in only: continue
    objs = skin_objs(r)
    for o in objs: o.hide_render = False
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn + mx) / 2; size = (mx - mn).length
    for v in views:
        if v == "34":
            d = Vector((1.0, -0.55, 0.55)).normalized()
        elif v == "side":
            d = Vector((1, 0, 0.08)).normalized()
        elif v == "top":
            d = Vector((0.15, -0.1, 1)).normalized()
        elif v == "front":
            d = Vector((0.25, -1, 0.3)).normalized()
        cd.type = "ORTHO"
        cam.location = ctr + d * size * 3
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        cp = [inv @ p for p in pts]
        cx = (max(p.x for p in cp) + min(p.x for p in cp)) / 2; cy = (max(p.y for p in cp) + min(p.y for p in cp)) / 2
        wx = max(p.x for p in cp) - min(p.x for p in cp); wy = max(p.y for p in cp) - min(p.y for p in cp)
        cam.location = cam.matrix_world @ Vector((cx, cy, 0))
        cd.ortho_scale = max(wx, wy * W / H) * 1.12
        cd.clip_end = size * 10
        for l in L:
            l.location = ctr + (l.location - ctr).normalized() * max(size * 2.5, 4)
            l.rotation_euler = (ctr - l.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{sid}_{v}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", sid, v)
    for o in objs: o.hide_render = True
