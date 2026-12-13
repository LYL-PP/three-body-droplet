import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';

const db = window.ARCHIVE;
const $ = selector => document.querySelector(selector);
const canvas = $('#space'), wait = $('#wait');
const press = (element, active) => element.setAttribute('aria-pressed', String(active));
const V = T.Vector3, Q = T.Quaternion, Z = new V(0, 0, 1);
const vec = a => new V(...a);
const {clamp, lerp, degToRad, radToDeg} = T.MathUtils;
const far = 1800000;
let toastTimer;
function notice(message) {
  clearTimeout(toastTimer);
  $('#toast').textContent = message;
  $('#toast').classList.remove('hidden');
  toastTimer = setTimeout(() => $('#toast').classList.add('hidden'), 1900);
}

// Each record has two CCW caps. Duplicate the rim for each side so machined
// edges stay sharp; the glass index range is drawn after opaque interiors.
async function unpack(key, precision) {
  const bytes = Uint8Array.from(atob(db[key]), c => c.charCodeAt(0));
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
  const data = new DataView(await new Response(stream).arrayBuffer());
  let vertexCount = 0, solid = 0, clear = 0;
  for (let i = 0; i < data.byteLength;) {
    const n = data.getUint8(i), m = data.getUint8(i + 1);
    i += 2 + 24 * n;
    if (n < 3 || !db.palette[m] || i > data.byteLength) throw Error(`Invalid section in ${key}`);
    vertexCount += 6 * n;
    const count = 12 * (n - 1);
    if (db.palette[m][6]) clear += count;
    else solid += count;
  }
  const positions = new Float32Array(vertexCount * 3);
  const paint = new Uint8Array(vertexCount);
  const Index = vertexCount > 65535 ? Uint32Array : Uint16Array;
  const indices = new Index(solid + clear);
  const copy = (to, from) => positions.copyWithin(3 * to, 3 * from, 3 * from + 3);
  let i = 0, base = 0, opaqueAt = 0, glassAt = solid;
  while (i < data.byteLength) {
    const n = data.getUint8(i++), m = data.getUint8(i++);
    const glass = db.palette[m][6];
    let at = glass ? glassAt : opaqueAt;
    paint.fill(m, base, base + 6 * n);
    for (let k = 0; k < 6 * n; k++, i += 4) {
      positions[3 * base + k] = data.getInt32(i, true) / precision;
    }
    const top = base + n;
    for (let j = 1; j < n - 1; j++) {
      indices[at++] = base; indices[at++] = base + j + 1; indices[at++] = base + j;
      indices[at++] = top; indices[at++] = top + j; indices[at++] = top + j + 1;
    }
    for (let j = 0; j < n; j++) {
      const k = (j + 1) % n, side = top + n + j * 4;
      copy(side, base + j);
      copy(side + 1, base + k);
      copy(side + 2, top + k);
      copy(side + 3, top + j);
      indices[at++] = side; indices[at++] = side + 1; indices[at++] = side + 2;
      indices[at++] = side; indices[at++] = side + 2; indices[at++] = side + 3;
    }
    if (glass) glassAt = at;
    else opaqueAt = at;
    base += 6 * n;
  }
  const geometry = new T.BufferGeometry();
  geometry.setAttribute('position', new T.BufferAttribute(positions, 3));
  geometry.setAttribute('paintId', new T.BufferAttribute(paint, 1));
  geometry.setIndex(new T.BufferAttribute(indices, 1));
  if (solid) geometry.addGroup(0, solid, 0);
  if (clear) geometry.addGroup(solid, clear, 1);
  geometry.computeVertexNormals();
  geometry.computeBoundingSphere();
  return geometry;
}

const noise = `
float hash(vec2 a) {
  vec3 p = fract(a.xyx * .1031);
  p += dot(p, p.yzx + 33.33);
  return fract((p.x + p.y) * p.z);
}
float noise2(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1,0)), f.x),
             mix(hash(i + vec2(0,1)), hash(i + 1.), f.x), f.y);
}`;

const worldVS = `
#include <common>
#include <logdepthbuf_pars_vertex>
varying vec3 P, N;
varying vec2 tex;
#ifdef HULL
  attribute float paintId;
  uniform vec4 paints[${2 * db.palette.length}];
  flat varying vec4 tint;
  flat varying vec2 surface;
#endif
void main() {
  vec4 point = vec4(position, 1.);
  vec3 direction = normal;
  #ifdef USE_INSTANCING
    point = instanceMatrix * point;
    direction = mat3(instanceMatrix) * direction;
  #endif
  #ifdef HULL
    int i = int(paintId) * 2;
    tint = paints[i];
    surface = paints[i+1].xy;
  #endif
  tex = uv;
  P = (modelMatrix * point).xyz;
  N = normalize(mat3(modelMatrix) * direction);
  gl_Position = projectionMatrix * (modelViewMatrix * point);
  #include <logdepthbuf_vertex>
}`;

const hullFS = `
#include <common>
#include <logdepthbuf_pars_fragment>
flat varying vec4 tint;
flat varying vec2 surface;
varying vec3 P, N;
uniform vec3 keyLight;
uniform vec4 lamps[${Math.max(1, db.lamps.length)}];
uniform float power[${Math.max(1, db.lamps.length)}];
${noise}
void main() {
  #include <logdepthbuf_fragment>
  if (tint.a > 0.) {
    gl_FragColor = vec4(tint.rgb * (.65*tint.a + .15 * sqrt(tint.a)), 1.);
    return;
  }
  vec3 n = normalize(N), v = normalize(cameraPosition - P);
  float nl = max(dot(n, keyLight), 0.);
  float nv = clamp(dot(n,v), 0., 1.);
  float halfCos = max(dot(n, normalize(keyLight + v)), 0.);
  vec2 p = P.xz + P.y * vec2(.47, .27);
  float grain = .7 * noise2(p * .094) + .3 * noise2(p * 1.25);
  float rough = clamp(surface.y * (.65 + .78 * grain), .08, .9);
  float metal = surface.x;
  float gloss = pow(halfCos, min(390., 9. / (rough * rough)));
  float rim = pow(1. - nv, 4.);
  vec3 cold = vec3(1.26, 1.45, 1.74);
  vec3 fill = vec3(.42,.26,.16) * max(dot(n,vec3(.27,-.52,-.81)),0.);
  vec3 albedo = tint.rgb * (.42 + .70 * grain);
  vec3 color = albedo * (vec3(.068,.103,.15) + fill + nl * cold * (1. - .44 * metal));
  vec3 specular = mix(vec3(.06), albedo, metal);
  color += cold * nl * specular * gloss * (3.6 - 2.8 * rough);
  color += vec3(.17,.25,.36) * rim * (.35 + metal);
  float amber = 0.;
  for (int i = 0; i < ${db.lamps.length}; i++) {
    vec3 delta = lamps[i].xyz - P;
    float d2 = dot(delta, delta);
    float r2 = d2 * lamps[i].w;
    float incidence = max(0., dot(n, delta) * inversesqrt(max(d2, .0001)));
    float spill = (1. - smoothstep(4., 25., r2)) * (1.16 / (.16 + r2));
    amber += power[i] * spill * (.32 + .68 * incidence);
  }
  float cavity = smoothstep(246.,390.,-P.y);
  float deck = smoothstep(0.,65.,max(abs(P.z+52.)-72.,abs(P.x+45.)-365.));
  color *= .8 * max(deck,.13+.87*cavity);
  color += vec3(1., .207, .034) * (albedo + .007) * amber * .084;
  #ifdef GLASS
    color += vec3(.034,.088,.13) * (.4 + 2. * rim);
    gl_FragColor = vec4(color, .47 + .4 * rim);
  #else
    gl_FragColor = vec4(color, 1.);
  #endif
}`;

async function addFleet(scene, keyLight) {
  const paints = db.palette.flatMap(([r,g,b,metal,rough,emission]) =>
    [new T.Vector4(r,g,b,emission), new T.Vector4(metal,rough,0,0)]);
  const uniforms = {
    paints: {value: paints}, keyLight,
    lamps: {value: db.lamps.map(([x,y,z,r]) => new T.Vector4(x,y,z,1/(r*r)))},
    power: {value: db.lamps.map(l => l[4])}
  };
  const common = {vertexShader: worldVS, fragmentShader: hullFS, uniforms};
  const materials = [
    new T.ShaderMaterial({...common, defines: {HULL: 1}}),
    new T.ShaderMaterial({...common, defines: {HULL: 1, GLASS: 1}, transparent: true, depthWrite: false})
  ];
  const groups = new Map();
  for (const [key, pos, q, scale, precision] of db.groups) {
    if (!groups.has(key)) groups.set(key, {geometry: unpack(key, precision), transforms: []});
    groups.get(key).transforms.push(new T.Matrix4().compose(
      vec(pos), new Q(...q).normalize(), new V().setScalar(scale)
    ));
  }
  for (const {geometry, transforms} of groups.values()) {
    const geo = await geometry;
    const mesh = transforms.length === 1 ? new T.Mesh(geo, materials)
      : new T.InstancedMesh(geo, materials, transforms.length);
    if (mesh.isInstancedMesh) transforms.forEach((m,i) => mesh.setMatrixAt(i,m));
    else mesh.applyMatrix4(transforms[0]);
    scene.add(mesh);
  }
  return materials;
}

async function addMarkings(scene, loader) {
  const decals = new T.Group();
  const textures = new Map();
  for (const [name, corners] of db.marks) {
    if (!textures.has(name)) {
      const map = await loader.loadAsync('data:image/png;base64,' + db.images[name]);
      map.colorSpace = T.SRGBColorSpace;
      map.anisotropy = 8;
      textures.set(name, new T.MeshBasicMaterial({
        map, alphaTest: .30, side: T.DoubleSide,
        polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2
      }));
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute('position', new T.Float32BufferAttribute(corners.flat(), 3));
    geo.setAttribute('uv', new T.Float32BufferAttribute([0,0, 1,0, 1,1, 0,1], 2));
    geo.setIndex([0,1,2, 0,2,3]);
    decals.add(new T.Mesh(geo, textures.get(name)));
  }
  scene.add(decals);
  return decals;
}

const planetFS = `
#include <common>
#include <logdepthbuf_pars_fragment>
uniform sampler2D jove;
uniform mat3 toAtlas;
uniform bool inMirror;
uniform vec3 keyLight;
varying vec3 P, N;
varying vec2 tex;
${noise}
void main() {
  #include <logdepthbuf_fragment>
  vec3 n = normalize(N);
  float day = max(dot(n,keyLight),0.);
  float edge = 1. - clamp(dot(n,normalize(cameraPosition-P)),0.,1.);
  vec3 local = toAtlas*n;
  vec2 t = inMirror ? tex : vec2(.395+1.06*local.y+.085*local.z, .46-.255*local.y+.785*local.z);
  t += .0031 * vec2(noise2(t*83.), noise2(t*93.)) + .0008 * noise2(t*310.);
  vec3 clouds = texture2D(jove,t).rgb * vec3(.23,.146,.092);
  vec3 rim = vec3(.82,.85,.89) * pow(edge, 17.);
  gl_FragColor = vec4(clouds * (.77 + day * 1.52) + rim, 1.);
}`;

function starfield() {
  let seed = 295;
  const random = () => (seed = (Math.imul(1664525,seed) + 1013904223) >>> 0) / 4294967296;
  const points = [], colors = [], axis = new V(.38,.128,.916).normalize();
  for (let i = 0; i < 30000; i++) {
    const a = random() * 2 * Math.PI, z = random()*2 - 1, r = Math.sqrt(1-z*z);
    const d = new V(r*Math.cos(a), r*Math.sin(a), z);
    if (i > 17500) d.addScaledVector(axis, -d.dot(axis)+(random()+random()+random()-1.5)*.14).normalize();
    points.push(...d.multiplyScalar(1590000).toArray());
    const b = (.028 + Math.pow(random(),7)*1.4) * (i > 17500 ? .23 : 1);
    colors.push(b*(.7+.45*random()), b*.94, b*(.85+.35*random()));
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute(points, 3));
  geo.setAttribute('color', new T.Float32BufferAttribute(colors, 3));
  return new T.Points(geo, new T.PointsMaterial({
    size: 1.1, sizeAttenuation: false, vertexColors: true, opacity: .53,
    depthWrite: false, transparent: true, blending: T.AdditiveBlending
  }));
}

async function addSky(scene, loader, keyLight) {
  const tex = await loader.loadAsync('data:image/jpeg;base64,' + db.planet);
  tex.colorSpace = T.SRGBColorSpace;
  tex.wrapS = T.RepeatWrapping;
  tex.wrapT = T.MirroredRepeatWrapping;
  const toAtlas = new T.Matrix3().setFromMatrix4(new T.Matrix4().makeRotationFromQuaternion(new Q(...db.jrot).invert()));
  const planet = new T.Mesh(new T.SphereGeometry(1, 224, 112).rotateX(Math.PI/2),
    new T.ShaderMaterial({vertexShader: worldVS, fragmentShader: planetFS,
      uniforms: {jove: {value: tex}, keyLight, toAtlas: {value:toAtlas}, inMirror: {value:false}}}));
  planet.onBeforeRender = (renderer,scene,cam) => {
    planet.material.uniforms.inMirror.value = !!renderer.getRenderTarget()?.isWebGLCubeRenderTarget;
  };
  planet.position.fromArray(db.jupiter);
  planet.quaternion.fromArray(db.jrot).normalize();
  planet.scale.setScalar(db.radius);
  const sun = new T.Mesh(new T.SphereGeometry(1900, 48, 32),
    new T.MeshBasicMaterial({color: new T.Color(24, 20, 15)}));
  sun.position.fromArray(db.sun);
  const stars = starfield();
  scene.add(planet, sun, stars);
  return {sun, stars};
}

const silverFS = `
#include <common>
#include <logdepthbuf_pars_fragment>
uniform samplerCube env;
varying vec3 P, N;
void main() {
  #include <logdepthbuf_fragment>
  vec3 v = normalize(cameraPosition-P), n = normalize(N);
  vec3 r = reflect(-v,n);
  float edge = 1. - clamp(dot(n,v),0.,1.);
  vec4 sampleEnv = textureCube(env,r);
  vec3 reflection = sampleEnv.rgb;
  // Compress only hot reflections, preserving the colour of each light.
  float peak = max(reflection.r,max(reflection.g,reflection.b));
  reflection *= 1.25 / (1. + .33 * peak);
  // Only rays that escape the scene see the soft sky reflection.
  float y = dot(r,vec3(.17,-.284,.944))*.5+.5;
  float light = .12+1.33*smoothstep(-.51,.64,dot(r,vec3(.51,.85,-.12)));
  float silver = .019 + .27*exp(-abs(y-.117)*9.) + .083*exp(-abs(y-.65)*9.);
  silver += .73*exp(-abs(y-.803)*17.) + .16*exp(-abs(y-.79)*6.);
  vec3 ridge = vec3(.61,.79,1.) * silver * light * (1.-sampleEnv.a);
  vec3 fresnel = pow(edge,10.)*vec3(.064,.128,.175) + pow(edge,32.)*vec3(.093,.202,.26);
  gl_FragColor = vec4(reflection + ridge + fresnel, 1.);
}`;

function droplet() {
  const points = [];
  const curves = [
    [[-1.54,0],[-.88,.068],[.17,.55],[.892,.55]],
    [[.892,.55],[1.244,.55],[1.54,.333],[1.54,0]]
  ];
  for (const curve of curves) {
    const spline = new T.CubicBezierCurve(...curve.map(([x,r]) => new T.Vector2(r,x)));
    const run = spline.getPoints(112);
    if (points.length) run.shift();
    points.push(...run);
  }
  const s = 3.5 / 3.08;
  return new T.LatheGeometry(points,192).rotateZ(-Math.PI/2).scale(s,s,s);
}

function makeReflector(renderer, scene, hull, decals, stars) {
  const size = Math.min(renderer.capabilities.maxCubemapSize, matchMedia('(pointer: coarse)').matches ? 1024 : 1536);
  const target = new T.WebGLCubeRenderTarget(size, {
    type: T.HalfFloatType, generateMipmaps: false, minFilter: T.LinearFilter
  });
  const cube = new T.CubeCamera(.015, far, target);
  const silver = new T.ShaderMaterial({
    vertexShader: worldVS, fragmentShader: silverFS, uniforms: {env: {value: target.texture}}
  });
  const drop = new T.Mesh(droplet(), silver);
  scene.add(drop);

  // Nothing in the reflected scene moves. An orbit needs no recapture.
  // Refresh one face at a time in transit, then all six on arrival or interruption.
  let complete = false, face = 0, last = -Infinity;
  function capture(now, inTransit) {
    if (complete && cube.position.equals(drop.position)) return;
    if (inTransit && now - last < 30) return;
    drop.visible = false;
    decals.visible = true;
    for (const mat of hull) mat.wireframe = false;
    stars.material.opacity = .055;
    cube.position.copy(drop.position);
    if (!inTransit || last === -Infinity) {
      cube.update(renderer, scene);
      complete = true;
    } else {
      cube.updateMatrixWorld();
      renderer.setRenderTarget(target, face);
      renderer.render(scene, cube.children[face]);
      renderer.setRenderTarget(null);
      face = (face + 1) % 6;
      complete = false;
    }
    last = now;
    stars.material.opacity = .53;
    for (const mat of hull) mat.wireframe = silver.wireframe;
    decals.visible = !silver.wireframe;
    drop.visible = true;
  }
  return {drop, capture, cube};
}

function makePipeline(renderer, scene, camera, sun) {
  const target = new T.WebGLRenderTarget(1, 1, {type: T.HalfFloatType, samples: 2});
  const glowA = new T.WebGLRenderTarget(1, 1, {type: T.HalfFloatType, depthBuffer: false});
  const glowB = glowA.clone();
  const vertexShader = `
    varying vec2 st;
    void main() { st = uv; gl_Position = vec4(position.xy,0.,1.); }`;
  const blur = new ShaderPass({
    uniforms: {tDiffuse: {value: null}, stepUV: {value: new T.Vector2()}, first: {value: true}},
    vertexShader,
    fragmentShader: `
      varying vec2 st;
      uniform sampler2D tDiffuse;
      uniform vec2 stepUV;
      uniform bool first;
      void main() {
        vec3 sum = vec3(0.);
        for (int i = -5; i <= 5; i++) {
          float f = float(i);
          vec3 c = texture2D(tDiffuse,st + stepUV*f).rgb;
          if (first) c = min(c,vec3(12.)) * smoothstep(2.8,6.,dot(c,vec3(.21,.72,.07)));
          sum += c * exp(-.16*f*f);
        }
        gl_FragColor = vec4(sum*.226,1.);
      }`
  });
  const grade = new ShaderPass({
    uniforms: {
      tDiffuse: {value: null}, bloom: {value: null},
      sunUV: {value: new T.Vector2()}, aspect: {value: 1}, shine: {value: false}
    },
    vertexShader,
    fragmentShader: `
      varying vec2 st;
      uniform sampler2D tDiffuse, bloom;
      uniform vec2 sunUV;
      uniform float aspect;
      uniform bool shine;
      void main() {
        vec3 c = texture2D(tDiffuse,st).rgb + .051 * texture2D(bloom,st).rgb;
        if (shine) {
          // A dark central sample means the solar disc is occluded.
          float visible = smoothstep(8.,15.,texture2D(tDiffuse,sunUV).b);
          vec2 d = (st-sunUV) * vec2(aspect,1.);
          float flare = .18 * exp(-abs(d.y)*720. - abs(d.x)*23.) + .29 * exp(-length(d)*64.);
          c += visible * vec3(1.,.83,.61) * flare;
        }
        float grain = fract(52.982 * fract(dot(gl_FragCoord.xy,vec2(.06711,.005837)))) - .5;
        c *= 1. - .16*smoothstep(.3,.75,length(st-.5)) + .017*grain;
        gl_FragColor = vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  // ShaderPass clones its uniforms, including any supplied textures.
  grade.uniforms.bloom.value = glowB.texture;
  grade.renderToScreen = true;
  const uv = new V();
  function resize(quality) {
    const w = innerWidth, h = innerHeight;
    camera.aspect = w / h;
    grade.uniforms.aspect.value = camera.aspect;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1920 / Math.max(w,h)) * quality);
    renderer.setSize(w, h);
    target.setSize(canvas.width, canvas.height);
    for (const rt of [glowA, glowB]) rt.setSize(Math.ceil(canvas.width/2), Math.ceil(canvas.height/2));
  }
  function develop() {
    uv.copy(sun.position).project(camera);
    grade.uniforms.sunUV.value.set(.5 + uv.x*.5, .5 + uv.y*.5);
    grade.uniforms.shine.value = Math.abs(uv.x) < 1 && Math.abs(uv.y) < 1 && uv.z > 0 && uv.z < 1;
    renderer.setRenderTarget(target);
    renderer.render(scene, camera);
    blur.uniforms.first.value = true;
    blur.uniforms.stepUV.value.set(1/glowA.width, 0);
    blur.render(renderer, glowA, target);
    blur.uniforms.first.value = false;
    blur.uniforms.stepUV.value.set(0, 1/glowB.height);
    blur.render(renderer, glowB, glowA);
    grade.render(renderer, null, target);
  }
  return {resize, develop};
}

// Sensor coordinates are independent of the viewport. Interpolating depth per
// millimetre of lens, rather than world XYZ, keeps the foreground in frame.
function onSensor({eye, target, focal, roll}, position, orientation) {
  const view = new Q().setFromRotationMatrix(new T.Matrix4().lookAt(eye, target, Z))
    .multiply(new Q().setFromAxisAngle(Z, roll)).invert();
  const local = position.clone().sub(eye).applyQuaternion(view);
  const scale = -local.z / focal;
  return {x: local.x / scale, y: local.y / scale, scale, q: view.multiply(orientation)};
}

function navigation(cam, drop) {
  const control = new OrbitControls(cam, canvas);
  control.enableDamping = true;
  control.dampingFactor = .09;
  control.screenSpacePanning = true;
  control.minDistance = .035;
  control.maxDistance = 104000;
  const keys = new Set();
  const shots = db.cams.map(([eye, target, mm, roll, pos, q]) => ({
    eye: vec(eye), target: vec(target), focal: mm, roll: degToRad(roll),
    position: vec(pos), orientation: new Q(...q).normalize()
  }));
  let focal = 43, roll = 0, cruise = false, flight = null;

  function menu(open) {
    $('#options').hidden = !open;
    $('#focus').setAttribute('aria-expanded', String(open));
  }
  $('#focus').onclick = () => menu($('#options').hidden);
  document.addEventListener('pointerdown', e => {
    if (!e.target.closest('.anchor')) menu(false);
  });
  const buttons = ['近舷', '热流', '银海', '静轨'].map((name, i) => {
    const b = document.createElement('button');
    b.className = 'shot';
    b.title = `${i+1} · ${name}`;
    b.innerHTML = `<img alt="" src="data:image/jpeg;base64,${db.stills[i]}"><span><span class="key">0${i+1}</span>${name}</span>`;
    b.onclick = () => go(shots[i], i);
    $('.shots').append(b);
    return b;
  });
  const anchors = ['水滴', '主舰 K-01', '轨道全景'];
  const choices = anchors.map((name, i) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => {
      const target = i === 0 ? drop.position.clone() : new V();
      const offset = i === 0 ? cam.position.clone().sub(target).setLength(6.9)
        : i === 1 ? new V(1120,-3950,900) : new V(5450,-14200,6250);
      if (!offset.lengthSq()) offset.set(1,-6.5,2);
      go({eye: target.clone().add(offset), target, roll: 0, focal: [49,38,36][i]}, -1, i);
    };
    $('#options').append(b);
    return b;
  });
  function mark(shot, anchor) {
    buttons.forEach((b,i) => press(b, i === shot));
    choices.forEach((b,i) => press(b, i === anchor));
    $('#focus b').textContent = anchors[anchor] ?? (shot >= 0 ? `机位 0${shot+1}` : '自由视点');
  }
  function interrupt() {
    if (flight) {
      flight = null;
      mark(-1, -1);
    }
    if (cruise) {
      cruise = false;
      press($('#cruise'), false);
    }
  }
  function arrive(s) {
    cam.position.copy(s.eye);
    control.target.copy(s.target);
    focal = s.focal;
    roll = s.roll;
    if (s.position) {
      drop.position.copy(s.position);
      drop.quaternion.copy(s.orientation);
    }
    flight = null;
  }
  function go(s, shot = -1, anchor = -1) {
    interrupt();
    menu(false);
    mark(shot, anchor);
    // Drain leftover damping without changing the first frame of the move.
    const eye = cam.position.clone(), target = control.target.clone();
    control.enableDamping = false;
    control.update();
    control.enableDamping = true;
    cam.position.copy(eye);
    control.target.copy(target);
    const from = eye.clone().sub(target), to = s.eye.clone().sub(s.target);
    const a = from.length(), b = to.length();
    const yaw = Math.atan2(from.y,from.x), turn = Math.atan2(to.y,to.x) - yaw;
    flight = {
      start: performance.now(), s, target, a, b, focal, roll, yaw,
      turn: Math.atan2(Math.sin(turn),Math.cos(turn)),
      low: Math.asin(from.z/a), high: Math.asin(to.z/b)
    };
    if (s.position) {
      const src = onSensor({eye, target, focal, roll}, drop.position, drop.quaternion);
      const dst = onSensor(s, s.position, s.orientation);
      // Free flight may start behind the subject. Keep that handoff continuous.
      if (src.scale > 0 && dst.scale > 0) flight.sensor = {src, dst};
      else flight.world = {pos: drop.position.clone(), q: drop.quaternion.clone()};
    }
  }
  function travel(now) {
    const f = flight;
    const t = clamp((now - f.start) / 1200, 0, 1);
    if (t === 1) return arrive(f.s);
    const u = t*t*(3 - 2*t);
    const distance = f.a * Math.pow(f.b/f.a, u);
    const blend = Math.abs(f.b - f.a) < .01 ? u : (distance - f.a)/(f.b - f.a);
    control.target.lerpVectors(f.target, f.s.target, blend);
    const az = f.yaw + f.turn*u, el = lerp(f.low, f.high, u);
    cam.position.set(Math.cos(el)*Math.cos(az), Math.cos(el)*Math.sin(az), Math.sin(el))
      .multiplyScalar(distance).add(control.target);
    focal = lerp(f.focal, f.s.focal, u);
    roll = lerp(f.roll, f.s.roll, u);
    if (f.sensor) {
      const {src, dst} = f.sensor;
      const scale = src.scale * Math.pow(dst.scale/src.scale, u);
      cam.lookAt(control.target);
      cam.rotateZ(roll);
      drop.position.set(lerp(src.x,dst.x,u), lerp(src.y,dst.y,u), -focal)
        .multiplyScalar(scale).applyQuaternion(cam.quaternion).add(cam.position);
      drop.quaternion.slerpQuaternions(src.q,dst.q,u).premultiply(cam.quaternion);
    } else if (f.world) {
      drop.position.lerpVectors(f.world.pos,f.s.position,u);
      drop.quaternion.slerpQuaternions(f.world.q,f.s.orientation,u);
    }
  }

  window.addEventListener('pointermove', interrupt, {passive: true});
  canvas.addEventListener('pointerdown', interrupt, true);
  window.addEventListener('wheel', interrupt, {capture: true, passive: true});
  control.addEventListener('start', interrupt);
  $('#cruise').onclick = () => {
    const start = !cruise;
    interrupt();
    cruise = start;
    press($('#cruise'), cruise);
  };
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.altKey || e.metaKey || e.repeat) return;
    if (/^Digit[1-4]$/.test(e.code)) go(shots[e.code[5]-1], e.code[5]-1);
    if (/^Key[WASDQE]$/.test(e.code) || e.key === 'Shift') {
      interrupt();
      keys.add(e.code);
    }
    const button = {KeyC:'#cruise', KeyX:'#wire', KeyH:'#hide', KeyF:'#full', KeyM:'#sound'}[e.code];
    if (button) {
      e.preventDefault();
      $(button).click();
    }
    if (e.key === 'Escape') {
      menu(false);
      if (document.body.classList.contains('cinema')) $('#hide').click();
    }
  });
  document.addEventListener('keyup', e => keys.delete(e.code));
  window.addEventListener('blur', () => keys.clear());
  function steer(dt) {
    const axis = (a,b) => Number(keys.has('Key'+a)) - Number(keys.has('Key'+b));
    const step = cam.getWorldDirection(new V()).multiplyScalar(axis('W','S'))
      .addScaledVector(new V(1,0,0).applyQuaternion(cam.quaternion), axis('D','A'))
      .addScaledVector(Z, axis('E','Q'));
    if (!step.lengthSq()) return;
    const boost = keys.has('ShiftLeft') || keys.has('ShiftRight');
    step.setLength(clamp(control.getDistance()*.52,1.4,5200) * dt * (boost ? 6 : 1));
    cam.position.add(step);
    control.target.add(step);
    if ($('#focus b').textContent !== '自由视点') mark(-1,-1);
  }
  function update(now, dt) {
    if (flight) travel(now);
    else if (keys.size) steer(dt);
    if (cruise) cam.position.sub(control.target).applyAxisAngle(Z,dt*.071).add(control.target);
    control.update(dt);
    cam.rotateZ(roll);
    const cinema = document.body.classList.contains('cinema');
    const height = cinema ? innerHeight : innerHeight - Math.min(179,innerHeight*.22);
    cam.fov = radToDeg(2 * Math.atan(18 / (focal * Math.min(cam.aspect,16/9*height/innerHeight))));
    const offset = cinema ? 0 : Math.min(34,innerHeight*.045)*T.MathUtils.smoothstep(control.target.distanceTo(drop.position),0,1);
    cam.setViewOffset(innerWidth,innerHeight,0,offset,innerWidth,innerHeight);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    return !!flight?.s.position;
  }
  arrive(shots[0]);
  mark(0,-1);
  return {update, inspect: () => ({
    eye: cam.position.toArray(), target: control.target.toArray(),
    flying: !!flight, cruise, focal, roll: radToDeg(roll)
  })};
}

function soundscape() {
  const ctx = new AudioContext(), mix = ctx.createGain();
  mix.gain.value = .0001;
  mix.gain.exponentialRampToValueAtTime(.18, ctx.currentTime + 1.5);
  mix.connect(ctx.destination);
  function tone(hz, volume, dest) {
    const osc = ctx.createOscillator(), gain = ctx.createGain();
    osc.frequency.value = hz;
    gain.gain.value = volume;
    osc.connect(gain).connect(dest);
    osc.start();
  }
  tone(35,.48,mix);
  tone(35.17,.29,mix);
  tone(70.04,.13,mix);
  tone(104.8,.042,mix);
  const noise = ctx.createBuffer(1, ctx.sampleRate*4, ctx.sampleRate);
  const data = noise.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random()*2-1;
  const src = ctx.createBufferSource(), filter = ctx.createBiquadFilter();
  const distort = ctx.createWaveShaper(), radio = ctx.createGain();
  src.buffer = noise;
  src.loop = true;
  filter.type = 'bandpass';
  filter.frequency.value = 930;
  filter.Q.value = 5;
  distort.curve = Float32Array.from({length:257}, (_,i) => Math.tanh((i-128)*.032));
  radio.gain.value = .024;
  tone(.17,.017,radio.gain);
  tone(.094,215,filter.frequency);
  src.connect(filter).connect(distort).connect(radio).connect(mix);
  src.start();
  return ctx;
}

async function main() {
  const renderer = new T.WebGLRenderer({
    canvas, powerPreference: 'high-performance', logarithmicDepthBuffer: true
  });
  renderer.setClearColor(new T.Color(.00068,.0011,.0023),0);
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(30,1,.012,far);
  cam.up.copy(Z);
  const loader = new T.TextureLoader(), keyLight = {value: vec(db.keyLight).normalize()};
  const [hull, decals, {sun, stars}] = await Promise.all([
    addFleet(scene, keyLight), addMarkings(scene, loader), addSky(scene, loader, keyLight)
  ]);
  const {drop, capture, cube} = makeReflector(renderer, scene, hull, decals, stars);
  const pipeline = makePipeline(renderer, scene, cam, sun);
  const nav = navigation(cam, drop);
  let audio, quality = 1;
  function visibility() {
    const hidden = document.body.classList.toggle('cinema');
    $('#options').hidden = true;
    $('#focus').setAttribute('aria-expanded','false');
    for (const id of ['header','footer']) $(id).inert = hidden;
  }
  $('#hide').onclick = visibility;
  canvas.ondblclick = visibility;
  $('#full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      notice('请使用浏览器的全屏模式');
    }
  };
  $('#wire').onclick = () => {
    const wire = !drop.material.wireframe;
    for (const mat of [...hull, drop.material]) mat.wireframe = wire;
    decals.visible = !wire;
    press($('#wire'), wire);
  };
  $('#sound').onclick = async () => {
    try {
      audio ??= soundscape();
      const on = $('#sound').getAttribute('aria-pressed') !== 'true';
      if (on) await audio.resume();
      else await audio.suspend();
      press($('#sound'), on);
    } catch {
      notice('当前浏览器未允许音频播放');
    }
  };
  window.addEventListener('resize', () => pipeline.resize(quality));
  pipeline.resize(quality);
  let previous = performance.now(), stamp = previous, count = 0, warmup = 15, low = 0;
  function draw(now) {
    const dt = clamp((now - previous)*.001,0,.08);
    previous = now;
    const movingDrop = nav.update(now,dt);
    capture(now,movingDrop);
    pipeline.develop();
    if (warmup > 0) {
      stamp = now;
      warmup--;
    } else if (++count && now - stamp > 1350) {
      const fps = count * 1000 / (now - stamp);
      $('#fps').textContent = Math.round(fps) + ' FPS';
      low = fps < 50 && !document.hidden ? low + 1 : 0;
      if (low >= 2 && quality > .67) {
        quality = Math.max(.66, quality*.88);
        pipeline.resize(quality);
        low = 0;
      }
      count = 0;
      stamp = now;
    }
    if (!wait.classList.contains('hidden')) wait.classList.add('hidden');
    requestAnimationFrame(draw);
  }
  if (location.hash === '#verify') window.inspectScene = () => ({
    ...nav.inspect(), quality, wire: drop.material.wireframe, sound: audio?.state,
    drop: drop.position.toArray(), attitude: drop.quaternion.toArray(),
    ndc: drop.position.clone().project(cam).toArray(),
    reflection: cube.position.toArray(), resolution: cube.renderTarget.width
  });
  requestAnimationFrame(draw);
}

main().catch(error => {
  console.error(error);
  wait.className = 'error';
  wait.textContent = '无法初始化三维画面，请使用开启硬件加速的新版 Chrome 或 Edge。';
});
