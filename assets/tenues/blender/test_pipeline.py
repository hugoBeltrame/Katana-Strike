# Test du pipeline : mannequin de référence + 2 pièces -> FBX
import bpy, math, sys
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(name, size, loc, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return o
# Blender : Z haut, -Y avant, X droite (personnage) ; coordonnées Roblox (x,y,z) -> Blender (x,-z,y)
def rb(x,y,z): return (x, -z, y)
box("REF__UpperTorso", (2,1,1.6), rb(0,1.0,0))
box("REF__Head", (1.2,1.2,1.2), rb(0,2.4,0))
box("REF__RightHand", (1,1,0.3), rb(1.5,-0.57,0))
box("REF__LeftHand", (1,1,0.3), rb(-1.5,-0.57,0))
# pièce devant le torse (côté avant = -Z roblox), plus haute que large
box("UpperTorso__Plaque", (0.6,0.1,1.0), rb(0.4,1.2,-0.6))
# pièce tournée de 30° autour de l'axe vertical, à droite de la tête
box("Head__Corne", (0.2,0.2,0.8), rb(0.8,2.9,0), rot=(0,0,math.radians(30)))
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.export_scene.fbx(filepath=out, use_selection=False, object_types={'MESH'}, apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', bake_space_transform=False, add_leaf_bones=False)
