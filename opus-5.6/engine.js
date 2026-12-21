/* Рой. Один буфер на 2^20 точек, WebGL2, без библиотек.
   Каждая точка — vec4(x, y, z, w) в координатах сцены 1600×900, w = класс цвета * 10 + размер.
   При росте роя точка i рождается из точки i mod n: перелёт выглядит как деление. */
(function () {
  'use strict';
  const MAX = 1 << 20;

  const BG_VS = `#version 300 es
  void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); gl_Position = vec4(p*2.-1.,0.,1.); }`;

  const BG_FS = `#version 300 es
  precision highp float;
  uniform vec2 uOff; uniform float uScale, uH, uTime, uT;
  uniform vec3 uBgA,uBgB,uHaA,uHaB,uSuA,uSuB; uniform vec4 uSunA,uSunB; uniform vec2 uWave;
  out vec4 o;
  float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  // плоское небо с концентрическими полосами вокруг диска, как в шелкографии
  vec3 sky(vec2 p, vec3 bg, vec3 ha, vec3 su, vec4 s){
    float d = distance(p, s.xy);
    float a = atan(p.y-s.y, p.x-s.x);
    float w = s.w * (1. + .012*sin(a*9.+uTime*.35) + .008*sin(a*17.-uTime*.5));
    float k = max(0., (d - s.z)/w), px = 1.2/(uScale*w);
    float q = floor(k) + smoothstep(1.-px, 1., fract(k));
    vec3 c = mix(bg, ha, .82*pow(.70, q));
    return mix(c, su, 1.-smoothstep(s.z-1./uScale, s.z+1./uScale, d));
  }
  void main(){
    vec2 px = vec2(gl_FragCoord.x, uH-gl_FragCoord.y);
    vec2 p = (px-uOff)/uScale;
    float R = uT*uT*(3.-2.*uT)*2300.;
    float d = distance(p,uWave);
    vec4 sun = mix(uSunA,uSunB,smoothstep(0.,1.,uT));
    // ударная волна несёт новое небо
    float ring = exp(-pow((d-R)/70.,2.))*step(.001,uT)*(1.-uT);
    vec2 q = p + normalize(p-uWave+.001)*ring*-46.;
    vec3 A = sky(q,uBgA,uHaA,uSuA,sun), B = sky(q,uBgB,uHaB,uSuB,sun);
    vec3 c = mix(A,B, uT>=1. ? 1. : smoothstep(R+3.,R-3.,d)*step(.001,uT));
    c += ring*.16;
    c += (hash(px+fract(uTime)*61.)-.5)*.028;
    o = vec4(c,1.);
  }`;

  const VS = `#version 300 es
  precision highp float;
  layout(location=0) in vec4 aA; layout(location=1) in vec4 aB;
  uniform float uT,uTime,uScale,uDpr; uniform vec2 uOff,uRes;
  uniform vec4 uRotA,uRotB;      // rx, ry, rz, wave
  uniform vec3 uPivA,uPivB;
  uniform vec3 uColA[3],uColB[3]; uniform vec4 uStA,uStB; // size, alpha, drift, min px
  uniform vec3 uMouse;
  out vec4 vC; out float vS;
  float h1(float n){ return fract(sin(n*12.9898)*43758.5453); }
  vec3 xf(vec3 p, vec4 r, vec3 c, float drift, float h){
    p -= c;
    float s=sin(r.z),k=cos(r.z); p.xy=mat2(k,s,-s,k)*p.xy;
    s=sin(r.y);k=cos(r.y); p.xz=mat2(k,s,-s,k)*p.xz;
    s=sin(r.x);k=cos(r.x); p.yz=mat2(k,s,-s,k)*p.yz;
    p += c;
    p.y += r.w*sin(p.x*.007+p.z*.011+uTime*1.1)*(.4+.6*h);
    p += drift*vec3(sin(uTime*.7+h*40.),cos(uTime*.6+h*70.),0.);
    return p;
  }
  void main(){
    float id=float(gl_VertexID%65521), h=h1(id+1.), h2=h1(id+77.);
    float t=clamp(uT*1.55-h*.55,0.,1.); t=t*t*t*(t*(t*6.-15.)+10.);
    vec3 a=xf(aA.xyz,uRotA,uPivA,uStA.z,h), b=xf(aB.xyz,uRotB,uPivB,uStB.z,h);
    vec3 p=mix(a,b,t);
    float arc=sin(3.14159*t);
    float an=h*6.2832+t*3.;
    p.xy += arc*vec2(cos(an),sin(an))*(30.+150.*h2*h2);
    p.z  += arc*(h2-.5)*500.;
    vec2 m=p.xy-uMouse.xy; float md=length(m)+.01;
    p.xy += m/md*uMouse.z*exp(-md*md/9000.)*42.;
    float f=1400./max(200.,1400.+p.z);
    vec2 s=(p.xy-vec2(800.,450.))*f+vec2(800.,450.);
    vec2 px=s*uScale+uOff;
    gl_Position=vec4(px.x/uRes.x*2.-1.,1.-px.y/uRes.y*2.,0.,1.);
    float cA=floor(aA.w/10.),cB=floor(aB.w/10.);
    float sA=(aA.w-cA*10.)*uStA.x, sB=(aB.w-cB*10.)*uStB.x;
    float sz=mix(sA,sB,t)*f*uScale; float mn=mix(uStA.w,uStB.w,t)*uDpr;
    vS=max(sz,mn); gl_PointSize=vS+1.;
    vec3 c=mix(uColA[int(cA)],uColB[int(cB)],t);
    float al=mix(uStA.y,uStB.y,t)*clamp(f*1.25-.25,.12,1.);
    vC=vec4(c,al);
  }`;

  const FS = `#version 300 es
  precision highp float; in vec4 vC; in float vS; out vec4 o;
  void main(){
    float a=1.;
    if(vS>2.5){ float d=length(gl_PointCoord-.5)*(vS+1.); a=1.-smoothstep(vS*.5-.6,vS*.5+.4,d); }
    if(a<.01) discard;
    o=vec4(vC.rgb*vC.a*a,vC.a*a);
  }`;

  function prog(gl, v, f) {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x);
      if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x));
      gl.attachShader(p, x);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const k = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[k] = gl.getUniformLocation(p, k); }
    return { p, u };
  }

  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

  class Swarm {
    constructor(canvas) {
      this.cv = canvas;
      const gl = this.gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' });
      if (!gl) throw new Error('WebGL2 недоступен');
      this.bg = prog(gl, BG_VS, BG_FS); this.pt = prog(gl, VS, FS);
      this.empty = gl.createVertexArray(); this.vao = gl.createVertexArray();
      this.bufs = [gl.createBuffer(), gl.createBuffer()];
      for (const b of this.bufs) { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, MAX * 16, gl.DYNAMIC_DRAW); }
      this.A = this.B = null; this.nDraw = 0; this.t = 1; this.dur = 1; this.clock = 0;
      this.mouse = [0, 0, 0]; this.mTarget = 0; this.q = 1; this.slow = 0; this.wave = [800, 450];
      this.resize(); addEventListener('resize', () => this.resize());
      canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); location.reload(); });
    }
    resize() {
      this.dpr = Math.min(devicePixelRatio || 1, 2) * this.q;
      const w = innerWidth, h = innerHeight;
      this.cv.width = Math.round(w * this.dpr); this.cv.height = Math.round(h * this.dpr);
      const s = Math.min(w / 1600, h / 900);
      this.scale = s * this.dpr; this.off = [(w - 1600 * s) / 2 * this.dpr, (h - 900 * s) / 2 * this.dpr];
    }
    // look: тема кадра; data: Float32Array 4*n
    go(look, data, dur) {
      const n = data.length / 4;
      const prev = this.B || { look, data, n, spin: 0 };
      // если новый кадр пришёл посреди перелёта, стартуем из прежней цели
      this.A = prev; this.B = { look, data, n, spin: 0 };
      this.upload(0, prev.data, prev.n, Math.max(prev.n, n));
      this.upload(1, data, n, Math.max(prev.n, n));
      this.nDraw = Math.max(prev.n, n); this.t = dur > 0 ? 0 : 1; this.dur = dur || 1;
      this.wave = [look.sun[0], look.sun[1]];
    }
    upload(k, data, n, total) {
      const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.bufs[k]);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, data);
      for (let o = n; o < total; o += n) gl.bufferSubData(gl.ARRAY_BUFFER, o * 16, data, 0, Math.min(n, total - o) * 4);
    }
    frame(dt) {
      const gl = this.gl; this.clock += dt;
      if (this.t < 1) { this.t = Math.min(1, this.t + dt / this.dur); if (this.t === 1) this.nDraw = this.B.n; }
      this.mouse[2] += (this.mTarget * (this.B.look.play ? 1 : 0) - this.mouse[2]) * Math.min(1, dt * 6);
      const L = [this.A, this.B];
      for (const s of new Set(L)) s.spin += dt;
      gl.viewport(0, 0, this.cv.width, this.cv.height);
      gl.disable(gl.BLEND);
      let { p, u } = this.bg; gl.useProgram(p); gl.bindVertexArray(this.empty);
      gl.uniform2f(u.uOff, ...this.off); gl.uniform1f(u.uScale, this.scale); gl.uniform1f(u.uH, this.cv.height);
      gl.uniform1f(u.uTime, this.clock); gl.uniform1f(u.uT, this.t); gl.uniform2f(u.uWave, ...this.wave);
      ['A', 'B'].forEach((k, i) => {
        const l = L[i].look;
        gl.uniform3fv(u['uBg' + k], hex(l.bg)); gl.uniform3fv(u['uHa' + k], hex(l.halo)); gl.uniform3fv(u['uSu' + k], hex(l.disc));
        gl.uniform4fv(u['uSun' + k], l.sun);
      });
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      ({ p, u } = this.pt); gl.useProgram(p); gl.bindVertexArray(this.vao);
      for (let i = 0; i < 2; i++) { gl.bindBuffer(gl.ARRAY_BUFFER, this.bufs[i]); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 0, 0); }
      gl.uniform1f(u.uT, this.t); gl.uniform1f(u.uTime, this.clock); gl.uniform1f(u.uScale, this.scale); gl.uniform1f(u.uDpr, this.dpr);
      gl.uniform2f(u.uOff, ...this.off); gl.uniform2f(u.uRes, this.cv.width, this.cv.height); gl.uniform3f(u.uMouse, ...this.mouse);
      ['A', 'B'].forEach((k, i) => {
        const s = L[i], l = s.look, r = l.rot || [0, 0, 0, 0], v = l.spin || [0, 0, 0];
        gl.uniform4f(u['uRot' + k], r[0] + v[0] * s.spin, r[1] + v[1] * s.spin, r[2] + v[2] * s.spin, r[3] || 0);
        gl.uniform3fv(u['uPiv' + k], l.piv || [800, 450, 0]);
        gl.uniform3fv(u['uCol' + k], [l.dot, l.acc, l.dim || l.dot].flatMap(hex));
        gl.uniform4f(u['uSt' + k], l.size, l.alpha == null ? 1 : l.alpha, l.drift || 0, l.min || 0);
      });
      gl.drawArrays(gl.POINTS, 0, this.nDraw);
      // слабая видеокарта: снижаем разрешение, число точек не трогаем
      if (this.t === 1 && dt > .05 && dt < .5) { if (++this.slow > 25 && this.q > .5) { this.q *= .75; this.slow = 0; this.resize(); } }
      else this.slow = Math.max(0, this.slow - .5);
    }
  }
  window.Swarm = Swarm;
})();
