"""Convert selected Rocketbox avatars to posed 1.70 m glTF binaries.

Source FBX files are expected under /tmp/rocket-src/<Avatar>/<Avatar>.fbx.
Microsoft Rocketbox, MIT. See assets/licenses/microsoft-rocketbox-LICENSE.txt.
"""

import math
import os

import bpy
from mathutils import Vector

OUT = "/workspace/assets/characters"
SRC = os.environ.get("ROCKETBOX_SRC", "/tmp/rocket-src")
TARGET_H = 1.70

CHARS = {
    "char_mc": "Female_Adult_04",
    "char_mc_hatless": "Female_Adult_04",
    "char_joan": "Business_Female_03",
    "char_charlotte": "Business_Female_02",
    "char_clara": "Female_Adult_02",
    "char_npc_harold": "Business_Male_07",
    "char_lestrade": "Police_Male_03",
}


def world_bounds(meshes):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in meshes:
        eval_obj = obj.evaluated_get(deps)
        mesh = eval_obj.to_mesh()
        for vert in mesh.vertices:
            w = eval_obj.matrix_world @ vert.co
            mins.x = min(mins.x, w.x)
            mins.y = min(mins.y, w.y)
            mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x)
            maxs.y = max(maxs.y, w.y)
            maxs.z = max(maxs.z, w.z)
        eval_obj.to_mesh_clear()
    return mins, maxs


def compress_images():
    for img in bpy.data.images:
        if not img.size[0]:
            continue
        name = (img.name or "").lower()
        width, height = img.size
        longest = max(width, height)
        if longest > 1024:
            scale = 1024 / longest
            img.scale(max(1, int(width * scale)), max(1, int(height * scale)))
        img.file_format = "PNG" if ("opacity" in name or "glasses" in name) else "JPEG"


def fix_materials():
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        lowered = mat.name.lower()
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        color = next(
            (
                n
                for n in mat.node_tree.nodes
                if n.type == "TEX_IMAGE" and n.image and n.image.size[0] and "color" in n.image.name.lower()
            ),
            None,
        )
        if bsdf and color:
            mat.node_tree.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.58
            if "opacity" in lowered or "glasses" in lowered:
                mat.blend_method = "CLIP"
                mat.alpha_threshold = 0.35
                mat.node_tree.links.new(color.outputs["Alpha"], bsdf.inputs["Alpha"])


def pose_standing(arm):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    # Drop the T-pose arms to a relaxed stand. Axes follow the Rocketbox biped.
    turns = {
        "Bip01 L UpperArm": (0.0, math.radians(74), 0.0),
        "Bip01 R UpperArm": (0.0, math.radians(-74), 0.0),
        "Bip01 L Forearm": (math.radians(-8), 0.0, 0.0),
        "Bip01 R Forearm": (math.radians(-8), 0.0, 0.0),
    }
    for name, euler in turns.items():
        bone = arm.pose.bones.get(name)
        if not bone:
            print("missing bone", name)
            continue
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = euler
    # armature_apply snaps this Rocketbox rig back to the T-pose. Bake the posed
    # mesh instead, then export a static standing figure.
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    for obj in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        for mod in list(obj.modifiers):
            if mod.type == "ARMATURE":
                bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.update()


def convert(char_id, avatar):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = os.path.join(SRC, avatar)
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, avatar + ".fbx"))
    fix_materials()
    compress_images()
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    pose_standing(arm)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    mins, maxs = world_bounds(meshes)
    height = maxs.z - mins.z
    scale = TARGET_H / height
    root = bpy.data.objects.new(char_id + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    for obj in list(bpy.data.objects):
        if obj != root and obj.parent is None:
            obj.parent = root
    root.scale = (scale, scale, scale)
    bpy.context.view_layer.update()
    mins, maxs = world_bounds(meshes)
    root.location.x -= (mins.x + maxs.x) * 0.5
    root.location.y -= (mins.y + maxs.y) * 0.5
    root.location.z -= mins.z
    bpy.context.view_layer.update()
    mins, maxs = world_bounds(meshes)
    print(char_id, "height", round(maxs.z - mins.z, 3), "width", round(maxs.x - mins.x, 3), "depth", round(maxs.y - mins.y, 3))
    out = os.path.join(OUT, char_id + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=out,
        export_format="GLB",
        export_yup=True,
        export_animations=False,
        export_skins=False,
        export_apply=False,
        export_image_format="AUTO",
        export_jpeg_quality=82,
    )
    print("wrote", out, os.path.getsize(out))


only = os.environ.get("ROCKETBOX_ONLY")
for char_id, avatar in CHARS.items():
    if only and char_id != only:
        continue
    convert(char_id, avatar)
