# Blender headless test (spec §11.4 / §15-D): import STL, render a PNG with Cycles (CPU).
import os
import bpy

OUT = os.path.dirname(os.path.abspath(__file__))
stl = os.path.join(OUT, "box.stl")
png = os.path.join(OUT, "blender_render.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=stl)
obj = bpy.context.selected_objects[0]

cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (110, -90, 80)
direction = obj.location.copy()
direction.x += 30; direction.y += 17; direction.z += 6
rot = (direction - cam.location).to_track_quat("-Z", "Y")
cam.rotation_euler = rot.to_euler()
bpy.context.scene.camera = cam

light_data = bpy.data.lights.new("sun", type="SUN")
light_data.energy = 3
light = bpy.data.objects.new("sun", light_data)
light.rotation_euler = (0.8, 0.2, 0.6)
bpy.context.scene.collection.objects.link(light)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 640
scene.render.resolution_y = 400
scene.render.filepath = png
bpy.ops.render.render(write_still=True)

print("BLENDER_VERSION", bpy.app.version_string)
print("IMPORTED", obj.name, "VERTS", len(obj.data.vertices))
print("PNG_BYTES", os.path.getsize(png))
