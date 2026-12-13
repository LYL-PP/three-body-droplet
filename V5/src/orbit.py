"""V5 / shipyard. Blender 5.2 -b -P orbit.py -- proof 1 2 3 4"""
import sys, math, random, json, zlib, base64, struct
from pathlib import Path
import bpy as B
from mathutils import Vector as V, Quaternion, Euler
from math import pi,tau,cos,sin,sqrt,radians

src=Path(__file__).resolve().parent
out=src.parent
mode,*shots=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['build']
draft=mode=='draft'
proof=mode=='proof'
final=mode in ('build','final')
B.ops.wm.read_factory_settings(use_empty=True)
S=B.context.scene
S.name='05  /  木星轨道 · 无声'
S.render.engine='CYCLES'
S.cycles.samples=4 if draft else (7 if proof else 32)
S.cycles.use_adaptive_sampling=final
S.cycles.adaptive_threshold=.048
S.cycles.adaptive_min_samples=8
S.cycles.use_denoising=True
S.cycles.max_bounces=4
S.cycles.diffuse_bounces=2
S.cycles.glossy_bounces=3
S.cycles.filter_width=1.18
S.cycles.sample_clamp_indirect=40
S.render.resolution_x,S.render.resolution_y=(912,513) if draft else ((1920,1080) if proof else (2048,1152))
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGB'
S.render.image_settings.color_depth='16' if final else '8'
S.render.filepath='//frames/Orbit_'
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.frame_start=1;S.frame_end=4
S.unit_settings.system='METRIC'
def folder(name):
    c=B.data.collections.new(name);S.collection.children.link(c);return c
def obj(name,data,loc=(0,0,0),col=None):
    o=B.data.objects.new(name,data);(col or ship).objects.link(o);o.location=loc;return o
ship=folder('01   K-01  /  自然选择号')
flotilla=folder('02   伴飞编队')
env=folder('03   木星 · 星野')
optics=folder('04   日光与工作照明')
stage=folder('05   镜面与机位')
rng=random.Random(409)
pick=rng.choice
R=rng.uniform
db=dict(palette=[],groups=[],marks=[],lamps=[],cams=[])
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))

def node(t,name,x=0,y=0):
    n=t.nodes.new('ShaderNode'+name);n.location=x,y;return n
def link(t,a,b):t.links.new(a,b)
def shader(name):
    m=B.data.materials.new(name);m.use_nodes=True
    t=m.node_tree
    return m,t,t.nodes['Principled BSDF']
def emissive(name,c,power):
    m,t,p=shader(name);t.nodes.remove(p)
    e=node(t,'Emission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=power
    link(t,e.outputs[0],t.nodes['Material Output'].inputs[0])
    return m
paints=[]
def paint(name,c,metal,rough,power=0,glass=False):
    if power:m=emissive(name,c,power)
    else:
        m,t,p=shader(name)
        p.inputs['Base Color'].default_value=(*c,1)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        if glass:
            p.inputs['Coat Weight'].default_value=.32
            tr=node(t,'BsdfTransparent',-200,420);tr.inputs[0].default_value=(.76,.9,.95,1)
            mix=node(t,'MixShader',360,100);mix.inputs[0].default_value=.39
            link(t,p.outputs[0],mix.inputs[1]);link(t,tr.outputs[0],mix.inputs[2])
            link(t,mix.outputs[0],t.nodes['Material Output'].inputs[0])
        else:
            tc=node(t,'TexCoord',-1700,0)
            g=node(t,'TexNoise',-1450,0)
            g.inputs['Scale'].default_value=.093;g.inputs['Detail'].default_value=7
            g.inputs['Roughness'].default_value=.71
            link(t,tc.outputs['Object'],g.inputs[0])
            grime=node(t,'ValToRGB',-1190,0)
            ramp=grime.color_ramp
            ramp.elements[0].position=.21;ramp.elements[0].color=(*(v*.57 for v in c),1)
            ramp.elements[1].position=.65;ramp.elements[1].color=(*c,1)
            link(t,g.outputs[0],grime.inputs[0])
            rngmap=node(t,'MapRange',-750,-370)
            rngmap.inputs[3].default_value=rough*.54;rngmap.inputs[4].default_value=rough*1.5
            link(t,g.outputs[0],rngmap.inputs[0]);link(t,rngmap.outputs[0],p.inputs['Roughness'])
            if metal<.7:
                ao=node(t,'AmbientOcclusion',-740,265);ao.samples=3;ao.only_local=True
                ao.inputs['Distance'].default_value=9
                link(t,grime.outputs[0],ao.inputs[0]);link(t,ao.outputs[0],p.inputs['Base Color'])
            else:link(t,grime.outputs[0],p.inputs['Base Color'])
            micro=node(t,'Bump',-490,-140)
            micro.inputs['Strength'].default_value=.13;micro.inputs['Distance'].default_value=.048
            link(t,g.outputs[0],micro.inputs['Height']);link(t,micro.outputs[0],p.inputs['Normal'])
    m.diffuse_color=(*c,1)
    db['palette'].append([*c,metal,rough,power,glass]);paints.append(m);return len(paints)-1

void=paint('Carbon',(.011,.017,.022),.46,.54)
dark=paint('Gunmetal graphite',(.061,.081,.106),.77,.41)
steel=paint('Blue titanium',(.185,.231,.28),.78,.35)
tin=paint('Machined alloy',(.43,.49,.54),.9,.27)
ash=paint('Ceramic steel',(.33,.383,.414),.45,.46)
white=paint('Thermal ivory',(.775,.776,.72),.26,.38)
pearl=paint('Orbital grey',(.556,.596,.602),.39,.46)
clay=paint('Oxide red',(.56,.054,.013),.36,.46)
rust=paint('Safety vermilion',(.81,.137,.016),.22,.4)
brass=paint('Insulated copper',(.48,.238,.095),.8,.32)
gold=paint('Dock / sodium',(1,.372,.063),0,0,9)
arc=paint('Incandescent',(1,.652,.316),0,0,29)
cold=paint('Panel / cold',(.56,.81,1),0,0,3)
warm=paint('Room / amber',(1,.55,.23),0,0,3.2)
core=paint('Drive white',(1,.827,.564),0,0,68)
glass=paint('Recessed observation glazing',(.04,.105,.154),.33,.085,glass=True)

def octagon(w,h,b):
    a,c=w*.5,h*.5;b=min(b,a*.88,c*.88)
    if b<=0:return [(-a,-c),(a,-c),(a,c),(-a,c)]
    return [(-a+b,-c),(a-b,-c),(a,-c+b),(a,c-b),(a-b,c),(-a+b,c),(-a,c-b),(-a,-c+b)]

class Yard:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.smooth=[];self.raw=bytearray()
    def span(self,a,b,m,smooth=False,web=True):
        n=len(a);k=len(self.v)
        self.v.extend(a);self.v.extend(b)
        self.f.extend([tuple(range(k+n-1,k-1,-1)),tuple(range(k+n,k+2*n))])
        for j in range(n):
            i=k+j;l=k+(j+1)%n
            self.f.append((i,l,l+n,i+n))
        self.m.extend([m]*(n+2));self.smooth.extend([False,False]+[smooth]*n)
        if web:
            self.raw.extend(struct.pack('<BB',n,m))
            self.raw.extend(struct.pack('<%di'%(6*n),*(round(q*1000) for p in a+b for q in p)))
    def cut(self,poly,y,depth,m,tilt=0):
        self.span([(x,y+depth*.5,z) for x,z in poly],[(x+tilt,y-depth*.5,z) for x,z in poly],m)
    def box(self,x,y,z,l,w,h,m,b=0,axis='y',web=True):
        if axis=='y':a=[(x+i,y+w/2,z+j) for i,j in octagon(l,h,b)];d=(0,-w,0)
        elif axis=='z':a=[(x+i,y+j,z-h/2) for i,j in octagon(l,w,b)];d=(0,0,h)
        else:a=[(x-l/2,y+i,z+j) for i,j in octagon(w,h,b)];d=(l,0,0)
        self.span(a,[(i+d[0],j+d[1],k+d[2]) for i,j,k in a],m,web=web)
    def hull(self,x1,x2,y,z,w,h,m,b=10,taper=1,dy=0,dz=0):
        p=octagon(w,h,b)
        self.span([(x1,y+u,z+v) for u,v in p],[(x2,y+dy+u*taper,z+dz+v*taper) for u,v in p],m)
    def pipe(self,a,b,r,m,n=8,r2=None,web=True):
        start=V(a);end=V(b);d=(end-start).normalized()
        u=d.orthogonal().normalized();v=d.cross(u)
        circle=[u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
        self.span([start+p*r for p in circle],[end+p*(r if r2==None else r2) for p in circle],m,n>=10,web)
    def run(self,points,r,m):
        for a,b in zip(points,points[1:]):
            d=(V(b)-V(a)).normalized()
            self.pipe(V(a)-d*r*.38,V(b)+d*r*.38,r,m,12)
            self.pipe(V(a)-d*r*.11,V(a)+d*r*.6,r*1.28,steel,10)
    def ring(self,x,y,z,r,width,depth,m,n=32):
        for i in range(n):
            a=tau*i/n;b=a+tau/n
            cap=lambda t:[(t,y+u*cos(v),z+u*sin(v)) for v,u in [(a,r-width),(a,r),(b,r),(b,r-width)]]
            self.span(cap(x-depth/2),cap(x+depth/2),m)
    def bake(self,name,col=ship,bevel=0,key=None):
        mesh=B.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in paints:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.m)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        ob=obj(name,mesh,col=col)
        if bevel:
            mod=ob.modifiers.new('45° edge breaks','BEVEL')
            mod.width=bevel;mod.segments=1;mod.harden_normals=True
            mod.use_clamp_overlap=False;mod.angle_limit=.68
        key=key or 'mesh'+str(len(db['groups']))
        db[key]=base64.b64encode(zlib.compress(self.raw,5)).decode()
        self.register(key,ob)
        return ob
    def register(self,key,ob):
        q=ob.rotation_euler.to_quaternion()
        db['groups'].append([key,list(ob.location),[q.x,q.y,q.z,q.w],ob.scale.x,1000])

def label(filename,x,y,z,w,h,top=False):
    corners=[(x+w*a/2,y+h*b/2,z) if top else (x+w*a/2,y,z+h*b/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    db['marks'].append([filename,corners])
    mesh=B.data.meshes.new(filename);mesh.from_pydata(corners,[],[(0,1,2,3)])
    uv=mesh.uv_layers.new()
    for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=u
    m,t,p=shader(filename)
    tx=node(t,'TexImage',-540,0);tx.image=B.data.images.load(str(src/filename),check_existing=True)
    if not tx.image.packed_file:tx.image.pack()
    link(t,tx.outputs[0],p.inputs[0]);link(t,tx.outputs['Alpha'],p.inputs['Alpha'])
    p.inputs['Roughness'].default_value=.54
    mesh.materials.append(m);o=obj('丝印 / '+filename,mesh);o.visible_shadow=False

def lamp(loc,r,power,color=(1,.275,.046),export=True):
    data=B.data.lights.new('Sodium spill','POINT')
    data.energy=power;data.color=color;data.shadow_soft_size=r
    o=obj('工作照明',data,loc,optics)
    o.visible_glossy=False
    if export:db['lamps'].append([*loc,r*2.35,round(power/(4*pi*(r*2.35)**2),3)])

def load(part):exec(compile((src/part).read_text(encoding='utf8'),str(src/part),'exec'),globals())
load('yard.py')
load('photography.py')
print('Bodies:',len(db['groups']),'points:',sum(len(o.data.vertices) for o in ship.objects),flush=True)
(src/'assets.json').write_text(json.dumps(db,separators=(',',':')),encoding='utf8')
for area in [a for sc in B.data.screens for a in sc.areas if a.type=='VIEW_3D']:
    sp=area.spaces.active;sp.clip_start=.02;sp.clip_end=1800000
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_location=drop.location;sp.region_3d.view_distance=10
    sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
B.ops.object.select_all(action='DESELECT')
B.context.view_layer.objects.active=None
if final:
    for name in ('orbit.py','yard.py','photography.py','paint.py'):
        text=B.data.texts.new(name);text.from_string((src/name).read_text(encoding='utf8'));text.use_fake_user=True
    B.context.preferences.filepaths.save_version=0
    B.ops.wm.save_as_mainfile(filepath=str(out/'水滴_工业电影版_V5.blend'),compress=True)
for i in shots:
    S.frame_set(int(i))
    S.render.filepath=str((out/'frames' if final else src/'checks')/(('draft_' if draft else 'Orbit_')+'0'+i+'.png'))
    print('SHOT',i,S.camera.name,flush=True)
    B.ops.render.render(write_still=True)
