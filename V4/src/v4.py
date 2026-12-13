"""Blender 5.2 | run -b -P V4/src/v4.py -- preview 1 2 3 4"""
from pathlib import Path
from mathutils import Euler
from math import acos
src=Path(__file__).resolve().parent
exec(compile((src/'v3.py').read_text(encoding='utf8').split('\nflagship()\n')[0],str(src/'v3.py'),'exec'))
S.name='04   /   掠日 · 0.50 s'
S.render.filepath='//frames/Eclipse_'
S.view_settings.look='AgX - Medium High Contrast'
S.cycles.samples=6 if preview else 32
S.cycles.adaptive_min_samples=8
S.cycles.max_bounces=4
S.cycles.sample_clamp_indirect=65
S.cycles.filter_width=1.28
S.frame_start=1
S.frame_end=4
frozen=collection('06  /  冻结瞬间 · 0.50 s')
pilothouse=collection('07  /  舰桥观察廊')
D=V((-1940,-1400,504))
U=V((.96,.26,.075)).normalized()
up=V((-.28,.36,.91))
up=(up-U*up.dot(U)).normalized()
axis=U*cos(radians(20))+up*sin(radians(20))
K=D-U*3490
A=K+axis*4430
B0=K+axis*1820
eye=V((474,-641,695))
eye2=V((3850,-12200,2310))
JOVE=V((-.937,.276,-.242)).normalized()
jc=JOVE*510000
centre=(jc-eye2).normalized()
v=V((-.58,.814,-.003)).normalized()
perp=(v-centre*v.dot(centre)).normalized()
theta=acos((1-(320000/(jc-eye2).length)**2)**.5)+.0018
SUN=(centre*cos(theta)+perp*sin(theta)).normalized()
sunpos=eye2+SUN*1170000
JROT=V((-.21,.35,.91)).to_track_quat('Z','Y') @ Quaternion((0,0,1),radians(104))
web.update(jupiter=list(jc),sun=list(sunpos),jrot=[JROT.x,JROT.y,JROT.z,JROT.w],
           groups=[],sparks=[],dust=[],paths=[],points=[],direction=list(U),focus=[list(D),[0,0,0],list(B0),[-1070,0,0]])
for i,m in enumerate(fine[:6]):
    t=m.node_tree;p=t.nodes['Principled BSDF']
    p.inputs['Metallic'].default_value=.55+i*.04
    p.inputs['Roughness'].default_value=[.54,.47,.43,.36,.32,.28][i]
    nx=t.nodes.new('ShaderNodeTexNoise');nx.location=(-750,-390)
    nx.inputs['Scale'].default_value=1.83
    nx.inputs['Detail'].default_value=6
    link(t,t.nodes['Texture Coordinate'].outputs['Object'],nx.inputs[0])
    mrg=t.nodes.new('ShaderNodeMapRange');mrg.location=(-508,-522)
    mrg.inputs[3].default_value=.46-.036*i
    mrg.inputs[4].default_value=.75-.061*i
    link(t,nx.outputs[0],mrg.inputs[0]);link(t,mrg.outputs[0],p.inputs['Roughness'])

tones=[
 ('Oxide',(.34,.011,.002),.78),('Cooling',(.97,.034,.001),3.4),
 ('Lava',(1,.148,.008),7),('White heat',(1,.48,.083),22),('Metal spray',(1,.84,.57),54),
 ('Cold trace',(.44,.74,1),3.7),('Red return',(1,.055,.007),4.1),
 ('Pilot',(.67,.87,1),1.9),('Ice cyan',(.05,.39,.90),1.28),('Pinhole',(.78,.94,1),16)]
for name,c,e in tones:fine.append(material(name,c,power=e))
web['colours']=[[r*k,g*k,b*k] for _,(r,g,b),k in tones]
rand=random.Random(4585)
R=rand.uniform
def group(parts,name,loc,rot=Quaternion(),size=1,col=frozen,bevel=0):
    key='g'+str(len(web['groups']))
    parts.export(key)
    o=obj(col,name,parts.mesh(name,fine),loc)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
    o.scale=(size,)*3
    web['groups'].append([key,list(loc),[rot.x,rot.y,rot.z,rot.w],size,parts.precision])
    if bevel:
        b=o.modifiers.new('Chamfer','BEVEL');b.width=bevel;b.segments=1
    return o

def point(name,at,r,m,export=True):
    B.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=at)
    o=B.context.object;S.collection.objects.unlink(o);frozen.objects.link(o)
    o.name=name;o.data.materials.append(fine[m]);o.visible_shadow=False
    if export:web['points'].append([list(at),r,m])
    return o

def ruined(n,c,q):
    # Split hulls are closed, individually posed solids, including their cut faces.
    hot=n==1
    for s in (-1,1):
        g=Parts()
        a,x=g.armor,g.box
        a(291*s,0,0,573,166,132,25,1,.94)
        for j in range(9):
            u=(32+j*60)*s
            w=(201+27*sin(j*1.4))*(.8 if j>6 and s<0 else 1)
            a(u,0,0,57,w,159,28,rand.choice([1,2,3,4]),.88)
            for y in (-1,1):
                x(u,y*(w/2+1),2,53,6,27,0)
                for h in range(6):x(u-20+h*8,y*(w/2+5),4,3.6,2,2,rand.choice([7,7,2,8]))
                for k in range(6):
                    x(u+R(-22,22),y*w*.25,82,R(4,21),R(5,35),R(2,24),rand.choice([1,2,3]))
        if s>0:
            for y in [-80,0,80]:
                g.beam((486,y,0),(620,y,0),48,1,12)
                g.beam((620,y,0),(623,y,0),35,0,12)
                g.beam((623,y,0),(625,y,0),20,9,12)
            for j in range(4):a(271+j*11,0,80+j*19,157-j*19,103-j*11,23,6,2)
        else:
            a(-541,0,10,171,178,104,22,3,.66)
            for y in (-1,1):a(-362,97*y,0,340,56,91,17,2,.53)
        # Successive irregular layers of hot cut armour, blackened structural ribs and spall.
        a(-2*s,0,0,12,194,155,25,16 if hot else 15)
        for j in range(240):
            y,z=R(-98,98),R(-78,78)
            if abs(y)+abs(z)>158:continue
            h=rand.choice([17,18,19,16,17,1,0]) if hot else rand.choice([15,16,15,0,1])
            x(-s*R(8,22),y,z,R(6,38),R(3,21),R(2,16),h)
        for j in range(120):
            t=tau*j/120;y=102*cos(t);z=82*sin(t)
            l=R(15,96)
            g.beam((s*R(12,61),y,z),(-s*l,y*R(1,1.34),z*R(1,1.23)),R(.9,5.6),
                   rand.choice([0,1,1,2,16,18 if hot else 15]))
        for j in range(64):
            t=tau*j/64
            x(s*R(1,25),107*cos(t),85*sin(t),R(10,56),R(4,11),R(5,15),rand.choice([16,17,18] if hot else [15,15,16]))
        gap=67 if hot else 116
        pos=c+q@V((s*gap,s*(17 if hot else 54),s*(16 if hot else -49)))
        group(g,('Ⅱ / 炽白断面' if hot else 'Ⅰ / 余烬')+(' · 后段' if s>0 else ' · 前段'),
              pos,q@Euler((s*.11,s*.081,s*.048)).to_quaternion(),bevel=.8)
    g=Parts()
    ortho=axis.orthogonal().normalized()
    up=axis.cross(ortho)
    for k in range(1700 if hot else 880):
        t=R(0,tau)
        distance=R(0,1)**2.4
        sign=-1 if rand.random()>.25 else 1
        d=(-axis if sign<0 else axis)
        spread=R(0,1)**1.7*(90+distance*(239 if hot else 499))
        if k%5==0:spread*=2
        length=distance*(1140 if hot else 820)*R(.39,1)
        off=(ortho*cos(t)+up*sin(t))*spread+d*length
        start=c+off
        vel=(off+d*96).normalized()
        m=rand.choice([16,17,18,19,19,19,18]) if hot else rand.choice([15,15,16,16,17,22,2])
        r=R(.39,1.85)*(1.36-distance*.91)
        if k%15==0:r*=1.5
        ln=R(2,19)*(1+distance*1.6)
        g.beam(off,off+vel*ln,r,m)
        web['sparks'].append([n,*(round(v,2) for v in off),*(round(v*ln,2) for v in vel),round(r,2),m])
    obj(frozen,'断舰 %d / 高温金属滴束'%(n+1),g.mesh('Spray',fine),c)
    debris=Parts()
    for j in range(194):
        d=V((R(-1,1),R(-1,1),R(-1,1))).normalized()*R(101,740)
        r=R(1,11)
        debris.beam(d,d+V((R(-r,r),R(-r,r),R(-r,r)))*3,r,rand.choice([0,1,2,2,3,4,15]))
    group(debris,'断舰 %d / 游离碎甲'%(n+1),c)
    light=B.data.lights.new('热辐射','POINT')
    light.color=(1,.123,.012);light.energy=1370000 if hot else 230000;light.shadow_soft_size=58
    obj(frozen,'局部熔光',light,c)

def filament(name,start,end,index,r0,r1,fade=False):
    g=Geo()
    web['paths'].append([list(start),list(end),index,r0,r1,fade])
    d=(end-start).normalized()
    u=d.orthogonal().normalized();w=d.cross(u)
    for j in range(48):
        def cap(i):
            t=i/48
            c=start.lerp(end,t);r=r0+(r1-r0)*t
            if min(r0,r1)<.01 and max(r0,r1)>1:
                k=1-t if r1<r0 else t
                r=min(r0,r1)+max(r0,r1)*min(1,k*6)
                if index==21:r*=.59
            if fade:r*=.12+.88*t
            return [c+(cos(tau*k/8)*u+sin(tau*k/8)*w)*r for k in range(8)]
        g.tube(cap(j),cap(j+1),index)
    o=obj(frozen,name,g.mesh(name,fine))
    o.visible_shadow=False

def encounter():
    ruined(0,A,Euler((.29,-.24,-.98)).to_quaternion())
    ruined(1,B0,Euler((-.34,.39,.34)).to_quaternion())
    filament('银蓝流迹 · Ⅰ',A+axis*1190,K,20,2.5,2.28,True)
    filament('银蓝流迹 · Ⅱ',K,D-U*1.916,20,2.28,.002)
    attitude=U.to_track_quat('X','Z')
    drop=mercury()
    drop.location=D;drop.rotation_mode='QUATERNION';drop.rotation_quaternion=attitude
    web['attitude']=[attitude.x,attitude.y,attitude.z,attitude.w]
    # Delete V3 emission ring, wire shell and broad plume from the scene.
    for child in list(drop.children):B.data.objects.remove(child,do_unlink=True)
    m=drop.data.materials[0]
    m.node_tree.nodes.get('Mix Shader').inputs[0].default_value=.067
    m.node_tree.nodes.get('Math').inputs[1].default_value=2.8
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Emission Color'].default_value=(.35,.77,1,1)
    point('尾端针芯',D-U*1.749,.006,24)
    filament('冷电离细丝',D-U*1.752,D-U*1.918,23,.0021,.00054)
    hit=D+attitude@V((1.638,.314,.167))
    # A staged VFX path meeting one point on the actual lathed surface.
    x0=(1.638/3.5*3.08)
    nearest=min((f.co for f in drop.data.vertices if f.co.y>0 and f.co.z>0),key=lambda p:abs(p.x-x0)+abs(p.z-.147))
    hit=D+attitude@(nearest*(3.5/3.08))
    origin=V((-808,-370,447))
    returning=hit+V((3570,3380,5520))
    filament('朱线 · 入射',origin,hit,21,2.28,.00096)
    filament('朱线 · 逸出',hit,returning,21,.001,2.54)
    point('无痕 · 镜面高光',hit,.007,19)
    point('微光',origin,5.4,17)
    # Distance-limited optical point spread: completely transparent at macro distances.
    star=point('远距光学星芒',D,12.8,24,False)
    star.visible_glossy=star.visible_diffuse=False
    mat=fine[24].copy()
    star.data.materials[0]=mat
    t=mat.node_tree
    mx=t.nodes.new('ShaderNodeMixShader')
    tr=t.nodes.new('ShaderNodeBsdfTransparent')
    depth=t.nodes.new('ShaderNodeCameraData')
    ramp=t.nodes.new('ShaderNodeMapRange')
    ramp.inputs[1].default_value=900;ramp.inputs[2].default_value=6400
    link(t,depth.outputs['View Distance'],ramp.inputs[0])
    link(t,ramp.outputs[0],mx.inputs[0])
    link(t,tr.outputs[0],mx.inputs[1]);link(t,t.nodes['Emission'].outputs[0],mx.inputs[2])
    link(t,mx.outputs[0],t.nodes['Material Output'].inputs[0])
    web.update(wrecks=[list(A),list(B0)],hit=list(hit),kink=list(K))
    return drop

def universe():
    cosmos()
    sol=material('Sun · photosphere',(1,.82,.55),power=1350)
    fine.append(sol)
    point('掠日 · 光球',sunpos,5160,len(fine)-1,False)
    moon=V((-.496,.867,.052)).normalized()*237000
    B.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=48,radius=3170,location=moon)
    o=B.context.object;S.collection.objects.unlink(o);env.objects.link(o)
    o.name='Europa · 冰月'
    o.data.materials.append(fine[2]);o.visible_shadow=False
    web['moon']=list(moon)
    for i in range(3):
        sk=Parts()
        sk.armor(0,0,0,74,23,18,6,3,.52)
        sk.armor(7,0,9,33,14,9,3,1,.7)
        for s in (-1,1):
            sk.armor(11,s*13,-2,43,11,11,4,2,.36)
            sk.box(34,s*13,-2,2,6,5,12)
            sk.box(-14,s*8,5,7,3,2,7)
        group(sk,'穿梭艇 0%d'%(i+1),[(-620,-550,-631),(-777,-735,-675),(129,-936,173)][i],
              Euler((.1*i,-.15,-.39*i)).to_quaternion())
    for j,c in enumerate([(953,-154,823),(-2050,-410,141),(1843,-688,240),(628,-670,692)]):
        point('航行标识 %d'%j,V(c),2.55,[10,8][j%2])
    shards=Geo()
    for centre,radius,count in [(D,17,108),(D,227,260),(eye,152,184),(B0,2250,410),(eye2,3600,195)]:
        for _ in range(count):
            p=centre+V((R(-1,1),R(-1,1),R(-1,1)))*radius
            r=radius*R(.00006,.00045)
            shards.beam(p,p+V((r,.55*r,r*.72)),r,rand.choice([1,2,3,4]))
            web['dust'].append([*p,r])
    obj(frozen,'近场 · 冰晶',shards.mesh('Ice',fine))

def bridge(q,mm):
    # Real, camera-independent window. Local optical axis is -Z.
    g=Parts();g.precision=1000;box=g.box
    depth=4.6;w=36/mm*depth/2;h=w*9/16
    for side in (-1,1):
        for layer in range(4):
            z=-depth+.18*layer
            box(0,side*h*(1.04-.006*layer),z,2.82*w,.44*h,.21,layer%2)
            box(side*w*1.018,0,z,.37*w,2.6*h,.23,layer%2)
        box(0,side*h*.831,-4.56,1.68*w,.056,.13,1)
        box(side*w*.84,0,-4.55,.064,1.71*h,.1,2)
        for other in (-1,1):
            g.beam((w*side*.612,h*other*.86,-4.54),(w*side*.865,h*other*.491,-4.54),.19,0,8)
            g.beam((w*side*.61,h*other*.83,-4.56),(w*side*.84,h*other*.49,-4.56),.036,3)
        for j in range(17):
            u=w*(j-8)*.095
            box(u,side*h*.817,-4.30,w*.083,.34,.39,1 if j%3 else 2)
            box(u,side*h*.79,-4.09,w*.071,.23,.058,0)
            if j%4==0:box(u,side*h*.786,-4.04,.16,.021,.021,23)
        for j in range(6):
            box(side*w*.88,(j-2.5)*.45,-4.28,.29,.4,.46,1)
            box(side*w*.88,(j-2.5)*.45,-4.03,.22,.31,.053,0)
    for j in range(5):
        box((j-2)*.92,-h*.816,-4.08,.87,.49,.22,1)
        for k in range(7):
            box((j-2)*.92+(k-3)*.105,-h*.779,-3.95,.068,.023,.023,23 if j!=1 else 15)
    o=group(g,'舰桥 · 观察窗',eye,q,1,pilothouse,.009)
    for i in range(5):
        o.data.materials[i]=material('Window / '+str(i),(.004+i*.004,.007+i*.005,.011+i*.009),.68,.57)

def cameras(drop):
    def frame(n,title,c,t,mm,r,ap=0):
        data=B.data.cameras.new(title)
        cam=obj(cams,title,data,c)
        data.lens=mm;data.clip_start=.016;data.clip_end=1650000;data.display_size=.23
        data.passepartout_alpha=1
        q=(V(t)-V(c)).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(r))
        cam.rotation_euler=q.to_euler()
        if ap:
            data.dof.use_dof=True;data.dof.focus_distance=(D-c).length
            data.dof.aperture_fstop=ap
        if n==1:bridge(q,mm)
        m=S.timeline_markers.new(title,frame=n);m.camera=cam
        S.camera=cam
        web['cams'].append([list(c),list(t),mm,r,list(D)])
    frame(1,'01 · 舰桥观察窗',eye,(-3320,-1920,1590),15,-2)
    frame(2,'02 · 日食',eye2,(-1260,-400,415),43,0)
    frame(3,'03 · 无痕',D+V((-1.30,5.97,1.98)),D+V((.09,0,0)),50,-18,3.8)
    frame(4,'04 · 折返',(-4100,5820,7620),(-1540,-1200,480),34,24)
    S.frame_set(3)

flagship()
guards()
universe()
drop=encounter()
cameras(drop)
fx()
fxnodes=S.compositing_node_group.nodes
gl=fxnodes.get('Glare')
gl.inputs['Threshold'].default_value=3.75
gl.inputs['Size'].default_value=.226
gl.inputs['Strength'].default_value=.235
gl=fxnodes.get('Glare.001')
gl.inputs['Threshold'].default_value=77
gl.inputs['Strength'].default_value=.004
gl.inputs['Fade'].default_value=.945
print('20° corner',K,'wrecks',A,B0,'sun',SUN,flush=True)
(SRC/'assets.json').write_text(json.dumps(web,separators=(',',':')),encoding='utf8')
B.ops.object.select_all(action='DESELECT')
B.context.view_layer.objects.active=None
for screen in B.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_start=.016;sp.clip_end=1650000;sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_location=D;sp.region_3d.view_distance=6
            sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
if not preview:
    for name in ('scene.py','v3.py','v4.py'):
        tx=B.data.texts.new(name);tx.from_string((SRC/name).read_text(encoding='utf8'));tx.use_fake_user=True
    B.context.preferences.filepaths.save_version=0
    B.ops.wm.save_as_mainfile(filepath=str(OUT/'水滴_阵列与点_V4.blend'),compress=True)
for i in args[1:]:
    S.frame_set(int(i))
    S.render.filepath=str((SRC/'checks' if preview else OUT/'frames')/('Eclipse_0'+i+'.png'))
    print('SHOT',i,S.camera.name,flush=True)
    B.ops.render.render(write_still=True)
