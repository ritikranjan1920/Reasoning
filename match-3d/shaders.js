// All GLSL lives here. Numbers in [brackets] refer to the technique list in README.md.
const GLSL = {};

GLSL.head = `#version 300 es
precision highp float; precision highp int; precision highp sampler3D; precision highp sampler2DShadow;
#define PI 3.14159265
`;

// ---------- Shared noise ----------
GLSL.noise = `
float hash1(float n){ return fract(sin(n*127.1+11.7)*43758.5453); }
vec3 hash3(vec3 p){
  p=vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6)));
  return -1.+2.*fract(sin(p)*43758.5453);
}
// Interleaved gradient noise: well-spread per-pixel jitter
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
// [8] Simplex noise, 3D
vec3 md(vec3 x){return x-floor(x/289.)*289.;} vec4 md(vec4 x){return x-floor(x/289.)*289.;}
vec4 perm(vec4 x){return md((x*34.+1.)*x);}
float simplex(vec3 v){
  const vec2 C=vec2(1./6.,1./3.); vec3 i=floor(v+dot(v,C.yyy)), x0=v-i+dot(i,C.xxx);
  vec3 g=step(x0.yzx,x0.xyz), l=1.-g, i1=min(g,l.zxy), i2=max(g,l.zxy);
  vec3 x1=x0-i1+C.xxx, x2=x0-i2+C.yyy, x3=x0-.5; i=md(i);
  vec4 p=perm(perm(perm(i.z+vec4(0.,i1.z,i2.z,1.))+i.y+vec4(0.,i1.y,i2.y,1.))+i.x+vec4(0.,i1.x,i2.x,1.));
  vec4 j=p-49.*floor(p/49.), x_=floor(j/7.), y_=floor(j-7.*x_);
  vec4 x=(x_*2.+.5)/7.-1., y=(y_*2.+.5)/7.-1., h=1.-abs(x)-abs(y);
  vec4 b0=vec4(x.xy,y.xy), b1=vec4(x.zw,y.zw), s0=floor(b0)*2.+1., s1=floor(b1)*2.+1., sh=-step(h,vec4(0.));
  vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy, a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 g0=vec3(a0.xy,h.x),g1=vec3(a0.zw,h.y),g2=vec3(a1.xy,h.z),g3=vec3(a1.zw,h.w);
  vec4 n=1.79284291-.85373472*vec4(dot(g0,g0),dot(g1,g1),dot(g2,g2),dot(g3,g3));
  g0*=n.x;g1*=n.y;g2*=n.z;g3*=n.w;
  vec4 m=max(.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.); m*=m;
  return 42.*dot(m*m,vec4(dot(g0,x0),dot(g1,x1),dot(g2,x2),dot(g3,x3)));
}
`;

// [7] 3D Perlin noise, baked once into a tiling 3D texture so ray marching stays fast
GLSL.bakeFS = GLSL.head + GLSL.noise + `
uniform float uZ; uniform vec2 uR; out vec4 o;
float perlin(vec3 p,float per,float seed){
  vec3 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.); float r=0.;
  for(int k=0;k<8;k++){
    vec3 c=vec3(k&1,(k>>1)&1,(k>>2)&1); vec3 g=normalize(hash3(mod(i+c,per)+seed));
    vec3 w=mix(1.-u,u,c); r+=w.x*w.y*w.z*dot(g,f-c);
  }
  return r*1.5;
}
void main(){
  vec3 p=vec3(gl_FragCoord.xy/uR,uZ);
  float a=perlin(p*8.,8.,0.), b=perlin(p*8.,8.,37.), c=perlin(p*8.,8.,71.);
  // [9] FBM: three octaves summed
  float f=perlin(p*4.,4.,5.)+.5*perlin(p*8.,8.,9.)+.25*perlin(p*16.,16.,13.);
  o=vec4(a,b,c,f/1.4);
}`;

// ---------- Shared scene functions ----------
GLSL.scene = `
uniform sampler3D uNoise;
uniform float uT, uFront, uBurn;
const float HY=5.12;                                   // match head height, cm
vec2 bendXZ(float y,float fr){ float d=max(y-fr,0.); return vec2(.080,.024)*d*d; }
vec4 nz(vec3 p){ return texture(uNoise,p); }
float fbm(vec3 p){ return nz(p).r+.5*nz(p*2.03+.31).g+.25*nz(p*4.1+.57).b; } // [9]
`;
GLSL.shadow = `
uniform sampler2DShadow uShadow; uniform mat4 uLVP; uniform vec3 uLPos;
float shadowTap(vec3 w){
  vec4 q=uLVP*vec4(w,1.); if(q.w<.2) return 1.; vec3 c=q.xyz/q.w*.5+.5;
  if(any(greaterThan(abs(c.xy-.5),vec2(.49)))) return 1.; return texture(uShadow,c);
}
// [31] Shadow mapping, softened with a rotated 12-tap kernel that widens away from the caster
float shadow(vec3 w,vec3 n,float rot){
  w+=n*.035+normalize(uLPos-w)*.03; float s=0.;
  float rad=.022*length(uLPos-w);
  for(int i=0;i<12;i++){ float a=2.39996*float(i)+rot*6.2831,r=sqrt((float(i)+.5)/12.)*rad;
    s+=shadowTap(w+vec3(cos(a)*r,0.,sin(a)*r)); }
  return s/12.;
}`;

// ---------- Geometry pass ----------
// [3] Vertex shader with [14] vertex displacement
GLSL.deform = `
vec3 deform(vec3 p,vec3 n,float mat,float fr,float burn,out vec3 nn){
  nn=n; if(mat>2.5) return p;
  float ch=smoothstep(-.05,.35,p.y-fr)*burn;                // charred amount at this height
  vec3 q=p;
  if(mat<1.5){                                              // stick shrinks and warps
    float w=1.-.26*ch+.16*ch*textureLod(uNoise,vec3(.3,p.y*.16,.1),0.).r;
    float tw=ch*.5*max(p.y-fr,0.)*.35; float c=cos(tw),s=sin(tw);
    q.xz=mat2(c,s,-s,c)*(q.xz*w); nn.xz=mat2(c,s,-s,c)*nn.xz;
  } else {                                                  // head blisters
    float b=textureLod(uNoise,p*.42,0.).r+.6*textureLod(uNoise,p*.95,0.).g;
    q+=n*(burn*(b*.10-.025)+.010*textureLod(uNoise,p*1.6,0.).b);
  }
  float d=max(p.y-fr,0.)*burn;
  q.xz+=bendXZ(p.y,fr)*burn; nn.y-=dot(nn.xz,vec2(.16,.048))*d; nn=normalize(nn);
  return q;
}`;
GLSL.sceneVS = GLSL.head + GLSL.scene + GLSL.deform + `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec3 aL; layout(location=3) in vec2 aM;
uniform mat4 uVP,uPVP; uniform float uFrontP,uBurnP;
out vec3 vW,vN,vL; out vec4 vC,vPC; flat out vec2 vM;
void main(){
  vec3 n,n2; vec3 w=deform(aP,aN,aM.x,uFront,uBurn,n); vec3 wp=deform(aP,aN,aM.x,uFrontP,uBurnP,n2);
  vW=w; vN=n; vL=aL; vM=aM; vC=uVP*vec4(w,1.); vPC=uPVP*vec4(wp,1.); gl_Position=vC;
}`;
GLSL.shadowVS = GLSL.head + GLSL.scene + GLSL.deform + `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=3) in vec2 aM;
uniform mat4 uLVP; out float vKill;
void main(){ vec3 n; vec3 w=deform(aP,aN,aM.x,uFront,uBurn,n);
  // Wood wrapped inside the flame is lit from all sides, so it casts nothing
  vKill=(aM.x<2.5&&aP.y>uFront-.25)||aM.x>6.5?1.:0.; gl_Position=uLVP*vec4(w,1.); }`;
GLSL.shadowFS = GLSL.head + `in float vKill; void main(){ if(vKill>.01) discard; }`;

// [4] Fragment shader: [2] PBR, [12] procedural textures, [13] burn mask, [22] emissive
GLSL.sceneFS = GLSL.head + GLSL.noise + GLSL.scene + GLSL.shadow + `
in vec3 vW,vN,vL; in vec4 vC,vPC; flat in vec2 vM;
uniform vec3 uCam,uLA,uLB,uLCol; uniform mat4 uV; uniform float uEmber,uLit;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN; layout(location=2) out vec4 oV;
float D(float nh,float a){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float G(float nv,float nl,float a){ float k=a*.5+.0001; return .25/((nv*(1.-k)+k)*(nl*(1.-k)+k)); }
vec3 F(float vh,vec3 f0){ return f0+(1.-f0)*pow(1.-vh,5.); }
vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 base,float rough,float wrap){       // Cook-Torrance GGX
  float nl0=dot(n,l), nl=clamp((nl0+wrap)/(1.+wrap),0.,1.), nv=max(dot(n,v),.03);
  vec3 h=normalize(l+v); float a=max(rough*rough,.02); vec3 f0=vec3(.04), f=F(max(dot(v,h),0.),f0);
  vec3 sp=D(max(dot(n,h),0.),a)*G(nv,max(nl0,.001),a)*f*max(nl0,0.);
  return (1.-f)*base/PI*nl+min(sp,vec3(.35));
}
vec3 bump(vec3 n,vec3 p,float h,float k){                                // normals from a height field
  vec3 dx=dFdx(p),dy=dFdy(p); float hx=dFdx(h),hy=dFdy(h);
  vec3 r1=cross(dy,n),r2=cross(n,dx); float det=dot(dx,r1);
  vec3 g=sign(det)*(hx*r1+hy*r2); return normalize(abs(det)*n-k*g+n*1e-9);
}
float sdDrop(vec2 p,float r){ p.y+=r*.25; float t=clamp(p.y/(r*2.4),0.,1.); return length(p-vec2(0.,t*r*2.4))-r*(1.-t); }
vec3 wood(vec3 l,float seed,out float h){
  // [11] UV distortion makes the grain wander
  vec3 q=vec3(l.x,l.y*.10,l.z)*.9+seed*vec3(.37,.71,.13); q+=.05*nz(vec3(l.y*.05,l.x*.3,seed)).rgb;
  float g=fbm(q*1.6), fine=nz(vec3(l.x*3.,l.y*.12,l.z*3.)+seed).r;
  h=g*.5+fine*.5; return mix(vec3(.50,.30,.145),vec3(.80,.58,.34),clamp(.5+g*.9+fine*.35,0.,1.));
}
void main(){
  vec3 n=normalize(vN), v=normalize(uCam-vW); vec3 gn=n;
  float mat=vM.x, seed=vM.y, rough=.7, h=0., hk=0., wrap=0., inside=0.; vec3 base=vec3(.5), em=vec3(0.);
  if(mat<1.5||mat==3.){
    base=wood(vL,seed,h); hk=.012; rough=.62;
    if(mat<1.5){
      // [13] Burn mask: distance from the moving burn line, broken up by noise
      float m=vL.y-uFront+.30*fbm(vL*.30)+.10*nz(vL*1.3).g;
      float toast=smoothstep(-.95,-.02,m)*uBurn, chr=smoothstep(-.03,.10,m)*uBurn;
      base*=mix(vec3(1.),vec3(.23,.115,.055),toast*toast);
      float rid=1.-abs(nz(vec3(vL.x*.7,vL.y*.55,vL.z*.7)).r)*3.2, crk=smoothstep(.62,1.,rid);
      float ash=smoothstep(.15,.6,nz(vL*vec3(.8,.35,.8)+.4).g+.25*smoothstep(.6,2.2,m)-.12);
      vec3 coal=mix(vec3(.013,.011,.011),vec3(.16,.15,.145),ash*.45);
      base=mix(base,coal,chr); rough=mix(rough,.55+.4*ash,chr); h=mix(h,-crk*2.2+nz(vL*1.4).r,chr); hk=mix(hk,.022,chr);
      float line=exp(-pow((m-.03)/.075,2.))*uBurn;
      float pulse=.6+.6*nz(vec3(vL*.5)+vec3(0.,-uT*.09,uT*.05)).r+.25*sin(uT*2.1+vL.y*2.);
      em+=vec3(1.,.17,.018)*line*(2.6*uLit+2.6*uEmber)*(.5+.9*nz(vL*1.1+uT*.03).b+.4);
      em+=vec3(1.,.15,.015)*chr*uEmber*pulse*(crk*2.2*smoothstep(-.12,.35,nz(vL*vec3(.9,.4,.9)+vec3(.2,uT*.02,.6)).b)+.10)*exp(-max(m-.1,0.)*1.5);
      inside=smoothstep(-.1,.3,m)*uBurn; wrap=.5*inside;
    }
  } else if(mat==2.||mat==4.){
    float s=nz(vL*2.3+seed).r, s2=fbm(vL*.9+seed); base=mix(vec3(.30,.018,.012),vec3(.52,.055,.032),.5+.7*s2+.3*s);
    rough=.78; h=s+s2; hk=.02;
    if(mat==2.){
      float b=smoothstep(.0,.55,uBurn*1.35-.35*(.5+s2));
      float rid=smoothstep(.62,1.,1.-abs(nz(vL*.95+.05*nz(vL*2.).rgb).r)*3.);
      base=mix(base,mix(vec3(.014),vec3(.10,.095,.09),smoothstep(.0,.6,s2)),b); rough=mix(rough,.6,b); hk=mix(hk,.035,b); h+=-rid*b;
      em+=vec3(1.,.16,.016)*uEmber*b*(rid*1.9+.10)*(.6+.8*nz(vL*.4+uT*.07).g);
      inside=b; wrap=.5*b;
    }
  } else if(mat==5.){                                     // printed sleeve: label, border, striker
    vec2 u=vL.xz+.012*nz(vW*.6).rg; float fib=nz(vW*vec3(2.5,2.5,2.5)).r; base=vec3(.66,.58,.44);
    if(gn.y>.5){
      float px=.012; vec2 q=abs(u)-vec2(2.28,1.50); float fr=max(q.x,q.y);
      base=mix(vec3(.30,.016,.011),vec3(.76,.66,.47),smoothstep(-px,px,fr+.02)*(1.-smoothstep(-px,px,fr-.05)));
      float ci=length(u-vec2(.9,0.))-1.08; base=mix(base,vec3(.76,.66,.47),1.-smoothstep(-px,px,ci));
      base=mix(base,vec3(.30,.016,.011),1.-smoothstep(-px,px,abs(ci+.12)-.022));
      vec2 e=vec2(-(u.x-.9),0.)+vec2(0.,0.); vec2 d=vec2(u.y,(u.x-.9)+.25);
      base=mix(base,vec3(.74,.21,.03),1.-smoothstep(-px,px,sdDrop(d,.42)));
      base=mix(base,vec3(.88,.60,.16),1.-smoothstep(-px,px,sdDrop(d+vec2(0.,.10),.22)));
      for(int i=0;i<3;i++) base=mix(base,vec3(.76,.66,.47),(1.-smoothstep(-px,px,abs(u.x+1.0+float(i)*.32)-.05))*(1.-smoothstep(-px,px,abs(u.y)-1.05+float(i)*.25)));
      base*=.93+.25*fib*fib+.10*nz(vW*.25).r; rough=.62;
    } else if(abs(gn.z)>.5){
      vec2 g=vL.xy*7.5; g.x+=.5*mod(floor(g.y),2.); float dt=length(fract(g)-.5);
      float strip=smoothstep(.60,.57,abs(vL.y)); base=mix(base,mix(vec3(.10,.045,.03),vec3(.20,.09,.055),smoothstep(.36,.26,dt)),strip);
      rough=.85; h=smoothstep(.40,.25,dt)*strip; hk=.02;
    }
    h+=fib*.25; hk=max(hk,.0025);
  } else if(mat==6.){ float fib=nz(vW*2.2).r; base=vec3(.60,.52,.39)*(.95+.2*fib); rough=.85; h=nz(vW*5.).g; hk=.0012; }
  else if(mat==7.){                                       // walnut table
    float pl=floor(vW.z/3.4+.18), ed=abs(fract(vW.z/3.4+.18)-.5)*2.;
    vec3 q=vec3(vW.x*.030+pl*.37,pl*.23,vW.z*.34); q.z+=.07*nz(vec3(vW.x*.028,pl*.4,vW.z*.05)).a;
    float g=fbm(q), ring=.5+.5*sin((g*3.+q.z*4.)*9.), pore=smoothstep(.12,.42,nz(vec3(vW.x*.10,pl*.2,vW.z*2.6)).r);
    base=mix(vec3(.085,.040,.019),vec3(.27,.135,.062),clamp(.40+g*.8+ring*.22,0.,1.))*(1.-.45*pore);
    float gap=smoothstep(.985,.997,ed); base*=1.-.85*gap;
    rough=clamp(.36+.22*nz(vW*.11).a+.18*pore+.5*gap,.2,1.); h=-pore*.5-gap*3.+ring*.10; hk=.018;
  } else { oC=vec4(mix(vec3(1.,.42,.13),vec3(.18,.40,1.),seed)*3.2,0.); oN=vec4(mat3(uV)*n,-(uV*vec4(vW,1.)).z);
    vec2 a=vC.xy/vC.w-vPC.xy/vPC.w; oV=vec4(a*.5,0.,1.); return; }
  float dist=length(uCam-vW); n=bump(n,vW,h,hk*smoothstep(60.,12.,dist));
  // [25] Dynamic point light: nearest point on the flame's axis
  vec3 ab=uLB-uLA; vec3 lp=uLA+ab*clamp(dot(vW-uLA,ab)/dot(ab,ab),0.,1.);
  lp=mix(lp,uLPos,smoothstep(1.,4.,length(vW-lp)));
  vec3 L=lp-vW; float d2=dot(L,L); L/=sqrt(d2+1e-5);
  float sh=(mat<2.5&&vL.y>uFront-.6)?1.:shadow(vW,gn,ign(gl_FragCoord.xy));
  float att=1./(d2+.55);
  vec3 col=brdf(n,v,L,base,rough,wrap)*uLCol*att*sh*(1.-.55*inside);
  // Cool rim light from behind keeps the silhouette readable in the dark
  vec3 rl=normalize(vec3(-.62,.50,-.62)); col+=brdf(n,v,rl,base,rough,.0)*vec3(.26,.38,.62)*2.2*(mat==7.?.16:1.);
  vec3 fl=normalize(vec3(.6,.55,.6)); col+=brdf(n,v,fl,base,rough,.2)*vec3(.42,.46,.56)*.62*(mat==7.?.5:1.);
  // Ambient, stored separately so AO only darkens indirect light
  vec3 bounce=uLCol*.0045*exp(-length(vW.xz)*.12);
  vec3 amb=base*(mix(vec3(.010,.008,.007),vec3(.020,.025,.036),n.y*.5+.5)+bounce);
  float fres=pow(1.-max(dot(n,v),0.),5.); amb+=fres*(1.-rough)*vec3(.02,.03,.05);
  col+=em; vec3 tot=col+amb;
  float fade=mat==7.?exp(-max(length(vW.xz)-9.,0.)*.085):1.; tot*=fade;
  float lum=dot(tot,vec3(.3,.6,.1)); float af=clamp((dot(amb,vec3(.3,.6,.1))*fade+lum*.45*step(.5,1.-inside))/max(lum,1e-4),0.,1.);
  if(dot(em,vec3(1.))>.05) af*=.2;
  oC=vec4(tot,af); oN=vec4(normalize(mat3(uV)*n),-(uV*vec4(vW,1.)).z);
  oV=vec4((vC.xy/vC.w-vPC.xy/vPC.w)*.5,0.,1.);
}`;

// ---------- Fullscreen passes ----------
GLSL.quadVS = GLSL.head + `out vec2 uv; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); uv=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;

// [32] Screen-space ambient occlusion
GLSL.aoFS = GLSL.head + GLSL.noise + `
in vec2 uv; uniform sampler2D uN; uniform vec2 uTan; out vec4 o;
vec3 vp(vec2 u){ float z=texture(uN,u).w; return vec3((u*2.-1.)*uTan*z,-z); }
void main(){
  vec4 g=texture(uN,uv); if(g.w>80.){o=vec4(1.);return;}
  vec3 p=vp(uv),n=normalize(g.xyz); float r=ign(gl_FragCoord.xy)*6.2831,oc=0.;
  for(int i=0;i<16;i++){
    float f=(float(i)+.5)/16.,a=2.39996*float(i)+r,ph=sqrt(1.-f*f);
    vec3 s=vec3(cos(a)*ph,sin(a)*ph,f); s=s*sign(dot(s,n)); s=normalize(s+n*.35);
    vec3 q=p+n*.02+s*mix(.08,1.05,fract(f*7.31)*fract(f*7.31));
    vec2 su=q.xy/(-q.z)/uTan*.5+.5; float z=texture(uN,su).w; float dz=-q.z-z;
    oc+=step(.02,dz)*smoothstep(1.6,.3,dz);
  }
  o=vec4(pow(clamp(1.-oc/16.*1.25,0.,1.),1.5));
}`;
// Resolve lighting: depth-aware AO blur, background, then hand over to post
GLSL.resolveFS = GLSL.head + `
in vec2 uv; uniform sampler2D uC,uN,uAO; uniform vec3 uF,uUp; uniform vec2 uTan; out vec4 o;
void main(){
  vec4 c=texture(uC,uv); float z=texture(uN,uv).w; vec2 px=1./vec2(textureSize(uAO,0)); float a=0.,w=0.;
  for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){ vec2 u=uv+(vec2(x,y)+.5)*px; float k=exp(-abs(texture(uN,u).w-z)*4.)+1e-4; a+=texture(uAO,u).r*k; w+=k; }
  a/=w; vec3 col=c.rgb*(1.-c.a*(1.-a));
  if(z>200.) col=mix(vec3(.0012,.0013,.0018),vec3(.0075,.0095,.016),smoothstep(-.02,.42,uF.y+(uv.y*2.-1.)*uTan.y*uUp.y));
  o=vec4(col,z);
}`;

// [35] Depth of field, reading through [27] heat haze as [28] screen-space refraction
GLSL.dofFS = GLSL.head + GLSL.scene + `
in vec2 uv; uniform sampler2D uC; uniform vec3 uCam,uF,uRt,uUp; uniform vec2 uTan,uR; uniform float uFocus,uHaze,uTop; out vec4 o;
float coc(float z){ return clamp((abs(z-uFocus)-.55)/z*.052,0.,.0175)*uR.y; }
void main(){
  vec3 rd=uF+(uv.x*2.-1.)*uTan.x*uRt+(uv.y*2.-1.)*uTan.y*uUp;
  vec3 q=uCam+rd*(-uCam.z/min(rd.z,-.01)); // where this pixel's ray crosses the flame plane
  float cx=q.x-bendXZ(HY,uFront).x*uBurn, up=q.y-uFront;
  float m=exp(-cx*cx/(.35+.10*max(up,0.)))*smoothstep(.2,1.8,up)*exp(-max(q.y-uTop,0.)*.33)*uHaze;
  vec3 s=vec3(q.xy*.22,.3)+vec3(0.,-uT*1.15,uT*.13);
  vec2 off=(nz(s).rg+.5*nz(s*2.3).gb)*m*.017;
  vec2 u=uv+off; vec4 c=texture(uC,u); float r=coc(c.a); vec3 sum=c.rgb; float w=1.;
  int N=c.a>20.?110:32;
  if(r>.6) for(int i=0;i<N;i++){
    float a=2.39996*float(i),k=sqrt((float(i)+.5)/float(N))*r; vec4 t=texture(uC,u+vec2(cos(a),sin(a))*k/uR);
    float ww=smoothstep(k-1.5,k,coc(t.a)); sum+=min(t.rgb,vec3(12.))*ww; w+=ww; }
  o=vec4(sum/w,c.a);
}`;

// [6] Volumetric ray marching: [5] fire, [21] smoke, [29] light in the air
GLSL.volFS = GLSL.head + GLSL.noise + GLSL.scene + GLSL.shadow + `
in vec2 uv; uniform sampler2D uN; uniform vec3 uCam,uF,uRt,uUp,uLCol; uniform vec2 uTan,uSway;
uniform float uLit,uH,uW,uFlare,uSmoke,uSmokeT,uSeedJ; out vec4 o;
vec2 spine(float y){
  float ab=max(y-HY,0.),d=max(HY-uFront,0.);
  return uBurn*.88*(bendXZ(min(y,HY),uFront)+vec2(.16,.048)*d*.45*(1.-exp(-ab/.45)));
}
// Fire: x = depth inside the flame (0 edge .. 1 core), y = height 0..1
vec2 flame(vec3 p){
  float v=(p.y-(uFront-.20*uBurn-.12))/uH; if(v<0.||v>1.) return vec2(-1.,v);
  vec2 c=spine(p.y)+uSway*v*v;
  // [10] Domain warping: noise displaced by noise, scrolling up with the gas
  vec3 s=p*vec3(.17,.11,.17)-vec3(0.,uT*.82,uT*.05);
  vec3 w1=nz(s).rgb; vec3 w2=nz(p*vec3(.42,.26,.42)-vec3(0.,uT*1.55,0.)+w1*.12).rgb;
  vec2 q=p.xz-c-(w1.xy*.62*v*v+w2.xz*(.13+.55*uFlare)*v);
  float prof=pow(v,.45)*pow(1.-v,.78)*1.78, d=1.-length(q)/max(uW*prof,.001);
  float tear=nz(vec3(p.x*.30,p.y*.17-uT*1.25,p.z*.30+uT*.1)).g;
  d-=smoothstep(.50,1.,v)*max(tear-.05+.10*uFlare,0.)*1.9; return vec2(d,v);
}
float smokeD(vec3 p,float h){
  // Rising sheet that twists and folds, warped by [8] simplex noise
  float tm=uT*1.0,g=smoothstep(0.,3.8,h); vec3 hd=vec3(bendXZ(HY,uFront)*uBurn,0.);
  vec2 q=p.xz-hd.xy;
  float n1=simplex(vec3(p.xz*.25,h*.33-tm*1.05)),n2=simplex(vec3(p.zx*.25+7.,h*.33-tm*1.05));
  q-=g*vec2(.34*sin(h*1.25-tm*3.1)+.62*n1,.30*cos(h*1.05-tm*2.7)+.55*n2);
  float a=h*.62-tm*1.3+n1*.9*g; q=mat2(cos(a),sin(a),-sin(a),cos(a))*q;
  float th=.024+.014*h,wd=.05+.125*h; float curl=.30*g*sin(q.y*2.6/wd*.35+h*1.6-tm*3.);
  float d=exp(-pow((q.x-curl)/th,2.))*smoothstep(1.,.15,abs(q.y)/wd);
  float fil=.5+.5*sin(q.y/wd*7.+n2*3.+h*.8); d*=.30+1.15*fil*fil;                // strands within the sheet
  d+=.035*exp(-dot(q,q)/(wd*wd));
  d*=.62+1.1*nz(vec3(p.x*.2,h*.13-tm*.42,p.z*.2)).a+.35*nz(vec3(p.x*.5,h*.3-tm*.95,p.z*.5)).r;
  float reach=uSmokeT*2.5+uSmokeT*uSmokeT*.35;
  return max(d,0.)*smoothstep(-.05,.12,h)*smoothstep(reach,reach*.55,h)/(1.+.22*h)*3.0;
}
void main(){
  vec3 rd=normalize(uF+(uv.x*2.-1.)*uTan.x*uRt+(uv.y*2.-1.)*uTan.y*uUp);
  float z=texture(uN,uv).w, tS=z/dot(rd,uF), j=fract(ign(gl_FragCoord.xy)+uSeedJ);
  vec3 em=vec3(0.); float tr=1.;
  float tc=-uCam.z/min(rd.z,-.01), yc=uCam.y+rd.y*tc, xc=uCam.x+rd.x*tc;
  // [29] Volumetric lighting: scattered flame light, blocked by the shadow map
  if(uLit>.002){
    float a=max(tc-7.,.5),b=min(tS,tc+9.),dt=(b-a)/14.,sc=0.;
    if(b>a) for(int i=0;i<14;i++){ vec3 p=uCam+rd*(a+(float(i)+j)*dt); vec3 l=uLPos-p; float d2=dot(l,l);
      sc+=shadowTap(p)/(d2+1.3)*(.75+.6*nz(p*.06-vec3(0.,uT*.03,0.)).a)*dt; }
    em+=uLCol*sc*.0008;
  }
  // Fire
  float xs=spine(yc).x;
  if(uLit>.002&&yc>uFront-.8&&yc<uFront+uH+.4&&abs(xc-xs)<uW*2.+1.3){
    float hw=uW*1.15+.45,a=tc-hw,b=min(tS,tc+hw),dt=2.*hw/44.;
    for(int i=0;i<44;i++){ float t=a+(float(i)+j)*dt; if(t>b||tr<.02) break;
      vec2 f=flame(uCam+rd*t); float d=f.x,v=f.y; if(d<=0.) continue;
      float heat=clamp(d*1.15*(1.-.42*v)+.10,0.,1.);
      vec3 c=mix(vec3(1.,.13,.012),vec3(1.,.34,.055),smoothstep(.08,.35,heat)); c=mix(c,vec3(1.,.54,.16),smoothstep(.35,.85,heat));
      float soot=smoothstep(0.,.32,d)*mix(smoothstep(.07,.42,v),1.,uFlare);
      em+=tr*c*soot*(3.3+5.*uFlare)*(.45+.9*heat)*uLit*dt;
      float shell=smoothstep(0.,.10,d)*smoothstep(.62,.12,d)*smoothstep(.0,.03,v)*smoothstep(.25,.04,v);
      em+=tr*vec3(.03,.21,1.)*shell*.95*uLit*(1.-uFlare)*dt;
      tr*=exp(-soot*.75*uLit*dt);
    }
  }
  // Smoke
  float hc=yc-(HY+.22);
  if(uSmoke>.002&&hc>-.4&&hc<9.){
    float hh=max(hc,0.),hw=.22+.34*min(hh,4.),bx=bendXZ(HY,uFront).x;
    if(abs(xc-bx)<hw+.5){
      float a=tc-hw,b=min(tS,tc+hw),dt=2.*hw/64.; vec3 acc=vec3(0.);
      for(int i=0;i<64;i++){ float t=a+(float(i)+j)*dt; if(t>b) break; vec3 p=uCam+rd*t; float h=p.y-(HY+.22);
        float d=smokeD(p,h)*uSmoke; if(d<.002) continue;
        vec3 l=uLPos-p; vec3 li=vec3(.30,.36,.47)*1.45+uLCol*.05/(dot(l,l)+.8)+vec3(1.,.25,.05)*.9*exp(-h*2.6);
        float k=1.-exp(-d*2.0*dt); acc+=tr*k*li; tr*=1.-k; }
      em+=acc;
    }
  }
  o=vec4(em,1.-tr);
}`;

// ---------- Particles ----------
// [15] GPU particle system: physics runs in a vertex shader with transform feedback
GLSL.simVS = GLSL.head + GLSL.noise + `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aVel;  // xyz+age, xyz+life
uniform float uDt,uTime,uAlive,uSmokeE; uniform vec3 uEmit; uniform float uEmitH; uniform ivec2 uCount; out vec4 vPos,vVel;
vec3 curl(vec3 p){ float e=.12; vec3 a=vec3(31.4,0.,7.7),b=vec3(0.,17.3,3.1);
  #define PSI(q) vec3(simplex(q),simplex(q+a),simplex(q+b))
  vec3 X=PSI(p+vec3(e,0,0))-PSI(p-vec3(e,0,0)),Y=PSI(p+vec3(0,e,0))-PSI(p-vec3(0,e,0)),Z=PSI(p+vec3(0,0,e))-PSI(p-vec3(0,0,e));
  return vec3(Y.z-Z.y,Z.x-X.z,X.y-Y.x)/(2.*e); }
void main(){
  vec3 p=aPos.xyz,v=aVel.xyz; float age=aPos.w,life=aVel.w,id=float(gl_VertexID); int kind=gl_VertexID<uCount.x?0:gl_VertexID<uCount.y?1:2;
  float s=id*1.37+floor(uTime*60.)*.731; vec3 r=vec3(hash1(s),hash1(s+5.1),hash1(s+9.7));
  float prev=age; age+=uDt;
  if(prev<0.&&age>=0.){                                   // birth
    float an=r.x*6.2831; age=0.;
    if(kind==0){ float el=mix(-.25,1.35,r.y); float sp=mix(3.,17.,pow(r.z,1.6)); p=uEmit; v=vec3(cos(an)*cos(el),sin(el),sin(an)*cos(el))*sp; life=mix(.35,1.5,hash1(s+2.2)); }
    else if(kind==1){ if(uAlive<.5){ age=-.2; } else { p=uEmit+vec3(cos(an)*.18,-r.y*uEmitH,sin(an)*.18); v=vec3(0.,2.+2.*r.z,0.); life=mix(.8,2.6,hash1(s+2.2)); } }
    else { if(r.y>uSmokeE){ age=-.12; } else { p=uEmit+(r-.5)*.12; v=vec3((r.x-.5)*.5,2.1+.9*r.z,(r.y-.5)*.5); life=mix(1.4,2.8,hash1(s+2.2)); } }
  } else if(age>=0.&&age<life){
    // [17] Physics: gravity, drag, buoyancy, bounce.  [18] Turbulence: curl noise wind
    if(kind==0){ v.y-=15.*uDt; v*=exp(-1.3*uDt); v+=curl(p*.45+vec3(0.,-uTime,0.))*3.*uDt; }
    else if(kind==1){ v.y+=(3.4-v.y)*1.2*uDt; v+=curl(p*.5+vec3(0.,-uTime*.9,id*.001))*7.*uDt; v.xz*=exp(-1.1*uDt); }
    else { v.y+=(4.2-v.y)*1.4*uDt; v+=curl(p*.30+vec3(0.,-uTime*.6,0.))*1.3*uDt; v.xz*=exp(-.6*uDt); }
    p+=v*uDt; if(p.y<.03&&kind<2){ p.y=.03; v.y=abs(v.y)*.38; v.xz*=.6; }
  } else if(age>=life&&kind>0) age=-.05-.7*r.x;
  vPos=vec4(p,age); vVel=vec4(v,life);
}`;
GLSL.simFS = GLSL.head + `out vec4 o; void main(){ o=vec4(0.); }`;
// [16] Instanced quads: sparks stretch along their velocity, smoke billboards face the camera
GLSL.partVS = GLSL.head + GLSL.noise + `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aVel; layout(location=2) in vec2 aQ;
uniform mat4 uVP; uniform vec3 uCam,uRt,uUp,uLPos,uLCol; uniform float uT; uniform int uKind;
out vec2 q; out float vA,vZ,vS; out vec3 vCol;
void main(){
  float k=aPos.w/aVel.w; q=aQ; vS=hash1(float(gl_InstanceID)+.5);
  if(aPos.w<=0.||k>=1.){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 p=aPos.xyz,w;                                       // [19] lifetime drives size, colour, opacity
  if(uKind==0){
    vec3 d=aVel.xyz; float sp=length(d); d/=max(sp,.001);
    vec3 side=normalize(cross(d,uCam-p)); float sz=mix(.0125,.005,k)*(.5+.9*vS);
    w=p+side*aQ.x*sz*1.9+d*aQ.y*(sz*2.+sp*.0125);
    float f=(1.-k); vCol=mix(vec3(1.,.13,.01),vec3(1.,.52,.16),f*f)*(1.5+11.*f*f)*(.65+.35*sin(uT*47.+vS*90.)); vA=smoothstep(0.,.04,k);
  } else {
    float sz=mix(.10,1.25,pow(k,.8))*(.7+.6*vS),a=vS*6.28+uT*(vS-.5); vec2 r=mat2(cos(a),sin(a),-sin(a),cos(a))*aQ;
    w=p+(uRt*r.x+uUp*r.y)*sz; vec3 l=uLPos-p; vCol=vec3(.10,.12,.16)+uLCol*.0018/(dot(l,l)+1.2);
    vA=smoothstep(0.,.12,k)*pow(1.-k,1.6)*.055;
  }
  gl_Position=uVP*vec4(w,1.); vZ=gl_Position.w;
}`;
GLSL.partFS = GLSL.head + GLSL.scene + `
in vec2 q; in float vA,vZ,vS; in vec3 vCol; uniform sampler2D uN; uniform vec2 uR; uniform int uKind; out vec4 o;
void main(){
  float z=texture(uN,gl_FragCoord.xy/uR).w;
  float r=dot(q,q); if(r>1.) discard;
  if(uKind==0){ float a=exp(-r*4.5)*vA*smoothstep(0.,.12,z-vZ); o=vec4(vCol*a,0.); }    // [23] additive
  else { float soft=smoothstep(0.,.9,z-vZ);                                             // [30] soft depth fade
    float n=.55+.9*nz(vec3(q*.16+vS*7.,vS*3.+uT*.05)).a+.4*nz(vec3(q*.35,vS+uT*.07)).r;
    float a=clamp((1.-r)*(1.-r)*n,0.,1.)*vA*soft; o=vec4(vCol*a,a); }                   // [24] alpha
}`;

GLSL.copyVolFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; out vec4 o; void main(){ vec2 p=1./vec2(textureSize(uC,0)); vec4 s=vec4(0.); for(int y=-1;y<2;y++)for(int x=-1;x<2;x++) s+=texture(uC,uv+vec2(x,y)*p)*float((2-abs(x))*(2-abs(y))); o=s/16.; }`;

// [36] Motion blur along the velocity buffer
GLSL.mblurFS = GLSL.head + GLSL.noise + `
in vec2 uv; uniform sampler2D uC,uVel; out vec4 o;
void main(){ vec2 v=texture(uVel,uv).xy; float l=length(v); v*=min(1.,.03/max(l,1e-5)); vec3 s=vec3(0.); float j=ign(gl_FragCoord.xy)-.5;
  if(l<.0004){ o=texture(uC,uv); return; }
  for(int i=0;i<9;i++) s+=texture(uC,uv+v*((float(i)+j)/8.-.5)).rgb; o=vec4(s/9.,1.); }`;

// [33] Bloom: threshold, then a blur pyramid
GLSL.downFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; uniform vec2 uPx; uniform float uFirst; out vec4 o;
vec3 t(vec2 d){ vec3 c=texture(uC,uv+d*uPx).rgb; if(uFirst>.5){ float l=max(c.r,max(c.g,c.b)); c*=max(l-.55,0.)/max(l,1e-4); c=min(c,vec3(14.)); } return c; }
void main(){ vec3 s=t(vec2(0.))*.25; s+=(t(vec2(-1,-1))+t(vec2(1,-1))+t(vec2(-1,1))+t(vec2(1,1)))*.125; s+=(t(vec2(-2,0))+t(vec2(2,0))+t(vec2(0,2))+t(vec2(0,-2)))*.0625; o=vec4(s,1.); }`;
GLSL.upFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; uniform vec2 uPx; uniform float uK; out vec4 o;
void main(){ vec3 s=texture(uC,uv).rgb*4.; for(int i=0;i<4;i++){ float a=float(i)*1.5708; vec2 d=vec2(cos(a),sin(a)); s+=texture(uC,uv+d*uPx).rgb*2.+texture(uC,uv+(d+vec2(-d.y,d.x))*uPx).rgb; } o=vec4(s/16.*uK,1.); }`;

// [34] ACES tone mapping and final grade
GLSL.finalFS = GLSL.head + GLSL.noise + `
in vec2 uv; uniform sampler2D uC,uB,uN,uAO,uVol,uVel; uniform vec2 uR; uniform float uExp,uFade,uT; uniform int uView; out vec4 o;
vec3 aces(vec3 x){ x=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*x;
  x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);
  return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*x,0.,1.); }
void main(){
  vec3 c=texture(uC,uv).rgb+texture(uB,uv).rgb*.050; vec2 d=(uv-.5)*vec2(min(uR.x/uR.y,1.2),1.);
  c*=uExp*(1.-.85*dot(d,d)); c=aces(c*1.5); c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.18);
  c*=uFade; c+=(fract(ign(gl_FragCoord.xy+floor(uT*60.)*5.588))-.5)*.014;
  if(uView==2) c=texture(uN,uv).xyz*.5+.5; if(uView==3) c=vec3(1.-texture(uN,uv).w/30.); if(uView==4) c=texture(uAO,uv).rrr;
  if(uView==5) c=aces(texture(uVol,uv).rgb); if(uView==6) c=aces(texture(uB,uv).rgb*.3); if(uView==7) c=vec3(.5)+vec3(texture(uVel,uv).xy*40.,0.);
  o=vec4(c,1.);
}`;
