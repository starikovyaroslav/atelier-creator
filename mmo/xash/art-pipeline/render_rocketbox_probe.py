import bpy,pathlib,sys
from mathutils import Vector
p=pathlib.Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(p/'worker-retarget-probe.blend'))
scene=bpy.context.scene;arm=next(o for o in scene.objects if o.type=='ARMATURE')
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=540;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.display.shading.light='STUDIO';scene.display.shading.color_type='TEXTURE';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Review');scene.world.color=(.09,.09,.09)
bpy.ops.object.camera_add(location=(3,-5,2.7));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.95))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.35;scene.camera=cam
for action in ['RB_Idle_Loop','RB_Walk_Loop']:
 arm.animation_data.action=bpy.data.actions[action]
 lo,hi=arm.animation_data.action.frame_range
 for n,f in enumerate([lo,(lo+hi)/2,hi]):
  scene.frame_set(int(f));scene.render.filepath=str(p/(action+str(n)+'.png'));bpy.ops.render.render(write_still=True)
