// Every mesh is generated here. 1 unit = 10 cm.
// Vertex layout: position(3) normal(3) local(3) material,seed(2). Material ids are listed in shaders.js.
const LAND = [0.10, 1.12, 1.25];                         // where the match comes to rest

function buildScene() {
  const V=[], I=[]; let k=0; const rnd=(a=0,b=1)=>{ k++; const x=Math.sin(k*91.731+3.1)*43758.5453; return a+(b-a)*(x-Math.floor(x)); };
  const add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]), mulS=(a,s)=>a.map(x=>x*s);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], norm=v=>{ const l=Math.hypot(...v)||1; return v.map(x=>x/l); };
  const h3=(x,y,z)=>{ const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453; return s-Math.floor(s); };
  const vn=(x,y,z)=>{ const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),f=t=>t*t*(3-2*t),u=f(x-X),v=f(y-Y),w=f(z-Z),L=(a,b,t)=>a+(b-a)*t;
    return L(L(L(h3(X,Y,Z),h3(X+1,Y,Z),u),L(h3(X,Y+1,Z),h3(X+1,Y+1,Z),u),v),L(L(h3(X,Y,Z+1),h3(X+1,Y,Z+1),u),L(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),u),v),w)*2-1; };
  // Parametric surface; normals from finite differences, turned to agree with `out`
  const surf=(nu,nv,f,m,s,loc,out)=>{ const base=V.length/11,e=1e-3;
    for(let j=0;j<=nv;j++) for(let i=0;i<=nu;i++){ const u=i/nu,v=j/nv,p=f(u,v); const du=sub(f(Math.min(u+e,1),v),f(Math.max(u-e,0),v)),dv=sub(f(u,Math.min(v+e,1)),f(u,Math.max(v-e,0)));
      let n=norm(cross(du,dv)); const o=out(u,v,p); if(Math.hypot(...n)<.5) n=norm(o); if(n[0]*o[0]+n[1]*o[1]+n[2]*o[2]<0) n=mulS(n,-1); V.push(...p,...n,...loc(u,v,p),m,s); }
    for(let j=0;j<nv;j++) for(let i=0;i<nu;i++){ const a=base+j*(nu+1)+i,b=a+nu+1; I.push(a,b,a+1,a+1,b,b+1); } };
  // Rough cylinder from a to b with cut ends
  const limb=(a,b,r0,r1,m,s,{rings=10,seg=14,wob=.12,ends=5,bow=0}={})=>{
    const d=sub(b,a),L=Math.hypot(...d),y=norm(d),x=norm(cross(Math.abs(y[1])<.9?[0,1,0]:[1,0,0],y)),z=cross(x,y);
    const c=t=>add(add(a,mulS(d,t)),mulS(x,bow*Math.sin(Math.PI*t))), rad=(u,t)=>{ const an=u*2*Math.PI; return (r0+(r1-r0)*t)*(1+wob*vn(Math.cos(an)*1.3+s*9,t*L*.55,Math.sin(an)*1.3)+wob*.4*vn(Math.cos(an)*4+s*5,t*L*1.4,Math.sin(an)*4)); };
    const ring=(u,t,k=1)=>{ const an=u*2*Math.PI,r=rad(u%1,t)*k; return add(c(t),add(mulS(x,Math.cos(an)*r),mulS(z,Math.sin(an)*r))); };
    const lc=(u,t,q=1)=>{ const an=u*2*Math.PI,r=rad(u%1,t)*q; return [Math.cos(an)*r,t*L,Math.sin(an)*r]; };
    surf(seg,rings,(u,v)=>ring(u,v),m,s,(u,v)=>lc(u,v),(u,v,p)=>sub(p,c(v)));
    if(ends) for(const t of [0,1]) surf(seg,2,(u,v)=>add(ring(u,t,v),[0,0,0]),ends,s,(u,v)=>lc(u,t,v),()=>mulS(y,t?1:-1)); };
  const rock=(c,r,s,m=6,seg=14,flat=.72)=>surf(seg,Math.round(seg*.7),(u,v)=>{ const a=(u%1)*2*Math.PI,b=(v-.5)*Math.PI,n=[Math.cos(a)*Math.cos(b),Math.sin(b),Math.sin(a)*Math.cos(b)];
    const q=r*(1+.24*vn(n[0]*1.4+s*7,n[1]*1.4,n[2]*1.4+s)+.09*vn(n[0]*3.5+s*3,n[1]*3.5,n[2]*3.5)); return [c[0]+n[0]*q*(1+.25*h3(s,1,1)),c[1]+n[1]*q*flat,c[2]+n[2]*q]; },m,s,(u,v,p)=>p,(u,v,p)=>sub(p,c));
  const gy=(x,z)=>{ const r=Math.hypot(x,z),f=Math.min(Math.max((r-5)/12,0),1); return f*(.35*vn(x*.12,1,z*.12)+.9*vn(x*.035,2,z*.035))-.02; };

  // ---- The match (moved as a rigid body by uM). Local y runs from tail (-.05) to head (1). ----
  { const r=.030,e=.28,q=u=>{ const a=u*2*Math.PI,c=Math.cos(a),s=Math.sin(a); return [Math.sign(c)*Math.abs(c)**e*r,Math.sign(s)*Math.abs(s)**e*r]; };
    const bend=y=>.10*Math.max(y-.72,0)**2*4;
    surf(20,40,(u,v)=>{ const [x,z]=q(u),y=-.05+v*1.02,w=y>.76?.74:1; return [x*w+bend(y),y,z*w]; },1,1.3,(u,v,p)=>[p[0]-bend(p[1]),p[1],p[2]],(u,v,p)=>[p[0]-bend(p[1]),0,p[2]]);
    surf(20,1,(u,v)=>{ const [x,z]=q(u); return [x*v,-.05,z*v]; },1,1.3,(u,v,p)=>p,()=>[0,-1,0]);
    surf(24,20,(u,v)=>{ const a=(u%1)*2*Math.PI,b=(v-.5)*Math.PI,c=Math.cos(b),n=1+.14*vn(Math.cos(a)*c*2,v*4,Math.sin(a)*c*2); return [Math.cos(a)*c*.046*n+bend(.98),.99+Math.sin(b)*.072*n,Math.sin(a)*c*.046*n]; },2,1.3,(u,v,p)=>p,(u,v,p)=>sub(p,[bend(.98),.99,0])); }

  // ---- Fire pit ----
  for(let i=0;i<14;i++){ const a=i/14*2*Math.PI+rnd(-.05,.05),r=rnd(.86,1.12)*(Math.sin(a)>.6?.80:1),R=4.75+rnd(-.12,.12); rock([Math.cos(a)*R,r*.38,Math.sin(a)*R],r,i+.37,6,22); }
  // Tinder nest: grass stalks and shavings
  for(let i=0;i<520;i++){ const a=rnd(0,6.283),r=Math.sqrt(rnd())*2.05,h=.92*(1-(r/2.3)**2)*rnd(.15,1)+.04,L=rnd(.7,1.8),d=rnd(0,6.283),tl=rnd(-.22,.30),w=rnd(.012,.030),c=[Math.cos(a)*r,h,Math.sin(a)*r+.15],b=rnd(-.3,.3),s=rnd();
    surf(5,1,(u,v)=>{ const t=u-.5,x=t*L; return [c[0]+Math.cos(d)*x-Math.sin(d)*(b*t*t*4+(v-.5)*w*2),c[1]+tl*x+.18*Math.cos(t*3)-.15+(v-.5)*w*.8,c[2]+Math.sin(d)*x+Math.cos(d)*(b*t*t*4+(v-.5)*w*2)]; },3,s,(u,v)=>[u*L,v*w,0],()=>[0,1,.2]); }
  // Kindling, then a teepee of split logs with the front left open to the camera
  for(let i=0;i<20;i++){ const a=rnd(-.35,.35)+i/20*2*Math.PI,f=Math.sin(a); if(f>.72) continue; const R=rnd(1.7,2.3); limb([Math.cos(a)*R,.1,Math.sin(a)*R],[Math.cos(a+rnd(-.5,.5))*.35,rnd(2.3,3.3),Math.sin(a)*.35],rnd(.06,.11),rnd(.04,.07),4,rnd(1,9),{rings:7,seg:8,bow:rnd(-.18,.18)}); }
  for(const [a,l,r] of [[3.45,5.9,.29],[4.05,6.6,.33],[4.62,6.1,.28],[5.15,6.8,.32],[5.80,6.0,.30],[.05,6.4,.31],[2.85,6.2,.30],[3.75,5.4,.24],[5.45,5.6,.25]]) { const R=2.95; limb([Math.cos(a)*R,.05,Math.sin(a)*R],[-Math.cos(a)*(.75+rnd(-.2,.3)),l*.86,-Math.sin(a)*(.75+rnd(-.2,.3))],r,r*.72,4,rnd(1,9),{rings:30,seg:20,wob:.20,bow:rnd(-.22,.22)}); }
  limb([-2.9,.42,2.05],[-.95,.40,.55],.34,.30,4,3.1,{rings:16,seg:20,wob:.15}); limb([3.0,.40,1.9],[1.05,.38,.35],.32,.28,4,6.4,{rings:16,seg:20,wob:.15});

  // ---- Camp ----
  // Ridge tent, opening towards the fire
  { const yaw=.50,cy=Math.cos(yaw),sy=Math.sin(yaw),O=[-14.5,0,-15.5],W=8,H=12.5,D=19, T=p=>[O[0]+p[0]*cy+p[2]*sy,p[1],O[2]-p[0]*sy+p[2]*cy], TN=p=>[p[0]*cy+p[2]*sy,p[1],-p[0]*sy+p[2]*cy];
    const ridge=z=>H-.55*Math.sin(Math.PI*-z/D);
    for(const sd of [-1,1]) surf(26,18,(u,v)=>{ const z=-u*D+.6,sag=.75*Math.sin(Math.PI*v)*(.55+.45*Math.abs(Math.sin(u*Math.PI*2))); return T([sd*(W*(1-v)-sag*.8),ridge(z)*v-sag*.35+.05,z]); },8,1.2+sd,(u,v)=>[u*D,v*14.8,0],()=>TN([sd,.6,0]));
    for(const sd of [-1,1]) surf(12,20,(u,v)=>{ const o=W*(1-v),open=v<.86?.86*Math.pow(1-v/.86,.42):0,x=o*(1-u)+o*open*u; return T([sd*x,H*v+.05,.15*Math.sin(u*9)*(1-v)+.55*u*(1-v)]); },8,4.1+sd,(u,v)=>[u*4,v*14.8,1],()=>TN([0,0,1]));
    surf(4,8,(u,v)=>T([(u*2-1)*W*(1-v),H*v,-D+.6]),8,5.5,(u,v)=>[u*16,v*14,2],()=>TN([0,0,-1]));
    limb(T([0,0,.35]),T([0,H+.5,.35]),.16,.14,10,2.2,{rings:4,seg:8,wob:.03,ends:10});
    for(const [a,b] of [[[0,H,.3],[0,0,9]],[[-W*.5,H*.5,.4],[-W-4,0,3.5]],[[W*.5,H*.5,.4],[W+4,0,3.5]],[[W*.5,H*.5,-D],[W+4,0,-D-2]]]){ limb(T(a),T(b),.035,.035,12,1,{rings:2,seg:5,wob:0,ends:0}); const q=T(b); limb([q[0],-.2,q[2]],[q[0]+.15,.75,q[2]+.1],.07,.09,12,2,{rings:2,seg:6,wob:.05,ends:12}); } }
  // Sitting log and a mug
  limb([9.6,1.15,-7.5],[17.2,1.2,.8],1.32,1.2,10,4.4,{rings:30,seg:30,wob:.10}); limb([-9.2,.75,2.5],[-14.8,.8,6.8],.95,.9,10,8.4,{rings:24,seg:26,wob:.12});
  { const c=[11.1,2.42,-5.75],prof=[[0,0],[.40,0],[.45,.05],[.45,1.18],[.47,1.22],[.42,1.2],[.41,.12],[0,.10]]; surf(28,28,(u,v)=>{ const t=v*7,i=Math.min(6,Math.floor(t)),f=t-i,r=prof[i][0]*(1-f)+prof[i+1][0]*f,y=prof[i][1]*(1-f)+prof[i+1][1]*f,a=u*2*Math.PI; return [c[0]+Math.cos(a)*r,c[1]+y,c[2]+Math.sin(a)*r]; },13,1,(u,v,p)=>sub(p,c),(u,v,p)=>{ const o=sub(p,c); return v>.62?[-o[0],.3,-o[2]]:[o[0],o[1]<.03?-1:0,o[2]]; });
    surf(14,8,(u,v)=>{ const a=(u-.5)*Math.PI,b=v*2*Math.PI,r=.30+.06*Math.cos(b); return [c[0]+.45+Math.cos(a)*r,c[1]+.6+Math.sin(a)*r,c[2]+.06*Math.sin(b)]; },13,2,()=>[0,.6,0],(u,v,p)=>{ const a=(u-.5)*Math.PI; return sub(p,[c[0]+.45+Math.cos(a)*.3,c[1]+.6+Math.sin(a)*.3,c[2]]); }); }
  // Ground, pebbles, twigs, grass
  surf(170,170,(u,v)=>{ const s=t=>{ const q=t*2-1; return Math.sign(q)*Math.abs(q)**1.8*170; }; const x=s(u),z=s(v)-30; return [x,gy(x,z),z]; },7,0,(u,v,p)=>p,()=>[0,1,0]);
  for(let i=0;i<150;i++){ const a=rnd(0,6.283),r=rnd(6,30),x=Math.cos(a)*r,z=Math.sin(a)*r; rock([x,gy(x,z)+.02,z],rnd(.07,.32),rnd(1,40),6,8,.6); }
  for(let i=0;i<70;i++){ const a=rnd(0,6.283),r=rnd(6,24),x=Math.cos(a)*r,z=Math.sin(a)*r,d=rnd(0,6.283),L=rnd(.5,2.2); limb([x,gy(x,z)+.07,z],[x+Math.cos(d)*L,gy(x+Math.cos(d)*L,z+Math.sin(d)*L)+.10,z+Math.sin(d)*L],.05,.03,10,rnd(1,9),{rings:4,seg:6,bow:rnd(-.2,.2),ends:10}); }
  for(let c=0;c<330;c++){ const a=rnd(0,6.283),r=7.2+Math.pow(rnd(),.8)*36,X=Math.cos(a)*r,Z=Math.sin(a)*r-5; if(Math.hypot(X,Z)<6.6||(X>-27&&X<-5&&Z<-11&&Z>-38)) continue;
    for(let b=0;b<9;b++){ const x=X+rnd(-.7,.7),z=Z+rnd(-.7,.7),H=rnd(.5,1.9),d=rnd(0,6.283),l=rnd(.1,.8),w=rnd(.03,.06),s=rnd(),y=gy(x,z)-.05; surf(1,4,(u,v)=>[x+Math.cos(d)*l*v*v-Math.sin(d)*(u-.5)*w*2*(1-v*.9),y+H*v*(1-.15*v),z+Math.sin(d)*l*v*v+Math.cos(d)*(u-.5)*w*2*(1-v*.9)],11,s,(u,v)=>[u,v*H,0],()=>[Math.cos(d),.4,Math.sin(d)]); } }
  // Pines: tiers of drooping, ragged boughs
  const pine=(x,z,H,s)=>{ limb([x,-.5,z],[x+rnd(-1,1),H*.96,z],H*.017,H*.004,10,s,{rings:8,seg:9,wob:.1,ends:0}); const n=Math.round(15+H*.09),R=H*rnd(.17,.215);
    for(let t=0;t<n;t++){ const f=t/n,y=H*(.10+.88*f),r=R*Math.pow(1-f,.85)+.5,seg=34,ph=rnd(0,6.283);
      surf(seg,3,(u,v)=>{ const i=Math.round((u%1)*seg),a=(u%1)*2*Math.PI+ph,rg=(i%2?.50:1)*(.72+.5*h3(i,t,s)),q=r*v*rg; return [x+Math.cos(a)*q,y+H*.045*(1-v)-r*.30*v*v*rg+H*.012*Math.sin(v*3.1),z+Math.sin(a)*q]; },9,s,(u,v,p)=>[p[0]-x,p[1],p[2]-z],(u,v,p)=>[p[0]-x,r*.9,p[2]-z]); } };
  [[-33,-34,62],[-22,-52,74],[-9,-60,66],[3,-50,58],[13,-58,78],[24,-42,64],[33,-30,56],[41,-46,80],[-45,-48,82],[-56,-30,70],[52,-26,66],[-14,-82,92],[8,-90,96],[30,-80,92],[-38,-78,96],[54,-70,98],[-64,-66,100],[20,-98,104],[-26,-100,106],[70,-52,92],[-78,-46,90],[44,-100,110],[-52,-104,112],[0,-116,112],[72,-92,112],[-84,-86,112]].forEach(([x,z,h],i)=>pine(x,z,h*(.36+.16*h3(i,2,3)),i+.5));
  return {verts:new Float32Array(V),idx:new Uint32Array(I)};
}
