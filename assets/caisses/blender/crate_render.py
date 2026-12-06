"""Katana Strike — CRATE-001 : vidéo d'aperçu d'une ouverture (Cycles), avec le vrai skin tiré du stock COS-004.
Usage : python crate_render.py --blend OUT/ks_caisses.blend --rarity Mythique --out DIR [--skin skin_katana_tenku]
        [--skins-blend .../skins-armes/ks_skins_armes.blend] [--size 960x540] [--samples 12] [--frames 1,60,120] [--step 1]
Sortie : DIR/<Rareté>_<skin>/f####.png (assembler ensuite avec ffmpeg, voir README)."""
import bpy, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cratelib import *

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d
rarity = arg("--rarity", "Mythique")
skin = arg("--skin", PREVIEW_SKIN[rarity])
skins_blend = arg("--skins-blend", "/mnt/project-files/combat/skins-armes/ks_skins_armes.blend")
W, H = map(int, arg("--size", "960x540").split("x"))
out = os.path.join(arg("--out", "render"), f"{rarity}_{skin}")
os.makedirs(out, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=arg("--blend"))
sc = bpy.context.scene
activate(rarity)

# --- skin : collection du stock COS-004, posée sur WeaponAnchor (plus grande dimension = REVEAL_SIZE, debout, face caméra)
with bpy.data.libraries.load(skins_blend, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c.startswith(skin + " |")]
col = dst.collections[0]
sc.collection.children.link(col)
rig = next(o for o in col.all_objects if o.name.endswith(".Rig"))
meshes = [o for o in col.all_objects if o.type == "MESH"]
inv = rig.matrix_world.inverted()
pts = [inv @ (o.matrix_world @ Vector(c)) for o in meshes for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ext, ctr = mx - mn, (mn + mx) / 2
order = sorted(range(3), key=lambda i: -ext[i])  # axe le plus long -> haut (Z), moyen -> droite (X), fin -> caméra (Y)
basis = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
target = {order[0]: Vector((0, 0, 1)), order[1]: Vector((1, 0, 0)), order[2]: Vector((0, -1, 0))}
R = Matrix((target[0], target[1], target[2])).transposed()
if R.determinant() < 0:
    target[order[2]] = -target[order[2]]
    R = Matrix((target[0], target[1], target[2])).transposed()
s = REVEAL_SIZE / ext[order[0]]
anchor = bpy.data.objects["WeaponAnchor"]
rig.parent = anchor
rig.matrix_parent_inverse = Matrix.Identity(4)
rig.matrix_basis = Matrix.Scale(s, 4) @ R.to_4x4() @ Matrix.Translation(-ctr)
if rig.animation_data:
    rig.animation_data.action = None
for o in meshes:  # matériaux _Neon : un peu d'émission pour la vidéo
    for m in o.data.materials:
        if m and m.name.endswith("_Neon") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
                b.inputs["Emission Strength"].default_value = 4.0

# --- rendu
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(arg("--samples", "12")); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.45
sc.render.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass
# éblouissement (Glare / Bloom) : --glare seulement (le compositeur de Blender 5 demande un GPU ; sans GPU il plante)
if "--glare" not in a:
    pass
else:
  try:
      tree = bpy.data.node_groups.new("KS_Glow", "CompositorNodeTree")
      sc.compositing_node_group = tree
      rl = tree.nodes.new("CompositorNodeRLayers")
      gl = tree.nodes.new("CompositorNodeGlare")
      for k, v in (("glare_type", "BLOOM"), ("quality", "HIGH")):
          try:
              setattr(gl, k, v)
          except Exception:
              pass
      for name, v in (("Type", "Bloom"), ("Threshold", 0.9), ("Size", 0.6), ("Strength", 0.6)):
          if name in gl.inputs:
              try:
                  gl.inputs[name].default_value = v
              except Exception:
                  pass
      outn = tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
      go = tree.nodes.new("NodeGroupOutput")
      tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
      tree.links.new(gl.outputs["Image"], go.inputs[0])
      print("glare ok")
  except Exception as e:
      print("pas de glare :", e)

frames = [int(x) for x in arg("--frames").split(",")] if arg("--frames") else list(range(sc.frame_start, sc.frame_end + 1, int(arg("--step", "1"))))
for f in frames:
    p = os.path.join(out, f"f{f:04d}.png")
    if os.path.exists(p) and "--resume" in a:
        continue
    sc.frame_set(f)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
print("OK", out, len(frames), "images")
