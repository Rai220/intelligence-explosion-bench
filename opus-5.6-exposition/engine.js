/* Движок «Экспозиции». Каждый зал — кадр, посчитанный трассировкой пути, плюс глубина и доли света по группам.
   Шейдер заново проецирует кадр под движущуюся камеру (отсюда параллакс и пролёт сквозь двери) и меняет свет вживую. */
(function () {
  'use strict';
  const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){ v=vec2(p.x*.5+.5,.5-p.y*.5); gl_Position=vec4(p,0,1); }`;
  const FS = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray;
in vec2 v; out vec4 outc;
uniform vec4 uView;            // x0,y0,w,h видимой области в единицах сцены
uniform vec3 uCam;             // фокус и точка схода текущей камеры
uniform float uTime,uExpo,uGrain,uMixAB,uHaze,uBoost,uSat,uRipple,uStars,uFlash; uniform int uMode; // 0 зал, 1 зал + дверь, 2 наплыв
uniform sampler2D tFwd,tInv;
uniform sampler2D aBase,aDep,aMsk; uniform sampler2DArray aLit; uniform vec4 aP; uniform vec3 aO; uniform float aW[16]; uniform int aN,aS;
uniform sampler2D bBase,bDep,bMsk; uniform sampler2DArray bLit; uniform vec4 bP; uniform vec3 bO; uniform float bW[16]; uniform int bN,bS;
uniform vec4 uDoor; uniform vec3 uDoorAt; uniform vec2 uDoorS; uniform vec3 uGlow; // дверь: w,h,арка,- ; низ центра в осях камеры; экранная точка оси
uniform vec4 uTorch; uniform sampler2D aGbuf; uniform float uHasG,uStarY; // фонарик: x,y,сила,радиус
uniform vec4 uFl[16]; uniform int uFlN; uniform vec4 uWin; uniform vec4 uWin2; uniform float uWinT; uniform sampler2D tWin; uniform sampler2D tMap; uniform float uMapOn; uniform vec3 uIn,uFlashAt; uniform vec4 uWob,uWobP; uniform vec4 uSw; uniform vec3 uSwD; float gSw=1.;
const vec2 OFF=vec2(40.,90.), PL=vec2(1680.,1080.);
vec2 uvOf(vec2 u){ return (u+OFF)/PL; }
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
vec3 inv(vec3 y){ return exp2(vec3(texture(tInv,vec2(y.r*.9990234+.0004883,.5)).r,texture(tInv,vec2(y.g*.9990234+.0004883,.5)).r,texture(tInv,vec2(y.b*.9990234+.0004883,.5)).r)); }
float fw1(float x){ return texture(tFwd,vec2((log2(max(x,1e-5))+14.)/22.*.998047+.000977,.5)).r; }
vec3 fwd(vec3 x){ return vec3(fw1(x.r),fw1(x.g),fw1(x.b)); }
// где луч текущей камеры встречает поверхность кадра: экранная точка кадра и обратная глубина
vec4 march(sampler2D D,vec2 d,vec3 o,vec4 P,int N){
  vec2 e=o.xy-d*o.z; float wm=P.w, w0=o.z>0.?min(wm,1./(o.z+.04)):wm; vec2 c=P.yz; float f=P.x;
  if(dot(e,e)*f*f*w0*w0<.09){ vec2 u=c+f*d; return vec4(u,texture(D,uvOf(u)).r*wm,0.); }
  float pw=w0, fill=-1.; bool ins=false; float st=w0/float(N);
  for(int i=1;i<=N;i++){
    float w=w0-st*float(i); if(i==N) w=0.; vec2 u=c+f*(d+e*w); float s=texture(D,uvOf(u)).r*wm;
    if(s>=w){
      if(!ins){ float lo=w,hi=pw; for(int k=0;k<6;k++){ float m=.5*(lo+hi); float q=texture(D,uvOf(c+f*(d+e*m))).r*wm; if(q>=m) lo=m; else hi=m; }
        float q=texture(D,uvOf(c+f*(d+e*lo))).r*wm; if(q-lo<=.05*lo+.004*wm+st*.02) return vec4(c+f*(d+e*lo),lo,0.); if(fill<0.) fill=hi; ins=true; }
    } else ins=false;
    pw=w;
  }
  float w=fill<0.?0.:fill; return vec4(c+f*(d+e*w),texture(D,uvOf(c+f*(d+e*w))).r*wm,1.);
}
uniform int aK,bK;
vec3 lit(sampler2D B,sampler2DArray L,vec2 u,float hole,int n,float W[16],int pk){ // hole: место, которого в кадре не было видно, берём размытое соседнее
  vec2 q=uvOf(u); vec3 x=inv(hole>.5?textureLod(B,q,3.4).rgb:texture(B,q).rgb); vec3 rest=vec3(1.),f=vec3(0.);
  if(pk>0){ float e=0.; for(int i=0;i<2;i++){ vec3 r=texture(L,vec3(q,float(i))).rgb; r*=r; rest-=r; f+=r*W[i==0?0:13]; } for(int i=0;i<4;i++){ vec3 r=texture(L,vec3(q,float(i+2))).rgb; r*=r; e+=dot(r,vec3(W[i*3+1],W[i*3+2],W[i*3+3])); } return x*(f+max(rest,0.)*e); }
  for(int i=0;i<n;i++){ vec3 r=texture(L,vec3(q,float(i))).rgb; r*=r; rest-=r; f+=r*W[i+1]*(i+1==int(uSw.z+.5)?gSw:1.); }
  rest=max(rest,0.); float ry=dot(rest,vec3(.3,.5,.2)); rest=mix(vec3(ry),rest,smoothstep(.03,.34,ry)); return x*(f+rest*W[0]);
}
vec2 ripple(vec2 u,float w,vec4 P,float amp){ // рябь: отражение сдвигается по шуму в координатах воды
  float z=1./max(w,1e-4); vec2 q=vec2((u.x-P.y)/P.x*z,z); float k=P.x*w*amp; float a=vn(q*vec2(.9,2.6)+vec2(uTime*.22,uTime*.55)),b=vn(q*vec2(2.7,7.)+vec2(-uTime*.4,uTime*.9)); return vec2((b-.5)*.8,(a-.5)*2.2+(b-.5)*.9)*min(k,16.);
}
float arch(vec2 p,vec2 s,float e){ float r=s.x*.5, d=p.y<s.y-r?max(abs(p.x)-r,-p.y):length(p-vec2(0.,s.y-r))-r; return smoothstep(e,-e,d); }
void main(){
  vec2 s=uView.xy+v*uView.zw; vec2 sc=clamp(s,-OFF+1.,PL-OFF-1.); vec2 d=(sc-uCam.yz)/uCam.x; vec3 col; float edge=1.; 
  vec4 h; if(uMapOn>.5){ h=texelFetch(tMap,ivec2(gl_FragCoord.xy/uMapOn),0); if(h.w<.5) h=vec4(aP.yz+aP.x*d,0.,1.); else h.w-=1.; } else h=march(aDep,d,aO,aP,aS); vec2 u=h.xy; vec2 mk=texture(aMsk,uvOf(u)).rg;
  if(uRipple>0.&&mk.r>.5) u+=ripple(u,h.z,aP,uRipple)*smoothstep(.5,.9,mk.r);
  if(uWobP.x>0.&&(uWobP.w<=0.||h.z<uWobP.w)){ vec2 q=min(u-uWob.xy,uWob.zw-u); float k=smoothstep(0.,26.,min(q.x,q.y)); if(k>0.){ vec2 n=vec2(vn(u*uWobP.y+vec2(uTime*uWobP.z,3.1)),vn(u*uWobP.y*1.27+vec2(9.7,-uTime*uWobP.z*.8)))-.5; vec2 u2=u+n*uWobP.x*k*vec2(2.,1.); vec2 g=normalize(n+1e-5)*3.; if(uWobP.w<=0.||max(texture(aDep,uvOf(u2+g)).r,texture(aDep,uvOf(u2-g)).r)*aP.w<uWobP.w) u=u2; } } // туман, облако, листва
  for(int i=0;i<uFlN;i++){ vec4 F=uFl[i]; vec2 q=(u-F.xy)/F.w; if(abs(q.x)<1.2&&abs(q.y)<1.3){ float k=smoothstep(.75,-.9,q.y)*exp(-q.x*q.x*3.); float n=vn(vec2(uTime*3.1+float(i)*7.3,q.y*1.4+uTime*5.)); u.x+=(n-.5)*F.w*.42*k; u.y+=(vn(vec2(uTime*4.3+float(i)*3.7,9.))-.5)*F.w*.22*k; } }
  if(uSw.z>.5){ float q=uSwD.z>.5?-length(u-uSwD.xy):dot(u,uSwD.xy); gSw=mix(uSw.w,1.,smoothstep(uSw.x+uSw.y,uSw.x-uSw.y,q)); }
  col=lit(aBase,aLit,u,h.w,aN,aW,aK); gSw=1.;
  if(uStars>0.&&h.z<1e-4&&u.y<uStarY){ vec3 y=texture(aBase,uvOf(u)).rgb,b=textureLod(aBase,uvOf(u),4.).rgb; float st=max(0.,dot(y-b,vec3(.33))-.03); float tw=vn(floor(u/7.)*13.7+uTime*1.7); col*=1.+uStars*smoothstep(0.,.08,st)*(tw*1.8-.75); }
  if(uWin.z>0.){ vec2 g=vec2(u.x,u.y>uWinT?2.*uWinT-u.y:u.y); vec2 c=(g-uWin.xy)/uWin.zw; vec2 id=floor(c); if(id.x>=0.&&id.y>=0.&&id.x<8.&&id.y<8.){ vec2 fr=(c-id)*uWin.zw; float R=uWin2.x*.5; vec2 q2=vec2(abs(fr.x-R),fr.y-R); float sd=q2.y<0.?max(length(q2)-R,-1e3):max(q2.x-R,fr.y-uWin2.y); float in_=1.-smoothstep(-1.5,2.5,sd); float k=texelFetch(tWin,ivec2(id),0).r; col*=mix(1.,mix(.035,1.,k),in_); } }
  if(uTorch.z>0.&&uHasG>.5){ // фонарик у камеры: тень от него не видна, поэтому хватает нормали и альбедо
    vec2 q=uvOf(u); vec3 n=texture(aGbuf,vec2(q.x,q.y*.5)).rgb*2.-1.; vec3 al=texture(aGbuf,vec2(q.x,q.y*.5+.5)).rgb; al*=al; float z=1./max(h.z,1e-3); vec3 P=vec3((u-aP.yz)/aP.x,1.)*z; vec3 L=normalize(P); float nl=max(0.,-dot(n,vec3(L.x,-L.y,L.z)*vec3(1.,1.,1.))); float r=length(s-uTorch.xy)/uTorch.w; float cone=exp(-r*r*2.2)*.85+.15*exp(-r*r*.5); col+=al*vec3(1.,.86,.66)*(nl*.9+.1)*cone*uTorch.z*min(1.,120./(z*z)+.12)*step(1e-4,h.z); }
  if(uMode==1){
    float zd=uDoorAt.z-aO.z; if(zd>.001&&(uMapOn>.5?h.z<=1./(uDoorAt.z-.06):mk.g>.02)){ vec2 q=aO.xy+d*zd-uDoorAt.xy; q.y=-q.y; float px=zd/uCam.x*uView.w/900.*1.2; float in_=uMapOn<.5?smoothstep(.2,.8,mk.g):uDoor.z>.5?arch(q,uDoor.xy,px*.8):step(abs(q.x),uDoor.x*.5)*step(0.,q.y)*step(q.y,uDoor.y);
      if(in_>.004){ vec3 col0=col; vec2 db=(sc-uDoorS)/uCam.x; vec4 k=march(bDep,db,bO,bP,bS); vec2 ub=clamp(k.xy,-OFF+2.,PL-OFF-2.); float ov=length(k.xy-ub); vec3 c2=lit(bBase,bLit,ub,k.w,bN,bW,bK)*uBoost; float hz=uHaze*(1.-.35*smoothstep(0.,uDoor.y,q.y)); col=mix(c2,uGlow,clamp(hz,0.,1.)); col*=mix(1.,.72,smoothstep(0.,160.,ov)); col=mix(col0,col,in_); } }
  } else if(uMode==3){ vec2 ub=uIn.xy+(u-aP.yz)*uIn.z; vec2 m=PL*.5-abs(ub-(PL*.5-OFF)); float k=smoothstep(0.,70.,min(m.x,m.y)); if(k>0.) col=mix(col,lit(bBase,bLit,ub,0.,bN,bW,bK),k);
  } else if(uMode==2){ vec4 k=march(bDep,(sc-uCam.yz)/uCam.x,bO,bP,bS); col=mix(col,lit(bBase,bLit,k.xy,k.w,bN,bW,bK)*uBoost,uMixAB); }
  if(uFlash>0.){ float fr=length(s-uFlashAt.xy)/uFlashAt.z; col=mix(col,uGlow,clamp(uFlash*1.5*exp(-fr*fr*2.2*(1.-uFlash)),0.,1.)); } // свет хлещет из проёма
 col*=uExpo; vec3 y=fwd(col); if(uSat!=1.){ float g=dot(y,vec3(.2126,.7152,.0722)); y=max(vec3(0.),g+(y-g)*uSat); }
  float n=hash(gl_FragCoord.xy+fract(floor(uTime*24.)*vec2(.754877,.569840))*512.)+hash(gl_FragCoord.yx+fract(floor(uTime*24.)*vec2(.569840,.754877))*512.+91.)-1.; float l=dot(y,vec3(.3,.6,.1)); y+=n*(uGrain*(.35+1.3*sqrt(max(l,0.))*(1.-l*.6))+.0022);
  vec2 o2=max(abs(s-(PL*.5-OFF))-PL*.5,0.); y*=1.-.92*smoothstep(0.,150.,length(o2));
  outc=vec4(y,1.);
}`;
  // Пролёт: кадр натянут на сетку по глубине, в буфер пишется «какая точка кадра видна в этом пикселе»
  const GVS = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D aDep; uniform vec4 uView,aP; uniform vec3 uCam,aO; uniform ivec2 uGrid; out vec3 q;
void main(){ ivec2 g=ivec2(gl_VertexID>>1,gl_InstanceID+(gl_VertexID&1)); vec2 t=vec2(g)/vec2(uGrid-1); ivec2 sz=textureSize(aDep,0); float w=texelFetch(aDep,ivec2(t*vec2(sz-1)+.5),0).r*aP.w; vec2 u=t*vec2(1680.,1080.)-vec2(40.,90.); vec2 e=(u-aP.yz)/aP.x; vec2 X=e-aO.xy*w; float Z=1.-aO.z*w; vec2 c=vec2(uView.x+uView.z*.5,uView.y+uView.w*.5); vec2 k=(uCam.x*X+(uCam.yz-c)*Z)/(uView.zw*.5); gl_Position=vec4(k.x,-k.y,Z-.08*w,Z); q=vec3(u,w); }`;
  const GFS = `#version 300 es
precision highp float; in vec3 q; uniform vec4 uM; out vec4 o; void main(){ vec2 d=fwidth(q.xy); float m=uM.x*max(1.-uM.y*q.z,1e-4); o=vec4(q,(d.x+d.y)<m*.5?2.:1.); }`;
  const PVS = `#version 300 es
precision highp sampler2D; layout(location=0) in vec4 a; layout(location=1) in vec4 b; uniform vec4 uView; uniform vec3 uCam,aO; uniform vec4 aP; uniform float uPx,uTime; uniform sampler2D aDep; out vec4 c; out float k;
void main(){ vec3 q=a.xyz-aO; if(q.z<.05){ gl_Position=vec4(2,2,2,1); return; } vec2 s=uCam.yz+uCam.x*q.xy/q.z; vec2 u=aP.yz+aP.x*a.xy/a.z; float w=textureLod(aDep,(u+vec2(40.,90.))/vec2(1680.,1080.),0.).r*aP.w; float vis=w>1./a.z+.004*aP.w+.03/a.z?0.:1.; vec2 n=(s-uView.xy)/uView.zw; gl_Position=vec4(n.x*2.-1.,1.-n.y*2.,0,1); gl_PointSize=clamp(a.w*uCam.x/q.z*uPx,1.,420.); c=b*vis; k=a.w; }`;
  const PFS = `#version 300 es
precision highp float; in vec4 c; in float k; out vec4 o; void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.||c.a<=0.) discard; float g=exp(-r*4.5)*(1.-r); o=vec4(c.rgb*g*c.a,0.); }`;
  const sh = (g, t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(o)); return o; };
  const prog = (g, a, b) => { const p = g.createProgram(); g.attachShader(p, sh(g, g.VERTEX_SHADER, a)); g.attachShader(p, sh(g, g.FRAGMENT_SHADER, b)); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i < n; i++) { const q = g.getActiveUniform(p, i).name.replace('[0]', ''); u[q] = g.getUniformLocation(p, q); } return { p, u }; };
  const bmp = b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });

  class Stage {
    constructor(canvas, tone) {
      const g = this.g = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!window.__shot }); if (!g) throw new Error('нет WebGL2');
      this.cv = canvas; this.M = prog(g, VS, FS); this.P = prog(g, PVS, PFS); if (g.getExtension('EXT_color_buffer_float')) { try { this.G = prog(g, GVS, GFS); this.evao = g.createVertexArray(); } catch (e) { console.warn(e.message); } } this.vao = g.createVertexArray(); g.bindVertexArray(this.vao); const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const l = g.getAttribLocation(this.M.p, 'p'); g.enableVertexAttribArray(l); g.vertexAttribPointer(l, 2, g.FLOAT, false, 0, 0);
      this.pvao = g.createVertexArray(); g.bindVertexArray(this.pvao); this.pb = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, this.pb); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 4, g.FLOAT, false, 32, 0); g.enableVertexAttribArray(1); g.vertexAttribPointer(1, 4, g.FLOAT, false, 32, 16);
      this.tFwd = this.lut(tone.fwd); this.tInv = this.lut(tone.inv); this.one = this.tex(g.R8, 1, 1, g.RED, g.UNSIGNED_BYTE, new Uint8Array([0]), g.NEAREST); this.win = this.tex(g.R8, 8, 8, g.RED, g.UNSIGNED_BYTE, new Uint8Array(64).fill(255), g.NEAREST); this.plates = new Map(); this.scale = 1; this.view = [0, 0, 1600, 900];
    }
    tex(f, w, h, a, b, d, fl, tgt) { const g = this.g, t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_ALIGNMENT, 1); g.texImage2D(g.TEXTURE_2D, 0, f, w, h, 0, a, b, d); for (const k of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(g.TEXTURE_2D, k, fl || g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); return t; }
    lut(a) { const g = this.g; return this.tex(g.R16F, a.length, 1, g.RED, g.FLOAT, new Float32Array(a)); }
    /* загрузка зала; всё тяжёлое (распаковка, декодирование) идёт вне основного потока или кусками */
    load(key, dir) {
      if (this.plates.has(key)) return this.plates.get(key).ready;
      const pl = { key, dir, ok: false }; this.plates.set(key, pl);
      pl.ready = (async () => {
        const blob = async f => { const r = await fetch(dir + f); if (!r.ok) throw new Error(dir + f + ' ' + r.status); return r.blob(); };
        const meta = await (await blob('meta.json')).text().then(JSON.parse); pl.m = meta; if (meta.eye[2] > 12) meta.ground = meta.eye[2] - 1.65; // вид с высоты: в дверь входим на высоте глаз
       
        const [base, light, dep, gb] = await Promise.all([blob('base.avif').then(bmp), meta.layers ? blob('light.avif').then(bmp) : null, blob('depth.bin').then(b => new Response(b.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()), meta.gbuf ? blob('gbuf.webp').then(bmp) : null]);
        const { dw: w, dh: h } = meta, n = w * h, raw = new Uint8Array(dep), q = new Uint16Array(n), F = new Float32Array(n), mk = new Uint8Array(n * 2); let i = 0;
        for (let y = 0; y < h; y++) for (let x = 0; x < w; x++, i++) { const a = x ? q[i - 1] : 0, b = y ? q[i - w] : 0, c = x && y ? q[i - w - 1] : 0; q[i] = (raw[i] << 8 | raw[n + i]) - 32768 + a + b - c; F[i] = q[i] / 65535; const m = raw[2 * n + i]; mk[2 * i] = (m >> 4) * 17; mk[2 * i + 1] = (m & 15) * 17; }
        await new Promise(r => setTimeout(r)); const g = this.g; if (this.dead) return pl;
        pl.dep = this.tex(g.R16F, w, h, g.RED, g.FLOAT, F); pl.msk = this.tex(g.RG8, w, h, g.RG, g.UNSIGNED_BYTE, mk);
        pl.base = g.createTexture(); g.bindTexture(g.TEXTURE_2D, pl.base); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, g.RGBA, g.UNSIGNED_BYTE, base); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); base.close();
        pl.lit = g.createTexture(); g.bindTexture(g.TEXTURE_2D_ARRAY, pl.lit); const L = Math.max(1, meta.layers), lw = meta.layers ? light.width : 1, lh = meta.layers ? Math.round(light.height / L) : 1; g.texStorage3D(g.TEXTURE_2D_ARRAY, 1, g.RGBA8, lw, lh, L);
        for (let k = 0; k < meta.layers; k++) { const c = await createImageBitmap(light, 0, k * lh, lw, lh, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); g.bindTexture(g.TEXTURE_2D_ARRAY, pl.lit); g.texSubImage3D(g.TEXTURE_2D_ARRAY, 0, 0, 0, k, lw, lh, 1, g.RGBA, g.UNSIGNED_BYTE, c); c.close(); }
        g.bindTexture(g.TEXTURE_2D_ARRAY, pl.lit); for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D_ARRAY, a, b); if (light) light.close();
        if (gb) { pl.gbuf = g.createTexture(); g.bindTexture(g.TEXTURE_2D, pl.gbuf); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, g.RGBA, g.UNSIGNED_BYTE, gb); for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, a, b); gb.close(); }
        pl.ok = true; return pl;
      })(); pl.ready.catch(e => { console.warn(e); this.plates.delete(key); }); return pl.ready;
    }
    get(key) { const p = this.plates.get(key); return p && p.ok ? p : null; }
    keep(keys) { for (const [k, p] of this.plates) if (p.ok && !keys.includes(k)) { const g = this.g; for (const t of [p.base, p.dep, p.msk, p.lit, p.gbuf]) if (t) g.deleteTexture(t); this.plates.delete(k); } }
    setWindows(a) { const g = this.g; g.bindTexture(g.TEXTURE_2D, this.win); g.pixelStorei(g.UNPACK_ALIGNMENT, 1); g.texSubImage2D(g.TEXTURE_2D, 0, 0, 0, 8, 8, g.RED, g.UNSIGNED_BYTE, a); }
    size(w, h, dpr) { const cap = 4.4e6, k = Math.min(1, Math.sqrt(cap / (w * h * dpr * dpr))) * dpr * this.scale; const W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k)); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } const s = Math.min(w / 1600, h / 900); this.view = [800 - w / s / 2, 450 - h / s / 2, w / s, h / s]; }
    /* S: {a,b: залы, cam:[f,cx,cy], ao,bo: смещения камеры [x,вниз,вперёд], wa,wb: веса света, mode, ...} */
    map(S) {
      const g = this.g, a = S.a, { u } = this.G, k = Math.min(1, 1500 / this.cv.width), W = Math.round(this.cv.width * k), H = Math.round(this.cv.height * k); if (!this.fb || this.fw !== W || this.fh !== H) { this.fb = this.fb || g.createFramebuffer(); if (this.mt) { g.deleteTexture(this.mt); g.deleteRenderbuffer(this.rb); } this.mt = this.tex(g.RGBA32F, W, H, g.RGBA, g.FLOAT, null, g.NEAREST); this.rb = g.createRenderbuffer(); g.bindRenderbuffer(g.RENDERBUFFER, this.rb); g.renderbufferStorage(g.RENDERBUFFER, g.DEPTH_COMPONENT24, W, H); g.bindFramebuffer(g.FRAMEBUFFER, this.fb); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, this.mt, 0); g.framebufferRenderbuffer(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.RENDERBUFFER, this.rb); this.fw = W; this.fh = H; this.fbok = g.checkFramebufferStatus(g.FRAMEBUFFER) === g.FRAMEBUFFER_COMPLETE; }
      if (!this.fbok) { g.bindFramebuffer(g.FRAMEBUFFER, null); return 0; }
      g.bindFramebuffer(g.FRAMEBUFFER, this.fb); g.viewport(0, 0, W, H); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT); g.enable(g.DEPTH_TEST); g.disable(g.BLEND); g.useProgram(this.G.p); g.bindVertexArray(this.evao); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, a.dep); g.uniform1i(u.aDep, 0); g.uniform4fv(u.uView, this.view); g.uniform4f(u.aP, a.m.f, a.m.vp[0], a.m.vp[1], a.m.wmax); g.uniform3fv(u.uCam, S.cam); g.uniform3fv(u.aO, S.ao); g.uniform4f(u.uM, this.view[2] / W * a.m.f / S.cam[0], S.ao[2], 0, 0); const q = this.grid || 896; g.uniform2i(u.uGrid, q, Math.round(q * .643)); g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, q * 2, Math.round(q * .643) - 1); g.disable(g.DEPTH_TEST); g.bindFramebuffer(g.FRAMEBUFFER, null); return k;
    }
    draw(S) {
      const g = this.g, { u } = this.M, a = S.a, b = S.b && S.b.ok ? S.b : null; const mk = S.mesh && this.G ? this.map(S) : 0; g.viewport(0, 0, this.cv.width, this.cv.height); g.disable(g.BLEND); g.useProgram(this.M.p); g.bindVertexArray(this.vao); let n = 0;
      const T = (loc, t, tg) => { g.activeTexture(g.TEXTURE0 + n); g.bindTexture(tg || g.TEXTURE_2D, t); g.uniform1i(loc, n++); };
      T(u.tFwd, this.tFwd); T(u.tInv, this.tInv); const mode = b ? S.mode : 0, q = b || a;
      for (const [x, p] of [['a', a], ['b', q]]) { T(u[x + 'Base'], p.base); T(u[x + 'Dep'], p.dep); T(u[x + 'Msk'], p.msk); T(u[x + 'Lit'], p.lit, g.TEXTURE_2D_ARRAY); g.uniform4f(u[x + 'P'], p.m.f, p.m.vp[0], p.m.vp[1], p.m.wmax); g.uniform1i(u[x + 'N'], p.m.layers); g.uniform1i(u[x + 'K'], p.m.pack || 0); }
      T(u.aGbuf, a.gbuf || this.one); g.uniform1f(u.uHasG, a.gbuf ? 1 : 0); T(u.tWin, this.win); T(u.tMap, mk ? this.mt : this.one); g.uniform1f(u.uMapOn, mk ? 1 / mk : 0); if (S.inset) g.uniform3fv(u.uIn, S.inset);
      const W = (l, w) => { const f = new Float32Array(16).fill(1); (w || []).forEach((v, i) => { f[i] = v; }); g.uniform1fv(l, f); }; W(u.aW, S.wa); W(u.bW, S.wb);
      g.uniform4fv(u.uView, this.view); g.uniform3fv(u.uCam, S.cam); g.uniform3fv(u.aO, S.ao || [0, 0, 0]); g.uniform3fv(u.bO, S.bo || [0, 0, 0]); g.uniform1i(u.aS, S.na || 10); g.uniform1i(u.bS, S.nb || 14); g.uniform1i(u.uMode, mode);
      const D = a.m.portal; if (D && mode === 1) { g.uniform4f(u.uDoor, D.w, D.h, D.arch === false ? 0 : 1, 0); g.uniform3f(u.uDoorAt, D.x, -D.y, D.z); g.uniform2fv(u.uDoorS, S.doorS); }
      g.uniform3fv(u.uGlow, S.glow || [1, .8, .5]); g.uniform1f(u.uTime, S.t % 4096); g.uniform1f(u.uExpo, S.expo == null ? 1 : S.expo); g.uniform1f(u.uGrain, S.grain || 0); g.uniform1f(u.uMixAB, S.mix || 0); g.uniform1f(u.uHaze, S.haze == null ? .3 : S.haze); g.uniform1f(u.uBoost, S.boost == null ? 1.4 : S.boost); g.uniform1f(u.uSat, S.sat == null ? 1 : S.sat); g.uniform1f(u.uRipple, S.ripple || 0); g.uniform1f(u.uFlash, S.flash || 0); g.uniform3fv(u.uFlashAt, S.flashAt || [800, 450, 900]); g.uniform1f(u.uStars, S.stars || 0); g.uniform1f(u.uStarY, S.starY || 0); g.uniform4fv(u.uTorch, S.torch || [0, 0, 0, 1]); g.uniform4fv(u.uSw, S.sweep || [0, 1, 0, 0]); g.uniform3fv(u.uSwD, S.sweepD || [1, 0, 0]); g.uniform4fv(u.uWob, S.wob ? S.wob.box : [0, 0, 0, 0]); g.uniform4fv(u.uWobP, S.wob ? S.wob.p : [0, 1, 0, 0]);
      const fl = S.flames || []; g.uniform1i(u.uFlN, Math.min(16, fl.length)); if (fl.length) { const f = new Float32Array(64); fl.slice(0, 16).forEach((k, i) => f.set([k.x, k.y, k.z, k.h], i * 4)); g.uniform4fv(u.uFl, f); }
      const w = S.windows ? a.m.windows : null; g.uniform4f(u.uWin, w ? w.x0 : 0, w ? w.y0 : 0, w ? w.dx : 0, w ? w.dy : 0); if (w) { g.uniform4f(u.uWin2, w.w, w.h, 0, 0); g.uniform1f(u.uWinT, w.water); }
      if (S.alpha != null) { g.enable(g.BLEND); g.blendColor(0, 0, 0, S.alpha); g.blendFunc(g.CONSTANT_ALPHA, g.ONE_MINUS_CONSTANT_ALPHA); }
      g.drawArrays(g.TRIANGLES, 0, 3);
      if (S.pts && S.pts.length) { const { u: v } = this.P; g.useProgram(this.P.p); g.bindVertexArray(this.pvao); g.bindBuffer(g.ARRAY_BUFFER, this.pb); g.bufferData(g.ARRAY_BUFFER, S.pts, g.DYNAMIC_DRAW); g.uniform4fv(v.uView, this.view); g.uniform3fv(v.uCam, S.cam); g.uniform3fv(v.aO, S.ao || [0, 0, 0]); g.uniform4f(v.aP, a.m.f, a.m.vp[0], a.m.vp[1], a.m.wmax); g.uniform1f(v.uPx, this.cv.height / this.view[3]); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, a.dep); g.uniform1i(v.aDep, 0); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_COLOR); g.drawArrays(g.POINTS, 0, S.pts.length / 8); }
    }
  }
  /* пролёт из зала a в зал b: k 0..1. До PASS камера идёт к двери, в проёме слепнет от света, дальше новый зал проступает и замирает */
  const PASS = .66, mix = (x, y, t) => x + (y - x) * t, sst = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  Stage.flight = function (a, b, k, straight) {
    const D = a.m.portal, g = b.m.eye[2] - (b.m.ground || 0), q = Math.min(1, k / PASS), near = Math.min(.9, D.w * a.m.f / 2300 / D.z), E = (q < .5 ? 2 * q * q : 1 - (1 - q) ** 1.7 * 2 ** .7) * (1 - near), r = 1 - E, lat = straight ? E : 1 - r ** 1.75, fl = sst(PASS - .19, PASS - .02, k) * (1 - sst(PASS, .94, k));
    if (k < PASS) { const f = a.m.f, cx = a.m.vp[0], cy = a.m.vp[1], ty = -(D.y + g), ao = [D.x * lat, ty * lat, D.z * E], z = D.z - ao[2], c = [f, straight ? cx - f * (D.x - ao[0]) / z * sst(.1, .95, q) : mix(cx, 800, sst(0, 1, q) * .8), cy]; return { phase: 0, mode: 1, cam: c, ao, doorS: [c[1] + f * (D.x - ao[0]) / z, c[2] + f * (ty - ao[1]) / z], bo: [0, 0, -z * mix(5, 1.2, E)], flash: fl, flashAt: [c[1] + f * (D.x - ao[0]) / z, c[2] + f * (-(D.y + D.h * .5) - ao[1]) / z, Math.max(120, f * D.h * .9 / z)], q }; }
    const t = (k - PASS) / (1 - PASS), s = (1 - t) ** 3; return { phase: 1, mode: 0, cam: [b.m.f, b.m.vp[0], b.m.vp[1]], ao: [0, 0, -s * .09 / Math.max(.02, b.m.wmax * .35)], flash: 1 - sst(PASS, PASS + .07, k), q: 1, t };
  };
  window.Stage = Stage;
})();
