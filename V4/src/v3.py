"""Run in Blender 5.2: blender -b --factory-startup -P src/v3.py -- final 1 2 3 4"""
import base64, json, struct, zlib
from pathlib import Path
SRC=Path(__file__).resolve().parent
base=(SRC/'scene.py').read_text(encoding='utf8')
exec(compile(base.split('\ndef make():')[0],str(SRC/'scene.py'),'exec'))
OUT=SRC.parent
S.name='03   /   潮汐边界   ·   TIDAL LIMIT'
fleet.name='02   /   三层护航编队'
flag.name='03   /   天穹级 · 昆仑 K-01'
S.cycles.transmission_bounces=3
S.cycles.max_bounces=6
S.cycles.samples=5 if preview else 32
S.cycles.adaptive_min_samples=8
S.cycles.sample_clamp_indirect=90
S.render.resolution_percentage=40 if preview else 100
S.render.filepath='//frames/Tide_'
web={'ships':[],'cams':[]}
fine.extend([material('Helium / cold',(.037,.33,1),power=4.2),
             material('Helium / hot',(.25,.78,1),power=8),
             material('Dock / amber',(1,.42,.076),power=7.2),
             material('Chalk',(.71,.75,.74),.32,.57)])

class Parts(Geo):
    offset=0
    precision=10
    def __init__(self):
        super().__init__()
        self.packed=bytearray()
    def tube(self,a,b,m):
        if self.offset:
            a=[(x,y+self.offset,z) for x,y,z in a]
            b=[(x,y+self.offset,z) for x,y,z in b]
        super().tube(a,b,m)
        self.packed.extend(struct.pack('<BB',len(a),m))
        for pt in a+b:
            self.packed.extend(struct.pack('<hhh',*(round(v*self.precision) for v in pt)))
    def export(self,name):
        web[name]=base64.b64encode(zlib.compress(self.packed,9)).decode()
    def ring(self,x,y,z,r,w,depth,m,n=64):
        for i in range(n):
            a,b=tau*i/n,tau*(i+1)/n
            def end(t):
                return [(t,y+d*cos(u),z+d*sin(u)) for u,d in [(a,r-w),(a,r),(b,r),(b,r-w)]]
            self.tube(end(x-depth*.5),end(x+depth*.5),m)

def flagship():
    g=Parts()
    A,X,R=g.armor,g.box,g.beam
    rng=random.Random(9812)
    pick,U=rng.choice,rng.uniform
    A(-110,0,90,4200,560,428,98,0)
    A(-2050,0,38,700,704,552,112,2,.54)
    A(-2408,0,38,36,366,281,52,0)
    for i in range(8):
        X(-2430,0,127-i*27,10,272-abs(i-4)*21,10,2 if i!=2 else 8)
    # Stepped prows, segmented load-bearing collars and twin lateral sponsons.
    for s in (-1,1):
        A(-1710,s*286,-32,1280,218,340,62,2,.65)
        A(-1945,s*296,21,750,187,265,47,3,.53)
        for i in range(21):
            x=-2220+i*46
            A(x,s*(317+min(42,i*4)),26,38,115,255,24,pick([1,2,3,3]))
            X(x,s*(387+min(42,i*4)),40,40,27,50,1)
            if i%4==0:X(x,s*(388+min(42,i*4)),43,10,32,35,6)
        A(-1110,s*318,-63,1160,293,398,57,1,.8)
        A(1450,s*455,34,1480,313,493,72,2,.53)
        for i in range(27):
            x=810+48*i
            A(x,s*508,63,43,218,362,39,pick([1,1,2,3]),.95)
            X(x,s*620,30,44,12,54,0)
            for j in range(6):
                X(x+j*6-16,s*627,36,3.2,2,1.65,pick([7,7,1]))
        # Side forest of radiators and truss-supported thermal spines.
        for start,number,height in [(-1020,23,330),(680,24,520),(1590,16,550)]:
            for i in range(number):
                x=start+i*28
                h=height-abs(i-number/2)*7
                y=s*(517 if start<0 else 646)
                A(x,y,4,12,176,h,18,1 if i%4 else 2)
                X(x,y+s*88,4,13,8,h*.84,3)
                for z in [-1,1]:
                    X(x,y+s*65,z*h*.35,14,33,11,2)
            for z in (-1,1):
                R((start,y+s*65,z*height*.22),(start+number*28,y+s*65,z*height*.22),9,2,8)
        for i in range(8):
            y=s*(443+i*13)
            z=185+i*12
            R((-1150,y,z),(1150,y,z),9.5,3 if i%3 else 1,10)
            for j in range(12):
                x=-1130+j*201
                R((x,y,z),(x+12,y,z),13,2,10)
        for i in range(14):
            x=-630+i*96
            for z in (-1,1):
                R((x,s*430,132*z),(x+96,s*430,-132*z),10,3)
        # Recessed ventral port. No solid block across the open centre.
        A(-65,s*305,-260,1840,143,292,32,1)
        A(-53,s*327,-411,1880,185,81,25,3)
        for i in range(40):
            x=-935+i*45
            X(x,s*319,-352,42,171,91,pick([1,2,2,3]))
            X(x,s*275,-451,38,65,9,1)
            for a in (-1,1):
                X(x+10*a,s*252,-457,6,4,3,13)
            X(x,s*412,-362,32,18,36,0)
            for j in range(4): X(x-10+j*7,s*422,-365,3,3,1.8,7)
            X(x,s*227,-259,21,11,173,1)
            X(x,s*219,-309,13,6,5,13)
            if i%6==0:
                X(x,s*330,-456,16,138,4,6)
        for i in range(6):
            R((-922,s*(204-i*9),-145),(838,s*(204-i*9),-145),4,3,8)
    X(-50,0,-120,1830,568,50,0)
    for i in range(64):
        x=-926+i*27.9
        X(x,0,-152,23,290,10,pick([0,1,2]))
        for s in (-1,1):
            X(x,s*110,-160,12,5,5,13)
            X(x,s*77,-161,3,4,4,8)
    for x in (-940,842):
        A(x,0,-265,85,515,247,30,1)
        for i in range(11):
            X(x+(47 if x<0 else -47),0,-195-i*16,12,415,8,2)
    # Layered armour plating, charcoal service trenches and rivet-scale lights.
    for idx,(x,l,w,h,z) in enumerate([(-1680,810,665,463,78),(-1100,323,810,621,39),
        (-536,716,787,326,162),(142,551,750,334,180),(655,378,931,395,144),
        (1130,459,1041,707,-1),(1695,534,1114,792,4),(2050,213,1125,789,5)]):
        A(x,0,z,l,w,h,80,1)
        n=max(4,int(l/67))
        for i in range(n):
            u=x+l*((i+.5)/n-.5)
            A(u,0,z,l/n-3,w+17,h+21,85,pick([1,2,2,3]))
            for s in (-1,1):
                for j in range(6):
                    y=s*(j+.5)*(w-200)/12
                    X(u,y,z+h/2+11,l/n-4,(w-200)/12-2,U(4,22),pick([1,2,2,3,4]))
                X(u,s*(w/2+11),z+22,l/n-1,14,62,0)
                for j in range(12):
                    if rng.random()<.74:X(u+(j-5.5)*l/n/13,s*(w/2+19),z+28,2.6,2.4,1.9,pick([7,7,8]))
                for j in range(13):
                    X(u+U(-.39,.39)*l/n,s*(w/2+10),z+pick([-1,1])*U(54,h*.32),U(6,22),U(6,18),U(4,19),pick([1,2,3,4]))
        if idx in (0,1,5,6):
            for dx in (0,28):
                A(x-l*.24+dx,0,z,16,w+32,h+39,87,6)
    # Twin stacked command islands, comms lattice and radio dishes.
    for x,scale in [(767,1), (1544,.58)]:
        g.offset=-128 if scale==1 else 198
        for i in range(7):
            zz=352+(i+.5)*69*scale
            w=(621-i*55)*scale
            l=(722-i*79)*scale
            u=x+i*32*scale
            A(u,0,zz,l,w,79*scale,18*scale,2 if i%2 else 1,.88)
            A(u,0,zz+19*scale,l+26,w+26,16*scale,5,3)
            for s in (-1,1):
                X(u,s*(w/2+3),zz,l,10,19*scale,0)
                for j in range(42):
                    if rng.random()>.24:
                        X(u+(j-20.5)*l/44,s*(w/2+9),zz,l/74,3,3.8*scale,pick([7,7,8]))
                for j in range(11):
                    X(u+(j-5)*l/12,s*(w/2+3),zz-21*scale,11,19,31*scale,3)
        for i in range(19):
            u=x+(202+U(-64,64))*scale
            y=U(-95,95)*scale
            z=352+472*scale
            h=U(69,322)*scale
            R((u,y,z),(u,y,z+h),pick([2,3.6,5]),3,6)
            X(u,y,z+h,3.5,3.5,4,10)
            if i%4==1:
                X(u,y,z+h*.64,10,64,13,2)
                X(u,y,z+h*.78,10,46,12,3)
        for s in (-1,1):
            a=x+90*scale
            y=s*199*scale
            z=352+358*scale
            R((a,y,z-183*scale),(a,y,z),12,1,10)
            R((a,y,z),(a-13,y-14,z+5),59*scale,3,24)
            R((a-13,y-14,z+5),(a-17,y-18,z+6),49*scale,1,24)
            R((a,y,z),(a-54,y-52,z+24),4,4,8)
    g.offset=0
    # Cantilever supported watch gallery on the port side of the command island.
    A(645,-365,580,384,512,92,25,1)
    for j in range(9):
        y=-251-j*49
        X(654,y,557,367,7,37,3)
        R((521,y,557),(554,y+310,349),13,2,6)
        R((785,y,557),(739,y+310,349),13,2,6)
        for k in range(9):X(451,y+2*k,582,3,1,2,7)
    for j in range(4):
        A(651,-564,605+j*22,304-j*18,181,18,5,2)
        for k in range(29):X(652+(k-14)*8,-655,608+j*22,4,2,2,7)
    # Non-functional cinematic turret silhouettes.
    for x in (-1420,-822,-223,219):
        z=331
        R((x,0,z-33),(x,0,z+45),146,1,12)
        R((x,0,z+43),(x,0,z+64),135,3,12)
        A(x,0,z+107,239,265,115,41,2,.7)
        A(x+25,0,z+145,183,211,53,22,3)
        for y in (-76,0,76):
            A(x-253,y,z+144,389,39,47,11,1)
            A(x-196,y,z+144,246,51,54,9,2)
            X(x-288,y,z+171,16,43,5,6)
    # Four annular drives, three recesses per bell with segmented rims.
    for y in (-279,279):
        for z in (-195,195):
            R((2048,y,z),(2272,y,z),197,0,48)
            for u,r,d,m in [(2150,212,36,2),(2205,208,24,3),(2273,203,29,1),(2310,199,13,3),
                             (2319,172,42,0),(2357,184,18,2),(2371,167,9,3),(2300,129,62,1)]:
                g.ring(u,y,z,r,d,37,m,48)
            g.ring(2280,y,z,130,14,10,11)
            g.ring(2284,y,z,107,8,10,12)
            g.ring(2290,y,z,67,21,13,11)
            for j in range(32):
                a=tau*j/32
                R((2154,y+205*cos(a),z+205*sin(a)),(2341,y+186*cos(a),z+186*sin(a)),9,3)
    # Oversize inlaid identification on both sides (also exported to WebGL).
    digits=['1001000011100010','1010000100010110','1100110100010010','1010000100010010','1001000011100111']
    for s in (-1,1):
        X(-1590,s*444,-24,404,26,173,1)
        for i,line in enumerate(digits):
            for j,c in enumerate(line):
                if c=='1':X(-1590-s*(j-7.5)*19,s*460,22-i*23,19.3,6,23.1,14)
        for i in range(8):
            X(-1772+i*12,s*459,-91,6,6,9,6)
        for i in range(80):
            u=-926+i*22.1
            X(u,s*344,-451,21,78,8,pick([1,1,2,3]))
            for k in range(3):
                X(u,s*(321+k*22),-455,15,17,3,pick([0,1,2,3]))
            X(u,s*386,-418,21,72,51,pick([1,2,3]))
            for k in range(5):
                X(u,s*423,-435+k*8,19,3,4,1)
        for j in range(7):
            R((-923,s*(284+j*9),-461),(855,s*(284+j*9),-461),3.7,2 if j%2 else 3,8)
        for k in range(80):
            u=-1300+k*35
            for j in range(2):
                X(u,s*440,-216-j*23,34,48,18,pick([1,2,3,4]))
        for k in range(24):
            X(760+k*60,s*626,-164,49,19,42,pick([2,1,3]))
            for j in range(5):X(746+k*60+j*8,s*638,-159,2,5,3,7)
        for k in range(24):
            x=-1380+k*15
            X(x,s*461,-58,13,17,143,pick([1,2,2,3]))
            for j in range(6):X(x,s*470,-111+19*j,9,6,16,pick([1,2,3,4]))
            if k%2==0:X(x,s*475,-64,5,4,2,7)
        for k in range(12):
            z=-97+24*k
            X(700,s*450,z,35,149,22,pick([1,2,3]))
            for j in range(7):X(679,s*(398+j*17),z,14,12,16,pick([1,2,2,3]))
        for k in range(87):
            x=-864+19*k
            X(x,s*412,-278,17,31,52,pick([1,2,2,3]))
            for j in range(3):X(x,s*429,-297+j*13,15,4,8,pick([1,3,4]))
        for k in range(8):
            R((-895,s*441,-337+k*4),(872,s*441,-337+k*4),2,3,8)
    g.export('capital')
    hull=obj(flag,'K-01  /  昆仑 · 超级旗舰',g.mesh('KUNLUN / hard surface',fine))
    mod=hull.modifiers.new('Rolled titanium edges','BEVEL')
    mod.width=.63
    mod.use_clamp_overlap=False
    mod.segments=2
    mod.harden_normals=True

def guards():
    templates=[]
    for k in range(4):
        c=B.data.collections.new(['羽林','长风','远星','昴宿'][k])
        obj(c,'护航舰 / '+c.name,ship(k))
        templates.append(c)
    def add(t,i,x,y,z,k,scale):
        o=obj(tiers[t],'%02d / %03d'%(t+1,i+1),None,(x,y,z))
        o.instance_type='COLLECTION'
        o.instance_collection=templates[k]
        o.empty_display_size=8
        o.scale=(scale,)*3
        web['ships'].append([t,k,x,y,z,scale])
    tiers=[B.data.collections.new(n) for n in ('Ⅰ 近卫 · 10','Ⅱ 主力 · 56','Ⅲ 远星 · 432')]
    for c in tiers:fleet.children.link(c)
    for i in range(10):
        a=tau*(i+.25)/10
        add(0,i,230+660*(i%3),3380*cos(a),2220*sin(a),i%4,1.27+.085*(i%3))
    for i in range(56):
        a=tau*(i%14+.3*(i//14))/14
        add(1,i,1260+2190*(i//14),6300*cos(a),3690*sin(a),i%4,.88+.045*(i%4))
    for i in range(432):
        col,row=i%24,i//24
        if row<10:
            add(2,i,-13000-1490*(row%3)-470*abs(col-11.5),1270*(col-14),1410*(row-4.5),(row+col)%4,.74+.052*(i%4))
        else:
            add(2,i,12200+1590*(row%3)+590*abs(col-11.5),1480*(col-11.5),1595*(row-13.5),(row+col)%4,.64+.048*(i%4))

def mercury():
    drop=droplet()
    m=drop.data.materials[0]
    t=m.node_tree
    p=t.nodes['Principled BSDF']
    p.inputs['Coat Weight'].default_value=.085
    p.inputs['Coat Roughness'].default_value=0
    p.inputs['Coat Tint'].default_value=(.34,.78,1,1)
    film=t.nodes.new('ShaderNodeBsdfPrincipled')
    film.location=(-310,-630)
    for nm,val in [('Base Color',(.62,.85,1,1)),('Roughness',0),('Metallic',1),
                   ('Thin Film Thickness',376),('Thin Film IOR',1.37)]:
        film.inputs[nm].default_value=val
    f=t.nodes.new('ShaderNodeFresnel')
    f.location=(-480,310)
    f.inputs[0].default_value=1.087
    mul=t.nodes.new('ShaderNodeMath')
    mul.operation='MULTIPLY'
    mul.location=(-282,310)
    mul.inputs[1].default_value=5.1
    link(t,f.outputs[0],mul.inputs[0])
    p.inputs['Emission Color'].default_value=(.099,.57,1,1)
    link(t,mul.outputs[0],p.inputs['Emission Strength'])
    mix=t.nodes.new('ShaderNodeMixShader')
    mix.location=(387,240)
    mix.inputs[0].default_value=.079
    link(t,p.outputs[0],mix.inputs[1])
    link(t,film.outputs[0],mix.inputs[2])
    t.nodes['Material Output'].location=(620,240)
    link(t,mix.outputs[0],t.nodes['Material Output'].inputs[0])
    ring=drop.children[0]
    glow=ring.data.materials[0].node_tree.nodes['Emission'].inputs['Strength']
    for i,e in enumerate([35,30,13,235],1):
        glow.default_value=e
        glow.keyframe_insert('default_value',frame=i)
        ring.scale=(1,)*3 if i==4 else (.45,)*3
        ring.keyframe_insert('scale',frame=i)
    tail=Geo()
    for j in range(11):
        a=j*2.4
        r=.008+.009*sin(j)**2
        x=-1.65-j*.027
        tail.beam((-1.54,r*cos(a),r*sin(a)),(x,.003*cos(a),.003*sin(a)),.001,j%2)
    jet=obj(probe,'冷等离子 · 针焰',tail.mesh('Plasma',[
        material('Ion / core',(.02,.31,1),power=4),material('Ion / rim',(.015,.15,1),power=2)]))
    jet.parent=drop
    for i in (1,2,3,4):
        jet.scale=(1,)*3 if i==4 else (.001,)*3
        jet.keyframe_insert('scale',frame=i)
    warp=material('Local curvature',(.32,.72,1))
    t=warp.node_tree
    t.nodes.remove(t.nodes['Principled BSDF'])
    r=t.nodes.new('ShaderNodeBsdfRefraction')
    r.inputs['IOR'].default_value=1.0022
    r.inputs['Roughness'].default_value=0
    tr=t.nodes.new('ShaderNodeBsdfTransparent')
    tr.location=(-320,0)
    mix=t.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.0035
    link(t,tr.outputs[0],mix.inputs[1])
    link(t,r.outputs[0],mix.inputs[2])
    link(t,mix.outputs[0],t.nodes['Material Output'].inputs[0])
    shell=obj(probe,'曲率场 · 轻微折射',drop.data.copy())
    shell.parent=drop
    shell.data.materials[0]=warp
    shell.scale=(1.025,1.055,1.055)
    shell.visible_shadow=shell.visible_glossy=False
    shell.display_type='WIRE'
    return drop

def lenses(drop):
    def frame(i,n,c,t,mm,r,d,aperture=0):
        data=B.data.cameras.new(n)
        cam=obj(cams,n,data,c)
        data.lens=mm
        data.clip_start=.035
        data.clip_end=1200000
        data.display_size=.35
        data.passepartout_alpha=1
        q=(V(t)-V(c)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(r))
        cam.rotation_euler=q.to_euler()
        if i==1:d=V(c)+q@V((-.205,.011,-1))*104
        drop.location=d
        drop.keyframe_insert('location',frame=i)
        drop.rotation_euler.z=1.12 if i==2 else 0
        drop.keyframe_insert('rotation_euler',frame=i)
        if aperture:
            data.dof.use_dof=True
            data.dof.focus_distance=(V(d)-V(c)).length
            data.dof.aperture_fstop=aperture
        marker=S.timeline_markers.new(n,frame=i)
        marker.camera=cam
        web['cams'].append([list(c),list(t),mm,r,list(d)])
        S.camera=cam
    frame(1,'01 · 群星拱卫',(-5180,-10850,3200),(-440,0,-55),52,-8,(0,0,0))
    frame(2,'02 · 昆仑腹港',(-1630,-799,-884),(395,-375,-240),24,8,(-1538,-812,-855))
    p=V((-1630,-1410,385))
    frame(3,'03 · 镜像潮汐',p+V((-.17,6.12,.74)),p+V((.075,0,0)),48,-17,p,6.3)
    p=V((-6150,-2640,-1180))
    frame(4,'04 · 越界',p+V((-4.65,-3.12,-.28)),p+V((.51,0,.13)),41,12,p,5.6)
    S.frame_set(3)

flagship()
guards()
cosmos()
lenses(mercury())
fx()
S.compositing_node_group.nodes.get('Glare.001').inputs['Strength'].default_value=.0035
(SRC/'assets.json').write_text(json.dumps(web,separators=(',',':')),encoding='utf8')
B.ops.object.select_all(action='DESELECT')
B.context.view_layer.objects.active=None
for screen in B.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active
            sp.clip_start=.025
            sp.clip_end=1200000
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_location=probe.objects[0].location
            sp.region_3d.view_distance=6
            sp.shading.color_type='MATERIAL'
            sp.overlay.show_overlays=False
if not preview:
    for name in ('scene.py','v3.py'):
        tx=B.data.texts.new(name)
        tx.from_string((SRC/name).read_text(encoding='utf8'))
        tx.use_fake_user=True
    B.context.preferences.filepaths.save_version=0
    B.ops.wm.save_as_mainfile(filepath=str(OUT/'水滴_阵列与点_V3.blend'),compress=True)
for i in args[1:]:
    S.frame_set(int(i))
    S.render.filepath=str((SRC/'checks' if preview else OUT/'frames')/('Tide_0'+i+'.png'))
    print('SHOT',i,S.camera.name,flush=True)
    B.ops.render.render(write_still=True)
