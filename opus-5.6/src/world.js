/* Мир: море, небо, объёмные буквы, лодка и рой бусин. three.js, собирается в ../engine.js.
   Единица мира = 100 px сцены 1600×900, плоскость z = 0 всегда совпадает со сценой:
   камера сдвигается вместе с несимметричной пирамидой видимости, как взгляд в окно. */
import * as THREE from 'three';

THREE.ColorManagement.enabled = false;
const MAX = 1 << 20, D = 11, V3 = THREE.Vector3;
const col = h => new THREE.Color(h);
const ease = t => t * t * t * (t * (t * 6 - 15) + 10), mix = (a, b, t) => a + (b - a) * t;

const G = { uTime: { value: 0 }, uT: { value: 1 }, uClip: { value: 0 }, uLight: { value: new V3(-.4, .7, .6) }, uHaze: { value: col('#000') }, uDeep: { value: col('#000') }, uSkyC: { value: col('#000') }, uGlow: { value: col('#fff') }, uOrb: { value: new V3() }, uOrbK: { value: 0 } };

const SHADE = `
uniform vec3 uLight,uHaze,uDeep,uSkyC,uGlow,uOrb; uniform float uOrbK;
vec3 shade(vec3 P, vec3 N, vec3 V, vec3 base, float env){
  float w = dot(N,uLight)*.5+.5;
  vec3 c = base*(.42+.70*w*w) + base*uSkyC*.16*(N.y*.5+.5);
  c *= mix(vec3(1.), mix(uDeep+.25,vec3(1.),smoothstep(-1.,.35,N.y)), .55);
  vec3 R = reflect(-V,N);
  vec3 e = mix(uDeep, mix(uHaze,uSkyC,smoothstep(.05,.8,R.y)), smoothstep(-.12,.10,R.y));
  float f = pow(1.-max(dot(N,V),0.),3.5);
  c = mix(c, e, env*(.10+.75*f));
  float box = smoothstep(.80,.93,dot(R,normalize(vec3(-.55,.72,.62))));
  c += box*env*vec3(1.,.97,.9)*.55;
  c += uGlow*pow(max(dot(R,normalize(vec3(.75,.05,-.65))),0.),6.)*env*.45;
  vec3 o = uOrb-P; float od = length(o)+.02;
  c += uOrbK*vec3(1.,.66,.30)*max(dot(N,o/od)*.6+.4,0.)*3.2/(1.+od*od*.10)*base;
  return c;
}`;

/* ---------- бусины ---------- */
const BEAD_VS = `
in vec4 aA; in vec4 aB;
uniform float uT,uTime,uPx; uniform vec4 uRotA,uRotB,uStA,uStB; uniform vec3 uPivA,uPivB,uColA[3],uColB[3],uMouse; uniform vec2 uSea; uniform float uFly;
uniform vec3 uMatA,uMatB; uniform ivec2 uN; uniform vec2 uPin; uniform vec3 uOrb; out vec3 vC,vP; out float vS,vH; flat out float vM;
float h1(float n){ return fract(sin(n*12.9898)*43758.5453); }
vec3 xf(vec3 p, vec4 r, vec3 c, float drift, float h){
  p-=c; float s=sin(r.z),k=cos(r.z); p.xy=mat2(k,s,-s,k)*p.xy;
  s=sin(r.y);k=cos(r.y); p.xz=mat2(k,s,-s,k)*p.xz;
  s=sin(r.x);k=cos(r.x); p.yz=mat2(k,s,-s,k)*p.yz; p+=c;
  p.y+=r.w*(sin(p.x*.007+p.z*.004+uTime*1.1)+.5*sin(p.x*.013-p.z*.009+uTime*1.7));
  p+=drift*vec3(sin(uTime*.7+h*40.),cos(uTime*.6+h*70.),sin(uTime*.5+h*90.)); return p;
}
vec3 wld(vec3 p,float sea){ return vec3((p.x-800.)*.01,(sea-p.y)*.01,-p.z*.01); }
void main(){
  float id=float(gl_VertexID%65521), h=h1(id+1.), h2=h1(id+77.);
  float t=clamp(uT*1.5-h*.5,0.,1.); t=t*t*t*(t*(t*6.-15.)+10.);
  vec3 p=mix(wld(xf(aA.xyz,uRotA,uPivA,uStA.z,h),uSea.x),wld(xf(aB.xyz,uRotB,uPivB,uStB.z,h),uSea.y),t);
  if(uPin.x>.5&&gl_VertexID%uN.x==0) p=mix(uOrb,p,t); if(uPin.y>.5&&gl_VertexID%uN.y==0) p=mix(p,uOrb,t);
  float arc=sin(3.14159*t), an=h*6.2832+t*4.;
  p.xy+=arc*vec2(cos(an),sin(an)+.25)*(.3+1.9*h2*h2); p.z+=arc*(h2*5.-1.6);
  vec2 q=p.xy-uMouse.xy; float md=length(q)+.001; p.xy+=q/md*uMouse.z*exp(-md*md/.9)*.45;
  float cA=floor(aA.w/10.),cB=floor(aB.w/10.);
  float s=mix((aA.w-cA*10.)*uStA.x,(aB.w-cB*10.)*uStB.x,t)*.01;
  vec4 mv=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv;
  float px=s*uPx*${D.toFixed(1)}/max(.6,-mv.z), mn=mix(uStA.w,uStB.w,t);
  vS=max(px,mn); gl_PointSize=vS+1.; vP=p; vH=h2;
  vC=mix(uColA[int(cA)],uColB[int(cB)],t); vM=t>.5?uMatB[int(cB)]:uMatA[int(cA)];
}`;
const BEAD_FS = `
precision highp float; in vec3 vC,vP; in float vS,vH; flat in float vM; uniform sampler2D uMats; uniform float uClip,uFlip; out vec4 o; ${SHADE}
void main(){
  if(uClip>.5&&vP.y<0.) discard;
  vec2 q=(gl_PointCoord-.5)*2.*(vS+1.)/vS; q.y=-q.y; q*=uFlip; float r=dot(q,q); float a=1.;
  vec3 N; if(vS>2.6){ if(r>1.) { a=1.-(sqrt(r)-1.)*vS*.5; if(a<=0.) discard; r=1.; } N=vec3(q,sqrt(max(0.,1.-r))); }
  else { float t=vH*6.2832; N=normalize(vec3(cos(t)*.7,sin(t)*.7,.7)); }
  vec3 V=normalize(cameraPosition-vP);
  vec3 c=shade(vP,normalize(N),mix(vec3(0,0,1),V,.3),vC,mix(.12,1.,smoothstep(3.,10.,vS)));
  if(vM>-.5&&vS>2.6){ vec2 k=clamp(N.xy,-.97,.97)*.49+.5; k.y=1.-k.y; vec2 cell=vec2(mod(vM,2.),floor(vM*.5)); vec3 m=texture(uMats,vec2(cell.x+k.x,2.-(cell.y+k.y))*.5).rgb; m*=mix(uSkyC,vec3(1.),.88)*1.3; c=mix(m,mix(uHaze,uSkyC,.4),pow(1.-N.z,3.)*.35)+vC*.06; }
  float fog=smoothstep(30.,150.,-vP.z); c=mix(c,uHaze,fog*.85);
  o=vec4(c,a);
}`;

/* ---------- буквы, лодка, реквизит ---------- */
const OBJ_VS = `out vec3 vP,vN; out vec2 vU; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=mat3(modelMatrix)*normal; vU=uv; gl_Position=projectionMatrix*viewMatrix*w; }`;
const OBJ_FS = `
precision highp float; in vec3 vP,vN; uniform float uClip,uTime,uEnv,uA; uniform vec3 uInk,uSide; out vec4 o; ${SHADE}
void main(){
  if(uClip>.5&&vP.y<0.) discard;
  vec3 N=normalize(vN), V=normalize(cameraPosition-vP); float f=smoothstep(.93,.995,N.z);
  vec3 c=shade(vP,N,V,mix(uSide,uInk,smoothstep(.25,.95,N.z)),uEnv);
  c=mix(c,uInk+uOrbK*vec3(1.,.6,.25)*.5/(1.+dot(uOrb-vP,uOrb-vP)*.04),f*.80);
  c=mix(c,uHaze,smoothstep(26.,170.,-vP.z)*.8);
  o=vec4(c,uA);
}`;

const SKY_FS = `
precision highp float; in vec3 vP,vN; in vec2 vU; out vec4 o;
uniform sampler2D uTexA,uTexB; uniform float uT,uTime,uHasA,uHasB,uTintA,uTintB; uniform vec3 uBgA,uBgB,uHaA,uHaB,uDiA,uDiB; uniform vec4 uSunA,uSunB; uniform float uStA_,uStB_;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
vec3 sky(sampler2D tx,float has,float tint,vec3 bg,vec3 ha,vec3 di,vec4 sun,float star,vec2 u,vec2 px){
  u=vec2((u.x-.5)*2.+.5,u.y*2.);
  float y=u.y; vec3 c=mix(ha,bg,smoothstep(.0,.62,y));
  float cl=fbm(vec2(u.x*5.+uTime*.006,y*15./(.35+y))); c=mix(c,mix(ha,di,.35),smoothstep(.5,.85,cl)*.5*(1.-smoothstep(.3,.8,y)));
  if(has>.5){ vec2 q=(u-vec2(.5,0.))*(1.-.012*sin(uTime*.05))+vec2(.5,0.); q.x+=.004*sin(uTime*.04); q.y=min(q.y,.995); vec3 t=texture(tx,q).rgb; c=mix(t,c,tint); }
  c+=star*step(.9975,h(floor(px*.55)))*(.4+.6*sin(uTime*2.+px.x))*smoothstep(.12,.5,y);
  float d=distance(px,sun.xy);
  if(sun.z>0.){ c=mix(c,di,1.-smoothstep(sun.z-1.5,sun.z+1.5,d)); c+=di*sun.w*(.55*exp(-max(d-sun.z,0.)/130.)+.35*exp(-max(d-sun.z,0.)/420.)); }
  return c;
}
void main(){ vec2 px=vec2((vP.x)*${(100 * D).toFixed(1)}/${(D + 400).toFixed(1)}+800.,vP.y*${(100 * D).toFixed(1)}/${(D + 400).toFixed(1)});
  float t=smoothstep(.1,.9,uT);
  vec3 a=sky(uTexA,uHasA,uTintA,uBgA,uHaA,uDiA,uSunA,uStA_,vU,px), b=sky(uTexB,uHasB,uTintB,uBgB,uHaB,uDiB,uSunB,uStB_,vU,px);
  vec3 c=mix(a,b,t); c+=(h(px+fract(uTime))-.5)*.016; o=vec4(c,1.); }`;

const SEA_FS = `
precision highp float; in vec3 vP,vN; out vec4 o; uniform sampler2D uRef; uniform mat4 uTM; uniform float uTime,uFlow,uCalm,uGlint; uniform vec3 uHaze,uDeep,uGlow,uOrb; uniform float uOrbK;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float H(vec2 p){ float t=uTime; return .50*n(p*.55+vec2(t*.22,t*.15))+.28*n(p*1.25+vec2(-t*.33,t*.24))+.15*n(p*2.9+vec2(t*.5,-t*.42))+.07*n(p*6.3+vec2(-t*.8,t*.7)); }
void main(){
  vec2 p=vP.xz+vec2(0.,uFlow); float d=length(cameraPosition-vP); float e=.05+d*.006;
  float c0=H(p); vec2 g=vec2(H(p+vec2(e,0.))-c0,H(p+vec2(0.,e))-c0)/e;
  float k=uCalm/(1.+d*.05); vec3 N=normalize(vec3(-g.x*k,1.,-g.y*k));
  vec3 V=normalize(cameraPosition-vP);
  vec4 q=uTM*vec4(vP,1.); vec2 uv=q.xy/q.w; uv+=vec2(N.x*.10,-abs(N.z)*.22)*(1.+4./d);
  vec2 bl=vec2(.0022,.0060)*(1.+3./d); vec3 r=(texture(uRef,clamp(uv,.002,.998)).rgb*2.+texture(uRef,clamp(uv+bl,.002,.998)).rgb+texture(uRef,clamp(uv-bl,.002,.998)).rgb+texture(uRef,clamp(uv+bl*vec2(-1.7,1.7),.002,.998)).rgb)*.2;
  float f=.36+.64*pow(1.-max(dot(N,V),0.),3.);
  vec3 c=mix(uDeep*(.75+.5*c0),r,f);
  vec3 L=normalize(uOrb-vP); float od=distance(uOrb,vP);
  c+=uOrbK*vec3(1.,.62,.25)*pow(max(dot(reflect(-L,N),V),0.),24.)*5./(1.+od*od*.06);
  c+=uGlow*uGlint*smoothstep(.70,.95,c0+.3*N.z)*.35*exp(-abs(vP.x)*.05);
  c=mix(c,uHaze,smoothstep(40.,360.,d)*.9);
  o=vec4(c,1.);
}`;

const GLOW_FS = `precision highp float; in vec2 vU; in vec3 vP; uniform float uK; uniform vec3 uC; out vec4 o; void main(){ float d=length(vU-.5)*2.; float a=exp(-d*7.)*1.1+exp(-d*2.6)*.33*smoothstep(1.,.5,d); o=vec4(uC*a*uK*smoothstep(1.,.8,d),1.); }`;

const mat = (vs, fs, u, o = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: { ...G, ...u }, ...o });

class Swarm {
  constructor(canvas, opt) {
    this.opt = opt; this.cv = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = true;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = false;
    this.vcam = new THREE.PerspectiveCamera(); this.vcam.matrixAutoUpdate = false;
    this.rt = new THREE.WebGLRenderTarget(1024, 576, { samples: 0 });
    this.A = this.B = null; this.t = 1; this.dur = 1; this.q = 1; this.slow = 0; this.mouse = [800, 450, 0]; this.mTarget = 0; this.eye = [0, 0]; this.clock = 0; this.flow = 0; this.sets = new Map(); this.live = []; this.tex = {}; this.glyph = new Map();
    this.build(); this.resize(); addEventListener('resize', () => { this.dirty = true; });
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); location.reload(); });
  }
  build() {
    const S = this.scene, blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true;
    const c = () => ({ value: col('#000') }), v4 = () => ({ value: new THREE.Vector4() }), f = (x = 0) => ({ value: x });
    this.sky = new THREE.Mesh(new THREE.PlaneGeometry(1600, 900), mat(OBJ_VS, SKY_FS, { uTexA: { value: blank }, uTexB: { value: blank }, uHasA: f(), uHasB: f(), uTintA: f(), uTintB: f(), uBgA: c(), uBgB: c(), uHaA: c(), uHaB: c(), uDiA: c(), uDiB: c(), uSunA: v4(), uSunB: v4(), uStA_: f(), uStB_: f() }, { depthWrite: false }));
    this.sky.position.set(0, 450, -400); this.sky.renderOrder = -10; S.add(this.sky);
    const sg = new THREE.PlaneGeometry(1600, 408, 1, 40); sg.rotateX(-Math.PI / 2);
    this.sea = new THREE.Mesh(sg, mat(OBJ_VS, SEA_FS, { uRef: { value: this.rt.texture }, uTM: { value: new THREE.Matrix4() }, uFlow: f(), uCalm: f(1.4), uGlint: f(0) }));
    this.sea.position.set(0, 0, -195); this.sea.renderOrder = -5; S.add(this.sea);
    // рой
    const g = new THREE.BufferGeometry(); this.attr = ['aA', 'aB'].map(k => { const a = new THREE.BufferAttribute(new Float32Array(MAX * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; });
    g.setAttribute('position', this.attr[1]);
    const v3 = () => ({ value: new V3() }), c3 = () => ({ value: [col('#000'), col('#000'), col('#000')] });
    this.beads = new THREE.Points(g, mat(BEAD_VS, BEAD_FS, { uPx: f(1), uFlip: f(1), uRotA: v4(), uRotB: v4(), uStA: v4(), uStB: v4(), uPivA: v3(), uPivB: v3(), uColA: c3(), uColB: c3(), uMats: { value: this.load('mats.jpg') }, uMatA: v3(), uMatB: v3(), uN: { value: new THREE.Vector2(1, 1) }, uPin: { value: new THREE.Vector2() }, uMouse: v3(), uSea: { value: new THREE.Vector2() } }, { alphaToCoverage: true }));
    this.beads.frustumCulled = false; S.add(this.beads);
    // свет точки
    this.glow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat(OBJ_VS, GLOW_FS, { uK: f(0), uC: { value: col('#FFC06A') } }, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); this.glow.renderOrder = 20; S.add(this.glow);
    this.makeBoat();
  }
  load(f) { const t = new THREE.TextureLoader().load('assets/' + f); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t; }
  objMat(ink, side, env = .8) { return mat(OBJ_VS, OBJ_FS, { uInk: { value: col(ink) }, uSide: { value: col(side) }, uEnv: { value: env }, uA: { value: 1 } }); }
  makeBoat() {
    const [w, h, lx, ly] = this.opt.boat, H = 2.9, W = H * w / h, g = this.boat = new THREE.Group(), geo = new THREE.PlaneGeometry(W, H, 1, 1); geo.translate(0, H / 2 - .16, 0);
    this.bm = mat(OBJ_VS, `precision highp float; in vec2 vU; in vec3 vP; uniform sampler2D uTex,uTex2; uniform float uDay,uClip,uFogK; uniform vec3 uHaze,uSkyC; out vec4 o; void main(){ if(uClip>.5&&vP.y<0.) discard; vec4 a=texture(uTex,vU),b=texture(uTex2,vU); vec4 c=mix(a,b,uDay); if(c.a<.04) discard; c.rgb*=mix(vec3(1.),uHaze*1.15+.25,.35); c.rgb=mix(c.rgb,uHaze,uFogK); o=c; }`, { uTex: { value: this.load('boat.webp') }, uTex2: { value: this.load('boat_day.webp') }, uDay: { value: 0 }, uFogK: { value: 0 } }, { transparent: true });
    const m = new THREE.Mesh(geo, this.bm); m.renderOrder = 5; g.add(m); this.lamp = new THREE.Object3D(); this.lamp.position.set((lx - .5) * W, (1 - ly) * H - .16, .06); g.add(this.lamp); this.scene.add(g);
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.dpr = Math.min(devicePixelRatio || 1, 2) * this.q;
    this.r.setPixelRatio(this.dpr); this.r.setSize(w, h, false); this.s = Math.min(w / 1600, h / 900); this.W = w / this.s / 100; this.H = h / this.s / 100;
    const k = this.q < .8 ? .4 : .6; this.rt.setSize(Math.round(w * k * Math.min(1.5, this.dpr)), Math.round(h * k * Math.min(1.5, this.dpr)));
  }
  texture(name) { if (!name || !this.opt.skies.includes(name)) return null; if (!this.tex[name]) { const t = this.tex[name] = new THREE.TextureLoader().load(`assets/${name}.jpg`, () => { t.ok = true; }); t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.MirroredRepeatWrapping; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; } return this.tex[name]; }

  /* ---------- объёмные заголовки ---------- */
  letter(font, ch) {
    const k = font + ch; if (this.glyph.has(k)) return this.glyph.get(k);
    const [w, cmds] = this.opt.glyphs[font].g[ch], sp = new THREE.ShapePath();
    for (const c of cmds) { const a = c.slice(1); if (c[0] === 'm') sp.moveTo(...a); else if (c[0] === 'l') sp.lineTo(...a); else if (c[0] === 'q') sp.quadraticCurveTo(...a); else sp.currentPath.closePath(); }
    // дырки различаем по вложенности: направление обхода в шрифте непостоянно
    const P = sp.subPaths.filter(p => p.getPoints(2).length > 2).map(p => ({ p, a: THREE.ShapeUtils.area(p.getPoints(6)), pts: p.getPoints(6) })).sort((a, b) => Math.abs(b.a) - Math.abs(a.a)), shapes = [];
    const inside = (q, poly) => { let r = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) if ((poly[i].y > q.y) !== (poly[j].y > q.y) && q.x < (poly[j].x - poly[i].x) * (q.y - poly[i].y) / (poly[j].y - poly[i].y) + poly[i].x) r = !r; return r; };
    for (const o of P) { const h = shapes.filter(s => inside(o.pts[0], s.pts)).pop(); if (!h) { const s = new THREE.Shape(); s.curves = o.p.curves; shapes.push({ s, pts: o.pts }); } else { { const q = new THREE.Path(); q.curves = o.p.curves; h.s.holes.push(q); } } }
    const geo = new THREE.ExtrudeGeometry(shapes.map(s => s.s), { depth: .20, bevelEnabled: true, bevelThickness: .022, bevelSize: .012, bevelOffset: -.010, bevelSegments: 3, curveSegments: 7 });
    geo.translate(0, 0, -.222); const r = [w, geo]; this.glyph.set(k, r); return r;
  }
  titles(key, look) {
    if (this.sets.has(key)) return this.sets.get(key);
    const g = new THREE.Group(), m = this.objMat(look.ink3 || look.ink, look.side || look.acc, .9), ls = .012; g.userData = { m, ch: [] };
    for (const el of this.opt.titles(key)) {
      const F = this.opt.glyphs[el.font]; if (!F) continue;
      el.lines.forEach((line, li) => {
        const lh = el.lh * el.fs, base = el.y + li * lh + (lh - (F.asc - F.desc) * el.fs) / 2 + F.asc * el.fs, W = [...line].reduce((s, c) => s + (c === ' ' ? .24 : F.g[c][0]) + ls, 0) * el.fs;
        let x = el.x + (el.center ? (el.w - W) / 2 : 0);
        for (const c of line) { if (c === ' ') { x += (.24 + ls) * el.fs; continue; } const [w, geo] = this.letter(el.font, c), o = new THREE.Mesh(geo, m), s = el.fs / 100; o.scale.setScalar(s); o.userData = { px: x, py: base, i: g.userData.ch.length, z: el.z || 0 }; g.userData.ch.push(o); g.add(o); x += (w + ls) * el.fs; }
      });
    }
    g.visible = false; this.scene.add(g); this.sets.set(key, g); return g;
  }
  prop(look) {
    if (!look.prop) return null; const k = 'prop:' + look.prop; if (this.sets.has(k)) return this.sets.get(k);
    const g = new THREE.Group(); g.userData = {};
    if (look.prop === 'moon') { const o = new THREE.Mesh(new THREE.SphereGeometry(2.5, 72, 48), this.objMat('#050308', '#050308', .35)); o.material.uniforms.uInk.value = col('#050308'); g.add(o); g.userData.at = [800, 450, 0]; }
    if (look.prop === 'wall') { const o = new THREE.Mesh(new THREE.BoxGeometry(.16, 3.4, 9), this.objMat('#E33A2C', '#A51E1A', .8)); o.position.set(-1.9, 1.0, -4.6); g.add(o); }
    if (look.prop === 'hills') {
      const T = this.opt.terrain, geo = new THREE.PlaneGeometry(190, 120, 260, 150); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) - 78; p.setXYZ(i, x, T(x, z), z); } const flat = geo.toNonIndexed(); flat.computeVertexNormals(); g.add(new THREE.Mesh(flat, this.objMat('#8E2F3E', '#5A1838', .28)));
    }
    if (look.prop === 'stems') { g.userData.stems = true; g.userData.m = this.objMat(look.ink, look.ink, .2); }
    g.visible = false; this.scene.add(g); this.sets.set(k, g); return g;
  }

  /* ---------- смена кадра ---------- */
  go(look, data, dur, key) {
    const n = data.length / 4, prev = this.B || { look, data, n, spin: 0, key };
    this.A = prev; this.B = { look, data, n, spin: 0, key };
    this.upload(0, prev.data, prev.n, Math.max(n, prev.n)); this.upload(1, data, n, Math.max(n, prev.n));
    this.beads.geometry.setDrawRange(0, Math.max(n, prev.n)); this.t = dur > 0 ? 0 : 1; this.dur = dur || 1;
    if (prev.key !== key || !this.cur) {
      this.live.forEach(o => { if (o.out == null) o.out = 0; });
      this.cur = { g: this.titles(key, look), look, in: 0, out: null }; this.live = this.live.filter(o => o.g !== this.cur.g); this.live.push(this.cur);
      const p = this.prop(look), q = this.propLive; if (q && q.g !== p) q.g.visible = false; this.propLive = p ? { g: p, look } : null;
    }
    this.texture(look.sky);
  }
  upload(k, data, n, total) { const a = this.attr[k], A = a.array; A.set(data); for (let o = n; o < total; o += n) A.set(n > total - o ? data.subarray(0, (total - o) * 4) : data, o * 4); a.clearUpdateRanges(); a.addUpdateRange(0, total * 4); a.needsUpdate = true; }

  frame(dt) {
    if (this.dirty) { this.dirty = false; this.resize(); } // только перед отрисовкой, иначе мелькнёт пустой кадр
    this.clock += dt; const was = this.t; if (this.t < 1) { this.t = Math.min(1, this.t + dt / this.dur); if (this.t === 1) this.beads.geometry.setDrawRange(0, this.B.n); }
    const a = this.A.look, b = this.B.look, t = this.t, e = ease(Math.min(1, t * 1.15)), T = this.clock;
    for (const s of new Set([this.A, this.B])) s.spin += dt;
    const lerpC = (u, x, y, k = e) => u.value.set(x).lerp(col(y), k);
    G.uTime.value = T; G.uT.value = t;
    lerpC(G.uHaze, a.halo, b.halo); lerpC(G.uDeep, a.deep, b.deep); lerpC(G.uSkyC, a.bg, b.bg); lerpC(G.uGlow, a.glow || a.disc, b.glow || b.disc);
    // камера-окно
    const sea = mix(a.sea, b.sea, e), hor = mix(a.hor, b.hor, e), swx = this.mTarget ? (this.mouse[0] - 800) / 800 : 0, swy = this.mTarget ? (this.mouse[1] - 450) / 450 : 0;
    this.eye[0] += ((swx * 1.5 + Math.sin(T * .23) * .55) - this.eye[0]) * Math.min(1, dt * 2.2); this.eye[1] += ((-swy * .45 + Math.sin(T * .31) * .14) - this.eye[1]) * Math.min(1, dt * 2.2);
    const cx = this.eye[0], cy = Math.max(.35, (sea - hor) / 100 + this.eye[1]), mid = (sea - 450) / 100, nr = .5, k = nr / D, C = this.cam;
    const l = (-this.W / 2 - cx) * k, r = (this.W / 2 - cx) * k, top = (mid + this.H / 2 - cy) * k, bot = (mid - this.H / 2 - cy) * k;
    const setCam = (cam, sy, roll, lx, rx) => { cam.projectionMatrix.makePerspective(lx, rx, top, bot, nr, 900); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.matrix.makeRotationZ(roll).setPosition(cx, sy, D); cam.matrixWorld.copy(cam.matrix); cam.matrixWorldInverse.copy(cam.matrix).invert(); };
    setCam(C, cy, 0, l, r); setCam(this.vcam, -cy, Math.PI, -r, -l); C.matrixWorldNeedsUpdate = this.vcam.matrixWorldNeedsUpdate = false; C.matrixWorldAutoUpdate = this.vcam.matrixWorldAutoUpdate = false;
    // небо
    const U = this.sky.material.uniforms; [['A', a], ['B', b]].forEach(([k, L]) => { const x = this.texture(L.sky); U['uHas' + k].value = x && x.ok ? 1 : 0; if (x && x.ok) U['uTex' + k].value = x; U['uTint' + k].value = L.tint == null ? .3 : L.tint; U['uBg' + k].value.set(L.bg); U['uHa' + k].value.set(L.halo); U['uDi' + k].value.set(L.disc); U['uSt' + k + '_'].value = L.stars || 0; const s = L.sunp || [800, 0, 0, 0]; U['uSun' + k].value.set(...s); });
    // море
    const boost = t < 1 ? Math.sin(Math.PI * t) * 26 : 0; this.flow += dt * (.35 + boost); const S = this.sea.material.uniforms; S.uFlow.value = -this.flow; S.uCalm.value = mix(a.calm || 1.3, b.calm || 1.3, e); S.uGlint.value = mix(a.glint || 0, b.glint || 0, e);
    // рой
    const Q = this.beads.material.uniforms; Q.uSea.value.set(a.sea, b.sea); this.mouse[2] += (this.mTarget * (b.play ? 1 : 0) - this.mouse[2]) * Math.min(1, dt * 6); Q.uMouse.value.set((this.mouse[0] - 800) / 100, (sea - this.mouse[1]) / 100, this.mouse[2]);
    [['A', this.A], ['B', this.B]].forEach(([k, s]) => { const L = s.look, r = L.rot || [0, 0, 0, 0], v = L.spin || [0, 0, 0], w = L.sway ? Math.sin(s.spin * .45) * L.sway : 0; Q['uRot' + k].value.set(r[0] + v[0] * s.spin, r[1] + v[1] * s.spin + w, r[2] + v[2] * s.spin, r[3] || 0); Q['uPiv' + k].value.set(...(L.piv || [800, 450, 0])); [L.dot, L.acc3 || L.acc, L.dim || L.dot].forEach((c, i) => Q['uCol' + k].value[i].set(c)); Q['uMat' + k].value.set(...(L.m || [-1, -1, -1])); Q.uN.value[k === 'A' ? 'x' : 'y'] = s.n; Q.uPin.value[k === 'A' ? 'x' : 'y'] = L.pin ? 1 : 0; Q['uSt' + k].value.set(L.size, 1, L.drift || 0, (L.min || .9) * this.dpr); });
    // лодка: плывёт всю дорогу
    const pb = L => L.boat || [1300, 14, 1], A = pb(a), Bb = pb(b), bx = mix(A[0], Bb[0], e), bz = mix(A[1], Bb[1], e), bs = mix(A[2], Bb[2], e), B = this.boat;
    B.position.set((bx - 800) / 100 * (D + bz) / D, Math.sin(T * 1.1) * .05 * bs, -bz); B.scale.setScalar(bs); B.rotation.set(t < 1 ? Math.sin(Math.PI * t) * .08 : 0, 0, Math.sin(T * .8) * .03); this.bm.uniforms.uDay.value = mix(a.day || 0, b.day || 0, e); this.bm.uniforms.uFogK.value = Math.min(.6, Math.max(0, bz - 4) / 70); B.updateMatrixWorld(true);
    const lit = mix(a.lamp == null ? .5 : a.lamp, b.lamp == null ? .5 : b.lamp, e); this.lamp.getWorldPosition(G.uOrb.value); G.uOrbK.value = lit * Math.min(1, bs / 1.6); this.glow.position.copy(G.uOrb.value); this.glow.scale.setScalar(4.6 * bs); this.glow.material.uniforms.uK.value = lit * (.93 + .07 * Math.sin(T * 7) * Math.sin(T * 3.1));
    // буквы: старые проплывают мимо камеры, новые поднимаются из моря
    this.live = this.live.filter(o => { if (o.out != null && o.out > 1) { o.g.visible = false; return false; } return true; });
    for (const o of this.live) {
      o.in += dt; if (o.out != null) o.out += dt / .8; const g = o.g, u = g.userData; g.visible = true; const st = o.look.stand, z0 = st || 0, sc = (D + z0) / D;
      for (const c of u.ch) { const d = c.userData, q = Math.min(1, Math.max(0, (o.in - .15 - d.i * .05) / 1.1)), k = 1 - Math.pow(1 - q, 4), bob = Math.sin(T * .9 + d.i * .55) * .025;
        let X = (d.px - 800) / 100, Y = (o.look.sea - d.py) / 100; const s0 = c.userData.s || (c.userData.s = c.scale.x);
        if (st) { X *= sc; Y = (o.look.base - d.py) / 100 * sc; } c.scale.setScalar(s0 * (st ? sc : 1));
        const z = o.out != null ? ease(Math.min(1, o.out)) * 13 : 0;
        if (o.look.tz) { const m = (D - o.look.tz) / D; X *= m; Y = cy + (Y - cy) * m; c.scale.setScalar(s0 * m); }
        c.position.set(X * (o.out != null ? 1 + z * .05 : 1), Y - (1 - k) * (Y + s0 * 1.3) + (st ? 0 : bob), -z0 + (o.look.tz || 0) + z - (1 - k) * 7); c.rotation.set((1 - k) * -1.1, (st ? 0 : Math.sin(T * .5 + d.i * .4) * .03) + (1 - k) * .8 + z * .03 * (d.i % 2 ? 1 : -1), 0); }
    }
    if (this.propLive) { const { g, look } = this.propLive, q = ease(Math.min(1, Math.max(0, (t - .15) / .85))); g.visible = this.cur.look === look; if (g.userData.at) { const p = g.userData.at; g.position.set((p[0] - 800) / 100, (look.sea - p[1]) / 100, 0); g.scale.setScalar(Math.max(.001, q)); } else if (!g.userData.stems) g.position.y = -(1 - q) * 14; if (g.userData.stems) this.stems(g, q); }
    this.render(); if (t === 1 && was === 1 && dt > .05 && dt < .5 && !document.hidden) { if (++this.slow > 25 && this.q > .5) { this.q *= .75; this.slow = 0; this.dirty = true; } } else this.slow = Math.max(0, this.slow - .5);
  }
  stems(g, q) { // тонкие стойки под точками графика
    const D0 = this.B.data, n = this.B.n; if (!g.userData.geo) { g.userData.geo = new THREE.CylinderGeometry(.012, .012, 1, 8); g.userData.geo.translate(0, .5, 0); }
    while (g.children.length < n) g.add(new THREE.Mesh(g.userData.geo, g.userData.m)); g.userData.m.uniforms.uInk.value.set(this.B.look.acc); g.userData.m.uniforms.uSide.value.set(this.B.look.acc);
    g.children.forEach((c, i) => { c.visible = i < n; if (!c.visible) return; c.position.set((D0[i * 4] - 800) / 100, 0, -D0[i * 4 + 2] / 100 - .32); c.scale.set(1, Math.max(.001, (this.B.look.sea - D0[i * 4 + 1]) / 100 * q), 1); });
  }
  render() {
    const R = this.r, S = this.scene, Q = this.beads.material.uniforms, dr = this.beads.geometry.drawRange, n = dr.count;
    this.sea.visible = false; G.uClip.value = 1; Q.uFlip.value = -1; Q.uPx.value = this.rt.height / this.H; if (n > 2e5) dr.count = Math.floor(n * (this.B.look.refl || .25));
    this.glow.rotation.z = Math.PI; R.setRenderTarget(this.rt); R.clear(); R.render(S, this.vcam);
    dr.count = n; this.glow.rotation.z = 0; this.sea.visible = true; G.uClip.value = 0; Q.uFlip.value = 1; Q.uPx.value = this.cv.height / this.H;
    const M = this.sea.material.uniforms.uTM.value; M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(this.vcam.projectionMatrix).multiply(this.vcam.matrixWorldInverse);
    R.setRenderTarget(null); R.render(S, this.cam);
  }
}
window.Swarm = Swarm;
