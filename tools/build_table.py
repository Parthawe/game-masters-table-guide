"""Build an original table arrangement for the three Game Masters visit routes."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name,color,rough=.48):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=rough
    return mat

wood=material('Honey ash',(.49,.255,.11))
board=material('Bottle green cloth',(.036,.15,.12))
blue=material('Cobalt',(.062,.17,.66))
cream=material('Cotton',(.92,.81,.59))
orange=material('Persimmon',(.91,.23,.076))
brown=material('Coffee',(.093,.036,.01),.35)
yellow=material('Butter',(.92,.61,.16))
dark=material('Dark teal',(.024,.094,.093))

def finish(name,mat,bevel):
    obj=bpy.context.object
    obj.name=name
    obj.data.materials.append(mat)
    if bevel:
        edge=obj.modifiers.new('Round edges','BEVEL')
        edge.width,edge.segments=bevel,3
        obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return obj

def box(name,location,size,mat,bevel=.03,angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=location)
    obj=bpy.context.object
    obj.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.rotation_euler.z=angle
    return finish(name,mat,bevel)

def cylinder(name,location,radius,depth,mat,bevel=.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, location=location,radius=radius,depth=depth)
    return finish(name,mat,bevel)

box('Ash tabletop',(0,0,-.12),(8.8,6.25,.24),wood,.09)
box('Felt play mat',(.25,.15,.025),(7.1,5.05,.05),board,.055)
box('Open-play tile',(-1.77,-.92,.066),(2.02,1.82,.075),cream,.06,-.08)
box('Calendar tile',(1.65,-.88,.066),(2.00,1.87,.075),blue,.06,.11)
box('Organizer tile',(1.49,1.50,.066),(2.00,1.65,.075),orange,.063,-.11)
for label,x,y,mat in [('Cream',-2.16,-.78,cream),('Orange',-1.53,-1.16,orange),('Blue',-1.38,-.60,blue),('Gold',-2.04,-1.24,yellow)]:
    cylinder(label+' game token',(x,y,.195),.235,.19,mat,.035)
    cylinder(label+' player marker',(x,y,.377),.15,.185,mat,.04)

for i in range(3):
    box('Calendar paper',(1.64+i*.065,-.94+i*.07,.127+i*.035),(1.32,1.10,.048),cream,.028,.20-i*.12)
for x in [1.32,1.69,2.06]:
    for y in [-.68,-.96,-1.24]:
        box('Calendar grid mark',(x,y,.230),(.17,.14,.016),blue,.02)

for x,y,rot in [(1.10,1.45,.21),(1.91,1.36,-.12),(1.58,1.98,.31)]:
    box('Host tile',(x,y,.23),(.54,.50,.25),yellow,.067,rot)
    cylinder('Host marker',(x,y,.392),.086,.07,dark,.01)

def cup():
    x,y=-2.0,1.61
    cylinder('Saucer',(x,y,.09),.72,.12,cream,.041)
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=18,
        location=(x,y,.41),major_radius=.40,minor_radius=.105)
    finish('Cup rim',orange,0)
    cylinder('Cup body',(x,y,.30),.425,.35,orange,.025)
    cylinder('Coffee surface',(x,y,.479),.331,.018,brown,.003)
    bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=12,
        location=(x-.44,y,.31),rotation=(math.pi/2,0,0),major_radius=.225,minor_radius=.061)
    finish('Handle',orange,0)

cup()
bpy.ops.export_scene.gltf(filepath=str(root/'assets/table.glb'),export_format='GLB')

box('Backdrop',(0,0,-.3),(160,160,.12),dark)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Studio world')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.29,.35,.29,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.34
for name,pos,power,size,color in [('Window',(-5,-5,8),960,7,(1,.82,.62)),('Bounce',(4,-1,5),610,5,(.76,.84,1)),('Rim',(0,6,6),470,6,(1,.87,.63))]:
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.energy,lamp.shape,lamp.size,lamp.color=power,'DISK',size,color
    obj=bpy.data.objects.new(name,lamp)
    scene.collection.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(Vector((0,0,0))-obj.location).to_track_quat('-Z','Y').to_euler()
lens=bpy.data.cameras.new('Camera')
cam=bpy.data.objects.new('Camera',lens)
scene.collection.objects.link(cam)
cam.location=(1.65,-7.5,12)
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
lens.type='ORTHO'
lens.ortho_scale=10.35
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x,scene.render.resolution_y=1220,920
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=88
scene.render.filepath=str(root/'assets/table.jpg')
bpy.ops.render.render(write_still=True)
