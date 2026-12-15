collect('10    Light    /    PL15 window and PL05 grazing light')
def aim(o,pt):
    o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,target,w,col,sz,sy=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=w;d.color=rgb(col)[:3]; d.shape='DISK' if sy==None else 'RECTANGLE';d.size=sz
    if sy:d.size_y=sy
    o=place(name,d,pos);aim(o,target);return o
light('PL01 | Linen softbox',(-5.6,-3.7,8.4),(0,0,1.5),762,'FFE8D4',4.8,6.8)
light('PL05 | Edge of the window',(3.8,2.88,6.75),(0,0,2.67),480,'FFE3B5',2.2,4.9)
light('Cream card',(4,-6,4.17),(0,0,2),183,'E6F4FF',5.4)
sun=bpy.data.lights.new('Morning sun','SUN');sun.energy=3.12;sun.angle=rad(6.5);sun.color=rgb('FFDFAB')[:3]
o=place('Morning sun',sun,(-8,-3.5,5.22));aim(o,(0,0,0))
def gobo(pos,dim):
    o=box('PL15 | Mullion',pos,dim,0,forest)
    o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False;return o
for y in [-7.1,-4.36,-1.33,1.98,5.26]:gobo((-7.5,y,6),(.09,.36,18))
for z in [4.2,7.74,11.07]:gobo((-7.5,-1,z),(.09,22,.41))
collect('11    Camera    /    12 exposures per second')
camera=bpy.data.cameras.new('Miniature macro lens');cam=place('Camera',camera,(0,-14,3))
S.camera=cam
camera.dof.use_dof=True;camera.sensor_width=36;camera.clip_start=.02;camera.clip_end=120
camera.dof.aperture_blades=8
def shot(f,pt,width,az,el,fl,focus,fstop,roll=0):
    dist=width*fl/36;az=rad(az);el=rad(el)
    fw=Vector((cos(el)*sin(az),-cos(el)*cos(az),sin(el)))
    pos=Vector(pt)+fw*dist
    key(cam,f,location=pos,rotation_euler=(pi/2-el,0,az))
    if roll:
        e=cam.rotation_euler.copy();e.rotate_axis('Z',rad(roll));key(cam,f,rotation_euler=e)
    key(camera,f,lens=fl)
    key(camera.dof,f,focus_distance=(pos-Vector(focus)).dot(fw),aperture_fstop=fstop)

