"""Blender 5.2 / Cycles. Run with -b -t 10 -P build_v2.py -- preview 1 2 3 4"""
import bpy as B
from mathutils import Vector as V, Quaternion
from math import sin, cos, pi, tau, sqrt, radians
import random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['build']
mode = args[0]
preview = mode == 'preview'
B.ops.wm.read_factory_settings(use_empty=True)
S = B.context.scene
S.name = 'A  /  黑暗森林 · 电影取景'
S.render.engine = 'CYCLES'
S.render.resolution_x, S.render.resolution_y = 2048,1152
S.render.resolution_percentage = 37 if preview else 100
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGB'
S.render.image_settings.color_depth = '8' if preview else '16'
S.render.image_settings.compression = 22
S.render.use_persistent_data = True
S.render.dither_intensity = 1.0
C = S.cycles
C.device = 'CPU'
C.samples = 5 if preview else 32
C.use_denoising = True
C.denoiser = 'OPENIMAGEDENOISE'
C.use_adaptive_sampling = not preview
C.adaptive_min_samples = 8
C.adaptive_threshold = .028
C.max_bounces = 3
C.diffuse_bounces = 1
C.glossy_bounces = 3
C.blur_glossy = 0
C.caustics_reflective = C.caustics_refractive = False
C.sample_clamp_indirect = 32
C.filter_width = 1.2
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
S.world = B.data.worlds.new('Interplanetary vacuum')
S.world.color = (.00028,.00048,.0009)
def sky():
    # Optical studio fill for specular rays that escape directly into the void.
    # No images here; occluded directions always see the real meshes instead.
    t = S.world.node_tree
    t.nodes.clear()
    def node(name,x,y):
        a=t.nodes.new('ShaderNode'+name)
        a.location=(x,y)
        return a
    path=node('LightPath',-200,-300)
    tc=node('TexCoord',-1400,260)
    sep=node('SeparateXYZ',-1170,220)
    t.links.new(tc.outputs['Camera'],sep.inputs[0])
    def ramp(socket,keys,y):
        a=node('MapRange',-960,y)
        a.inputs[1].default_value=-1
        t.links.new(socket,a.inputs[0])
        b=node('ValToRGB',-730,y)
        t.links.new(a.outputs[0],b.inputs[0])
        r=b.color_ramp
        r.interpolation='EASE'
        r.elements.remove(r.elements[1])
        for j,(s,k) in enumerate(keys):
            e=r.elements.new((s+1)/2) if j else r.elements[0]
            e.position=(s+1)/2
            e.color=(k*.66,k*.81,k,1)
        return b.outputs[0]
    strips=ramp(sep.outputs[1],[(-1,.048),(-.94,.012),(-.70,.092),(-.54,.49),(-.51,.014),
            (-.16,.002),(.25,.009),(.60,.075),(.70,.65),(.718,2.2),(.74,.17),(.94,.012),(1,.021)],460)
    limb=ramp(sep.outputs[2],[(-1,.82),(-.92,.16),(-.73,.028),(-.31,0),(.75,.003),(.966,.25),(1,2.8)],70)
    add=node('VectorMath',-350,360)
    add.operation='ADD'
    t.links.new(strips,add.inputs[0])
    t.links.new(limb,add.inputs[1])
    mix=node('MixRGB',40,200)
    mix.inputs[1].default_value=(.0006,.001,.002,1)
    t.links.new(path.outputs['Is Glossy Ray'],mix.inputs[0])
    t.links.new(add.outputs[0],mix.inputs[2])
    # A continuous galactic plane with filamentary dust. This field is in world space.
    def calc(op,a,b,x,y):
        m=node('Math',x,y)
        m.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(float,int)):
                m.inputs[i].default_value=v
            else:
                t.links.new(v,m.inputs[i])
        return m.outputs[0]
    nrm=tc.outputs['Normal']
    axis=node('VectorMath',-1160,-410)
    axis.operation='DOT_PRODUCT'
    axis.inputs[1].default_value=(.38,.128,.916)
    t.links.new(nrm,axis.inputs[0])
    dust=node('TexNoise',-1160,-660)
    dust.inputs['Scale'].default_value=33
    dust.inputs['Detail'].default_value=8
    dust.inputs['Roughness'].default_value=.69
    t.links.new(nrm,dust.inputs[0])
    f=dust.outputs[0]
    jitter=calc('MULTIPLY_ADD',f,.14,-940,-630)
    jitter.node.inputs[2].default_value=-.07
    lat=calc('ADD',axis.outputs['Value'],jitter,-750,-460)
    density=ramp(lat,[(-1,0),(-.19,0),(-.06,.32),(-.018,.95),(.0,.08),(.028,1.3),(.10,.12),(.24,0),(1,0)],-880)
    mod=calc('POWER',f,4,-520,-500)
    strength=calc('MULTIPLY_ADD',path.outputs['Is Glossy Ray'],7.5,20,-390)
    strength.node.inputs[2].default_value=.21
    st=calc('MULTIPLY',strength,mod,210,-390)
    gal=node('VectorMath',425,-160)
    gal.operation='SCALE'
    t.links.new(density,gal.inputs[0])
    t.links.new(st,gal.inputs['Scale'])
    combined=node('VectorMath',620,130)
    combined.operation='ADD'
    t.links.new(mix.outputs[0],combined.inputs[0])
    t.links.new(gal.outputs[0],combined.inputs[1])
    bg=node('Background',835,180)
    t.links.new(combined.outputs[0],bg.inputs[0])
    t.links.new(bg.outputs[0],node('OutputWorld',1060,220).inputs[0])
    S.world.cycles.sampling_method='NONE'
S.frame_end = 4
S.unit_settings.system = 'METRIC'

def collection(name):
    c = B.data.collections.new(name)
    S.collection.children.link(c)
    return c

def obj(group,name,data=None,loc=(0,0,0)):
    o = B.data.objects.new(name,data)
    group.objects.link(o)
    o.location = loc
    return o

env = collection('01   /   天体  ·  太阳光')
fleet = collection('02   /   联合舰队  ·  100 × 20')
flag = collection('03   /   量子号  ·  阵角')
probe = collection('04   /   水滴  ·  3.50 m')
cams = collection('05   /   摄影机  ·  选第 1—4 帧切换')

def link(t,a,b):
    t.links.new(a,b)

def material(name,col,metal=0,rough=.5,power=0):
    m = B.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*col,1)
    t = m.node_tree
    p = t.nodes.get('Principled BSDF')
    if power:
        t.nodes.remove(p)
        p = t.nodes.new('ShaderNodeEmission')
        p.inputs[0].default_value = (*col,1)
        p.inputs[1].default_value = power
        link(t,p.outputs[0],t.nodes['Material Output'].inputs[0])
        m.cycles.emission_sampling = 'NONE'
    else:
        p.inputs['Base Color'].default_value = (*col,1)
        p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = rough
    return m

def metal(name,v,rough=.42):
    return material(name,(.79*v,.9*v,v),.55,rough)

mats = [metal('00 • Carbon',.038),metal('01 • Iron',.095),metal('02 • Gunmetal',.165),
        metal('03 • Titanium',.24),metal('04 • Aluminium',.37),metal('05 • Porcelain',.53),
        material('06 • Faded amber',(.46,.152,.039),.24,.55),
        material('07 • Habitation', (1,.64,.31),power=3.6),
        material('08 • Guidance',(.64,.87,1),power=5),
        material('09 • Torch',(.14,.41,1),power=.085),
        material('10 • Navigation',(1,.095,.019),power=6)]

def weather(m):
    n = m.copy()
    n.name = 'Hull  /  '+m.name
    t = n.node_tree
    p = t.nodes['Principled BSDF']
    tx = t.nodes.new('ShaderNodeTexCoord')
    tx.location = (-1000,160)
    noise = t.nodes.new('ShaderNodeTexNoise')
    noise.location = (-780,160)
    noise.inputs['Scale'].default_value = .34
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Roughness'].default_value = .7
    link(t,tx.outputs['Object'],noise.inputs[0])
    ramp = t.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-520,200)
    for e,k,v in zip(ramp.color_ramp.elements,(.25,1.32),(.29,.68)):
        e.position = v
        e.color = (*[k*x for x in m.diffuse_color[:3]],1)
    link(t,noise.outputs[0],ramp.inputs[0])
    link(t,ramp.outputs[0],p.inputs['Base Color'])
    bump = t.nodes.new('ShaderNodeBump')
    bump.location = (-400,-120)
    bump.inputs['Strength'].default_value = .32
    bump.inputs['Distance'].default_value = .048
    link(t,noise.outputs[0],bump.inputs['Height'])
    link(t,bump.outputs[0],p.inputs['Normal'])
    return n

fine = [weather(m) if i<7 else m for i,m in enumerate(mats)]

class Geo:
    def __init__(self):
        self.v,self.f,self.ids = [],[],[]
    def face(self,f,m):
        self.f.append(f)
        self.ids.append(m)
    def tube(self,a,b,m):
        i,n = len(self.v),len(a)
        self.v.extend(a)
        self.v.extend(b)
        self.face(tuple(range(i+n-1,i-1,-1)),m)
        self.face(tuple(range(i+n,i+n*2)),m)
        for j in range(n):
            u,w = i+j,i+(j+1)%n
            self.face((u,w,w+n,u+n),m)
    def box(self,x,y,z,l,w,h,m):
        a,b,c = l/2,w/2,h/2
        def end(d):
            return [(d,y-b,z-c),(d,y+b,z-c),(d,y+b,z+c),(d,y-b,z+c)]
        self.tube(end(x-a),end(x+a),m)
    def armor(self,x,y,z,l,w,h,c,m,taper=1):
        a,b = w*.5,h*.5
        c = min(c,a*.94,b*.94)
        def end(d,k):
            return [(d,y+s*k,z+t*k) for s,t in [(-a+c,-b),(a-c,-b),(a,-b+c),
                    (a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]]
        self.tube(end(x-l/2,taper),end(x+l/2,1),m)
    def beam(self,a,b,r,m,n=4):
        a,b = V(a),V(b)
        d = (b-a).normalized()
        u = d.orthogonal().normalized()*r
        v = d.cross(u)
        ring = [u*cos(tau*j/n)+v*sin(tau*j/n) for j in range(n)]
        self.tube([a+t for t in ring],[b+t for t in ring],m)
    def mesh(self,name,materials=mats):
        me = B.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in materials:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids)
        me.update()
        return me

def ship(variant,hero=False):
    rng = random.Random(420+variant)
    pick,rand = rng.choice,rng.uniform
    g = Geo()
    box,armor,beam = g.box,g.armor,g.beam
    # Load bearing girder, recessed cargo spine and a split armoured prow.
    armor(-32,0,0,1080,98,74,16,0)
    armor(-516,0,0,153,160,108,21,2,.69)
    armor(-588,0,0,20,105,71,16,1)
    armor(-599,0,0,5,85,58,9,0)
    for s in (-1,1):
        armor(-443,s*61,0,278,54,78,11,3,.8)
        box(-598,s*43,0,12,10,68,3)
        box(-600,0,s*22,6,75,6,3)
        box(-604,s*24,13,1,18,1.5,8)
        box(-604,s*19,-15,1,13,1.4,7)
        for z in (-1,1):
            box(-100,s*53,z*33,870,8,9,2)
    if variant==1:
        armor(76,0,36,620,107,95,16,2,.68)
        armor(-330,0,-49,440,77,33,9,3,.55)
    if variant==2:
        for s in (-1,1):
            armor(-248,s*84,-22,570,62,80,11,2,.72)
            armor(-490,s*87,-26,98,61,73,10,4,.74)
    if variant==3:
        armor(-376,0,39,307,89,76,10,3,.78)
        armor(188,0,-59,434,121,64,12,2)
    spans=[(-399,205,151,106),(-207,165,142,100),(-55,101,132,106),
           (132,157,160,122),(324,173,194,150),(482,126,205,161)]
    for ix,(x,l,w,h) in enumerate(spans):
        armor(x,0,0,l,w,h,16,pick([1,1,2]))
        count = 7 if hero else 5
        for j in range(count):
            dx = l/count
            u = x-l*.5+dx*(.5+j)
            armor(u,0,0,dx-1.7,w+5,h+4,17,pick([2,2,3,3,4]))
            for s in (-1,1):
                box(u,s*(w/2+3),0,dx-3,4,h*.32,1)
                for k in (-1,1):
                    box(u,s*(w/2+5),k*h*.145,dx-3,2,4,pick([2,3,4]))
                if j%2==0:
                    for a in range(9 if hero else 5):
                        if rng.random()<.72:
                            box(u-dx*.4+a*dx*(.09 if hero else .17),s*(w/2+5.1),3,
                                .85 if hero else 1.7,.4,.55 if hero else 1, pick([7,7,8]))
        for s in (-1,1):
            if ix in (0,3,4):
                armor(x-l*.28,0,0,5,w+7,h+6,17,6)
            if hero:
                # Segmented top and keel panels; recesses, fixings, edges, conduits.
                for j in range(12):
                    for k in range(10):
                        a,b = l/12,(w-35)/10
                        u,v = x-l/2+a*(j+.5), b*(k-4.5)
                        z = h*.5+2
                        t = rand(.22,.85)
                        box(u,v,s*(z+t*.43),a-.22,b-.22,t,pick([1,2,2,3,3,3,4]))
                        if rng.random()<.38:
                            box(u,v,s*(z+t),a*.69,b*.72,.16,pick([1,2,3,4]))
                        if s==1 and ix<=1:
                            for f in (-1,1):
                                for q in (-1,1):
                                    box(u+f*(a/2-.53),v+q*(b/2-.5),z+t*.94,.24,.24,.13,1)
                            if rng.random()<.4:
                                for p in range(7):
                                    box(u+a*.043*(p-3),v,z+t+.14,.32,b*.43,.18,0)
                for j in range(110):
                    u = rand(x-l*.46,x+l*.46)
                    box(u,s*(w*.5+6),rand(-h*.29,h*.29),rand(.6,9),rand(1,4),rand(.5,4),pick([1,2,3,4]))
                for z in (-1,1):
                    for k in range(4):
                        beam((x-l*.49,s*(w*.5+4),z*(h*.21+1.3*k)),
                             (x+l*.49,s*(w*.5+4),z*(h*.21+1.3*k)),.56,pick([2,4]),8)
    for s in (-1,1):
        # Exposed structural bays and paired heat exchangers.
        for x,l in ((25,57),(211,47),(570,70)):
            for k in range(6):
                a = x-l/2+k*l/6
                beam((a,s*57,-31),(a+l/6,s*57,31),2,4)
                beam((a,s*57,31),(a+l/6,s*57,-31),2,2)
        armor(329,s*111,4,287,46,69,9,2,.65)
        armor(432,s*114,4,112,58,86,9,3)
        for k in range(16):
            box(226+k*9,s*125,0,3,51,81,1 if k%4 else 3)
        for k in range(12):
            box(75+k*9,s*54,65,4,25,33,2)
        for x in [-362,124,296]:
            box(x,s*55,64,65,11,12,2)
            for i in range(13):
                box(x-29+i*4.7,s*61,64,1.1,.5,.72,7)
        for z in (-1,1):
            for y in (s*27,s*80):
                a = (522,y,z*34)
                beam(a,(585,y,z*34),25,1,12)
                beam((575,y,z*34),(594,y,z*34),22,3,12)
                beam((593,y,z*34),(595,y,z*34),19,0,12)
                for q,(radius,mat) in enumerate([(16,2),(13,9),(11.5,0),(8,9),(4,8)]):
                    beam((595+q,y,z*34),(596+q,y,z*34),radius,mat,20)
                for q in range(12):
                    ang=tau*q/12
                    box(581,y+22*cos(ang),z*34+22*sin(ang),23,3,3,1)
        for cx,l,w,h in spans:
            for q in range(6):
                x=cx+(q-2.5)*l/7
                z=-h*.5-2
                armor(x,s*22,z,l/7-.9,39,6,2,pick([1,2,3]))
                if not hero:
                    armor(x,s*26,-z,l/7-1,29,rand(5,17),2,pick([1,2,3,4]))
                for k in range(3):
                    box(x+(k-1)*l/29,s*26,z-4,l/39,22,2.7,1)
                for a in range(4):
                    box(x+a*2,s*(w*.5+5),-5,1.2,2,.74,pick([7,7,1]))
            for k in range(3):
                box(cx,s*(9+k*2),-h*.5-6,l,1.6,3,3)
        if variant in (1,3):
            armor(170,s*109,7,260,39,58,9,1,.69)
            for k in range(14):
                box(109+k*7,s*138,7,2,57,39,2)
    # Tiered observation island, antenna booms and navigation lights.
    for j in range(3):
        armor(315+j*13,0,78+17*j,141-j*28,102-j*15,23,6,2+j%2)
        for s in (-1,1):
            for k in range(16):
                box(315+j*13+(k-7.5)*3.9,s*(51.3-j*7.5),79+17*j,1.4,1,.8,7)
    for k in range(7):
        x,y,z = 325+rand(-18,28),rand(-30,30),rand(126,163)
        box(x,y,(z+119)/2,1.7,1.5,z-119,3)
        box(x,y,z,1.5,1.5,1.4,10)
    if hero:
        for s in (-1,1):
            for x0,length in [(-430,115),(-211,138)]:
                y = s*43
                armor(x0,y,60,length,26,13,3,1)
                for j in range(28):
                    x = x0+(j-13.5)*length/29
                    box(x,y,68,1.4,23,21,2)
                    box(x,y,78.6,1.55,23,.7,4)
                    for i in range(5):
                        box(x+.72,y+(i-2)*4,68,.28,1,18,3)
                for k in range(4):
                    beam((x0-length*.54,y+s*(14+k*1.4),56),
                         (x0+length*.54,y+s*(14+k*1.4),56),.59,3,8)
                for i in range(10):
                    box(x0+(i-4.5)*length/10,y+s*16,56,.7,7.2,1.8,2)
                for i in range(15):
                    x=x0+(i-7)*length/15
                    box(x,s*29.8,60,length/15-.17,1.5,10.3,pick([1,2,2,3]))
                    box(x,s*29,60,length/15-1.4,.25,6.7,0)
                    for k in range(7):
                        box(x,s*28.75,60+(k-3)*.86,length/15-1.75,.55,.44,2)
                    if i%3==0:
                        box(x,s*29,64.5,2,.34,.26,7)
                    for q in (-1,1):
                        box(x+q*(length/30-.46),s*29,64.35,.23,.34,.23,4)
                for i in range(2):
                    box(x0,s*28.8,56+i*.65,length,.57,.48,3)
            for x0,l in ((-403,179),(-208,156)):
                box(x0,21*s,55.4,l,4,2.7,1)
                for k in range(3):
                    beam((x0-l*.5,s*(19.65+k*1.36),57),(x0+l*.5,s*(19.65+k*1.36),57),.52,4,10)
                for j in range(19):
                    x=x0-l*.46+l*j/20
                    box(x,21*s,57,.76,5.5,1.7,2)
                    box(x,17*s,56.15,2,1.3,.42,6)
                    if j%4==0:
                        box(x,18*s,57.35,.56,.4,.39,8)
            for j in range(26):
                x=-480+j*6
                box(x,s*9,56,3.8,.54,.27,5)
                box(x,s*11,56,5.95,.86,.27,6)
            for j in range(90):
                x,y = rand(-494,-310),s*rand(23,56)
                box(x,y,56,rand(1,7),rand(.7,3),rand(.6,3),pick([1,2,3,4]))
        for j in range(28):
            x = -492+6.64*j
            box(x,0,56,6.2,9,.5,1)
            box(x,0,56.4,6,7.5,.4,2)
            for k in range(8):
                box(x, (k-3.5)*.8,56.63,4.8,.32,.18,0)
    # Subdivide the sunlit armour shoulders and bridge flats on all four classes.
    for s in (-1,1):
        for x,l,w,h in spans:
            for j in range(14):
                u=x-l/2+(j+.5)*l/14
                for t in (-1,1):
                    v=s*(w*.5+3)
                    box(u,v,t*h*.24,l/14-.65,rand(1.8,5),h*.122,pick([1,2,2,2,3,4]))
                    if j%3==1:
                        box(u,v+s*2.6,t*h*.24,l/14*.76,1.2,h*.093,1)
                if j%2:
                    for k in range(6):
                        box(u+(k-2.5)*l/110,s*(w*.5+5.2),-9,l/187,1.2,.64,pick([7,7,1,1]))
                if not hero:
                    box(u,s*(w*.5-23),h*.5+2,l/14-.6,13,rand(2,6),pick([1,2,3,3]))
            for i in range(2):
                box(x,s*(w*.5+4),h*(.175+.15*i),l,.88,1.1,3)
        for k in range(14):
            box(-562+k*17,s*88,0,11,4,rand(21,53),pick([1,2,3]))
    if variant==1:
        for x,l,w,h in spans:
            for side in (-1,1):
                for i in range(115):
                    u=x+rand(-.49,.49)*l
                    z=rand(-.30,.30)*h
                    box(u,side*(w/2+5),z,rand(.55,8),rand(1.5,5),rand(.7,3),pick([1,1,2,3,4]))
                for n in range(3):
                    box(x,side*(w/2+6),h*.28+2*n,l,.96,1,pick([2,3]))
                for k in range(31):
                    if rng.random()>.38:
                        box(x+l*(k-15)/33,side*(w/2+7.6),h*.20,1.05,1,.52,7)
        for s in (-1,1):
            for i in range(45):
                x=44+i*5.5
                box(x,s*128,3,5,rand(3,8),rand(15,32),pick([1,1,2,3]))
                box(x,s*132,4,2,2,.87,pick([1,7,7,2]))
            for j in range(9):
                x=383+12.1*j
                for k in range(6):
                    z=-25+11*k
                    box(x,s*143.5,z,11.7,rand(1.6,3.2),10.6,pick([1,2,2,3,3,4]))
                    if (k+j)%3==1:
                        box(x,s*145,z,9.9,1.1,8,1)
                        for u in range(7):
                            box(x,s*145.6,z-3+u,9,.5,.38,3)
                box(x,s*146,-8,11.75,1.2,4.6,1)
                for u in range(5):
                    box(x+u*2-4,s*146.7,-8.5,1,.4,.54,pick([1,7,7]))
            for j in range(3):
                box(431,s*146,14+j*1.7,111,2,1.2,3)
            box(409,s*147,25,3,1.9,12,6)
    return g.mesh('Yard / '+str(variant)+(' • HD' if hero else ''),fine if hero or variant==1 else mats)

PITCH=1040
def observatory():
    # External service gallery beside the superstructure. All dimensions in metres.
    g=Geo()
    box,beam=g.box,g.beam
    rand=random.Random(86)
    for i in range(20):
        x=229+i*8.3
        g.armor(x,69,79,8.18,50,6.3,1.2,rand.choice([1,2,2,3]))
        for j in range(7):
            y=48+j*6.9
            box(x,y,82.24,8.12,6.77,.32,rand.choice([1,2,2,3,4]))
            for s in (-1,1):
                box(x+s*3.72,y,82.46,.13,5.9,.13,1)
                for t in (-1,1):
                    box(x+s*3.55,y+2.9*t,82.53,.25,.25,.16,4)
        for y in (64,76,78):
            box(x,y,82.44,8.3,.26,.08,5 if y==76 else 6)
        for j in range(12):
            box(x-3.78+j*.68,85,82.5,.43,4,.21,1)
            for sign in (-1,1):
                box(x-3.78+j*.68,85+sign*1.63,82.62,.13,.13,.06,3)
        box(x,92,82.42,7.9,.8,.35,1)
        if i%2==0:
            box(x,92,82.71,1.2,.23,.12,7)
        if i%4==0:
            for k in range(9):
                box(x,67+k*.59,82.48,1.2,.28,.09,5)
    for i in range(36):
        x=236+i*4.2
        h=rand.uniform(4,12)
        g.armor(x,52,82+h/2,4,8,h,.65,rand.choice([1,2,3]))
        for k in range(3):
            box(x,56,83+k,3.9,.83,.51,2)
        if i%3==0:
            box(x,56.2,85,2.5,.75,.25,7)
    for i in range(10):
        x=229+i*15.8
        box(x,61,82.75,.66,4.6,1.3,1)
        for k in range(5):
            beam((x,59+k*.92,83.58),(x+15.8,59+k*.92,83.58),.42,3,12)
    for j in range(3):
        a=62+j*47
        for y in (58,89):
            box(a,y,73,42,3,3,1)
            box(a,y,99,42,2,2,4)
            for i in range(5):
                x=a-20+i*10
                box(x,y,86,1.5,2,26,2)
                if i!=4:
                    beam((x,y,74),(x+10,y,98),1.1,3)
                    beam((x+10,y,74),(x,y,98),.9,2)
        for k in range(12):
            box(a-18+k*3.3,74,85,1,29,25,1)
        for z in (76,77,78,94):
            beam((a-20,91,z),(a+20,91,z),.41,3,10)
        for i in range(13):
            box(a-18+i*3,91,96,.95,.28,.33,7)
    for k in range(6):
        x=234+k*29
        for y in (90,94):
            box(x,y,83.7,.18,.18,2.8,4)
            box(x,y,85.2,.19,.19,.15,8)
    for i in range(13):
        x=251+i*5.6
        box(x,81,86,.28,.32,7.4,2)
        box(x,81,89.5,.56,.58,.58,2)
        box(x,81,83,.93,.83,1.4,1)
        box(x,81,84,.48,.47,.6,6)
        if i<12:
            beam((x,81,83),(x+5.6,81,89.5),.23,2,8)
            beam((x,81,89.5),(x+5.6,81,83),.19,1,8)
    for z in (84,86,89.5):
        box(284.6,81,z,67.4,.29,.3,2)
    for j in range(7):
        z=87.7+j*.32
        beam((250,80.51,z),(319,80.51,z),.15,rand.choice([1,2,3]),10)
    for j in range(32):
        x=250+2.17*j
        box(x,80.46,88.64,.19,.56,2.53,2)
        box(x,80.2,89.48,.12,.13,.31,6)
        box(x,80.2,87.79,.13,.12,.11,4)
    for j in range(17):
        x=253.2+j*4.06
        g.armor(x,80.4,84.45,4.02,1.1,4.12,.28,rand.choice([1,2,3]))
        box(x,79.82,84.38,3.71,.14,3.62,1)
        for k in range(17):
            box(x,79.68,82.83+k*.182,3.54,.28,.097,rand.choice([2,3]))
        for sign in (-1,1):
            box(x+sign*1.79,79.63,84.36,.13,.33,3.52,2)
            for k in range(6):
                box(x+sign*1.79,79.44,82.9+k*.58,.094,.08,.09,4)
        if j%3==0:
            box(x,79.79,86.29,1.1,.25,.097,7)
    box(317.6,80.62,86.48,2.3,2.45,8.1,1)
    for s in (-1,1):
        for k in range(4):
            beam((317.6+(k-1.5)*.32,80.62+s*1.47,82.8),
                 (317.6+(k-1.5)*.32,80.62+s*1.47,90.5),.14,3,10)
    for i in range(8):
        box(319.1,80.62,83+i*.95,.51,2.2,.76,2)
        box(319.4,80.62,83+i*.95,.1,1.5,.35,1)
        if i in [3,6]:
            box(319.5,80.62,83+i*.95,.09,.79,.09,7)
    for k in range(13):
        box(317.6,80.62,82.8+k*.63,2.59,2.72,.22,2 if k!=10 else 6)
    for j in range(34):
        x=259+j*3.84
        box(x,88,82.46,3.7,.6,.17,6)
        box(x,89,82.56,1.15,.22,.19,5)
        box(x,90.1,82.65,3.8,1.52,.43,2)
        for k in range(6):
            box(x+.51*(k-2.5),90.1,82.91,.2,.99,.11,1)
    for q in range(8):
        x=307+q*5.9
        for i in range(7):
            beam((x,74+i*.61,82.69),(x+.32,74+i*.61,82.69),.33,2,12)
        for k in range(6):
            box(x+.46*k,72.7,82.48,.26,.65,.11,6)
    for j in range(7):
        y=74+j*.61
        beam((236,y,82.69),(363,y,82.69),.26,3,10)
    for j in range(18):
        box(237+7.3*j,76,82.86,.42,4.8,.49,1)
    # Raised, plated identification panels, machine lettering and warning stripes.
    for i in range(12):
        x=264+i*9.6
        box(x,52.2,98,9.48,2,18,rand.choice([1,2,2,3]))
        box(x,53.3,104,9.48,.5,.76,6)
        for z in (92,101):
            for y in range(12):
                box(x-4+y*.71,53.35,z,.24,.3,.36,4)
    me=g.mesh('量子号 • 外部作业廊',fine)
    o=obj(flag,'量子号  /  星侧作业廊',me)
    bevel=o.modifiers.new('Panel radius','BEVEL')
    bevel.width=.043
    bevel.segments=2
    for name,x,h in [('Q   /   01',317,9),('QUANTUM    |    01',281,2.2),('NORTH   •   03',349,2.1)]:
        font=B.data.curves.new('Hull stencil','FONT')
        font.body=name
        font.align_x='CENTER'
        font.align_y='CENTER'
        font.size=h
        font.extrude=.012
        font.materials.append(fine[5])
        o=obj(flag,name,font,(x,53.6,97.2))
        o.rotation_euler=(pi/2,0,pi)

def build_fleet():
    templates=[]
    for i,n in enumerate(['Atlas','Meridian','Kepler','Vanguard']):
        c=B.data.collections.new(n)
        obj(c,n,ship(i))
        templates.append(c)
    for y in range(100):
        for z in range(20):
            loc=(0,PITCH*y,PITCH*z)
            if y==z==0:
                o=obj(flag,'量子号  /  QUANTUM',ship(0,True),loc)
                mod=o.modifiers.new('Milled edges','BEVEL')
                mod.width=.078
                mod.segments=2
                mod.limit_method='ANGLE'
                mod.use_clamp_overlap=False
                mod.harden_normals=True
                observatory()
            else:
                k=(y+3*z)%4
                name='云号' if (y,z)==(1,0) else '青铜时代号' if (y,z)==(0,1) else '联合舰队'
                o=obj(fleet,'%02d • %03d  %s'%(z+1,y+1,name),None,loc)
                o.instance_type='COLLECTION'
                o.instance_collection=templates[k]
                o.empty_display_size=6
                o.scale=[(1,1,1),(.83,.83,.83),(.73,.82,.82),(.91,.87,.87)][k]

def reference_scene(drop):
    ref=B.data.scenes.new('B  /  原著阵列 · 20 km')
    ref.unit_settings.system='METRIC'
    ref.world=S.world
    ref.render.engine='CYCLES'
    ref.cycles.samples=20
    ref.cycles.use_denoising=True
    ref.collection.children.link(flag)
    for o in env.objects:
        if o.type=='LIGHT':
            ref.collection.objects.link(o)
    line=B.data.collections.new('100 × 20  /  实距')
    for o in fleet.objects:
        q=o.copy()
        q.location=tuple(round(v/PITCH)*20000 for v in o.location)
        line.objects.link(q)
    ref.collection.children.link(line)
    p=drop.copy()
    p.animation_data_clear()
    p.location=(-1000000,990000,190000)
    p.rotation_euler=(0,0,0)
    ref.collection.objects.link(p)
    c=B.data.cameras.new('阵列全貌')
    c.lens=40
    c.clip_start=25
    c.clip_end=5500000
    cam=obj(ref.collection,'阵列全貌  /  1980 × 380 km',c,(-2530000,990000,190000))
    cam.rotation_euler=V((1,0,0)).to_track_quat('-Z','Y').to_euler()
    ref.camera=cam

def sun(name,direction,energy,color,width):
    l=B.data.lights.new(name,'SUN')
    l.energy,l.color,l.angle=energy,color,radians(width)
    o=obj(env,name,l,V(direction)*4000)
    o.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()

def cosmos():
    sky()
    jp=JOVE
    sun('Eclipse  /  grazing sunlight',SUN,19,(1,.898,.774),.22)
    sun('Jovian bounce',(-.66,-.8,.48),1.12,(1,.75,.58),63)
    B.ops.mesh.primitive_uv_sphere_add(segments=384,ring_count=192,radius=1)
    j=B.context.object
    S.collection.objects.unlink(j)
    env.objects.link(j)
    j.name='木星  /  Cassini  ·  PIA07782'
    j.location=jp*510000
    j.scale=(320000,320000,320000)
    j.rotation_euler=JROT.to_euler()
    j.visible_shadow=False
    for f in j.data.polygons:
        f.use_smooth=True
    m=material('Cloud belts  /  NASA · JPL · SSI',(1,.65,.35),0,.85)
    j.data.materials.append(m)
    t=m.node_tree
    p=t.nodes['Principled BSDF']
    p.inputs['Specular IOR Level'].default_value=0
    tx=t.nodes.new('ShaderNodeTexImage')
    tx.location=(-770,240)
    tx.image=B.data.images.load(str(ROOT/'PIA07782.jpg'))
    tx.image.pack()
    mix=t.nodes.new('ShaderNodeVectorMath')
    mix.operation='MULTIPLY'
    mix.location=(-390,250)
    mix.inputs[1].default_value=(.215,.13,.059)
    link(t,tx.outputs[0],mix.inputs[0])
    link(t,mix.outputs[0],p.inputs['Base Color'])
    f=t.nodes.new('ShaderNodeFresnel')
    f.inputs[0].default_value=1.063
    f.location=(-480,-180)
    def nd(typ,x,y):
        n=t.nodes.new('ShaderNode'+typ); n.location=(x,y);return n
    coord=nd('TexCoord',-1750,420)
    uv=coord.outputs['UV']
    for i,(scale,freq) in enumerate([(74,.0019),(247,.00055),(620,.00019)]):
        noise=nd('TexNoise',-1540+i*205,870)
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=5
        noise.inputs['Roughness'].default_value=.72
        noise.inputs['Distortion'].default_value=1.6
        link(t,uv,noise.inputs[0])
        wr=nd('VectorMath',-1540+i*204,405)
        wr.operation='MULTIPLY_ADD'
        wr.inputs[1].default_value=(freq,freq,0)
        wr.inputs[2].default_value=(0,0,0)
        link(t,noise.outputs['Color'],wr.inputs[0])
        plus=nd('VectorMath',-1530+i*204,180)
        plus.operation='ADD'
        link(t,uv,plus.inputs[0]);link(t,wr.outputs[0],plus.inputs[1])
        uv=plus.outputs[0]
    link(t,uv,tx.inputs[0])
    shade=nd('MixRGB',-317,-185)
    shade.blend_type='ADD'
    shade.inputs[2].default_value=(1.3,.69,.36,1)
    link(t,f.outputs[0],shade.inputs[0]);link(t,mix.outputs[0],shade.inputs[1])
    link(t,shade.outputs[0],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=.95
    g=Geo()
    rng=random.Random(1875)
    for i in range(48000):
        a,z=rng.uniform(0,tau),rng.uniform(-1,1)
        b=sqrt(1-z*z)
        d=V((b*cos(a),b*sin(a),z))
        if i>=24000:
            normal=V((.38,.128,.916)).normalized()
            d=(d-normal*d.dot(normal)+normal*rng.gauss(0,.064)).normalized()
        if d.dot(jp)>.79:
            continue
        r=rng.uniform(855000,926000)
        center=d*r
        size=r*(.000095+.00042*rng.random()**9)*(.62 if i>=24000 else 1)
        u=d.orthogonal().normalized()*size
        v=u.cross(d)
        k=len(g.v)
        g.v.extend([center-u,center-v,center+u,center+v,center-d*size,center+d*size])
        m=rng.choice([0,0,0,1,2])
        for q in range(4):
            g.face((k+q,k+(q+1)%4,k+4),m)
            g.face((k+(q+1)%4,k+q,k+5),m)
    stars=[material('F • Vega',(.64,.78,1),power=1.2),material('K • Arcturus',(1,.8,.55),power=.8),
           material('B • Rigel',(.71,.85,1),power=2.6)]
    o=obj(env,'恒星球  /  Parallax',g.mesh('Stellar octahedra',stars))
    o.visible_shadow=False
    o.display_type='WIRE'

def droplet():
    # Revolve a C1 profile with one vertex at each pole. Head has a vertical tangent.
    g=Geo()
    profile=[]
    for controls in [[(-1.54,0),(-.88,.068),(.17,.55),(.892,.55)],
                     [(.892,.55),(1.244,.55),(1.54,.333),(1.54,0)]]:
        for i in range(160):
            t=i/160
            a=1-t
            profile.append(sum((V(p)*s for p,s in zip(controls,(a**3,3*t*a*a,3*t*t*a,t**3))),V((0,0))))
    n=384
    g.v.append((-1.54,0,0))
    for x,r in profile[1:]:
        k=len(g.v)
        for j in range(n):
            a=tau*j/n
            g.v.append((x,r*cos(a),r*sin(a)))
            u,v=k+j,k+(j+1)%n
            g.face((0,v,u) if k==1 else (u-n,v-n,v,u),0)
    for j in range(n):
        g.face((k+j,k+(j+1)%n,len(g.v)),0)
    g.v.append((1.54,0,0))
    mirror=material('Strong interaction  /  Ag ∞',(.935,.969,1),1,0)
    drop=obj(probe,'水滴  /  Specular  ·  2.800 : 1',g.mesh('Seamless lathe', [mirror]))
    drop.scale=(3.5/3.08,)*3
    for f in drop.data.polygons:
        f.use_smooth=True
    ion=material('Ionisation  /  460 nm',(.021,.235,1),power=1)
    B.ops.mesh.primitive_torus_add(major_radius=.099,minor_radius=.0028,major_segments=256,minor_segments=16)
    ring=B.context.object
    S.collection.objects.unlink(ring)
    probe.objects.link(ring)
    ring.name='电离环  /  ON @ 04'
    ring.data.materials.append(ion)
    ring.parent=drop
    ring.location=(-1.539,0,0)
    ring.rotation_euler.y=pi/2
    inp=ion.node_tree.nodes.get('Emission').inputs['Strength']
    for i,e in ((1,0),(2,0),(3,0),(4,320)):
        inp.default_value=e
        inp.keyframe_insert('default_value',frame=i)
        ring.scale=(1,1,1) if i==4 else (.0001,.0001,.0001)
        ring.keyframe_insert('scale',frame=i)
    return drop

def setup_cameras(drop):
    def shot(i,title,location,aim,mm,point,roll=0,aperture=0):
        data=B.data.cameras.new(title)
        cam=obj(cams,title,data,location)
        data.lens=mm
        data.sensor_width=36
        data.clip_start=.025
        data.clip_end=1100000
        data.display_size=.3
        data.passepartout_alpha=1
        q=(V(aim)-V(location)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(roll))
        cam.rotation_euler=q.to_euler()
        drop.location=point
        drop.keyframe_insert('location',frame=i)
        if aperture:
            data.dof.use_dof=True
            data.dof.focus_distance=(V(point)-V(location)).length
            data.dof.aperture_fstop=aperture
        marker=S.timeline_markers.new(title,frame=i)
        marker.camera=cam
        return cam
    pos=V((-34200,-12500,36700))
    cam=shot(1,'01  /  阵列与点',pos,(0,76500,8100),77,pos,-6)
    drop.location=pos+cam.rotation_euler.to_quaternion()@V((-.122,-.006,-1))*250
    drop.keyframe_insert('location',frame=1)
    shot(2,'02  /  量子号',(332,66,87.4),(251,243,103),24,(293,132,103),-9)
    p=V((-3320,2380,8760))
    shot(3,'03  /  银河的映像',p+V((-.94,5.89,1.48)),p+V((.09,0,0)),50,p,-19,4.5)
    p=V((-11240,-2650,8440))
    shot(4,'04  /  初始环',p+V((-3.85,-4.14,-.68)),p+V((.12,0,.13)),48,p,13,4.8)
    for i,yaw in enumerate([0,30,0,0],1):
        drop.rotation_euler.z=radians(yaw)
        drop.keyframe_insert('rotation_euler',frame=i)
    S.camera=cam
    S.frame_set(3)

def fx():
    t=B.data.node_groups.new('Optics  /  Halation','CompositorNodeTree')
    S.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=t.nodes.new('CompositorNodeRLayers')
    a.location=(-400,0)
    b=t.nodes.new('CompositorNodeGlare')
    b.inputs['Type'].default_value='Fog Glow'
    b.inputs['Quality'].default_value='High'
    b.inputs['Threshold'].default_value=1.4
    b.inputs['Size'].default_value=.33
    b.inputs['Strength'].default_value=.72
    out=t.nodes.new('NodeGroupOutput')
    out.location=(660,0)
    streak=t.nodes.new('CompositorNodeGlare')
    streak.location=(320,0)
    streak.inputs['Type'].default_value='Streaks'
    streak.inputs['Quality'].default_value='High'
    streak.inputs['Threshold'].default_value=12
    streak.inputs['Strength'].default_value=.009
    streak.inputs['Streaks'].default_value=2
    streak.inputs['Fade'].default_value=.93
    streak.inputs['Iterations'].default_value=4
    streak.inputs['Color Modulation'].default_value=.06
    link(t,a.outputs[0],b.inputs[0])
    link(t,b.outputs[0],streak.inputs[0])
    link(t,streak.outputs[0],out.inputs[0])

def make():
    build_fleet()
    cosmos()
    drop=droplet()
    setup_cameras(drop)
    fx()
    if not preview:
        reference_scene(drop)
        code=B.data.texts.new('build_v2.py')
        code.from_string(Path(__file__).read_text(encoding='utf-8'))
        code.use_fake_user=True
    B.ops.object.select_all(action='DESELECT')
    B.context.view_layer.objects.active=None
    for screen in B.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active
                sp.clip_start=.02
                sp.clip_end=5500000
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_distance=5.5
                sp.region_3d.view_location=drop.location
                sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL'
    S.render.filepath='//frames/Contact_'
    if not preview:
        B.context.preferences.filepaths.save_version=0
        B.ops.wm.save_as_mainfile(filepath=str(ROOT/'水滴_阵列与点_V2.blend'),compress=True)
    for i in args[1:]:
        S.frame_set(int(i))
        S.render.filepath=str(ROOT/('checks' if preview else 'frames')/('Contact_0'+i+'.png'))
        print('SHOT',i,S.camera.name,flush=True)
        B.ops.render.render(write_still=True)

make()
