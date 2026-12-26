const DURATION = 13, IMPACT = 2.42, CRACKLE = 8.6;
const canvas = document.getElementById('c'), msg = document.getElementById('msg');
const gl = canvas.getContext('webgl2', {antialias:false, preserveDrawingBuffer:true, powerPreference:'high-performance'});
if (!gl || !gl.getExtension('EXT_color_buffer_float')) {
  msg.style.opacity = 1; msg.textContent = 'This animation needs WebGL 2 with float render targets. The video version works everywhere.';
  throw new Error('WebGL2 float targets unavailable');
}
gl.getExtension('OES_texture_float_linear');

// ---------- Keyframes: smooth curves through authored values ----------
const KEYS = {
  // Camera: rides down with the match, holds on the catch, then pulls back to reveal the camp
  camX:  [[0,.9],[2.4,1.2],[4.4,.7],[9.2,4.2],[13,2.2]],
  camY:  [[0,9.0],[2.45,2.8],[4.4,2.75],[9.2,5.6],[13,5.0]],
  camZ:  [[0,4.5],[2.4,5.6],[4.4,6.6],[9.2,24],[13,25.5]],
  tgtX:  [[0,.25],[2.4,.15],[4.6,.05],[9.2,-2.6],[13,-2.3]],
  tgtY:  [[0,9.12],[.8,7.70],[1.6,5.15],[2.42,1.62],[4.4,1.75],[9.2,5.7],[13,6.3]],
  tgtZ:  [[0,1.2],[4.4,.8],[9,-1],[13,-1]],
  spread:[[0,0],[2.5,0],[2.9,.35],[4.2,1.15],[5.6,2.6],[7.5,3.6],[13,3.8]],   // burn front in the tinder
  logs:  [[0,0],[4.4,0],[5.2,.9],[8,2.15],[13,3.0]],                          // burn front in the logs
  bed:   [[0,0],[3.6,0],[7,.6],[13,1]],
  mchar: [[0,.74],[2.4,.72],[3.4,.45],[4.8,-.12],[13,-.12]],                 // burn front along the match
  mlit:  [[0,.0],[.12,1],[5,1],[6,0],[13,0]],
  fire:  [[0,0],[2.6,0],[3.2,.06],[4.4,.18],[5.4,.45],[6.6,.85],[8,1],[13,1]],
  radius:[[0,.0],[2.55,.0],[2.7,.45],[3.4,.75],[4.4,1.6],[5.6,2.9],[7,3.3],[13,3.3]],  // ray-march bounds
  psize: [[0,.16],[2.6,.22],[4.4,.38],[7,1],[13,1]],
  smoke: [[0,.0],[2.5,.0],[2.8,.55],[4.6,.9],[7,.55],[13,.45]],
  expo:  [[0,1.35],[2.4,1.3],[4.4,1.05],[7,.86],[9.5,1.0],[13,1.0]],
};
// Fire tongues: x, z, base height, seed, then keys for height and width. They catch one after another.
const TONGUES = [
  {p:[LAND[0]+.46,LAND[2]+.10,.90,.3], h:[[2.5,0],[3.1,.55],[4.2,1.35],[5.6,2.6],[7.4,3.6]], w:[[2.5,.05],[3.1,.15],[4.2,.30],[5.6,.62],[7.4,.80]]},
  {p:[-.30,.75,.40,1.1],  h:[[3.1,0],[4.0,1.0],[5.2,2.4],[7.2,4.4]], w:[[3.1,.08],[4,.24],[5.2,.55],[7.2,.90]]},
  {p:[.15,.05,.25,2.4],   h:[[3.6,0],[4.6,1.7],[5.8,5.8],[7.6,10.6],[13,11.0]], w:[[3.6,.12],[4.6,.42],[5.8,1.0],[7.6,1.55]]},
  {p:[-.95,-.15,.25,3.7], h:[[4.1,0],[5.4,3.0],[7.4,7.6]], w:[[4.1,.12],[5.4,.55],[7.4,1.05]]},
  {p:[1.05,-.10,.25,5.2], h:[[4.0,0],[5.5,3.2],[7.6,8.0]], w:[[4,.12],[5.5,.55],[7.6,1.05]]},
  {p:[.10,-1.05,.25,6.6], h:[[4.5,0],[6.0,3.6],[7.8,7.2]], w:[[4.5,.15],[6,.75],[7.8,1.2]]},
  {p:[.45,.95,.35,8.1],   h:[[3.9,0],[5.2,1.7],[7.0,3.2]], w:[[3.9,.10],[5.2,.38],[7,.68]]},
];
function key(name, t) {            // monotone cubic: no overshoot between keys
  const k = typeof name==='string' ? KEYS[name] : name, n = k.length;
  if (t <= k[0][0]) return k[0][1]; if (t >= k[n-1][0]) return k[n-1][1];
  let i = 0; while (t > k[i+1][0]) i++;
  const sl = j => (k[j+1][1]-k[j][1])/(k[j+1][0]-k[j][0]);
  const tan = j => { if (j===0||j===n-1) return 0; const a=sl(j-1), b=sl(j); return a*b<=0 ? 0 : 2*a*b/(a+b); };
  const h = k[i+1][0]-k[i][0], u = (t-k[i][0])/h, u2=u*u, u3=u2*u;
  return (2*u3-3*u2+1)*k[i][1]+(u3-2*u2+u)*h*tan(i)+(-2*u3+3*u2)*k[i+1][1]+(u3-u2)*h*tan(i+1);
}
const h1 = n => { const x=Math.sin(n*127.1)*43758.5453; return x-Math.floor(x); };
const n1 = (x,s=0) => { const i=Math.floor(x), f=x-i, u=f*f*(3-2*f); return (h1(i+s*57)*(1-u)+h1(i+1+s*57)*u)*2-1; };

// ---------- Matrices ----------
const sub=(a,b)=>a.map((x,i)=>x-b[i]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], unit=a=>{const l=Math.hypot(...a);return a.map(x=>x/l);};
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;};
const persp=(tx,ty,n,f)=>new Float32Array([1/tx,0,0,0, 0,1/ty,0,0, 0,0,(f+n)/(n-f),-1, 0,0,2*f*n/(n-f),0]);
function look(e,t,up){const F=unit(sub(t,e)),R=unit(cross(F,up)),U=cross(R,F);
  return {F,R,U,m:new Float32Array([R[0],U[0],-F[0],0,R[1],U[1],-F[1],0,R[2],U[2],-F[2],0,-dot(R,e),-dot(U,e),dot(F,e),1])};}

// ---------- The match as a rigid body: slow-motion fall, one small bounce, rest ----------
function matchPose(t) {
  const REST=1.70, T=Math.min(t,IMPACT); let ang=.55+T*.52+.16*T*T, yaw=.10+T*.06, x=.35-.20*T/IMPACT, y=8.9-1.15*T-.5*(7.78-1.15*IMPACT)*2/(IMPACT*IMPACT)*T*T, z=LAND[2];
  const ar=.55+IMPACT*.52+.16*IMPACT*IMPACT;               // angle at impact, eased to rest with a bounce
  if (t>IMPACT) { const u=t-IMPACT, e=Math.exp(-u*5); y=LAND[1]+.16*Math.abs(Math.sin(u*6.5))*Math.exp(-u*4.2); ang=REST+(ar-REST)*e*Math.cos(u*8); yaw=.10+IMPACT*.06+.05*(1-e); x=.15+.05*(1-e)-.05; x=.15-.05*(1-e); y-=.78*sst(3.2,5.4,t); ang+=.12*sst(3.4,5,t); }
  const c=Math.cos(ang),s=Math.sin(ang),cy=Math.cos(yaw),sy=Math.sin(yaw);
  // local y points along the match; it tips over in the plane set by yaw
  const Y=[s*cy,c,s*sy], X=[c*cy,-s,c*sy], Z=[-sy,0,cy], o=[x-Y[0]*.5,y-Y[1]*.5,z-Y[2]*.5];
  return {m:new Float32Array([...X,0,...Y,0,...Z,0,...o,1]), head:[o[0]+Y[0]*.96,o[1]+Y[1]*.96,o[2]+Y[2]*.96]};
}
// ---------- Everything that varies with time ----------
const mix=(a,b,k)=>a+(b-a)*k, sst=(a,b,x)=>{ const k=Math.min(Math.max((x-a)/(b-a),0),1); return k*k*(3-2*k); };
function stateAt(t, aspect) {
  const s={t}; for (const k in KEYS) s[k]=key(k,t);
  const mp=matchPose(t); s.M=mp.m; s.head=mp.head;
  const vy=t<IMPACT?1.15+(7.78-1.15*IMPACT)*2/(IMPACT*IMPACT)*t:0;           // falling air stretches the flame
  s.msize=[(.62+.10*Math.min(vy,3)+.05*n1(t*9,2))*mix(1,.9,sst(2.4,3,t)), .105-.006*Math.min(vy,3)];
  s.flick=1+.11*n1(t*6.3)+.07*n1(t*14,2)+.04*n1(t*27,3);
  const gust=.10*n1(t*.9,7)+.05*n1(t*2.3,8); s.lean=[gust+.03,.05*n1(t*1.1,9)];
  s.fl=[]; s.fs=[]; s.top=0;
  TONGUES.forEach((q,i)=>{ const H=key(q.h,t)*(1+.13*n1(t*2.9,20+i)+.07*n1(t*7.1,40+i)), W=key(q.w,t)*(1+.08*n1(t*2.3,60+i)); const y=q.p[2]-(i?0:.58*sst(3.2,5.4,t)); s.fl.push(q.p[0],y,q.p[1],q.p[3]); s.fs.push(H,W); s.top=Math.max(s.top,y+H); });
  const c=sst(3.2,6,t); s.fc=[mix(LAND[0]+.5,0,c),.4,mix(LAND[2]-.1,0,c)];
  const ty=Math.tan(17.5*Math.PI/180)*Math.max(1,1.25/aspect); s.tan=[ty*aspect,ty];
  s.cam=[s.camX+.05*n1(t*.6,11)*s.psize*3,s.camY+.04*n1(t*.5,12)*s.psize*3,s.camZ]; s.tgt=[s.tgtX,s.tgtY+.015*n1(t*.8,14),s.tgtZ];
  s.view=look(s.cam,s.tgt,[0,1,0]); s.vp=mul(persp(s.tan[0],s.tan[1],.4,600),s.view.m);
  // One light: it rides with the match flame, then grows into the campfire
  const g=sst(2.7,6.8,t), f=s.fire;
  const mp0=[s.head[0]+.05,s.head[1]+.42,s.head[2]+.18], fp=[.25+s.lean[0]*4+.22*n1(t*5,30),mix(2.3,5.6,g),.45+.22*n1(t*4.3,31)];
  s.lpos=mp0.map((v,i)=>mix(v,fp[i],g)); s.soft=mix(.45,20,g*g);
  const I=(5.2*s.mlit*(1-g)+900*Math.pow(f,1.7)*mix(.35,1,g))*s.flick; s.lcol=[I,I*.45,I*.145];
  s.fog=mix(.0014,.00009,g); s.hc=[mix(s.head[0],0,g),mix(s.head[1]+.1,1.5,g),mix(s.head[2],0,g)]; s.hs=mix(.22,2.3,g);
  s.emit=t<4.2?[LAND[0]+.5,LAND[1]+.05,LAND[2]-.05]:[0,1.6,.1]; s.er=t<4.2?.12:1.5;
  s.rate=t<2.5?0:Math.min(1,.10+.9*f)*(t>CRACKLE&&t<CRACKLE+.5?1:.42);
  { const d=sst(2.0,2.6,t),e=sst(4.5,7,t); s.focus=s.head.map((v,i)=>mix(mix(v,LAND[i],d),[0,2,2][i],e)); }
  s.lvp=mul(persp(Math.tan(1.27),Math.tan(1.27),.2,120),look(s.lpos,[s.lpos[0],s.lpos[1]-1,s.lpos[2]],[0,0,-1]).m);
  return s;
}

// ---------- GL helpers ----------
function program(vs, fs, tf) {
  const p=gl.createProgram();
  for (const [ty,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
    const s=gl.createShader(ty); gl.shaderSource(s,src); gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) { const l=gl.getShaderInfoLog(s), n=+(l.match(/0:(\d+)/)||[])[1]; throw new Error(l+'\n'+src.split('\n').slice(n-2,n+1).join('\n')); }
    gl.attachShader(p,s);
  }
  if(tf) gl.transformFeedbackVaryings(p,tf,gl.INTERLEAVED_ATTRIBS);
  gl.linkProgram(p); if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u={}; let unit=0; const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);
  for(let i=0;i<n;i++){ const a=gl.getActiveUniform(p,i),l=gl.getUniformLocation(p,a.name),nm=a.name.replace('[0]','');
    const S=[gl.SAMPLER_2D,gl.SAMPLER_3D,gl.SAMPLER_2D_SHADOW].includes(a.type);
    if(S){ const k=unit++,tgt=a.type===gl.SAMPLER_3D?gl.TEXTURE_3D:gl.TEXTURE_2D; u[a.name]=v=>{gl.activeTexture(gl.TEXTURE0+k);gl.bindTexture(tgt,v);gl.uniform1i(l,k);}; }
    else u[nm]={[gl.FLOAT]:v=>gl.uniform1f(l,v),[gl.INT]:v=>gl.uniform1i(l,v),[gl.FLOAT_VEC2]:v=>gl.uniform2fv(l,v),[gl.INT_VEC2]:v=>gl.uniform2iv(l,v),[gl.FLOAT_VEC3]:v=>gl.uniform3fv(l,v),[gl.FLOAT_VEC4]:v=>gl.uniform4fv(l,v),[gl.FLOAT_MAT4]:v=>gl.uniformMatrix4fv(l,false,v)}[a.type]; }
  return {p,use(vals){ gl.useProgram(p); for(const k in vals) if(u[k]) u[k](vals[k]); }};
}
function tex(w,h,fmt=gl.RGBA16F,filter=gl.LINEAR){ const t=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,t); gl.texStorage2D(gl.TEXTURE_2D,1,fmt,w,h);
  for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,filter],[gl.TEXTURE_MAG_FILTER,filter],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,k,v); return t; }
function target(w,h,fmt){ const t=tex(w,h,fmt),f=gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER,f); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0); return {t,f,w,h}; }
const bind=r=>{ gl.bindFramebuffer(gl.FRAMEBUFFER,r?r.f:null); gl.viewport(0,0,r?r.w:canvas.width,r?r.h:canvas.height); };
const emptyVAO=gl.createVertexArray();
const full=(prog,vals,dst)=>{ bind(dst); prog.use(vals); gl.bindVertexArray(emptyVAO); gl.drawArrays(gl.TRIANGLES,0,3); };

const P={ bake:program(GLSL.quadVS,GLSL.bakeFS), scene:program(GLSL.sceneVS,GLSL.sceneFS), shadow:program(GLSL.shadowVS,GLSL.shadowFS),
  ao:program(GLSL.quadVS,GLSL.aoFS), resolve:program(GLSL.quadVS,GLSL.resolveFS), dof:program(GLSL.quadVS,GLSL.dofFS), vol:program(GLSL.quadVS,GLSL.volFS),
  copy:program(GLSL.quadVS,GLSL.copyVolFS), mblur:program(GLSL.quadVS,GLSL.mblurFS), down:program(GLSL.quadVS,GLSL.downFS), up:program(GLSL.quadVS,GLSL.upFS),
  final:program(GLSL.quadVS,GLSL.finalFS), sim:program(GLSL.simVS,GLSL.simFS,['vPos','vVel']), part:program(GLSL.partVS,GLSL.partFS) };

// ---------- Bake the 3D noise ----------
const NOISE=64, noiseTex=gl.createTexture();
gl.bindTexture(gl.TEXTURE_3D,noiseTex); gl.texStorage3D(gl.TEXTURE_3D,1,gl.RGBA16F,NOISE,NOISE,NOISE);
for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_3D,k,gl.LINEAR);
for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_R]) gl.texParameteri(gl.TEXTURE_3D,k,gl.REPEAT);
{ const f=gl.createFramebuffer(); for(let z=0;z<NOISE;z++){ gl.bindFramebuffer(gl.FRAMEBUFFER,f); gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,noiseTex,0,z);
  full(P.bake,{uZ:(z+.5)/NOISE,uR:[NOISE,NOISE]},{f,w:NOISE,h:NOISE}); } gl.deleteFramebuffer(f); }

// ---------- Scene mesh ----------
const mesh=buildScene(), meshVAO=gl.createVertexArray(); gl.bindVertexArray(meshVAO);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,mesh.verts,gl.STATIC_DRAW);
gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,mesh.idx,gl.STATIC_DRAW);
[[0,3,0],[1,3,12],[2,3,24],[3,2,36]].forEach(([l,n,o])=>{ gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l,n,gl.FLOAT,false,44,o); });
const drawMesh=()=>{ gl.bindVertexArray(meshVAO); gl.drawElements(gl.TRIANGLES,mesh.idx.length,gl.UNSIGNED_INT,0); };

// ---------- Shadow map ----------
const SH=1536, shadowTex=tex(SH,SH,gl.DEPTH_COMPONENT24), shadowRT={t:shadowTex,f:gl.createFramebuffer(),w:SH,h:SH};
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
gl.bindFramebuffer(gl.FRAMEBUFFER,shadowRT.f); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadowTex,0);

// ---------- Particles ----------
const NSPARK=300, NEMBER=260, NSMOKE=300, NP=NSPARK+NEMBER+NSMOKE, DT=1/60;
const pBuf=[0,1].map(()=>gl.createBuffer()), tfo=gl.createTransformFeedback(), quadBuf=gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER,quadBuf); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
const simVAO=pBuf.map(b=>{ const v=gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER,b);
  for(const l of [0,1]){ gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l,4,gl.FLOAT,false,32,l*16); } return v; });
const drawVAO=(b,first)=>{ const v=gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER,b);
  for(const l of [0,1]){ gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l,4,gl.FLOAT,false,32,first*32+l*16); gl.vertexAttribDivisor(l,1); }
  gl.bindBuffer(gl.ARRAY_BUFFER,quadBuf); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2,2,gl.FLOAT,false,0,0); return v; };
const sparkVAO=pBuf.map(b=>drawVAO(b,0)), smokeVAO=pBuf.map(b=>drawVAO(b,NSPARK+NEMBER));
let cur=0, simStep=0;
function resetParticles(){
  const d=new Float32Array(NP*8);
  for(let i=0;i<NP;i++){ const r=h1(i+.3), wait=i<70 ? IMPACT+.01+.10*r : i<NSPARK ? CRACKLE+.40*r*r : i<NSPARK+NEMBER ? 2.6+1.5*r : 2.5+1.8*r; d[i*8+3]=-wait; d[i*8+7]=1; }
  for(const b of pBuf){ gl.bindBuffer(gl.ARRAY_BUFFER,b); gl.bufferData(gl.ARRAY_BUFFER,d,gl.DYNAMIC_COPY); }
  gl.bindBuffer(gl.ARRAY_BUFFER,null); cur=0; simStep=0;
}
resetParticles();
function stepParticles(t){                       // fixed steps, so a given time always looks the same
  const want=Math.floor(t/DT+1e-4); if(want<simStep) resetParticles();
  if(want===simStep) return;
  gl.enable(gl.RASTERIZER_DISCARD);
  for(;simStep<want;simStep++){
    const tt=simStep*DT, s=stateAt(tt,1), n=1-cur;
    P.sim.use({uDt:DT,uTime:tt,uRate:s.rate,uSmokeE:s.smoke,uEmit:s.emit,uER:s.er,uPS:s.psize,uCount:[NSPARK,NSPARK+NEMBER]});
    gl.bindVertexArray(simVAO[cur]); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,tfo); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,pBuf[n]);
    gl.beginTransformFeedback(gl.POINTS); gl.drawArrays(gl.POINTS,0,NP); gl.endTransformFeedback(); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,null); cur=n;
  }
  gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,null); gl.disable(gl.RASTERIZER_DISCARD);
}

// ---------- Frame buffers ----------
let RT=null, volScale=.5;
function resize(w,h){
  if(RT&&RT.w===w&&RT.h===h&&RT.vs===volScale) return;
  if(RT){ RT.all.forEach(r=>{gl.deleteTexture(r.t);gl.deleteFramebuffer(r.f);}); RT.rb.forEach(r=>gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(RT.ms); RT.rs.forEach(f=>gl.deleteFramebuffer(f)); }
  const samples=Math.min(4,gl.getParameter(gl.MAX_SAMPLES)), ms=gl.createFramebuffer(), rb=[];
  const g=[target(w,h),target(w,h),target(w,h)];
  gl.bindFramebuffer(gl.FRAMEBUFFER,ms);
  for(let i=0;i<4;i++){ const r=gl.createRenderbuffer(); rb.push(r); gl.bindRenderbuffer(gl.RENDERBUFFER,r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER,samples,i<3?gl.RGBA16F:gl.DEPTH_COMPONENT24,w,h);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER,i<3?gl.COLOR_ATTACHMENT0+i:gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,r); }
  const st=gl.checkFramebufferStatus(gl.FRAMEBUFFER); if(st!==gl.FRAMEBUFFER_COMPLETE) throw new Error('framebuffer '+st);
  const rs=g.map(r=>r.f).slice(0,0), hw=Math.ceil(w/2),hh=Math.ceil(h/2);
  const ao=target(hw,hh,gl.RGBA8), lit=target(w,h), hdr=target(w,h), mb=target(w,h), vol=target(Math.ceil(w*volScale),Math.ceil(h*volScale)), bloom=[];
  for(let i=0,a=hw,b=hh;i<7&&Math.min(a,b)>4;i++,a=Math.ceil(a/2),b=Math.ceil(b/2)) bloom.push(target(a,b));
  RT={w,h,vs:volScale,ms,rb,rs,g,ao,lit,hdr,mb,vol,bloom,all:[...g,ao,lit,hdr,mb,vol,...bloom]};
}

let view=1;
function renderFrame(t,w,h){
  if(canvas.width!==w||canvas.height!==h){ canvas.width=w; canvas.height=h; }
  resize(w,h); stepParticles(t);
  const s=stateAt(t,w/h), q=stateAt(Math.max(t-DT,0),w/h), V=s.view;
  const U={uNoise:noiseTex,uT:t,uTP:q.t,uM:s.M,uPM:q.M,uSpread:s.spread,uLogs:s.logs,uBed:s.bed,uFire:s.fire,uMLit:s.mlit,uMChar:s.mchar,uG:[LAND[0]+.46,LAND[1]-.1,LAND[2]+.10],uHead:s.head,uSoft:s.soft,uPS:s.psize,uVP:s.vp,uPVP:q.vp,uV:V.m,uCam:s.cam,uF:V.F,uRt:V.R,uUp:V.U,uTan:s.tan,uR:[w,h],
    uLVP:s.lvp,uLPos:s.lpos,uLCol:s.lcol,uShadow:shadowTex};
  gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
  // Shadow map from the flame
  bind(shadowRT); gl.clear(gl.DEPTH_BUFFER_BIT); { const {uShadow,...S}=U; P.shadow.use(S); drawMesh(); }
  // Multisampled geometry pass: colour, normal+depth, velocity
  bind({f:RT.ms,w,h}); const AT=[gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]; gl.drawBuffers(AT);
  gl.clearBufferfv(gl.COLOR,0,[0,0,0,0]); gl.clearBufferfv(gl.COLOR,1,[0,0,1,500]); gl.clearBufferfv(gl.COLOR,2,[0,0,0,0]); gl.clearBufferfv(gl.DEPTH,0,[1]);
  P.scene.use(U); drawMesh();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,RT.ms);
  for(let i=0;i<3;i++){ gl.readBuffer(AT[i]); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,RT.g[i].f); gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST); }
  gl.disable(gl.DEPTH_TEST);
  const [gc,gn,gv]=RT.g;
  full(P.ao,{uN:gn.t,uTan:s.tan},RT.ao);
  full(P.resolve,{...U,uC:gc.t,uN:gn.t,uAO:RT.ao.t},RT.lit);
  full(P.dof,{...U,uC:RT.lit.t,uFocus:dot(sub(s.focus,s.cam),V.F),uHaze:Math.min(1,.5*s.mlit+s.fire),uHC:s.hc,uHS:s.hs},RT.hdr);
  full(P.vol,{...U,uN:gn.t,uLean:s.lean,uMSize:s.msize,uFl:s.fl,uFs:s.fs,uFC:s.fc,uFR:s.radius,uFTop:s.top,uFog:s.fog,uSeedJ:(Math.floor(t*60)*.618)%1},RT.vol);
  // Transparent layers into the HDR frame
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  bind(RT.hdr); P.part.use({...U,uN:gn.t,uKind:1}); gl.bindVertexArray(smokeVAO[cur]); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,NSMOKE);
  full(P.copy,{uC:RT.vol.t},RT.hdr);
  gl.blendFunc(gl.ONE,gl.ONE);
  bind(RT.hdr); P.part.use({...U,uN:gn.t,uKind:0}); gl.bindVertexArray(sparkVAO[cur]); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,NSPARK+NEMBER);
  gl.disable(gl.BLEND);
  full(P.mblur,{uC:RT.hdr.t,uVel:gv.t},RT.mb);
  const B=RT.bloom; B.forEach((b,i)=>{ const src=i?B[i-1]:RT.mb; full(P.down,{uC:src.t,uPx:[1/src.w,1/src.h],uFirst:i?0:1},b); });
  gl.enable(gl.BLEND); for(let i=B.length-1;i>0;i--) full(P.up,{uC:B[i].t,uPx:[1/B[i].w,1/B[i].h],uK:.92},B[i-1]); gl.disable(gl.BLEND);
  const fade=Math.min(t/.4,1)*Math.min(Math.max((DURATION-.03-t)/.6,0),1);
  full(P.final,{uC:RT.mb.t,uB:B[0].t,uN:gn.t,uAO:RT.ao.t,uVol:RT.vol.t,uVel:gv.t,uR:[w,h],uExp:s.expo,uFade:view===1?fade:1,uT:t,uView:view},null);
}

// ---------- Playback ----------
window.renderAt=(t,w,h,vs=1)=>{ volScale=vs; renderFrame(t,w,h); };
window.setView=v=>{ view=v; };
if(!location.hash.includes('manual')){
  let start=performance.now(), last=start, scale=1, slow=0;
  canvas.onclick=()=>{ start=performance.now(); };
  const names=['','Final image','Normals','Depth','Ambient occlusion','Fire, smoke and light volumes','Bloom','Motion vectors'];
  addEventListener('keydown',e=>{ const k=+e.key; if(k>=1&&k<=7){ view=k; msg.textContent=names[k]; msg.style.opacity=1; setTimeout(()=>msg.style.opacity=0,1500); } });
  const loop=now=>{
    const dt=now-last; last=now;               // lower the resolution if the GPU cannot keep up
    slow=dt>26&&dt<500?slow+1:Math.max(slow-1,0); if(slow>20&&scale>.4){ scale*=.82; slow=0; }
    const dpr=Math.min(devicePixelRatio||1,1.5), cap=Math.min(1,1600/(Math.max(innerWidth,innerHeight)*dpr));
    renderFrame((Math.max(now-start,0)/1000)%DURATION,Math.round(innerWidth*dpr*cap*scale),Math.round(innerHeight*dpr*cap*scale));
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
