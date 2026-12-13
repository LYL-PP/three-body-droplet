import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';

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
palette.push(...db.colours);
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
async function capital(key="capital",precision=10){
 const packed=Uint8Array.from(atob(db[key]),c=>c.charCodeAt(0));
 const data=new DataView(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
 const b=batch();let i=0;
 const number=()=>{i+=2;return data.getInt16(i-2,true)/precision};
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
 vec3 n=normalize(N),v=normalize(cameraPosition-P),l=normalize(vec3(-.59,.807,-.008));
 float nl=max(dot(n,l),0.),h=max(dot(n,normalize(v+l)),0.);
 float rim=pow(max(0.,1.-abs(dot(n,v))),3.);
 vec2 p=vec2(P.x+P.y*.4,P.z+P.y*.17);
 float wear=.72+.32*noise2(p*.045)+.13*noise2(p*.79);
 float ao=.82+.18*smoothstep(-270.,330.,P.z);
 vec3 lit=tint.rgb*wear*ao*(vec3(.048,.074,.118)+nl*vec3(2.58,2.31,1.90)+vec3(.33,.24,.18)*max(0.,dot(n,vec3(-.54,-.75,.35))));
 lit+=vec3(.45,.63,.87)*(pow(h,31.)*.62+rim*.19)*(.17+nl);
 lit+=tint.rgb*vec3(2.,.17,.018)*(exp(-length(P-vec3(${db.wrecks[1].join(',')}))/146.)+.22*exp(-length(P-vec3(${db.wrecks[0].join(',')}))/150.));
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
${noise}
varying vec3 P,N;
varying vec2 tex;
#include <common>
#include <logdepthbuf_pars_fragment>
void main(){
 #include <logdepthbuf_fragment>
 vec3 n=normalize(N),L=normalize(vec3(-.59,.807,-.008));
 float d=dot(n,L),f=pow(1.-max(dot(n,normalize(cameraPosition-P)),0.),6.);
 vec2 t=tex; t+=.0015*vec2(noise2(tex*127.),noise2(tex*93.))+.00043*noise2(tex*351.); vec3 cloud=texture2D(jove,t).rgb*vec3(.30,.158,.078);
 gl_FragColor=vec4(cloud*(.74+max(d,0.)*3.)+vec3(.85,.43,.19)*pow(f,3.),1.);
}`;
const mercuryFS=`
uniform samplerCube env;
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
 c*=mix(vec3(1.),vec3(.50,.92,1.2)+film*.47,.067);
 c+=pow(1.-nv,5.)*vec3(.078,.25,.38);
 c+=pow(1.-nv,22.)*vec3(.57,1.8,3.9);
 gl_FragColor=vec4(c,1.);
}`;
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
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(30,1,.012,1700000);
 cam.up.copy(Z);
 const control=new OrbitControls(cam,canvas);
 control.enableDamping=true;control.dampingFactor=.09;control.zoomToCursor=false;control.screenSpacePanning=true;
 control.minDistance=.035;control.maxDistance=104000;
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
 planet.position.fromArray(db.jupiter);
 planet.quaternion.fromArray(db.jrot);
 planet.scale.set(320000,320000,320000);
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
    gl_FragColor=vec4(vec3(.044,.055,.075)*glow*pow(f,3.)+.0009,0.);
   }`}));
 galaxy.renderOrder=-9;
 scene.add(planet,stars,galaxy);
 const cubeRT=new T.WebGLCubeRenderTarget(1024,{type:T.HalfFloatType,generateMipmaps:false,minFilter:T.LinearFilter});
 const cube=new T.CubeCamera(.015,1700000,cubeRT);scene.add(cube);
 const probe=new T.Group();scene.add(probe);
 const silver=new T.ShaderMaterial({vertexShader:worldVS,fragmentShader:mercuryFS,uniforms:{env:{value:cubeRT.texture}}});
 const water=new T.Mesh(droplet(),silver);probe.add(water);
 probe.position.fromArray(db.focus[0]);probe.quaternion.fromArray(db.attitude);
 const parts=await Promise.all(db.groups.map(async ([key,pos,q,s,precision])=>{
   const geo=await capital(key,precision);
   if(precision===1000){
     const colors=geo.getAttribute('pigment');
     for(let j=0;j<colors.count;j++)if(!colors.getW(j)){
       colors.setXYZ(j,colors.getX(j)*.18,colors.getY(j)*.20,colors.getZ(j)*.23);
     }
   }
   const mesh=new T.Mesh(geo,hull);
   mesh.position.fromArray(pos);mesh.quaternion.fromArray(q);mesh.scale.setScalar(s);scene.add(mesh);
   return mesh;
 }));
 // The two freely rotating debris clouds share the exact centers of the sprays.
 const armorClouds=db.wrecks.map(p=>parts.find(o=>o.position.equals(v(p))));
 if(armorClouds.some(o=>!o))throw new Error('Missing wreck debris');
 const sphere=new T.SphereGeometry(1,48,32);
 function orb(pos,r,color){
   const body=new T.Mesh(sphere,new T.MeshBasicMaterial({color:new T.Color(...color)}));
   body.position.fromArray(pos);body.scale.setScalar(r);scene.add(body);return body;
 }
 const sol=orb(db.sun,5160,[95,76,49]);
 const moon=new T.Mesh(sphere,new T.ShaderMaterial({vertexShader:worldVS,fragmentShader:`
   varying vec3 N,P;
   #include <common>
   #include <logdepthbuf_pars_fragment>
   void main(){
     #include <logdepthbuf_fragment>
     float i=max(0.,dot(normalize(N),normalize(vec3(-.75,-.08,.52))));
     gl_FragColor=vec4(vec3(.27,.32,.4)*(.015+i*i),1.);
   }`}));
 moon.position.fromArray(db.moon);moon.scale.setScalar(3170);scene.add(moon);
 const lights=db.points.map(([p,r,m])=>orb(p,r,palette[m]));
 const beacons=lights.filter((o,i)=>[8,10].includes(db.points[i][2]));
 for(const beacon of beacons)beacon.userData.base=beacon.material.color.clone();
 const glint=orb(db.focus[0],12.8,palette[24]);
 const Y=new V(0,1,0),dummy=new T.Object3D();
 const ice=new T.InstancedMesh(new T.OctahedronGeometry(),new T.MeshBasicMaterial({color:0x6e7a8a}),db.dust.length);
 db.dust.forEach(([x,y,z,r],i)=>{
   dummy.position.set(x,y,z);dummy.scale.set(r,r*.67,r*1.6);dummy.updateMatrix();ice.setMatrixAt(i,dummy.matrix);
 });
 scene.add(ice);
 const sprays=db.wrecks.map((center,n)=>{
   const items=db.sparks.filter(s=>s[0]===n);
   const spray=new T.InstancedMesh(new T.CylinderGeometry(.6,1,1,5),new T.MeshBasicMaterial(),items.length);
   spray.position.fromArray(center);
   items.forEach(([,x,y,z,a,b,c,r,m],i)=>{
     const dir=new V(a,b,c);
     dummy.position.set(x,y,z).addScaledVector(dir,.5);dummy.scale.set(r,dir.length(),r);
     dummy.quaternion.setFromUnitVectors(Y,dir.normalize());dummy.updateMatrix();
     spray.setMatrixAt(i,dummy.matrix);spray.setColorAt(i,new T.Color(...palette[m]));
   });
   scene.add(spray);return spray;
 });
 const amber=[];
 for(const [a,b,m,r0,r1,fade] of db.paths){
   const delta=v(b).sub(v(a)),len=delta.length(),mat=new T.MeshBasicMaterial({color:new T.Color(...palette[m])});
   if(m===21)amber.push(mat);
   const profile=[];
   for(let j=0;j<=48;j++){
     const t=j/48,low=Math.min(r0,r1),high=Math.max(r0,r1);
     let r=T.MathUtils.lerp(r0,r1,t);
     if(low<.01&&high>1)r=(low+high*Math.min(1,(r0>r1?1-t:t)*6))*(m===21?.59:1);
     profile.push(new T.Vector2(r*(fade?.12+.88*t:1),len*t));
   }
   const tube=new T.Mesh(new T.LatheGeometry(profile,10),mat);
   tube.position.fromArray(a);tube.quaternion.setFromUnitVectors(Y,delta.normalize());scene.add(tube);
   // Subpixel continuity at fleet distances; the close-up still uses the tapered mesh.
   if(len>1){
     const line=new T.Line(new T.BufferGeometry().setFromPoints([v(a),v(b)]),
       new T.LineBasicMaterial({color:mat.color.clone().multiplyScalar(.46)}));
     scene.add(line);
   }
 }
 const target=new T.WebGLRenderTarget(innerWidth,innerHeight,{type:T.HalfFloatType,samples:2});
 // A short two-pass Gaussian keeps pin lights sharp and avoids wide, square bloom halos.
 const glowA=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false}),glowB=glowA.clone();
 const vertexShader=`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`;
 const blur=new ShaderPass({
   uniforms:{tDiffuse:{value:null},stepUV:{value:new T.Vector2()},first:{value:true}},
   vertexShader,fragmentShader:`varying vec2 st;uniform sampler2D tDiffuse;uniform vec2 stepUV;uniform bool first;
     void main(){
       vec3 sum=vec3(0.);
       for(int i=-6;i<=6;i++){
         float f=float(i);vec3 c=texture2D(tDiffuse,st+stepUV*f).rgb;
         if(first)c=min(c,vec3(22.))*smoothstep(3.85,7.,dot(c,vec3(.21,.72,.07)));
         sum+=c*exp(-.125*f*f);
       }
       gl_FragColor=vec4(sum*.2,1.);
     }`
 });
 const grade=new ShaderPass({
   uniforms:{tDiffuse:{value:null},bloom:{value:null},sunUV:{value:new T.Vector2()},aspect:{value:1},shine:{value:0}},
   vertexShader,
   fragmentShader:`varying vec2 st;uniform sampler2D tDiffuse,bloom;uniform vec2 sunUV;uniform float aspect,shine;
     void main(){
       vec3 c=texture2D(tDiffuse,st).rgb+.095*texture2D(bloom,st).rgb;
       vec2 d=(st-sunUV)*vec2(aspect,1.);
       float beam=exp(-abs(d.y)*530.-abs(d.x)*10.);
       c+=shine*vec3(1.,.78,.49)*(beam*.53+.43*exp(-length(d)*44.));
       float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))-.5;
       c*=1.-.18*smoothstep(.3,.75,length(st-.5))+.019*grain;
       gl_FragColor=vec4(c,1.);
       #include <tonemapping_fragment>
       #include <colorspace_fragment>
     }`
 });
 grade.uniforms.bloom.value=glowB.texture;grade.renderToScreen=true;
 function develop(){
   renderer.setRenderTarget(target);renderer.render(scene,cam);
   blur.uniforms.first.value=true;blur.uniforms.stepUV.value.set(1/glowA.width,0);
   blur.render(renderer,glowA,target);
   blur.uniforms.first.value=false;blur.uniforms.stepUV.value.set(0,1/glowA.height);
   blur.render(renderer,glowB,glowA);
   grade.render(renderer,null,target);
 }
 const shots=db.cams.map(([eye,t,mm,r])=>({eye:v(eye),target:v(t),focal:mm,roll:r*rad}));
 const anchors=db.focus.map(v);
 const names=['水滴','超级旗舰','断舰穿刺点','舰队全景'];
 let roll=0,focal=43,cruise=false,fly=null,moving=false,elapsed=0,hidden=false,quality=1;
 const keys=new Set();
 const btns=['舰桥视角','日食全景','水滴镜面','穿刺动线'].map((name,i)=>{
   const b=document.createElement('button');b.className='shot';b.title=`${i+1} · ${name}`;
   b.innerHTML=`<img alt="" src="data:image/jpeg;base64,${db.stills[i]}"><span><span class="key">CAM 0${i+1}</span>${name}</span>`;
   b.onclick=()=>choose(i);$('.shots').append(b);return b;
 });
 function menu(open){$('#options').hidden=!open;$('#focus').setAttribute('aria-expanded',String(open))}
 $('#focus').onclick=()=>menu($('#options').hidden);
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('.anchor'))menu(false)});
 const choices=names.map((name,i)=>{
   const b=document.createElement('button');b.textContent=name;
   b.onclick=()=>{
     menu(false);
     const offset=[[-1.55,6.3,2.3],[2100,-6250,1500],[410,-1120,490],[5100,-16400,6900]][i];
     go({eye:anchors[i].clone().add(v(offset)),target:anchors[i],roll:0,focal:i===0?50:39},i);
   };
   $('#options').append(b);return b;
 });
 function mark(which,anchor){
   btns.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===which)));
   choices.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===anchor)));
   $('#focus b').textContent=names[anchor]||'自由视点';
 }
 function interrupt(){
   if(fly){fly=null;mark(-1,-1)}
   if(cruise){cruise=false;press('#cruise',false)}
 }
 function go(s,anchor,which=-1,instant=false){
   interrupt();mark(which,anchor);
   // Drain old damping without disabling controls or carrying a pan into the next shot.
   const old=cam.position.clone(),pivot=control.target.clone();
   control.enableDamping=false;control.update();control.enableDamping=true;
   if(instant){
     cam.position.copy(s.eye);control.target.copy(s.target);roll=s.roll;focal=s.focal;return;
   }
   cam.position.copy(old);control.target.copy(pivot);
   const from=old.sub(pivot),to=s.eye.clone().sub(s.target);
   const a=from.length(),b=to.length();
   const q=new T.Quaternion().setFromUnitVectors(from.normalize(),to.normalize());
   fly={start:performance.now(),s,pivot,from,q,a,b,r:roll,f:focal};
 }
 function choose(i,instant=false){go(shots[i],[3,3,0,3][i],i,instant)}
 function travel(now){
   const {start,s,pivot,from,q,a,b,r,f}=fly;
   const t=clamp((now-start)/1200,0,1),u=t*t*(3-2*t);
   const distance=a*Math.pow(b/a,u);
   const blend=Math.abs(b-a)<.01?u:(distance-a)/(b-a);
   control.target.lerpVectors(pivot,s.target,blend);
   const dir=from.clone().applyQuaternion(new T.Quaternion().slerp(q,u));
   cam.position.copy(control.target).addScaledVector(dir,distance);
   focal=T.MathUtils.lerp(f,s.focal,u);roll=T.MathUtils.lerp(r,s.roll,u);
   if(t===1){cam.position.copy(s.eye);control.target.copy(s.target);fly=null}
 }
 window.addEventListener('pointermove',interrupt,{passive:true});
 canvas.addEventListener('pointerdown',interrupt,true);
 window.addEventListener('wheel',interrupt,{capture:true,passive:true});
 control.addEventListener('start',interrupt);
 function resize(){
   const w=innerWidth,h=innerHeight,pixel=Math.min(devicePixelRatio,1920/Math.max(w,h))*quality;
   cam.aspect=w/h;grade.uniforms.aspect.value=cam.aspect;
   renderer.setPixelRatio(pixel);renderer.setSize(w,h);
   target.setSize(canvas.width,canvas.height);
   for(const rt of [glowA,glowB])rt.setSize(Math.ceil(canvas.width*.5),Math.ceil(canvas.height*.5));
 }
 window.addEventListener('resize',resize);resize();
 function visibility(){
   hidden=!hidden;menu(false);document.body.classList.toggle('cinema',hidden);
   for(const s of ['header','footer'])$(s).inert=hidden;
 }
 $('#hide').onclick=visibility;canvas.ondblclick=visibility;
 $('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{notice('请使用浏览器的全屏模式')}};
 $('#wire').onclick=()=>{silver.wireframe=hull.wireframe=!hull.wireframe;press('#wire',hull.wireframe)};
 $('#cruise').onclick=()=>{if(cruise)interrupt();else{interrupt();cruise=true;press('#cruise',true)}};
 $('#time').onclick=()=>{
   moving=!moving;press('#time',moving);$('#time b').textContent=moving?'0.05× 子弹时间':'完全定格';
 };
 let audio;
 $('#sound').onclick=async()=>{
   try{
     if(!audio)audio=soundscape();
     const on=$('#sound').getAttribute('aria-pressed')!=='true';
     if(on)await audio.resume();else await audio.suspend();
     press('#sound',on);
   }catch{notice('当前浏览器未允许音频播放')}
 };
 document.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return;
   if(/^Digit[1-4]$/.test(e.code))choose(+e.code[5]-1);
   if(/^Key[WASDQE]$/.test(e.code)||e.key==='Shift'){interrupt();keys.add(e.code)}
   const b={KeyC:'#cruise',KeyX:'#wire',KeyH:'#hide',KeyF:'#full',Space:'#time',KeyM:'#sound'}[e.code];
   if(b){e.preventDefault();$(b).click()}
   if(e.key==='Escape'){menu(false);if(hidden)visibility()}
 });
 document.addEventListener('keyup',e=>keys.delete(e.code));
 window.addEventListener('blur',()=>keys.clear());
 function steer(dt){
   const axis=(a,b)=>Number(keys.has('Key'+a))-Number(keys.has('Key'+b));
   const step=cam.getWorldDirection(new V()).multiplyScalar(axis('W','S'))
     .addScaledVector(new V(1,0,0).applyQuaternion(cam.quaternion),axis('D','A')).addScaledVector(Z,axis('E','Q'));
   if(!step.lengthSq())return;
   const boost=keys.has('ShiftLeft')||keys.has('ShiftRight');
   step.setLength(clamp(control.getDistance()*.52,1.4,5200)*dt*(boost?6:1));
   cam.position.add(step);control.target.add(step);
   if($('#focus b').textContent!=='自由视点')mark(-1,-1);
 }
 function animate(t){
   sprays.forEach((s,i)=>{
     s.scale.setScalar(1+(.13+i*.12)*(1-Math.exp(-t*1.75)));
     armorClouds[i].rotation.set(t*.027,t*.016,t*(i?-.043:.034));
   });
   beacons.forEach((o,i)=>o.material.color.copy(o.userData.base).multiplyScalar(.25+1.3*Math.pow(.5+.5*Math.cos(6*t+i*2),6)));
   amber.forEach(m=>m.color.fromArray(palette[21]).multiplyScalar(.94+.06*Math.cos(t*41)));
   $('#state').textContent=`T + ${(t+.5).toFixed(3)} s`;
 }
 // The reflector is fixed in space. Refresh only changed world data, never the camera orbit.
 let captured=-1,face=0;
 function capture(){
   const wire=hull.wireframe;hull.wireframe=false;
   probe.visible=false;glint.visible=false;stars.material.opacity=.07;
   if(captured<0){
     cube.position.copy(probe.position);cube.update(renderer,scene);
   }else{
     renderer.setRenderTarget(cubeRT,face);
     renderer.render(scene,cube.children[face]);
     renderer.setRenderTarget(null);face=(face+1)%6;
   }
   stars.material.opacity=.63;probe.visible=true;hull.wireframe=wire;captured=elapsed;
 }
 choose(1,true);
 let prev=performance.now(),counter=0,stamp=prev,warmup=15,low=0;
 function draw(now){
   const dt=clamp((now-prev)*.001,0,.08);prev=now;
   if(fly)travel(now);
   if(keys.size)steer(dt);
   if(cruise){
     const offset=cam.position.clone().sub(control.target).applyAxisAngle(Z,dt*.071);
     cam.position.copy(control.target).add(offset);
   }
   control.update(dt);cam.lookAt(control.target);cam.rotateZ(roll);
   cam.fov=2*Math.atan(18/(focal*Math.min(cam.aspect,1.9)))/rad;
   cam.updateProjectionMatrix();cam.updateMatrixWorld();
   if(moving){elapsed+=dt*.05;animate(elapsed)}
   const distance=cam.position.distanceTo(probe.position);
   if(captured<0||(distance<60&&elapsed-captured>.009))capture();
   glint.visible=distance>900;glint.scale.setScalar(12.8*T.MathUtils.smoothstep(distance,900,5400));
   const uv=sol.position.clone().project(cam);
   grade.uniforms.sunUV.value.set(uv.x*.5+.5,uv.y*.5+.5);
   const d=sol.position.clone().sub(cam.position).normalize(),j=planet.position.clone().sub(cam.position);
   grade.uniforms.shine.value=uv.z<1&&uv.z>0?T.MathUtils.smoothstep(j.cross(d).length(),317000,321000):0;
   develop();
   if(warmup>0){stamp=now;warmup--}
   else if(++counter>0&&now-stamp>1350){
     const fps=counter*1000/(now-stamp);$('#fps').textContent=Math.round(fps)+' FPS';
     low=fps<48&&!document.hidden?low+1:0;
     if(low>=2&&quality>.67){quality=Math.max(.66,quality*.88);resize();low=0}
     counter=0;stamp=now;
   }
   if(!wait.classList.contains('hidden'))wait.classList.add('hidden');
   requestAnimationFrame(draw);
 }
 if(location.hash==='#verify')window.inspectScene=()=>({
   eye:cam.position.toArray(),target:control.target.toArray(),elapsed,flying:!!fly,cruise,
   scale:sprays[1].scale.x,sound:audio?.state,quality,wire:hull.wireframe,reflection:captured,
   lights:lights.map(o=>o.material.color.toArray()),rotations:parts.map(o=>o.quaternion.toArray())
 });
 requestAnimationFrame(draw);
}
function soundscape(){
 const ctx=new AudioContext(),mix=ctx.createGain();
 mix.gain.value=.0001;mix.gain.exponentialRampToValueAtTime(.18,ctx.currentTime+1.5);mix.connect(ctx.destination);
 function tone(hz,volume,dest){
   const osc=ctx.createOscillator(),gain=ctx.createGain();osc.frequency.value=hz;gain.gain.value=volume;
   osc.connect(gain).connect(dest);osc.start();
 }
 tone(35,.48,mix);tone(35.17,.29,mix);tone(70.04,.13,mix);tone(104.8,.042,mix);
 const noise=ctx.createBuffer(1,ctx.sampleRate*4,ctx.sampleRate),data=noise.getChannelData(0);
 for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
 const src=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),distort=ctx.createWaveShaper(),radio=ctx.createGain();
 src.buffer=noise;src.loop=true;filter.type='bandpass';filter.frequency.value=930;filter.Q.value=5;
 distort.curve=Float32Array.from({length:257},(_,i)=>Math.tanh((i-128)*.032));
 radio.gain.value=.024;tone(.17,.017,radio.gain);tone(.094,215,filter.frequency);
 src.connect(filter).connect(distort).connect(radio).connect(mix);src.start();
 return ctx;
}
function error(e){console.error(e);wait.className='error';wait.textContent='无法初始化三维画面，请使用开启硬件加速的新版 Chrome 或 Edge。'}
main().catch(error);
