// All GLSL. Shared passes first, then the shaders specific to this scene.
const GLSL = {};
GLSL.head = `#version 300 es
precision highp float; precision highp int; precision highp sampler3D; precision highp sampler2DShadow;
#define PI 3.14159265
`;
GLSL.noise = `
float hash1(float n){ return fract(sin(n*127.1+11.7)*43758.5453); }
vec3 hash3(vec3 p){
  p=vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6)));
  return -1.+2.*fract(sin(p)*43758.5453);
}
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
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
  // FBM: three octaves summed
  float f=perlin(p*4.,4.,5.)+.5*perlin(p*8.,8.,9.)+.25*perlin(p*16.,16.,13.);
  o=vec4(a,b,c,f/1.4);
}`;
GLSL.quadVS = GLSL.head + `out vec2 uv; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); uv=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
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
GLSL.copyVolFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; out vec4 o; void main(){ vec2 p=1./vec2(textureSize(uC,0)); vec4 s=vec4(0.); for(int y=-1;y<2;y++)for(int x=-1;x<2;x++) s+=texture(uC,uv+vec2(x,y)*p)*float((2-abs(x))*(2-abs(y))); o=s/16.; }`;
GLSL.simFS = GLSL.head + `out vec4 o; void main(){ o=vec4(0.); }`;
GLSL.mblurFS = GLSL.head + GLSL.noise + `
in vec2 uv; uniform sampler2D uC,uVel; out vec4 o;
void main(){ vec2 v=texture(uVel,uv).xy; float l=length(v); v*=min(1.,.03/max(l,1e-5)); vec3 s=vec3(0.); float j=ign(gl_FragCoord.xy)-.5;
  if(l<.0004){ o=texture(uC,uv); return; }
  for(int i=0;i<9;i++) s+=texture(uC,uv+v*((float(i)+j)/8.-.5)).rgb; o=vec4(s/9.,1.); }`;
GLSL.downFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; uniform vec2 uPx; uniform float uFirst; out vec4 o;
vec3 t(vec2 d){ vec3 c=texture(uC,uv+d*uPx).rgb; if(uFirst>.5){ float l=max(c.r,max(c.g,c.b)); c*=max(l-.55,0.)/max(l,1e-4); c=min(c,vec3(14.)); } return c; }
void main(){ vec3 s=t(vec2(0.))*.25; s+=(t(vec2(-1,-1))+t(vec2(1,-1))+t(vec2(-1,1))+t(vec2(1,1)))*.125; s+=(t(vec2(-2,0))+t(vec2(2,0))+t(vec2(0,2))+t(vec2(0,-2)))*.0625; o=vec4(s,1.); }`;
GLSL.upFS = GLSL.head + `in vec2 uv; uniform sampler2D uC; uniform vec2 uPx; uniform float uK; out vec4 o;
void main(){ vec3 s=texture(uC,uv).rgb*4.; for(int i=0;i<4;i++){ float a=float(i)*1.5708; vec2 d=vec2(cos(a),sin(a)); s+=texture(uC,uv+d*uPx).rgb*2.+texture(uC,uv+(d+vec2(-d.y,d.x))*uPx).rgb; } o=vec4(s/16.*uK,1.); }`;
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

// ================= Scene-specific shaders =================
GLSL.scene = `
uniform sampler3D uNoise; uniform float uT;
vec4 nz(vec3 p){ return texture(uNoise,p); }
float fbm(vec3 p){ return nz(p).r+.5*nz(p*2.03+.31).g+.25*nz(p*4.1+.57).b; }
`;
GLSL.shadow = `
uniform sampler2DShadow uShadow; uniform mat4 uLVP; uniform vec3 uLPos;
float shadowTap(vec3 w){
  vec4 q=uLVP*vec4(w,1.); if(q.w<.2) return 1.; vec3 c=q.xyz/q.w*.5+.5;
  vec2 e=abs(c.xy-.5); if(max(e.x,e.y)>.49) return 1.;
  return mix(texture(uShadow,c),1.,smoothstep(.36,.49,length(c.xy-.5)));     // fades out at the map edge
}
float shadow(vec3 w,vec3 n,float rot){
  float d=length(uLPos-w); w+=n*(.03+.006*d)+normalize(uLPos-w)*.04; float s=0.,rad=.045*d;
  for(int i=0;i<12;i++){ float a=2.39996*float(i)+rot*6.2831,r=sqrt((float(i)+.5)/12.)*rad; s+=shadowTap(w+vec3(cos(a)*r,0.,sin(a)*r)); }
  return s/12.;
}`;
// Materials: 1 match stick, 2 match head, 3 tinder, 4 fuel bark, 5 cut end, 6 stone, 7 ground,
//            8 tent canvas, 9 pine foliage, 10 bark, 11 grass, 12 rope and pegs, 13 enamel mug
GLSL.deform = `
uniform vec3 uG;                                           // where the match lands
float fuelBurn(vec3 w,float mat,float spread,float logs){  // >0 behind the burn front
  return mat<3.5 ? spread-length(w-uG) : logs-length((w-vec3(0.,1.5,0.))*vec3(1.,.72,1.));
}
vec3 deform(vec3 p,vec3 l,float mat,float seed,mat4 M,float t,float spread,float logs){
  if(mat<2.5) return (M*vec4(p,1.)).xyz;
  if(mat<3.5){ float b=smoothstep(0.,1.3,fuelBurn(p,mat,spread,logs)); p.y*=1.-.60*b; p.xz*=1.-.10*b; return p; } // tinder collapses
  if(mat==8.){ float f=textureLod(uNoise,vec3(l.xy*.018,t*.05),0.).r; p+=vec3(.25,0.,.35)*f*smoothstep(0.,4.,p.y); }
  if(mat==9.){ float k=p.y*p.y*.00012; p.x+=k*sin(t*.8+seed*6.)*1.3; p.y+=.10*sin(t*2.1+p.x*2.+seed*9.)*min(length(l.xz)*.2,1.); }
  if(mat==11.){ float k=l.y*l.y; p.x+=k*.22*sin(t*1.9+seed*20.); p.z+=k*.15*sin(t*1.4+seed*31.); }
  return p;
}`;
GLSL.sceneVS = GLSL.head + GLSL.scene + GLSL.deform + `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec3 aL; layout(location=3) in vec2 aM;
uniform mat4 uVP,uPVP,uM,uPM; uniform float uTP,uSpread,uLogs;
out vec3 vW,vN,vL; out vec4 vC,vPC; flat out vec2 vM;
void main(){
  vW=deform(aP,aL,aM.x,aM.y,uM,uT,uSpread,uLogs); vec3 wp=deform(aP,aL,aM.x,aM.y,uPM,uTP,uSpread,uLogs);
  vN=aM.x<2.5?mat3(uM)*aN:aN; vL=aL; vM=aM; vC=uVP*vec4(vW,1.); vPC=uPVP*vec4(wp,1.); gl_Position=vC;
}`;
GLSL.shadowVS = GLSL.head + GLSL.scene + GLSL.deform + `
layout(location=0) in vec3 aP; layout(location=2) in vec3 aL; layout(location=3) in vec2 aM;
uniform mat4 uLVP,uM; uniform float uSpread,uLogs; uniform vec3 uLPos; out float vKill;
void main(){ vec3 w=deform(aP,aL,aM.x,aM.y,uM,uT,uSpread,uLogs);
  vKill=(aM.x<2.5||aM.x==7.||length(w-uLPos)<.8)?1.:0.; gl_Position=uLVP*vec4(w,1.); }`;
GLSL.shadowFS = GLSL.head + `in float vKill; void main(){ if(vKill>.01) discard; }`;

GLSL.sceneFS = GLSL.head + GLSL.noise + GLSL.scene + GLSL.shadow + `
in vec3 vW,vN,vL; in vec4 vC,vPC; flat in vec2 vM;
uniform vec3 uCam,uLCol,uG,uHead; uniform mat4 uV; uniform float uSoft,uSpread,uLogs,uBed,uFire,uMLit,uMChar;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN; layout(location=2) out vec4 oV;
float D(float nh,float a){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float G(float nv,float nl,float a){ float k=a*.5+.0001; return .25/((nv*(1.-k)+k)*(nl*(1.-k)+k)); }
vec3 brdf(vec3 n,vec3 v,vec3 l,vec3 base,float rough,float wrap){
  float nl0=dot(n,l), nl=clamp((nl0+wrap)/(1.+wrap),0.,1.), nv=max(dot(n,v),.03);
  vec3 h=normalize(l+v); float a=max(rough*rough,.02); float f=.04+.96*pow(1.-max(dot(v,h),0.),5.);
  float sp=D(max(dot(n,h),0.),a)*G(nv,max(nl0,.001),a)*f*max(nl0,0.);
  return (1.-f)*base/PI*nl+min(sp,.35);
}
float ridge(float x,float k){ return 1.-abs(x)*k; }
float barkH(vec3 l,float seed){ vec2 a=normalize(l.xz+1e-5); float R=.13+.17*min(length(l.xz),1.5); vec3 q=vec3(a.x*R,l.y*.085,a.y*R)+seed; q+=.035*nz(l*.21+seed).rgb;
  return -smoothstep(.45,1.,ridge(nz(q*1.25).r,2.6))*.9+nz(q*vec3(2.,4.5,2.)).g*.8+.45*nz(q*5.).b; }
float charH(vec3 l,float seed){ return -smoothstep(.55,1.,ridge(nz(l*vec3(.55,.40,.55)+seed).g,3.1))*1.4+nz(l*.9).r*.6; }
float height(float mat,vec3 l,vec3 w,float seed,float chr){
  if(mat==4.) return mix(barkH(l,seed),charH(l,seed)*.6,chr); if(mat==10.) return barkH(l,seed);
  if(mat==6.) return fbm(l*.16+seed)+nz(l*.9+seed).g*.30+.12*nz(l*2.1).r;
  if(mat==7.) return fbm(w*.055)*1.4+nz(vec3(w.x*.55,.3,w.z*.55)).r*.45+.30*nz(vec3(w.x*1.4,.1,w.z*1.4)).g;
  if(mat==8.) return nz(l*.05+seed).a*2.2+.25*nz(l*.21).r; if(mat==9.) return nz(w*.4).g;
  if(mat<2.5) return nz(l*5.).r; return 0.; }
vec3 bump(vec3 n,float mat,vec3 l,vec3 w,float seed,float chr,float k){
  if(k<=0.) return n; vec3 dx=dFdx(w),dy=dFdy(w),lx=dFdx(l),ly=dFdy(l); float h0=height(mat,l,w,seed,chr);
  float hx=height(mat,l+lx,w+dx,seed,chr)-h0,hy=height(mat,l+ly,w+dy,seed,chr)-h0;
  vec3 r1=cross(dy,n),r2=cross(n,dx); float det=dot(dx,r1); return normalize(abs(det)*n-k*sign(det)*(hx*r1+hy*r2)+n*1e-9);
}
void main(){
  vec3 n=normalize(vN),v=normalize(uCam-vW); float mat=vM.x,seed=vM.y,rough=.8,h=0.,hk=0.,wrap=0.,trans=0.,inside=0.,chr=0.;
  if((mat==3.||mat==8.||mat==9.||mat==11.)&&dot(n,v)<0.) n=-n; vec3 gn=n;
  vec3 base=vec3(.4),em=vec3(0.); float dist=length(uCam-vW);
  if(mat==1.){                                             // match: raw wood, scorch, char near the head
    float g=fbm(vec3(vL.x*6.,vL.y*.5,vL.z*6.)); base=mix(vec3(.50,.31,.15),vec3(.80,.58,.34),clamp(.5+g,0.,1.)); rough=.6;
    float m=vL.y-uMChar+.06*fbm(vL*2.5); base*=mix(1.,.22,smoothstep(-.14,0.,m)); base=mix(base,vec3(.014),smoothstep(-.01,.03,m));
    em+=vec3(1.,.17,.02)*exp(-pow(m/.022,2.))*2.6*max(uMLit,.3); inside=smoothstep(-.02,.05,m); wrap=.7; h=0.; hk=.003;
  } else if(mat==2.){ float s=fbm(vL*5.); base=mix(vec3(.012),vec3(.08),smoothstep(.0,.6,s)); em+=vec3(1.,.18,.02)*smoothstep(.6,1.,1.-abs(nz(vL*7.).r)*3.)*1.2*uMLit; inside=1.; h=s; hk=.012; }
  else if(mat==3.||mat==4.||mat==5.){
    if(mat==3.){ base=mix(vec3(.34,.23,.10),vec3(.66,.50,.25),hash1(seed*17.))*(.8+.5*nz(vL*.7+seed).r); trans=.25; }
    else if(mat==4.){                                      // bark: long ridges and plates
      float bh=barkH(vL,seed); hk=.10; rough=.9; base=mix(vec3(.10,.062,.040),vec3(.36,.25,.165),smoothstep(-1.5,.9,bh))*(.85+.4*nz(vL*.12+seed).a);
    } else { float r=length(vL.xz); r+=.05*nz(vL*.8+seed).r; base=mix(vec3(.62,.43,.24),vec3(.42,.26,.13),.5+.5*sin(r*46.)); base*=.85+.4*fbm(vL*.9+seed); rough=.75; }
    // Spreading burn mask: raw, scorched, glowing edge, char, ash
    float d=mat<3.5?uSpread-length(vW-uG):uLogs-length((vW-vec3(0.,1.5,0.))*vec3(1.,.72,1.));
    float m=d+(mat<3.5?.38*fbm(vW*.22+seed):.34*fbm(vW*.13+seed)+.22*nz(vW*.62).r), on=step(.001,mat<3.5?uSpread:uLogs);
    base*=mix(1.,.20,smoothstep(-.8,0.,m)*on); chr=smoothstep(-.02,.12,m)*on;
    float crk=smoothstep(.55,1.,1.-abs(nz(vL*vec3(.55,.40,.55)+seed).g)*3.1), ash=smoothstep(.1,.5,nz(vL*.6+seed).b);
    base=mix(base,mix(vec3(.013),vec3(.17,.16,.155),ash*.5),chr); hk=mat<3.5?0.:mix(hk,.06,chr);
    float pul=.65+.7*nz(vW*.16+vec3(0.,-uT*.12,uT*.07)).a;
    em+=vec3(1.,.17,.018)*exp(-pow((m-.03)/(mat<3.5?.09:.13),2.))*on*(mat<3.5?3.4:2.0)*pul;
    em+=vec3(1.,.15,.015)*chr*crk*pul*(mat<3.5?1.6:1.9*smoothstep(-.05,.45,nz(vW*.11+vec3(0.,uT*.015,seed)).a))*exp(-max(vW.y-1.,0.)*.45);
  } else if(mat==6.){ float s=fbm(vL*.16+seed),q=nz(vL*.9+seed).g; base=mix(vec3(.115,.11,.105),vec3(.27,.25,.23),clamp(.5+s*.9+q*.25,0.,1.));
    float mo=smoothstep(.15,.5,nz(vL*.23+seed*3.).a+.35*n.y-.12); base=mix(base,vec3(.075,.095,.035),mo*.6);
    base*=mix(1.,.45,smoothstep(4.6,3.6,length(vW.xz))*smoothstep(1.4,.3,vW.y)); h=s+q*.35; hk=.16; rough=.82;
  } else if(mat==7.){
    float r=length(vW.xz),s=fbm(vW*.055),q=nz(vec3(vW.x*.55,.3,vW.z*.55)).r,ne=smoothstep(.35,.7,1.-abs(nz(vec3(vW.x*.42+.4*q,.7,vW.z*.42)).g)*2.6);
    base=mix(vec3(.085,.058,.036),vec3(.18,.125,.075),clamp(.5+s*.8+q*.3,0.,1.)); base=mix(base,vec3(.25,.16,.08),ne*.35);
    base=mix(base,vec3(.055,.075,.030),smoothstep(.05,.5,nz(vec3(vW.x*.021,.2,vW.z*.021)).a)*smoothstep(6.,14.,r)*.8);
    float pit=smoothstep(4.4,3.2,r); base=mix(base,vec3(.045,.042,.040)*(1.+.8*q),pit); h=s*1.2+q*.5+ne*.35; hk=.16; rough=.95;
    float co=smoothstep(.4,1.,1.-abs(nz(vec3(vW.x*.33,uT*.006,vW.z*.33)).r)*2.6); em+=vec3(1.,.15,.015)*uBed*smoothstep(2.6,.4,r)*(co*2.6+.22)*(.6+.8*nz(vec3(vW.xz*.1,uT*.1)).a);
  } else if(mat==8.){                                      // waxed canvas with weave and seams
    float w=sin(vL.x*34.)*sin(vL.y*34.),s=nz(vL*.05+seed).a; float fw=smoothstep(60.,20.,dist);
    float seam=smoothstep(.10,.03,abs(fract(vL.x/5.)-.5)*5.)+smoothstep(.10,.03,abs(vL.y-.35));
    base=mix(vec3(.36,.235,.10),vec3(.50,.35,.165),clamp(.5+s,0.,1.))*(1.+.10*w*fw)*(1.-.35*min(seam,1.)); rough=.8; trans=.35; h=s*2.+w*.03*fw; hk=.12;
  } else if(mat==9.){ float s=nz(vW*.13+seed).r; base=mix(vec3(.018,.036,.018),vec3(.05,.085,.035),clamp(.5+s,0.,1.)); rough=.85; trans=.2; h=nz(vW*.4).g; hk=.4; }
  else if(mat==10.){ base=mix(vec3(.065,.042,.028),vec3(.23,.16,.105),smoothstep(-1.5,.9,barkH(vL,seed))); hk=.14; rough=.9; }
  else if(mat==11.){ base=mix(vec3(.05,.075,.022),vec3(.20,.19,.07),clamp(hash1(seed*7.)*.6+vL.y*.35,0.,1.)); trans=.5; }
  else if(mat==12.){ base=vec3(.50,.44,.34); }
  else { base=mix(vec3(.30,.030,.022),vec3(.75,.72,.66),smoothstep(.02,-.02,abs(vL.y-1.18)-.06)); rough=.22; }
  n=bump(n,mat,vL,vW,seed,chr,hk/(1.+dist*.035));
  vec3 L=uLPos-vW; float d2=dot(L,L); L/=sqrt(d2+1e-5); float sh=mat<2.5?1.:shadow(vW,gn,ign(gl_FragCoord.xy));
  float att=1./(d2+uSoft); vec3 lc=uLCol*att*sh*(1.-.6*inside);
  vec3 col=brdf(n,v,L,base,rough,max(wrap,trans*.5))*lc+trans*base/PI*max(dot(-n,L),0.)*lc*.6;
  // Moonlight and night sky
  vec3 ml=normalize(vec3(.55,.62,-.45)); col+=(brdf(n,v,ml,base,rough,.15)+trans*base*.12*max(dot(-n,ml),0.))*vec3(.17,.25,.44)*1.0;
  vec3 bounce=uLCol*.10/(dot(vW-uG,vW-uG)+uSoft*4.+4.);
  vec3 amb=base*(mix(vec3(.010,.009,.010),vec3(.026,.036,.058),n.y*.5+.5)+bounce);
  float fres=pow(1.-max(dot(n,v),0.),5.); amb+=fres*(1.-rough)*vec3(.02,.03,.05);
  vec3 tot=col+amb+em; float fg=1.-exp(-max(dist-30.,0.)*.0060); tot=mix(tot,vec3(.018,.028,.048),fg);
  float lum=dot(tot,vec3(.3,.6,.1)); float af=clamp((dot(amb,vec3(.3,.6,.1))+lum*.5)/max(lum,1e-4),0.,1.); if(dot(em,vec3(1.))>.05) af*=.2;
  oC=vec4(tot,af*(1.-fg)); oN=vec4(normalize(mat3(uV)*n),-(uV*vec4(vW,1.)).z); oV=vec4((vC.xy/vC.w-vPC.xy/vPC.w)*.5,0.,1.);
}`;

GLSL.resolveFS = GLSL.head + GLSL.noise + `
in vec2 uv; uniform sampler2D uC,uN,uAO; uniform vec3 uF,uRt,uUp; uniform vec2 uTan; uniform float uT; out vec4 o;
void main(){
  vec4 c=texture(uC,uv); float z=texture(uN,uv).w; vec2 px=1./vec2(textureSize(uAO,0)); float a=0.,w=0.;
  for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){ vec2 u=uv+(vec2(x,y)+.5)*px; float k=exp(-abs(texture(uN,u).w-z)*3.)+1e-4; a+=texture(uAO,u).r*k; w+=k; }
  a/=w; vec3 col=c.rgb*(1.-c.a*(1.-a));
  if(z>390.){                                              // night sky with stars and a soft horizon
    vec3 d=normalize(uF+(uv.x*2.-1.)*uTan.x*uRt+(uv.y*2.-1.)*uTan.y*uUp);
    col=mix(vec3(.040,.060,.100),vec3(.008,.014,.034),smoothstep(-.02,.55,d.y));
    float mw=exp(-pow((d.x*.8+d.y*.6-.28)*4.,2.)); col+=vec3(.006,.008,.014)*mw*(.6+.8*simplex(d*5.));
    for(int i=0;i<2;i++){ float sc=i==0?70.:130.; vec3 q=d*sc,id=floor(q); vec3 r=hash3(id)*.5+.5; vec3 f=fract(q)-.25-.5*r;
      float s=step(.90,r.x)*exp(-dot(f,f)*(i==0?160.:110.)); col+=mix(vec3(.6,.75,1.),vec3(1.,.8,.6),r.y)*s*r.z*2.6*(.65+.35*sin(uT*(2.+4.*r.y)+r.z*40.))*smoothstep(.02,.2,d.y); }
  }
  o=vec4(col,z);
}`;

GLSL.dofFS = GLSL.head + GLSL.scene + `
in vec2 uv; uniform sampler2D uC; uniform vec3 uCam,uF,uRt,uUp,uHC; uniform vec2 uTan,uR; uniform float uFocus,uHaze,uHS; out vec4 o;
float coc(float z){ return clamp((abs(z-uFocus)-.10*uFocus)/(z*uFocus)*.052,0.,.013)*uR.y; }
void main(){
  vec3 rd=uF+(uv.x*2.-1.)*uTan.x*uRt+(uv.y*2.-1.)*uTan.y*uUp; float tz=dot(uHC-uCam,uF); vec3 q=(uCam+rd*tz-uHC)/uHS;
  float up=q.y, m=exp(-q.x*q.x/(.5+.16*max(up,0.)))*smoothstep(.2,1.5,up)*exp(-max(up-3.,0.)*.45)*uHaze;
  vec3 s=vec3(q.xy*.20,.3)+vec3(0.,-uT*.75,uT*.11); vec2 off=(nz(s).rg+.5*nz(s*2.3).gb)*m*.010*uHS/tz*9.;
  float z0=texture(uC,uv).a; if(z0<tz-uHS*.3) off=vec2(0.);
  vec2 u=uv+off; vec4 c=texture(uC,u); float r=coc(c.a); vec3 sum=c.rgb; float w=1.; int N=r>7.?64:32;
  if(r>.6) for(int i=0;i<N;i++){ float a=2.39996*float(i),k=sqrt((float(i)+.5)/float(N))*r; vec4 t=texture(uC,u+vec2(cos(a),sin(a))*k/uR);
    float ww=smoothstep(k-1.5,k,coc(t.a)); sum+=min(t.rgb,vec3(8.))*ww; w+=ww; }
  o=vec4(sum/w,c.a);
}`;

// Ray-marched fire: the campfire is a cluster of independently growing tongues
GLSL.volFS = GLSL.head + GLSL.noise + GLSL.scene + GLSL.shadow + `
#define NF 7
in vec2 uv; uniform sampler2D uN; uniform vec3 uCam,uF,uRt,uUp,uLCol,uHead,uFC; uniform vec2 uTan,uLean,uMSize;
uniform vec4 uFl[NF]; uniform vec2 uFs[NF]; uniform float uFR,uFTop,uMLit,uSeedJ,uSoft,uFog; out vec4 o;
// x = depth inside the flame (0 edge .. 1 core), y = height 0..1
vec2 flame(vec3 p,vec3 b,float H,float W,float sd,vec2 lean){
  float v=(p.y-b.y)/H; if(v<=0.||v>=1.) return vec2(-1.,v);
  vec2 q=p.xz-b.xz-lean*H*v*v; if(dot(q,q)>W*W*5.) return vec2(-1.,v);
  float k=.56/W, ts=clamp(sqrt(k),.55,1.25); vec3 s=p*k; s.xz+=sd*3.7;
  vec3 w1=nz(s*vec3(.17,.10,.17)-vec3(0.,uT*.80*ts,uT*.05)).rgb, w2=nz(s*vec3(.42,.25,.42)-vec3(0.,uT*1.5*ts,0.)+w1*.14).rgb;
  q-=(w1.xy*1.15*v+w2.xz*.34*sqrt(v))*W*(.35+v);
  float prof=pow(v,.38)*pow(1.-v,.82)*1.72, d=1.-length(q)/max(W*prof,1e-3);
  float tear=nz(vec3(s.x*.30,s.y*.17-uT*1.2*ts,s.z*.30)).g; d-=smoothstep(.38,1.,v)*max(tear+.03,0.)*2.2; return vec2(d,v);
}
// Bright sheets and dark gaps running up through the fire body
float fibre(vec3 p,float rise){ vec3 q=vec3(p.x*.115,p.y*.040-uT*rise,p.z*.115); q+=.055*nz(q*1.7+vec3(0.,-uT*.25,0.)).rgb;
  float a=1.-abs(nz(q).r)*2.7,b=1.-abs(nz(q*2.1+.4).g)*2.4; return smoothstep(.12,1.,a*.66+b*.40); }
void shade(vec2 f,float k,float dt,float wood,inout vec3 em,inout float tr){
  float d=f.x,v=f.y,heat=clamp(d*1.15*(1.-.45*v)+.08,0.,1.);
  vec3 c=mix(vec3(1.,.11,.010),vec3(1.,.31,.045),smoothstep(.08,.38,heat)); c=mix(c,vec3(1.,.55,.17),smoothstep(.36,.85,heat));
  float soot=smoothstep(0.,.34,d)*mix(smoothstep(.05,.36,v),1.,wood);
  em+=tr*c*soot*2.4*(.40+.9*heat)*k*dt; em+=tr*vec3(.03,.21,1.)*smoothstep(0.,.10,d)*smoothstep(.62,.12,d)*smoothstep(.25,.04,v)*.9*k*dt*step(wood,.05);
  tr*=exp(-soot*.62*k*dt);
}
void main(){
  vec3 rd=normalize(uF+(uv.x*2.-1.)*uTan.x*uRt+(uv.y*2.-1.)*uTan.y*uUp);
  float tS=texture(uN,uv).w/dot(rd,uF),j=fract(ign(gl_FragCoord.xy)+uSeedJ); vec3 em=vec3(0.); float tr=1.;
  { float tc=dot(uLPos-uCam,rd),R=3.+sqrt(uSoft)*4.,a=max(tc-R,.3),b=min(tS,tc+R),dt=(b-a)/14.,sc=0.;
    if(b>a) for(int i=0;i<14;i++){ vec3 p=uCam+rd*(a+(float(i)+j)*dt),l=uLPos-p; float d2=dot(l,l);
      sc+=shadowTap(p)/(d2+uSoft*1.6+.6)*(.75+.6*nz(p*.03-vec3(0.,uT*.03,0.)).a)*dt; }
    em+=uLCol*sc*uFog; }
  if(uFR>.01){
    vec2 rh=rd.xz; float A=dot(rh,rh),tc=dot(uFC.xz-uCam.xz,rh)/A,y=uCam.y+rd.y*tc; vec2 m=uCam.xz+rh*tc-uFC.xz; float R=uFR*1.35;
    if(dot(m,m)<R*R&&y>uFC.y-uFR&&y<uFTop+.5*uFR){
      float hw=sqrt((R*R-dot(m,m))/A),a=max(tc-hw,0.),b=min(tS,tc+hw),dt=2.*hw/52.; dt=max(dt,uFR*.012);
      for(int i=0;i<52;i++){ float t=a+(float(i)+j)*dt; if(t>b||tr<.02) break; vec3 p=uCam+rd*t;
        float fb=-1.; for(int k=0;k<NF;k++){ if(uFs[k].x<.02) continue; vec2 f=flame(p,uFl[k].xyz,uFs[k].x,uFs[k].y,uFl[k].w,uLean); if(f.x>0.){ if(fb<0.) fb=mix(1.,fibre(p,.42),smoothstep(.8,2.2,uFR)); f.x*=.42+.72*fb; shade(f,(.06+.74*fb*fb)/uFs[k].y,dt,.10,em,tr); } } }
    }
  }
  if(uMLit>.01){
    float tc=dot(uHead-uCam,uF)/dot(rd,uF); vec3 q=uCam+rd*tc-uHead; float W=uMSize.y;
    if(abs(q.x)<W*3.5&&q.y>-W*2.&&q.y<uMSize.x+W){ float hw=W*2.3,a=tc-hw,b=min(tS,tc+hw),dt=2.*hw/40.; vec3 e2=vec3(0.);
      for(int i=0;i<40;i++){ float t=a+(float(i)+j)*dt; if(t>b||tr<.02) break;
        vec2 f=flame(uCam+rd*t,uHead-vec3(0.,W*1.1,0.),uMSize.x,W,2.3,uLean*.3); if(f.x>0.) shade(f,.56/W*uMLit,dt,0.,e2,tr); } em+=e2; }
  }
  o=vec4(em,1.-tr);
}`;

// Particle physics on the GPU: 0 bursts, 1 rising embers, 2 smoke
GLSL.simVS = GLSL.head + GLSL.noise + `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aVel;
uniform float uDt,uTime,uRate,uSmokeE,uER,uPS; uniform vec3 uEmit; uniform ivec2 uCount; out vec4 vPos,vVel;
vec3 curl(vec3 p){ float e=.12; vec3 a=vec3(31.4,0.,7.7),b=vec3(0.,17.3,3.1);
  #define PSI(q) vec3(simplex(q),simplex(q+a),simplex(q+b))
  vec3 X=PSI(p+vec3(e,0,0))-PSI(p-vec3(e,0,0)),Y=PSI(p+vec3(0,e,0))-PSI(p-vec3(0,e,0)),Z=PSI(p+vec3(0,0,e))-PSI(p-vec3(0,0,e));
  return vec3(Y.z-Z.y,Z.x-X.z,X.y-Y.x)/(2.*e); }
void main(){
  vec3 p=aPos.xyz,v=aVel.xyz; float age=aPos.w,life=aVel.w,id=float(gl_VertexID); int kind=gl_VertexID<uCount.x?0:gl_VertexID<uCount.y?1:2;
  float s=id*1.37+floor(uTime*60.)*.731; vec3 r=vec3(hash1(s),hash1(s+5.1),hash1(s+9.7)); float prev=age; age+=uDt;
  if(prev<0.&&age>=0.){ float an=r.x*6.2831,rr=sqrt(r.y)*uER; age=0.; vec3 at=uEmit+vec3(cos(an)*rr,0.,sin(an)*rr);
    if(kind==0){ float el=mix(.25,1.45,r.y); p=uEmit; v=vec3(cos(an)*cos(el),sin(el),sin(an)*cos(el))*mix(2.5,11.,pow(r.z,1.5))*uPS; life=mix(.4,1.5,hash1(s+2.2)); }
    else if(kind==1){ if(r.z>uRate) age=-.15; else { p=at; v=vec3(0.,(3.+5.*r.x)*uPS,0.); life=mix(.8,3.0,hash1(s+2.2)); } }
    else { if(r.z>uSmokeE) age=-.15; else { p=at; v=vec3(0.,(1.6+r.x)*uPS,0.); life=mix(2.,4.2,hash1(s+2.2)); } }
  } else if(age>=0.&&age<life){
    if(kind==0){ v.y-=9.*uPS*uDt; v*=exp(-1.2*uDt); v+=curl(p*.3/uPS+vec3(0.,-uTime,0.))*2.*uPS*uDt; }
    else if(kind==1){ v.y+=(7.5*uPS-v.y)*.9*uDt; v+=curl(p*.17/uPS+vec3(0.,-uTime*.7,id*.002))*15.*uPS*uDt; v.xz*=exp(-1.*uDt); }
    else { v.y+=(4.6*uPS-v.y)*.7*uDt; v.x+=.35*uDt; v+=curl(p*.10/uPS+vec3(0.,-uTime*.3,0.))*2.6*uPS*uDt; v.xz*=exp(-.5*uDt); }
    p+=v*uDt; if(p.y<.05&&kind<2){ p.y=.05; v.y=abs(v.y)*.35; v.xz*=.55; }
  } else if(age>=life&&kind>0) age=-.03-.5*r.x;
  vPos=vec4(p,age); vVel=vec4(v,life);
}`;
GLSL.partVS = GLSL.head + GLSL.noise + `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aVel; layout(location=2) in vec2 aQ;
uniform mat4 uVP; uniform vec3 uCam,uRt,uUp,uLPos,uLCol; uniform float uT,uPS,uSoft; uniform int uKind;
out vec2 q; out float vA,vZ,vS; out vec3 vCol;
void main(){
  float k=aPos.w/aVel.w; q=aQ; vS=hash1(float(gl_InstanceID)+.5); if(aPos.w<=0.||k>=1.){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 p=aPos.xyz,w;
  if(uKind==0){ vec3 d=aVel.xyz; float sp=length(d); d/=max(sp,.001); vec3 side=normalize(cross(d,uCam-p)); float sz=mix(.026,.010,k)*(.5+.9*vS)*mix(uPS,1.,.25);
    w=p+side*aQ.x*sz*1.9+d*aQ.y*(sz*2.+sp*.0075); float f=1.-k; vCol=mix(vec3(1.,.13,.01),vec3(1.,.48,.13),f*f)*(1.8+10.*f*f)*(.6+.4*sin(uT*31.+vS*90.)); vA=smoothstep(0.,.04,k); }
  else { float sz=mix(.28,3.6,pow(k,.75))*(.7+.6*vS)*uPS,a=vS*6.28+uT*(vS-.5)*.5; vec2 r=mat2(cos(a),sin(a),-sin(a),cos(a))*aQ;
    w=p+(uRt*r.x+uUp*r.y)*sz; vec3 l=uLPos-p; vCol=vec3(.040,.052,.080)+uLCol*.050/(dot(l,l)+uSoft*3.+1.); vA=smoothstep(0.,.18,k)*pow(1.-k,1.4)*.058; }
  gl_Position=uVP*vec4(w,1.); vZ=gl_Position.w;
}`;
GLSL.partFS = GLSL.head + GLSL.scene + `
in vec2 q; in float vA,vZ,vS; in vec3 vCol; uniform sampler2D uN; uniform vec2 uR; uniform int uKind; out vec4 o;
void main(){
  float z=texture(uN,gl_FragCoord.xy/uR).w;
  float r=dot(q,q); if(r>1.) discard;
  if(uKind==0){ float a=exp(-r*4.5)*vA*smoothstep(0.,.12,z-vZ); o=vec4(vCol*a,0.); }    // additive
  else { float soft=smoothstep(0.,.9,z-vZ);                                             // soft depth fade
    float n=.55+.9*nz(vec3(q*.16+vS*7.,vS*3.+uT*.05)).a+.4*nz(vec3(q*.35,vS+uT*.07)).r;
    float a=clamp((1.-r)*(1.-r)*n,0.,1.)*vA*soft; o=vec4(vCol*a,a); }                   // alpha
}`;
