# planche.py — ARSENAL-001 : planche d'une rareté (4 classes × 4 armes) à partir des icônes + noms.
# Usage : Blender -b --python planche.py -- <icones> <export_json> <sortie.png> <Rareté>
import bpy, sys, os, json, glob, math
args = sys.argv[sys.argv.index("--") + 1:]
ICONS, EXPORT, OUT, RAR = args
LABEL = {"Commun": "COMMUN", "Rare": "RARE", "Epique": "ÉPIQUE", "Legendaire": "LÉGENDAIRE", "Mythique": "MYTHIQUE", "Divin": "DIVIN"}
COL = {"Commun": (0.65, 0.67, 0.71), "Rare": (0.37, 0.63, 1), "Epique": (0.67, 0.35, 0.92), "Legendaire": (0.96, 0.7, 0.2), "Mythique": (0.92, 0.2, 0.27), "Divin": (1, 0.95, 0.8)}
CLS = ["Katana", "Shuriken", "Fan", "Blowgun"]
CLS_LABEL = {"Katana": "SAMOURAÏ", "Shuriken": "NINJA", "Fan": "ÉVENTAIL", "Blowgun": "SARBACANE"}
items = [json.load(open(p)) for p in glob.glob(os.path.join(EXPORT, "skin_*.json"))]
items = [m for m in items if m["rarity"] == RAR]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 1760
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1)

def emit_mat(name, color=None, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], out.inputs[0])
    if image:
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(image)
        mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    else:
        em.inputs["Color"].default_value = (*color, 1)
    return m

def text(body, loc, size, color, align="CENTER"):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.active_object; t.data.body = body; t.data.size = size; t.data.align_x = align
    t.data.materials.append(emit_mat("t", color))
    return t

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 22; cam.location = (0, 0, 10); sc.camera = cam
W, H = 16 * 1600 / 1760 * 22 / 16, 22
text(f"ARSENAL · {LABEL[RAR]}", (0, 9.6, 0), 0.9, COL[RAR])
for r, cls in enumerate(CLS):
    row = sorted([m for m in items if m["classId"] == cls], key=lambda m: m["itemId"])
    y = 6.6 - r * 4.6
    text(CLS_LABEL[cls], (-9.6, y + 1.9, 0), 0.45, (0.8, 0.8, 0.85), align="LEFT")
    for c, m in enumerate(row):
        x = -7.0 + c * 4.65
        bpy.ops.mesh.primitive_plane_add(size=3.4, location=(x, y, 0))
        p = bpy.context.active_object
        p.data.materials.append(emit_mat("i", image=os.path.join(ICONS, m["itemId"] + ".png")))
        text(m["name"], (x, y - 2.05, 0), 0.26, COL[RAR])
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
