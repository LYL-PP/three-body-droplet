"""Lens, lighting and orbit. All four shots share a fixed hull and planet."""
def quat(q):return [q.x,q.y,q.z,q.w]
def globe(name,loc,r,mat,segments=48):
    B.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=segments//2,radius=1,location=loc)
    o=B.context.object;S.collection.objects.unlink(o);env.objects.link(o);o.name=name
    o.scale=(r,)*3;o.data.materials.append(mat);o.visible_shadow=False
    for p in o.data.polygons:p.use_smooth=True
    return o

def lighting():
    world=B.data.worlds.new('Silver latitudes');world.use_nodes=True;S.world=world
    t=world.node_tree
    path=node(t,'LightPath',-690,-310)
    # Soft, continuous reflection latitudes; no emissive disk or light card over the mirror.
    tc=node(t,'TexCoord',-1450,170)
    axis=node(t,'VectorMath',-1210,170);axis.operation='DOT_PRODUCT'
    axis.inputs[1].default_value=(.17,-.284,.944)
    link(t,tc.outputs['Generated'],axis.inputs[0])
    v=node(t,'Math',-996,160);v.operation='MULTIPLY_ADD'
    v.inputs[1].default_value=.5;v.inputs[2].default_value=.5
    link(t,axis.outputs[1],v.inputs[0])
    grad=node(t,'ValToRGB',-778,161);ramp=grad.color_ramp
    ramp.elements.remove(ramp.elements[1])
    for pos,value in [(0,.15),(.117,.34),(.25,.15),(.39,.023),(.52,.032),(.647,.102),(.757,.39),(.803,.94),(.816,.55),(.923,.095),(1,.061)]:
        e=ramp.elements.new(pos) if pos else ramp.elements[0]
        e.color=(value*.61,value*.792,value,1)
    ramp.interpolation='EASE'
    link(t,v.outputs[0],grad.inputs[0])
    skew=node(t,'VectorMath',-1190,556);skew.operation='DOT_PRODUCT'
    skew.inputs[1].default_value=(.51,.85,-.12)
    link(t,tc.outputs['Generated'],skew.inputs[0])
    strength=node(t,'MapRange',-740,622)
    strength.inputs[1].default_value=-.51;strength.inputs[2].default_value=.64
    strength.inputs[3].default_value=.12;strength.inputs[4].default_value=1.45
    link(t,skew.outputs[1],strength.inputs[0])
    sheen=node(t,'VectorMath',-501,304);sheen.operation='SCALE'
    link(t,grad.outputs[0],sheen.inputs[0]);link(t,strength.outputs[0],sheen.inputs['Scale'])
    refl=node(t,'MixRGB',-330,178);refl.inputs[1].default_value=(.001,.0013,.002,1)
    link(t,path.outputs['Is Glossy Ray'],refl.inputs[0]);link(t,sheen.outputs[0],refl.inputs[2])
    ambient=node(t,'MixRGB',-65,210);ambient.inputs[2].default_value=(.064,.076,.097,1)
    link(t,path.outputs['Is Diffuse Ray'],ambient.inputs[0]);link(t,refl.outputs[0],ambient.inputs[1])
    link(t,ambient.outputs[0],t.nodes['Background'].inputs[0])
    def sun(name,d,c,p,a):
        light=B.data.lights.new(name,'SUN');light.color=c;light.energy=p;light.angle=radians(a)
        o=obj(name,light,col=optics);o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler()
        o.visible_glossy=False
    key=V((-.73,-.43,.55)).normalized()
    db['keyLight']=list(key)
    sun('日光 / 甲板冷白',key,(.79,.903,1),6.9,.53)
    sun('木星 / 暖漫反射',(.27,-.52,-.81),(1,.603,.381),1.25,63)
    sun('远侧掠射',(.92,.61,.24),(.63,.78,1),4.3,1.15)

def jupiter():
    jc=V((-.46,.226,-.86)).normalized()*510000;r=424000
    jr=V((.47,.86,-.20)).to_track_quat('Z','Y')@Quaternion(Z,radians(117))
    m,t,p=shader('Cassini / cloud deck')
    tx=node(t,'TexImage',-971,220);tx.image=B.data.images.load(str(src/'PIA07782.jpg'));tx.image.pack()
    # Use a close-range, limb-local atlas for the visible cloud deck and the
    # full equirectangular Cassini mosaic for secondary (mirror) rays.
    tc=node(t,'TexCoord',-3020,284)
    uv2=node(t,'CombineXYZ',-2230,520)
    for i,(vec,off) in enumerate([((0,2.12,.17),.395),((0,-.51,1.57),.46)]):
        dp=node(t,'VectorMath',-2790,520-i*300);dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=vec
        link(t,tc.outputs['Generated'],dp.inputs[0])
        plus=node(t,'Math',-2520,520-i*300);plus.operation='ADD'
        plus.inputs[1].default_value=off-.5*sum(vec)
        link(t,dp.outputs[1],plus.inputs[0]);link(t,plus.outputs[0],uv2.inputs[i])
    mx=node(t,'MixRGB',-1920,220)
    link(t,node(t,'LightPath',-2240,-77).outputs['Is Camera Ray'],mx.inputs[0])
    link(t,tc.outputs['UV'],mx.inputs[1]);link(t,uv2.outputs[0],mx.inputs[2]);uv=mx.outputs[0]
    for i,freq in enumerate((83,310)):
        n=node(t,'TexNoise',-1710+i*230,800);n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=7;n.inputs['Distortion'].default_value=2.6
        link(t,uv,n.inputs[0])
        step=node(t,'VectorMath',-1560+i*245,260);step.operation='MULTIPLY_ADD'
        step.inputs[1].default_value=(.26/freq,.26/freq,0)
        link(t,n.outputs[1],step.inputs[0]);link(t,uv,step.inputs[2]);uv=step.outputs[0]
    link(t,uv,tx.inputs[0])
    cloud=node(t,'VectorMath',-638,160);cloud.operation='MULTIPLY'
    cloud.inputs[1].default_value=(.227,.15,.099)
    link(t,tx.outputs[0],cloud.inputs[0]);link(t,cloud.outputs[0],p.inputs[0])
    p.inputs['Roughness'].default_value=1;p.inputs['Specular IOR Level'].default_value=0
    thin=node(t,'Fresnel',-559,-200);thin.inputs[0].default_value=1.062
    glow=node(t,'MixRGB',-318,160);glow.blend_type='ADD';glow.inputs[2].default_value=(2.28,2.09,1.83,1)
    link(t,thin.outputs[0],glow.inputs[0]);link(t,cloud.outputs[0],glow.inputs[1])
    link(t,glow.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.59
    o=globe('木星 / PIA07782',jc,r,m,512);o.rotation_euler=jr.to_euler()
    # Place the distant glint just above the visible horizon from the orbit camera.
    d=(jc-high).normalized()
    u=V((-.363,.897,-.233)).normalized()
    perp=(u-d*u.dot(d)).normalized()
    theta=math.asin(r/(jc-high).length)+.0011
    loc=high+1060000*(d*cos(theta)+perp*sin(theta))
    globe('日出',loc,1900,emissive('日轮',(1,.82,.62),1700)).visible_glossy=False
    db.update(jupiter=list(jc),jrot=quat(jr),radius=r,sun=list(loc))
    vs=[];fs=[]
    for j in range(16700):
        a=R(0,tau);z=R(-1,1);k=sqrt(1-z*z)
        d=V((cos(a)*k,sin(a)*k,z))
        center=d*860000;size=R(85,185)+rng.random()**10*288
        e1=d.orthogonal().normalized()*size;e2=d.cross(e1);n=len(vs)
        vs.extend([center+e1,center+e2,center-e1,center-e2]);fs.append((n,n+1,n+2,n+3))
    mesh=B.data.meshes.new('Star field');mesh.from_pydata(vs,[],fs)
    mesh.materials.append(emissive('星点',(.67,.81,1),1.57))
    stars=obj('稀薄星场',mesh,col=env);stars.visible_shadow=False
    stars.visible_diffuse=False;stars.visible_glossy=False

def silver():
    v=[(-1.75,0,0)];faces=[];n=320
    sections=[[(-1.54,0),(-.88,.068),(.17,.55),(.892,.55)],[(.892,.55),(1.244,.55),(1.54,.333),(1.54,0)]]
    for k,pts in enumerate(sections):
        for j in range(1-k,180):
            t=j/180;s=1-t
            x,r=sum((V(q)*w for q,w in zip(pts,(s**3,3*t*s*s,3*t*t*s,t**3))),V((0,0)))*(3.5/3.08)
            base=len(v)
            for h in range(n):
                a=tau*h/n;v.append((x,r*cos(a),r*sin(a)))
                i=base+h;l=base+(h+1)%n
                faces.append((0,l,i) if base==1 else (i-n,l-n,l,i))
    for h in range(n):faces.append((base+h,base+(h+1)%n,len(v)))
    v.append((1.75,0,0))
    mesh=B.data.meshes.new('C1 / seamless polished meridian');mesh.from_pydata(v,[],faces)
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    m,t,p=shader('Platinum / 6.5% cyan coat')
    p.inputs[0].default_value=(.923,.956,1,1);p.inputs['Metallic'].default_value=1
    p.inputs['Roughness'].default_value=0
    p.inputs['Coat Weight'].default_value=.065;p.inputs['Coat Tint'].default_value=(.35,.84,1,1)
    p.inputs['Coat Roughness'].default_value=0
    f=node(t,'Fresnel',-410,-220);f.inputs[0].default_value=1.065
    p.inputs['Emission Color'].default_value=(.225,.36,.445,1)
    link(t,f.outputs[0],p.inputs['Emission Strength'])
    mesh.materials.append(m);o=obj('水滴  /  3.50 × 1.25 m',mesh,col=stage)
    o.rotation_mode='QUATERNION';return o

def lens(i,name,eye,look,mm,roll,cx,cy,span,angle,lean):
    eye=V(eye)
    q=(V(look)-eye).to_track_quat('-Z','Y')@Quaternion(Z,radians(roll))
    data=B.data.cameras.new(name);data.lens=mm;data.clip_start=.014;data.clip_end=1800000
    data.passepartout_alpha=1;data.display_size=.4
    cam=obj(name,data,eye,stage);cam.rotation_euler=q.to_euler()
    field=3.5/span;depth=mm*field/36
    pos=eye+q@V(((cx-.5)*field,(.5-cy)*field*9/16,-depth))
    rot=q@Quaternion(Z,radians(angle))@Quaternion(Y,radians(lean))
    drop.location=pos;drop.rotation_quaternion=rot
    drop.keyframe_insert('location',frame=i);drop.keyframe_insert('rotation_quaternion',frame=i)
    if i==3:
        data.dof.use_dof=True;data.dof.focus_distance=depth;data.dof.aperture_fstop=4.2
    marker=S.timeline_markers.new(name,frame=i);marker.camera=cam
    db['cams'].append([list(eye),list(eye-q@Z*depth),mm,roll,list(pos),quat(rot)])
    return cam

def optics_pass():
    t=B.data.node_groups.new('Lens / diffusion','CompositorNodeTree');S.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    render=t.nodes.new('CompositorNodeRLayers');render.location=(-490,0)
    glow=t.nodes.new('CompositorNodeGlare');glow.location=(-100,0)
    for key,val in [('Type','Fog Glow'),('Quality','High'),('Threshold',3.1),('Size',.31),('Strength',.39)]:
        glow.inputs[key].default_value=val
    output=t.nodes.new('NodeGroupOutput');output.location=(340,0)
    link(t,render.outputs[0],glow.inputs[0]);link(t,glow.outputs[0],output.inputs[0])

high=V((1930,-4470,1945))
lighting();jupiter();drop=silver()
first=lens(1,'01   /   近舷',(-1377,-1280,-135),(-559,-287,-82),35,-9,.614,.735,.643,168,3)
lens(2,'02   /   热流',(2070,-1220,-660),(604,-115,-365),24,14,.404,.768,.643,6,-1)
lens(3,'03   /   银海',(-624,-786,11),(16,-1585,99),50,-11,.51,.48,.79,194,-9)
lens(4,'04   /   静轨',high,(-283,0,-343),38,-5,.358,.756,.65,1,-6)
S.camera=first;S.frame_set(1)
optics_pass()
