import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const $=s=>document.querySelector(s), db=window.ARCHIVE, V=T.Vector3, v=a=>new V(...a);
const rad=Math.PI/180, Z=new V(0,0,1), clamp=T.MathUtils.clamp;
const canvas=$('#space'),wait=$('#wait');
const press=(id,b)=>$(id).setAttribute('aria-pressed',String(b));
let tid;
function notice(msg){clearTimeout(tid);$('#toast').textContent=msg;$('#toast').classList.remove('hidden');tid=setTimeout(()=>$('#toast').classList.add('hidden'),1900)}
const palette=[
 [.018,.026,.036],[.044,.054,.075],[.107,.134,.165],[.18,.206,.246],[.30,.34,.39],[.54,.59,.67],[.56,.16,.028],
 [5.2,2.94,1.27],[2.9,4.5,6.7],[.12,.38,.75],[7,.37,.045],[.08,1.7,5],[2,5.1,9],[7,2.21,.304],[.86,.93,.96]
];
// Each packed section is two polygonal end caps. The same sections generated the .blend.
function batch(){
 const xyz=[],col=[],idx=[];
 function face(a,b,c,d,m){
   const n=xyz.length/3;
   xyz.push(...a,...b,...c);
   for(let k=0;k<(d?4:3);k++)col.push(...palette[m],m>=7&&m!==14?1:0);
   idx.push(n,n+1,n+2);
   if(d){xyz.push(...d);idx.push(n,n+2,n+3)}
 }
 function section(a,b,m){
   let n=a.length;
   if(n===4){face(a[3],a[2],a[1],a[0],m);face(...b,m)}
   else for(let i=1;i<n-1;i++){face(a[0],a[i+1],a[i],null,m);face(b[0],b[i],b[i+1],null,m)}
   for(let i=0;i<n;i++){let j=(i+1)%n;face(a[i],a[j],b[j],b[i],m)}
 }
 function box(x,y,z,l,w,h,m,t=1){
   const cap=(x,s)=>[[x,y-w*s/2,z-h*s/2],[x,y+w*s/2,z-h*s/2],[x,y+w*s/2,z+h*s/2],[x,y-w*s/2,z+h*s/2]];
   section(cap(x-l*.5,t),cap(x+l*.5,1),m);
 }
 function build(){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));g.setAttribute('pigment',new T.Float32BufferAttribute(col,4));
   g.setIndex(idx);g.computeVertexNormals();g.computeBoundingSphere();return g;
 }
 return {section,box,build};
}
async function capital(){
 const packed=Uint8Array.from(atob(db.capital),c=>c.charCodeAt(0));
 const data=new DataView(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
 const b=batch();let i=0;
 const number=()=>{i+=2;return data.getInt16(i-2,true)*.1};
 while(i<data.byteLength){
   const n=data.getUint8(i++),m=data.getUint8(i++);
   const cap=()=>Array.from({length:n},()=>[number(),number(),number()]);
   b.section(cap(),cap(),m);
 }
 return b.build();
}
function escort(t,k){
 const b=batch(),box=b.box;
 box(-20,0,0,1100,112,94,1,.73);
 box(-477,0,0,208,157,116,3,.64);
 box(378,0,0,345,213,152,2,.85);
 box(350,0,89,140,99,62,3,.63);
 box(-132,0,8,478,159,120,2,.85);
 box(560,0,0,65,170,115,1);
 for(let s of [-1,1]){
   box(589,s*45,0,15,49,49,9);
   box(-584,s*34,12,7,24,4,8);
   box(210,s*105,0,279,55,89,3,.72);
   if(k===2||k===3)box(-204,s*83,-20,497,44,68,2,.56);
   if(t<2){
     for(let j=0;j<20;j++){
       const x=-452+j*47;
       box(x,0,0,44,x>210?204:155,x>210?162:132,[1,3,2,4,2][j%5],.96);
       box(x,s*(x>210?105:81),4,42,9,28,1);
       box(x,s*(x>210?110:86),6,15,2,2,7);
     }
     box(358,0,132,7,7,122,3);
     for(let i=0;i<15;i++)box(190+i*11,s*119,4,4,69,115,1);
   }
   if(!t){
     for(let j=0;j<50;j++){
       let x=-490+j*20;
       box(x,s*33,x>210?84:69,18,43,11+(j*19)%14,1+j%4);
       box(x,s*78,32,16,20,24,j%3+1);
       box(x,s*87,21,4,3,3,7);
     }
     for(let j=0;j<4;j++)box(315+j*11,0,86+j*15,155-j*29,130-j*17,14,j%2+2);
   }
 }
 return b.build();
}
const hullVS=`
attribute vec4 pigment;
varying vec4 tint;
varying vec3 N,P;
#include <common>
#include <logdepthbuf_pars_vertex>
void main(){
 vec4 a=vec4(position,1.);
 #ifdef USE_INSTANCING
 a=instanceMatrix*a;
 #endif
 P=(modelMatrix*a).xyz; N=mat3(modelMatrix)*normal;tint=pigment;
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
 #include <logdepthbuf_vertex>
}`;
const noise=`
float hash(vec2 a){vec3 p=fract(a.xyx*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise2(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}`;
const hullFS=`
varying vec4 tint;
varying vec3 N,P;
#include <common>
#include <logdepthbuf_pars_fragment>
${noise}
void main(){
 #include <logdepthbuf_fragment>
 vec3 n=normalize(N),v=normalize(cameraPosition-P),l=normalize(vec3(-.54,-.80,.60));
 float nl=max(dot(n,l),0.),h=max(dot(n,normalize(v+l)),0.);
 float rim=pow(1.-abs(dot(n,v)),3.);
 vec2 p=vec2(P.x+P.y*.4,P.z+P.y*.17);
 float wear=.72+.32*noise2(p*.045)+.13*noise2(p*.79);
 float ao=.82+.18*smoothstep(-270.,330.,P.z);
 vec3 lit=tint.rgb*wear*ao*(vec3(.06,.079,.099)+nl*vec3(1.15,1.32,1.48)+vec3(.19,.10,.06)*max(0.,dot(n,vec3(-.28,.82,-.5))));
 lit+=vec3(.45,.63,.87)*(pow(h,22.)*.29+rim*.08)*(.17+nl);
 gl_FragColor=vec4(mix(lit,tint.rgb,tint.a),1.);
}`;
const worldVS=`
varying vec3 P,N;
varying vec2 tex;
#include <common>
#include <logdepthbuf_pars_vertex>
void main(){
 tex=uv;P=(modelMatrix*vec4(position,1.)).xyz;N=normalize(mat3(modelMatrix)*normal);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
 #include <logdepthbuf_vertex>
}`;
const planetFS=`
uniform sampler2D jove;
varying vec3 P,N;
varying vec2 tex;
#include <common>
#include <logdepthbuf_pars_fragment>
void main(){
 #include <logdepthbuf_fragment>
 vec3 n=normalize(N),L=normalize(vec3(-.54,-.80,.6));
 float d=dot(n,L),f=pow(1.-max(dot(n,normalize(cameraPosition-P)),0.),6.);
 vec3 cloud=texture2D(jove,tex).rgb*vec3(1.35,.79,.45);
 gl_FragColor=vec4(cloud*(.012+max(d,0.))+vec3(.48,.27,.13)*f*.64,1.);
}`;
const mercuryFS=`
uniform samplerCube env;
uniform float energy;
varying vec3 P,N;
#include <common>
#include <logdepthbuf_pars_fragment>
void main(){
 #include <logdepthbuf_fragment>
 vec3 v=normalize(cameraPosition-P),n=normalize(N),r=reflect(-v,n);
 float nv=clamp(dot(n,v),0.,1.);
 vec4 e=textureCube(env,r);
 vec3 q=mat3(viewMatrix)*r;
 float y=q.y;
 float spec=.004+.14*pow(max(-q.z,0.),5.)+.10*pow(max(q.z,0.),12.);
 spec+=.12*exp(-abs(y-.4)*5.)+1.6*exp(-abs(y-.705)*31.)+.18*exp(-abs(y-.66)*8.);
 spec+=.62*exp(-abs(y+.6)*24.)+.099*exp(-abs(y+.61)*6.);
 vec3 light=spec*vec3(.60,.78,1.);
 vec3 c=e.rgb*1.18+(1.-e.a)*light;
 vec3 film=.5+.5*cos(vec3(.2,2.3,4.7)+nv*17.);
 c*=mix(vec3(1.),vec3(.50,.92,1.2)+film*.47,.085);
 c+=pow(1.-nv,5.)*vec3(.078,.58,1.05)*(.96+energy*.28);
 c+=pow(1.-nv,22.)*vec3(.57,1.8,3.9);
 gl_FragColor=vec4(c,1.);
}`;
const warpShader={
 uniforms:{tDiffuse:{value:null},ends:{value:new T.Vector4()},scale:{value:0},powerOn:{value:0},time:{value:0},pulse:{value:-1},ratio:{value:1}},
 vertexShader:`varying vec2 coord;void main(){coord=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform sampler2D tDiffuse;varying vec2 coord;
 uniform float powerOn,pulse,scale,time,ratio;
 uniform vec4 ends;
 ${noise}
 void main(){
 vec2 asp=vec2(ratio,1.),a=(coord-ends.xy)*asp,b=(ends.zw-ends.xy)*asp;
 float u=clamp(dot(a,b)/max(dot(b,b),.000001),0.,1.);
 vec2 dv=a-b*u;float d=length(dv);
 float local=d-scale*mix(.04,1.,smoothstep(0.,1.,u));
 float ridge=exp(-abs(local-.052*scale)*70./max(.15,scale*3.))*smoothstep(.018,.08,scale);
 vec2 xy=coord+.0013*ridge*normalize(dv+.00001)/asp;
 vec3 c=texture2D(tDiffuse,xy).rgb;
 c+=vec3(.001,.005,.012)*ridge;
 if(powerOn>0. || pulse>=0.){
  vec2 p=(coord-ends.xy)*asp;float l=length(p);
  float wave=exp(-abs(l-pulse*1.4)*121.)*step(0.,pulse)*(1.-pulse);
  vec2 dir=normalize(p+.00001);
  float phi=atan(dir.y,dir.x);
  float ray=floor(phi*210.);
  float line=smoothstep(.86,1.,hash(vec2(ray,31.)))*pow(max(0.,sin(l*12.-time*21.+hash(vec2(ray,0.))*64.)),5.);
  c+=vec3(.11,.62,1.)*(wave*1.6+powerOn*line*smoothstep(.15,.73,l)*.58);
  c+=vec3(.07,.41,1.)*powerOn*exp(-l*9.);
 }
 gl_FragColor=vec4(c,1.);
 }`};
function droplet(){
 const points=[];
 for(const p of [[[-1.54,0],[-.88,.068],[.17,.55],[.892,.55]],[[.892,.55],[1.244,.55],[1.54,.333],[1.54,0]]]){
   const c=new T.CubicBezierCurve(...p.map(([x,r])=>new T.Vector2(r,x)));
   const run=c.getPoints(112);if(points.length)run.shift();points.push(...run);
 }
 return new T.LatheGeometry(points,192).rotateZ(-Math.PI/2).scale(3.5/3.08,3.5/3.08,3.5/3.08);
}
function starfield(){
 let seed=295;
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const p=[],color=[];
 const axis=new V(.38,.128,.916).normalize();
 for(let i=0;i<32000;i++){
  const a=random()*6.283185,z=random()*2-1,r=Math.sqrt(1-z*z),d=new V(r*Math.cos(a),r*Math.sin(a),z);
  if(i>17000)d.addScaledVector(axis,-d.dot(axis)+(random()+random()+random()-1.5)*.14).normalize();
  d.multiplyScalar(910000);p.push(...d.toArray());
  const b=(.035+Math.pow(random(),7)*1.75)*(i>17000?.28:1);
  color.push(b*(.7+.45*random()),b*.94,b*(.85+.35*random()));
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));
 return new T.Points(g,new T.PointsMaterial({size:1.1,sizeAttenuation:false,vertexColors:true,depthWrite:false,transparent:true,blending:T.AdditiveBlending}));
}

async function main(){
 const renderer=new T.WebGLRenderer({canvas,alpha:true,powerPreference:'high-performance',logarithmicDepthBuffer:true,antialias:false});
 renderer.setClearColor(0x000103,0);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(30,1,.035,1200000);
 cam.up.copy(Z);
 const control=new OrbitControls(cam,canvas);
 control.enableDamping=true;control.dampingFactor=.09;control.zoomToCursor=false;control.screenSpacePanning=true;
 control.minDistance=2.05;control.maxDistance=104000;
 const [shipModel,tex]=await Promise.all([capital(),new T.TextureLoader().loadAsync('data:image/jpeg;base64,'+db.planet)]);
 tex.colorSpace=T.SRGBColorSpace;
 const hull=new T.ShaderMaterial({vertexShader:hullVS,fragmentShader:hullFS});
 const leader=new T.Mesh(shipModel,hull);scene.add(leader);
 for(let level=0;level<3;level++)for(let k=0;k<4;k++){
    const rows=db.ships.filter(s=>s[0]===level&&s[1]===k);
    const group=new T.InstancedMesh(escort(level,k),hull,rows.length);
    rows.forEach(([, ,x,y,z,s],i)=>group.setMatrixAt(i,new T.Matrix4().makeScale(s,s,s).setPosition(x,y,z)));
    scene.add(group);
 }
 const planet=new T.Mesh(new T.SphereGeometry(1,192,96).rotateX(Math.PI/2),
   new T.ShaderMaterial({vertexShader:worldVS,fragmentShader:planetFS,uniforms:{jove:{value:tex}}}));
 planet.position.set(-.287,.821,-.50).normalize().multiplyScalar(510000);
 planet.quaternion.setFromUnitVectors(Z,new V(-.38,.31,.87).normalize());planet.rotateZ(2.2);
 planet.scale.set(320000,320000,300000);
 const stars=starfield();
 const galaxy=new T.Mesh(new T.SphereGeometry(995000,48,32),new T.ShaderMaterial({
   side:T.BackSide,vertexShader:worldVS,depthWrite:false,fragmentShader:`
   varying vec3 P;
   #include <common>
   #include <logdepthbuf_pars_fragment>
   ${noise}
   void main(){
    #include <logdepthbuf_fragment>
    vec3 d=normalize(P-cameraPosition);
    float l=dot(d,normalize(vec3(.38,.128,.916)));
    vec2 a=vec2(d.x+.35*d.y,d.z+.3*d.y);
    float f=noise2(a*25.)*.44+noise2(a*58.)*.28+noise2(a*131.)*.17+noise2(a*293.)*.11;
    l+=(f-.5)*.15;
    float glow=exp(-abs(l)*17.)*(1.-.88*exp(-abs(l)*125.));
    gl_FragColor=vec4(vec3(.09,.136,.20)*glow*pow(f,3.)+.0009,0.);
   }`}));
 galaxy.renderOrder=-9;
 scene.add(planet,stars,galaxy);
 const cubeRT=new T.WebGLCubeRenderTarget(768,{type:T.HalfFloatType,generateMipmaps:false,minFilter:T.LinearFilter});
 const cube=new T.CubeCamera(.2,1200000,cubeRT);scene.add(cube);
 const probe=new T.Group();scene.add(probe);
 const silver=new T.ShaderMaterial({vertexShader:worldVS,fragmentShader:mercuryFS,uniforms:{env:{value:cubeRT.texture},energy:{value:0}}});
 const water=new T.Mesh(droplet(),silver);probe.add(water);
 const ringMat=new T.MeshBasicMaterial({color:new T.Color(.45,5,18)});
 const ring=new T.Mesh(new T.TorusGeometry(.112,.0045,10,128),ringMat);
 ring.position.x=-1.746;ring.rotation.y=Math.PI/2;probe.add(ring);
 const jet=new T.Mesh(new T.ConeGeometry(.014,1,16).rotateZ(Math.PI/2),new T.MeshBasicMaterial({color:new T.Color(.07,1.42,7.1),transparent:true,opacity:.86,blending:T.AdditiveBlending}));
 probe.add(jet);
 const target=new T.WebGLRenderTarget(innerWidth,innerHeight,{type:T.HalfFloatType,samples:2});
 const composer=new EffectComposer(renderer,target);
 const bend=new ShaderPass(warpShader);
 const bloom=new UnrealBloomPass(new T.Vector2(480,270),.45,.55,1.14);
 composer.addPass(new RenderPass(scene,cam));composer.addPass(bend);composer.addPass(bloom);composer.addPass(new OutputPass());
 const U=bend.uniforms;
 const shots=db.cams.map(([eye,target,mm,r,p],i)=>({eye:v(eye),target:v(target),roll:r*rad,focal:mm,p:v(p),yaw:i===1?1.12:0}));
 let shot=2,roll=0,fly=null,cruise=false,active=false,start=0,hidden=false,resetIndex=2;
 let speed=0,ratio=1,cap=1810,dirtyCube=true,quality=1,lastCube=-1;
 const btns=['检阅全景','旗舰仰拍','镜面特写','尾光对峙'].map((name,i)=>{
   const b=document.createElement('button');b.className='shot';b.title=`${i+1} · ${name}`;
   b.innerHTML=`<img alt="" src="data:image/jpeg;base64,${db.stills[i]}"><span><span class="key">CAM 0${i+1}</span>${name}</span>`;
   b.onclick=()=>choose(i);$('.shots').append(b);return b;
 });
 function resize(){
   const w=innerWidth,h=innerHeight;
   ratio=w/h;cam.aspect=ratio;U.ratio.value=ratio;
   const pixel=Math.min(devicePixelRatio,cap/Math.max(w,h))*quality;
   renderer.setPixelRatio(pixel);renderer.setSize(w,h);composer.setPixelRatio(pixel);composer.setSize(w,h);
   bloom.setSize(Math.max(160,w*pixel*.58),Math.max(120,h*pixel*.58));
 }
 let focal=48;
 function optics(){
   cam.fov=2*Math.atan(36/(2*focal*Math.min(ratio,2.1)))/rad;
   cam.setViewOffset(innerWidth,innerHeight,0,innerHeight*(ratio<1?.055:.039),innerWidth,innerHeight);
   cam.updateProjectionMatrix();
 }
 window.addEventListener('resize',()=>{resize();optics()});resize();
 function setShot(i,instant=false){
   const s=shots[i];shot=i;
   btns.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===i)));
   control.autoRotate=false;control.enabled=false;
   if(instant){
     cam.position.copy(s.eye);control.target.copy(s.target);probe.position.copy(s.p);
     probe.rotation.z=s.yaw;roll=s.roll;focal=s.focal;fly=null;dirtyCube=true;control.enabled=true;
   }else{
     fly={time:performance.now(),from:cam.position.clone().sub(control.target),origin:control.target.clone(),p:probe.position.clone(),r:roll,f:focal,y:probe.rotation.z,s};
   }
 }
 function choose(i){if(active)toggle(false,false);setShot(i)}
 function travel(now){
   if(!fly)return;
   const {time,from,origin,p,r,f,y,s}=fly;
   const raw=clamp((now-time)/(active?900:1650),0,1),u=raw*raw*(3-2*raw);
   const end=s.eye.clone().sub(s.target);
   const a=new T.Quaternion().setFromUnitVectors(from.clone().normalize(),end.clone().normalize());
   const d=Math.exp(T.MathUtils.lerp(Math.log(from.length()),Math.log(end.length()),u));
   const offset=from.clone().normalize().applyQuaternion(new T.Quaternion().slerp(a,u)).multiplyScalar(d);
   control.target.lerpVectors(origin,s.target,u);
   cam.position.copy(control.target).add(offset);
   probe.position.lerpVectors(p,s.p,u);probe.rotation.z=y+(s.yaw-y)*u;
   focal=f+(s.focal-f)*u;roll=r+(s.roll-r)*u;
   if(raw===1){fly=null;control.enabled=true;dirtyCube=true}
 }
 function toggle(on=!active,restore=true){
   active=on;press('#activate',active);start=performance.now();
   $('#activate span').textContent=active?'重置水滴':'启动水滴';
   $('#state').textContent=active?'突防模式':'实时渲染';
   $('#activate svg').innerHTML=active?'<path d="M4 10a8 8 0 1 1 2 8M4 4v6h6"/>':'<path d="M14 2 4 14h7l-1 8 10-12h-7Z"/>';
   if(active){resetIndex=shot;if(shot!==3)setShot(3);notice('电离推进  /  已启动')}
   else if(restore)setShot(resetIndex);
 }
 function visibility(){
    hidden=!hidden;for(const s of ['header','footer'])$(s).classList.toggle('hidden',hidden);
    if(hidden)notice('双击画面或按 H 恢复控制台');
 }
 $('#hide').onclick=visibility;canvas.ondblclick=visibility;
 $('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{notice('请使用浏览器的全屏模式')}};
 $('#wire').onclick=()=>{hull.wireframe=!hull.wireframe;silver.wireframe=hull.wireframe;press('#wire',hull.wireframe);dirtyCube=true};
 $('#cruise').onclick=()=>{cruise=!cruise;press('#cruise',cruise);notice(cruise?'自动电影巡航  /  开启':'已停止巡航')};
 $('#activate').onclick=()=>toggle();
 document.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return;
    if('1234'.includes(e.key))choose(+e.key-1);
    const b={KeyC:'#cruise',KeyW:'#wire',KeyH:'#hide',KeyF:'#full',Space:'#activate'}[e.code];
    if(b){e.preventDefault();$(b).click()}
    if(e.key==='Escape'&&hidden)visibility();
 });
 setShot(2,true);optics();
 let prev=performance.now(),counter=0,stamp=prev,warmup=9;
 const project=x=>new V(x,0,0).applyMatrix4(probe.matrixWorld).project(cam).multiplyScalar(.5).addScalar(.5);
 function draw(now){
    const dt=clamp((now-prev)*.001,0,.07);prev=now;
    travel(now);
    control.autoRotate=cruise&&!fly;control.autoRotateSpeed=.57;
    if(!fly)control.update(dt);
    cam.lookAt(control.target);cam.rotateZ(roll);
    const t=(now-start)/1000;
    speed+=((active?1:0)-speed)*Math.min(dt*9,1);
    const kick=active?Math.exp(-t*3)*.023:0;
    cam.rotateY(kick*Math.sin(121*t));cam.rotateX(kick*Math.cos(109*t));
    optics();cam.updateMatrixWorld();probe.updateMatrixWorld();
    if(dirtyCube||(fly&&now-lastCube>190&&cam.position.distanceTo(probe.position)<45)){
       probe.visible=false;stars.material.opacity=.055;
       cube.position.copy(probe.position);cube.update(renderer,scene);
       stars.material.opacity=1;probe.visible=true;dirtyCube=false;lastCube=now;
    }
    const thrust=shot===3?.95:.47;
    ring.scale.setScalar(thrust+speed*(.35+.18*Math.sin(now*.019)));
    ringMat.color.setRGB(.41+4*speed,3.79+14*speed,15+36*speed);
    jet.visible=shot===3||speed>.03;
    jet.scale.y=1;jet.scale.x=.45+speed*(1.8+.32*Math.sin(now*.048));jet.position.x=-1.75-jet.scale.x/2;
    silver.uniforms.energy.value=speed;
    bloom.strength=.41+speed*.32;
    const a=project(-1.75),b=project(1.00);
    U.ends.value.set(a.x,a.y,b.x,b.y);
    U.scale.value=fly?0:.3125/(Math.tan(cam.fov*rad*.5)*cam.position.distanceTo(probe.position));
    U.time.value=now*.001;U.powerOn.value=speed;U.pulse.value=active&&t<1.2?t/1.2:-1;
    bend.enabled=U.scale.value>.012||speed>.01;
    composer.render();
    if(warmup>0){stamp=now;warmup--}
    else if(++counter>0&&now-stamp>1350){
      const fps=counter*1000/(now-stamp);$('#fps').textContent=Math.round(fps)+' FPS';
      if(fps<29&&quality>.58&&!document.hidden){quality=Math.max(.55,quality*.8);resize()}
      counter=0;stamp=now;
    }
    if(!wait.classList.contains('hidden'))wait.classList.add('hidden');
    requestAnimationFrame(draw);
 }
 requestAnimationFrame(draw);
}
function error(e){console.error(e);wait.className='error';wait.textContent='无法初始化三维画面，请使用开启硬件加速的新版 Chrome 或 Edge。'}
main().catch(error);
