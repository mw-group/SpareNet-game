"""Player eye-height check at 1.5, 3.5, 7 and 14 metres."""
import math,bpy
def distance(root,scene,setup,body):
    cam=setup();cam.data.type='PERSP'
    cam.data.lens=24;cam.data.sensor_width=36
    cam.location=(0,0,1.62);cam.rotation_euler=(math.radians(78),0,0)
    objs=[]
    for distance,degrees,turn in [(1.5,-22,55),(3.5,4,173),(7,18,-53),(14,29,146)]:
        obj=body.copy();obj.data=body.data.copy();obj.parent=None;obj.modifiers.clear()
        scene.collection.objects.link(obj)
        a=math.radians(degrees)
        obj.location=(math.sin(a)*distance,math.cos(a)*distance,0)
        obj.rotation_euler[2]=math.radians(turn)-a
        objs.append(obj)
    body.hide_render=True
    scene.render.resolution_x=1540;scene.render.resolution_y=930;scene.render.resolution_percentage=100
    scene.render.filepath=str(root/'game.png')
    bpy.ops.render.render(write_still=True)
    for obj in objs:bpy.data.objects.remove(obj,do_unlink=True)
    body.hide_render=False
