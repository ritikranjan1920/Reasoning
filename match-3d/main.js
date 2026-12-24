const DURATION = 10, IGNITE = 0.9, DIE = 7.3, OUT = 7.95;
const canvas = document.getElementById('c'), msg = document.getElementById('msg');
const gl = canvas.getContext('webgl2', {antialias:false, preserveDrawingBuffer:true, powerPreference:'high-performance'});
if (!gl || !gl.getExtension('EXT_color_buffer_float')) {
  msg.style.opacity = 1; msg.textContent = 'This animation needs WebGL 2 with float render targets. The video version works everywhere.';
  throw new Error('WebGL2 float targets unavailable');
}
gl.getExtension('OES_texture_float_linear');

// ---------- [38] Keyframes: smooth curves through authored values ----------
const KEYS = {
  camX:  [[0,2.0],[1.1,2.2],[3.6,5.0],[7.2,1.6],[10,-.4]],
  camY:  [[0,5.9],[1.1,6.0],[3.6,7.3],[7.2,6.6],[10,6.9]],
  camZ:  [[0,8.0],[1.1,8.6],[3.6,14.6],[7.2,14.4],[10,12.6]],
  tgtX:  [[0,0],[3.6,.10],[7.2,.15],[10,.35]],
  tgtY:  [[0,5.25],[1.1,5.45],[3.6,4.55],[7.2,4.45],[10,5.75]],
  front: [[0,5.0],[.9,5.0],[1.6,4.86],[3,4.2],[5,3.35],[7.3,2.62],[7.9,2.55],[10,2.55]],
  burn:  [[0,0],[.9,0],[1.5,.85],[1.9,1],[10,1]],
  lit:   [[0,0],[.9,0],[1.02,1],[6.9,1],[7.3,.85],[7.75,.35],[7.95,0],[10,0]],
  height:[[0,.5],[.9,.6],[1.15,2.3],[1.7,2.7],[3,3.35],[5,3.75],[6.3,3.8],[7.3,2.9],[7.95,1.0],[10,1]],
  width: [[0,.3],[.9,.35],[1.08,.92],[1.6,.70],[2.6,.53],[6.4,.57],[7.3,.46],[7.95,.2],[10,.2]],
  flare: [[0,0],[.88,0],[.98,1],[1.25,.75],[1.9,.12],[2.4,0],[10,0]],
  smoke: [[0,0],[7.5,0],[8.1,1],[9,.95],[10,.6]],
  puff:  [[0,0],[.95,0],[1.1,.35],[1.5,.08],[2.4,.03],[7.4,.05],[7.8,.55],[10,.35]],
  ember: [[0,0],[7.2,0],[7.9,1],[8.8,.62],[10,.30]],
  expo:  [[0,1.7],[.9,1.6],[1.05,.85],[2.2,1],[7.2,1],[8.3,1.45],[10,1.5]],
};
function key(name, t) {            // monotone cubic: no overshoot between keys
  const k = KEYS[name], n = k.length;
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

// ---------- [37][39] Everything that varies with time ----------
function stateAt(t, aspect) {
  const s = {t}; for (const k in KEYS) s[k] = key(k,t);
  const age = t-IGNITE, weak = Math.min(Math.max((t-(DIE-1.3))/1.3,0),1);
  // [26] Flicker: layered noise, rougher while the flame struggles
  s.flick = 1+.10*n1(t*7.3)+.07*n1(t*17,2)+.03*n1(t*31,3)+weak*.28*n1(t*6,4);
  s.height *= 1+.07*n1(t*4.1,5)+.04*n1(t*11,6)+weak*.20*n1(t*6,4);
  s.sway = [.34*Math.sin(t*1.7)+.22*n1(t*2.9,7)+weak*.4*n1(t*3.4,8), .24*n1(t*2.3,9)];
  const jolt = age>0 ? Math.exp(-age*8)*.05 : 0;
  s.cam = [s.camX+.05*n1(t*.7,11)+jolt*Math.sin(t*90), s.camY+.04*n1(t*.6,12)+jolt*Math.cos(t*77), s.camZ];
  s.tgt = [s.tgtX+.03*n1(t*.8,13), s.tgtY+.03*n1(t*.9,14), 0];
  const ty = Math.tan(17.5*Math.PI/180)*Math.max(1,.8/aspect); s.tan=[ty*aspect,ty];
  s.view = look(s.cam,s.tgt,[0,1,0]); s.vp = mul(persp(s.tan[0],s.tan[1],.5,300),s.view.m);
  const d=5.12-s.front, hx=.080*d*d*s.burn, hz=.024*d*d*s.burn;
  s.headPos=[hx,5.30,hz]; s.top=s.front+s.height;
  const ly=s.front+s.height*.52;
  s.lpos=[hx*.7+s.sway[0]*.35-.06,ly,hz+.30+s.sway[1]*.5];
  s.lA=[hx*.15,s.front+.25,0]; s.lB=[hx+s.sway[0]*.6,s.front+s.height*.8,hz+s.sway[1]*.6];
  const I=(62+120*s.flare)*s.lit*s.flick; s.lcol=[I,I*.46,I*.135];
  s.lvp=mul(persp(Math.tan(1.22),Math.tan(1.22),.25,60),look(s.lpos,[s.lpos[0],0,s.lpos[2]],[0,0,-1]).m);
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
  for(let i=0;i<n;i++){ const a=gl.getActiveUniform(p,i),l=gl.getUniformLocation(p,a.name);
    const S=[gl.SAMPLER_2D,gl.SAMPLER_3D,gl.SAMPLER_2D_SHADOW].includes(a.type);
    if(S){ const k=unit++,tgt=a.type===gl.SAMPLER_3D?gl.TEXTURE_3D:gl.TEXTURE_2D; u[a.name]=v=>{gl.activeTexture(gl.TEXTURE0+k);gl.bindTexture(tgt,v);gl.uniform1i(l,k);}; }
    else u[a.name]={[gl.FLOAT]:v=>gl.uniform1f(l,v),[gl.INT]:v=>gl.uniform1i(l,v),[gl.FLOAT_VEC2]:v=>gl.uniform2fv(l,v),[gl.INT_VEC2]:v=>gl.uniform2iv(l,v),[gl.FLOAT_VEC3]:v=>gl.uniform3fv(l,v),[gl.FLOAT_MAT4]:v=>gl.uniformMatrix4fv(l,false,v)}[a.type]; }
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
const NSPARK=420, NEMBER=46, NSMOKE=220, NP=NSPARK+NEMBER+NSMOKE, DT=1/60;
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
  for(let i=0;i<NP;i++){ const r=h1(i+.3), wait=i<NSPARK ? IGNITE+.02+.85*r*r*r : i<NSPARK+NEMBER ? IGNITE+.5+1.6*r : IGNITE+.05+1.2*r; d[i*8+3]=-wait; d[i*8+7]=1; }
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
    P.sim.use({uDt:DT,uTime:tt,uAlive:tt>IGNITE&&tt<DIE?1:0,uSmokeE:s.puff,uEmit:s.headPos,uEmitH:Math.max(.2,5.2-s.front),uCount:[NSPARK,NSPARK+NEMBER]});
    gl.bindVertexArray(simVAO[cur]); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,tfo); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,pBuf[n]);
    gl.beginTransformFeedback(gl.POINTS); gl.drawArrays(gl.POINTS,0,NP); gl.endTransformFeedback(); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,null); cur=n;
  }
  gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,null); gl.disable(gl.RASTERIZER_DISCARD);
}

// ---------- [40] Frame buffers ----------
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
  const U={uNoise:noiseTex,uT:t,uFront:s.front,uBurn:s.burn,uFrontP:q.front,uBurnP:q.burn,uVP:s.vp,uPVP:q.vp,uV:V.m,uCam:s.cam,uF:V.F,uRt:V.R,uUp:V.U,uTan:s.tan,uR:[w,h],
    uLVP:s.lvp,uLPos:s.lpos,uLA:s.lA,uLB:s.lB,uLCol:s.lcol,uShadow:shadowTex,uLit:s.lit,uEmber:s.ember};
  gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
  // Shadow map from the flame
  bind(shadowRT); gl.clear(gl.DEPTH_BUFFER_BIT); if(s.lit>.002){ const {uShadow,...S}=U; P.shadow.use(S); drawMesh(); }
  // Multisampled geometry pass: colour, normal+depth, velocity
  bind({f:RT.ms,w,h}); const AT=[gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]; gl.drawBuffers(AT);
  gl.clearBufferfv(gl.COLOR,0,[0,0,0,0]); gl.clearBufferfv(gl.COLOR,1,[0,0,1,400]); gl.clearBufferfv(gl.COLOR,2,[0,0,0,0]); gl.clearBufferfv(gl.DEPTH,0,[1]);
  P.scene.use(U); drawMesh();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,RT.ms);
  for(let i=0;i<3;i++){ gl.readBuffer(AT[i]); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,RT.g[i].f); gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST); }
  gl.disable(gl.DEPTH_TEST);
  const [gc,gn,gv]=RT.g;
  full(P.ao,{uN:gn.t,uTan:s.tan},RT.ao);
  full(P.resolve,{uC:gc.t,uN:gn.t,uAO:RT.ao.t,uF:V.F,uUp:V.U,uTan:s.tan},RT.lit);
  full(P.dof,{...U,uC:RT.lit.t,uFocus:-(V.m[2]*.1+V.m[6]*4.8+V.m[14]),uHaze:Math.min(s.lit+.35*s.smoke,1),uTop:s.top},RT.hdr);
  full(P.vol,{...U,uN:gn.t,uSway:s.sway,uH:s.height,uW:s.width,uFlare:s.flare,uSmoke:s.smoke,uSmokeT:Math.max(t-7.5,0),uSeedJ:(Math.floor(t*60)*.618)%1},RT.vol);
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
