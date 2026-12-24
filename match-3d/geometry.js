// [1] Procedural geometry: every mesh is generated here, nothing is loaded.
// Vertex layout: position(3) normal(3) local(3) material,seed(2). Units are centimetres.
const MAT = {STICK:1, HEAD:2, WOOD:3, HEAD2:4, SLEEVE:5, TRAY:6, TABLE:7, BULB:8};

function buildScene() {
  const V = [], I = [];
  const vert = (p,n,l,m,s) => { V.push(...p,...n,...l,m,s); return V.length/11 - 1; };
  const grid = (nu,nv,f,m,s,xf) => {                 // surface from a parametric function
    const base = V.length/11;
    for (let j=0;j<=nv;j++) for (let i=0;i<=nu;i++) {
      const {p,n} = f(i/nu,j/nv); const q = xf ? xf(p,n) : [p,n]; vert(q[0],q[1],p,m,s);
    }
    for (let j=0;j<nv;j++) for (let i=0;i<nu;i++) {
      const a=base+j*(nu+1)+i, b=a+nu+1; I.push(a,b,a+1,a+1,b,b+1);
    }
  };
  const norm = v => { const l=Math.hypot(...v)||1; return v.map(x=>x/l); };

  // Square stick with rounded corners (superellipse), closed by a cap at each end
  const stick = (y0,y1,r,rings,m,s,xf) => {
    const ring = u => { const a=u*2*Math.PI, c=Math.cos(a), k=Math.sin(a), e=.28;
      const x=Math.sign(c)*Math.abs(c)**e, z=Math.sign(k)*Math.abs(k)**e;
      return {x:x*r, z:z*r, n:norm([Math.sign(x)*Math.abs(x)**6+c*.02,0,Math.sign(z)*Math.abs(z)**6+k*.02])}; };
    grid(32,rings,(u,v)=>{ const q=ring(u); return {p:[q.x,y0+(y1-y0)*v,q.z],n:q.n}; },m,s,xf);
    for (const [y,d] of [[y0,-1],[y1,1]]) grid(32,1,(u,v)=>{ const q=ring(u); return {p:[q.x*v,y,q.z*v],n:[0,d,0]}; },m,s,xf);
  };
  // Egg-shaped match head
  const head = (cy,rx,ry,m,s,seg,xf) => grid(seg,seg,(u,v)=>{
    const a=u*2*Math.PI, b=(v-.5)*Math.PI, w=1+.10*Math.sin(b)*-1, c=Math.cos(b)*w;
    return {p:[Math.cos(a)*c*rx,cy+Math.sin(b)*ry,Math.sin(a)*c*rx],n:norm([Math.cos(a)*c/rx,Math.sin(b)/ry,Math.sin(a)*c/rx])};
  },m,s,xf);
  // Box with rounded edges; local coords are relative to `lc`
  const box = (c,h,r,m,s=0,lc=c) => {
    for (let ax=0;ax<3;ax++) for (const sg of [-1,1]) {
      const u=(ax+1)%3, w=(ax+2)%3, st=k=>[-h[k],-h[k]+r*.35,-h[k]+r,h[k]-r,h[k]-r*.35,h[k]];
      const su=st(u), sw=st(w), base=V.length/11;
      for (const b of sw) for (const a of su) {
        const p=[0,0,0]; p[ax]=sg*h[ax]; p[u]=a; p[w]=b;
        const inn=p.map((x,k)=>Math.max(-(h[k]-r),Math.min(h[k]-r,x))), n=norm(p.map((x,k)=>x-inn[k]));
        const q=inn.map((x,k)=>x+n[k]*r+c[k]); vert(q,n,q.map((x,k)=>x-lc[k]),m,s);
      }
      for (let j=0;j<5;j++) for (let i=0;i<5;i++) { const a=base+j*6+i,b=a+6; I.push(a,b,a+1,a+1,b,b+1); }
    }
  };
  // Lays a match down: local +y points along `dir` in the table plane
  const lay = (x,y,z,ang,roll=0) => (p,n) => {
    const c=Math.cos(ang),s=Math.sin(ang),cr=Math.cos(roll),sr=Math.sin(roll);
    const f=v=>{ const a=v[0]*cr-v[2]*sr,b=v[0]*sr+v[2]*cr; return [v[1]*c-b*s, a, v[1]*s+b*c]; };
    const q=f(p); return [[q[0]+x,q[1]+y,q[2]+z],f(n)];
  };
  const match = (x,y,z,ang,roll,s) => { const X=lay(x,y,z,ang,roll);
    stick(-2.2,2.2,.105,6,MAT.WOOD,s,X); head(2.28,.165,.27,MAT.HEAD2,s,18,X); };

  // The hero match
  stick(.14,5.02,.112,150,MAT.STICK,1.7);
  head(5.12,.185,.31,MAT.HEAD,1.7,72);

  // Matchbox: sleeve on the left, tray slid out to the right, the match wedged in the gap
  const sl=[-2.75,.76,0], hx=2.58, hy=.76, hz=1.86, t=.035;
  box([sl[0],2*hy-t,0],[hx,t,hz],.03,MAT.SLEEVE,0,sl); box([sl[0],t,0],[hx,t,hz],.03,MAT.SLEEVE,0,sl);
  box([sl[0],hy,hz-t],[hx,hy,t],.03,MAT.SLEEVE,0,sl);  box([sl[0],hy,-hz+t],[hx,hy,t],.03,MAT.SLEEVE,0,sl);
  const tx=-.72, tl=2.5, tz=1.74, th=.62;
  box([tx,.12,0],[tl,.03,tz],.02,MAT.TRAY); box([tx,.09+th,tz],[tl,th,.03],.02,MAT.TRAY); box([tx,.09+th,-tz],[tl,th,.03],.02,MAT.TRAY);
  box([tx+tl,.09+th,0],[.03,th,tz],.02,MAT.TRAY); box([tx-tl,.09+th,0],[.03,th,tz],.02,MAT.TRAY);
  let k=0; const rnd=()=>{ k++; const x=Math.sin(k*91.7)*43758.5; return x-Math.floor(x); };
  for (let layer=0;layer<3;layer++) for (let z=-1.5;z<=1.51;z+=.30) {
    if (Math.abs(z)<.29) continue;
    match(-.92+(rnd()-.5)*.20,.30+layer*.24+(rnd()-.5)*.03,z+(rnd()-.5)*.07,(rnd()-.5)*.05,(rnd()-.5)*.6,rnd()*9);
  }
  match(3.5,.112,2.6,2.55,.1,3.3); match(4.6,.112,.3,1.15,.2,5.1); match(-1.6,.112,4.3,-.22,0,7.4);

  // Table, and small lamps far behind that depth of field turns into bokeh
  grid(1,1,(u,v)=>({p:[(u-.5)*240,0,(v-.5)*240],n:[0,1,0]}),MAT.TABLE,0);
  for (const [x,y,z,r,s] of [[-13,15.5,-44,.17,0],[-8.4,11.5,-50,.13,.9],[9.5,17,-46,.15,.85],[13.5,11,-40,.13,0],[5.2,9.2,-55,.10,.1],[-15,8.8,-52,.12,.1],[-4.2,18.5,-48,.10,.95],[2.2,14.0,-54,.12,.05],[17,15,-50,.12,.05]])
    grid(14,14,(u,v)=>{ const a=u*2*Math.PI,b=(v-.5)*Math.PI,n=[Math.cos(a)*Math.cos(b),Math.sin(b),Math.sin(a)*Math.cos(b)]; return {p:n.map((q,i)=>q*r*1.5+[x,y,z][i]),n}; },MAT.BULB,s);

  return {verts:new Float32Array(V), idx:new Uint32Array(I)};
}
