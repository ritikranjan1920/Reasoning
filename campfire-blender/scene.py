"""Builds the sets in Blender and renders plates/frames with Cycles.
python scene.py OUT A start end [scale spp]      real frames of the strike
python scene.py OUT B|C|D pass [scale spp]       one plate: moon, <light name>, ember, depth ; add _char for burnt tinder
python scene.py OUT Bm start end [scale spp]     match lowering frames"""
import bpy,sys,math,os
import numpy as np
from mathutils import Vector,Matrix,noise
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout as L
OUT,MODE=sys.argv[1:3]; ARG=sys.argv[3:]
rng=np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection

# ---------- helpers ----------
def mesh(name,v,f,mat=None,smooth=True,attrs={}):
    m=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); f=np.asarray(f,np.int32)
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel())
    k=f.shape[1]; m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    for n,a in attrs.items():
        at=m.attributes.new(n,'FLOAT','POINT'); at.data.foreach_set('value',np.asarray(a,np.float32))
    if mat: m.materials.append(getattr(mat,'m',mat))
    return m
def obj(m,loc=(0,0,0),rot=(0,0,0),sc=1):
    o=bpy.data.objects.new(m.name,m); C.objects.link(o); o.location=loc; o.rotation_euler=rot
    o.scale=(sc,)*3 if np.isscalar(sc) else sc; return o
def tube(P,R,n=6,cap=True):
    """Tube through points P (k,3) with radii R."""
    P=np.asarray(P,float); k=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    up=np.where(np.abs(T[:,2:])>.9,[[1,0,0]],[[0,0,1]]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=1)[:,None]; B=np.cross(T,A)
    a=np.arange(n)/n*2*np.pi; R=np.broadcast_to(R,(k,))
    V=P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*A[:,None]+np.sin(a)[None,:,None]*B[:,None])
    i=np.arange(k-1)[:,None]*n; j=np.arange(n)[None]; j2=(j+1)%n
    F=np.stack([i+j,i+j2,i+n+j2,i+n+j],-1).reshape(-1,4); return V.reshape(-1,3),F
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(F)
class N:
    """Tiny node-graph helper."""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.n('ShaderNodeOutputMaterial'); s.b=s.n('ShaderNodeBsdfPrincipled'); s.l(s.b.outputs[0],s.out.inputs[0])
    def n(s,k,**p):
        n=s.t.nodes.new(k)
        for a,v in p.items(): setattr(n,a,v)
        return n
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,i,v):
        if hasattr(v,'node'): s.l(v,i)
        else: i.default_value=v
    def math(s,op,a,b=0.,clamp=False):
        n=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(n.inputs[0],a); s.set(n.inputs[1],b); return n.outputs[0]
    def coord(s,scale=(1,1,1),kind='Object'):
        c=s.n('ShaderNodeTexCoord'); m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=scale; s.l(c.outputs[kind],m.inputs[0]); return m.outputs[0]
    def noise(s,v,scale,det=6,rough=.6,dist=0.):
        n=s.n('ShaderNodeTexNoise'); s.l(v,n.inputs['Vector']); n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; return n.outputs[0]
    def vor(s,v,scale,feature='DISTANCE_TO_EDGE'):
        n=s.n('ShaderNodeTexVoronoi',feature=feature); s.l(v,n.inputs['Vector']); n.inputs['Scale'].default_value=scale; return n.outputs[0]
    def ramp(s,x,stops):
        n=s.n('ShaderNodeValToRGB'); s.set(n.inputs[0],x); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if not np.isscalar(c) else (c,c,c,1)
        return n.outputs[0]
    def mixc(s,f,a,b):
        n=s.n('ShaderNodeMix',data_type='RGBA'); s.set(n.inputs[0],f)
        for i,v in ((6,a),(7,b)): s.set(n.inputs[i],v if hasattr(v,'node') else (*v,1))
        return n.outputs[2]
    def attr(s,name): return s.n('ShaderNodeAttribute',attribute_name=name).outputs['Fac']
    def rand(s): return s.n('ShaderNodeObjectInfo').outputs['Random']
    def value(s,name,v): n=s.n('ShaderNodeValue',name=name); n.outputs[0].default_value=v; return n.outputs[0]
    def bump(s,h,dist,strength=1.):
        n=s.n('ShaderNodeBump'); s.l(h,n.inputs['Height']); n.inputs['Distance'].default_value=dist; n.inputs['Strength'].default_value=strength; s.l(n.outputs[0],s.b.inputs['Normal'])
    def disp(s,h,scale,mid=.5):
        n=s.n('ShaderNodeDisplacement'); s.l(h,n.inputs['Height']); n.inputs['Scale'].default_value=scale; n.inputs['Midlevel'].default_value=mid
        s.l(n.outputs[0],s.out.inputs['Displacement']); s.m.displacement_method='BOTH'
    def base(s,c,rough=.8,spec=.3):
        s.set(s.b.inputs['Base Color'],c if hasattr(c,'node') else (*c,1)); s.set(s.b.inputs['Roughness'],rough); s.b.inputs['Specular IOR Level'].default_value=spec
    def emit(s,c,k): s.set(s.b.inputs['Emission Color'],c if hasattr(c,'node') else (*c,1)); s.set(s.b.inputs['Emission Strength'],k)

EMBER=(len(ARG)>0 and ARG[0].startswith('ember'))
CHAR=(len(ARG)>0 and ARG[0].endswith('_char'))

# ---------- match (built along +X from the head, unit = 1 cm times k) ----------
def match_objects(k=1.,length=9.):
    m=N('matchwood'); v=m.coord(); s=m.n('ShaderNodeSeparateXYZ'); m.l(v,s.inputs[0]); X=s.outputs[0]
    g=m.noise(m.coord((.5,9,9)),2.2,8,.62,.4); fine=m.noise(m.coord((1.2,40,40)),2,4,.6)
    wood=m.mixc(m.ramp(g,[(.35,0.),(.65,1.)]),(.50,.29,.125),(.80,.56,.30))
    wood=m.mixc(m.ramp(fine,[(.42,.0),(.62,.55)]),wood,(.36,.19,.075))
    wob=m.math('MULTIPLY',m.math('SUBTRACT',m.noise(v,5,5,.6),.5),.42)
    d=m.math('SUBTRACT',m.math('ADD',X,wob),m.value('front',1.))                # <0 burnt
    toast=m.ramp(m.math('MULTIPLY_ADD',d,1.6) if False else m.math('MULTIPLY',d,1.5),[(0,(.018,.010,.007)),(.22,(.16,.065,.022)),(.6,(.50,.27,.11)),(1,(1,1,1))])
    mu=m.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; m.l(wood,mu.inputs[6]); m.l(toast,mu.inputs[7])
    burnt=m.math('LESS_THAN',d,.03)
    crack=m.math('ADD',m.vor(m.coord((3.0,5,5)),3.3),m.math('MULTIPLY',m.math('SUBTRACT',m.noise(v,22,5,.7),.5),.10)); cr=m.ramp(crack,[(0,0.),(.09,1.)])
    col=m.mixc(burnt,mu.outputs[2],(.0075,.007,.007)); m.base(col,.7,.25)
    glow=m.math('MULTIPLY',m.ramp(m.math('MULTIPLY',m.math('ADD',d,.17),4.),[(0,0.),(.35,.15),(.62,1.),(.8,0.)]),m.ramp(m.noise(v,16,5,.7),[(.44,0.),(.66,1.)]))
    m.emit((1,.17,.02),m.math('MULTIPLY',glow,m.value('glow',0.)))
    h=m.mixc(burnt,m.math('MULTIPLY',m.math('ADD',g,fine),.35),m.math('MULTIPLY',cr,1.0)); m.bump(h,.035*k,.9)
    n=26; xs=np.linspace(-.02,length,180); q=.115     # rounded-square stick
    a=np.arange(n)/n*2*np.pi; sq=(np.abs(np.cos(a))**8+np.abs(np.sin(a))**8)**(-1/8)
    V=np.array([[x,q*sq[j]*np.cos(a[j]),q*sq[j]*np.sin(a[j])] for x in xs for j in range(n)])
    for i,p in enumerate(V): V[i,1:]*=1+.05*noise.noise(Vector((p[0]*1.3,p[1]*6,p[2]*6)))
    i=np.arange(len(xs)-1)[:,None]*n; j=np.arange(n)[None]; F=np.stack([i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j],-1).reshape(-1,4)
    stick=obj(mesh('stick',V,F,m.m)); 
    h=N('matchhead'); v=h.coord(); gr=h.noise(v,28,6,.7); big=h.noise(v,7,4,.6); b=h.value('burn',0.)
    red=h.mixc(h.ramp(gr,[(.35,0.),(.7,1.)]),(.20,.012,.008),(.46,.045,.022))
    dv=h.n('ShaderNodeVectorMath',operation='ADD'); h.l(v,dv.inputs[0]); nn=h.n('ShaderNodeTexNoise'); h.l(v,nn.inputs[0]); nn.inputs['Scale'].default_value=9; sv=h.n('ShaderNodeVectorMath',operation='SCALE'); h.l(nn.outputs[1],sv.inputs[0]); sv.inputs['Scale'].default_value=.16; h.l(sv.outputs[0],dv.inputs[1]); ck=h.vor(dv.outputs[0],10); mask=h.math('GREATER_THAN',b,h.math('MULTIPLY',big,.999))
    h.base(h.mixc(mask,red,h.mixc(h.ramp(gr,[(.45,0.),(.75,1.)]),(.008,.007,.007),(.022,.020,.019))),.75,.3)
    ge=h.math('MULTIPLY',h.math('MULTIPLY',h.ramp(ck,[(0,1.),(.045,.12),(.11,0.)]),h.ramp(h.noise(v,8,4,.6),[(.45,0.),(.68,1.)])),h.value('glow',0.)); h.emit((1,.2,.025),ge)
    hh=h.math('ADD',h.math('MULTIPLY',gr,.5),h.math('MULTIPLY',h.math('MULTIPLY',h.ramp(ck,[(0,0.),(.12,1.)]),mask),.8)); h.bump(hh,.035*k,1.)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=1); hd=bpy.context.object; me=hd.data
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    out=np.empty_like(co)
    for i,p in enumerate(co):
        t=(p[2]+1)/2; r=.178*(1-.18*t)          # bulb, thinner toward the stick
        w=1+.10*noise.fractal(Vector(p)*1.6,1.,2.,3)+.03*noise.noise(Vector(p)*7)
        out[i]=(-.16+.30*(p[2])+.10,p[0]*r*w,p[1]*r*w)
    me.vertices.foreach_set('co',out.ravel()); me.materials.append(h.m); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.update()
    root=bpy.data.objects.new('match',None); C.objects.link(root); root.scale=(k,)*3; stick.parent=root; hd.parent=root
    root.rotation_mode='QUATERNION'
    def state(front,burn,g):
        m.t.nodes['front'].outputs[0].default_value=front; m.t.nodes['glow'].outputs[0].default_value=g
        h.t.nodes['burn'].outputs[0].default_value=burn; h.t.nodes['glow'].outputs[0].default_value=g*.8
    return root,state
def pose(root,p,d):
    root.location=p; root.rotation_quaternion=Vector(d).to_track_quat('X','Z')

def light(name,loc,power,radius,col=(1,.42,.13)):
    l=bpy.data.lights.new(name,'POINT'); l.energy=power; l.shadow_soft_size=radius; l.color=col; o=obj(l,loc); return o
def area(name,loc,tgt,power,size,col):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.size=size; l.color=col; o=obj(l,loc)
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
CAMO=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(CAMO); S.camera=CAMO
def setcam(c,focus=None,fstop=4,unit=1.):
    CAMO.matrix_world=Matrix(((c.r[0],c.u[0],-c.f[0],c.pos[0]),(c.r[1],c.u[1],-c.f[1],c.pos[1]),(c.r[2],c.u[2],-c.f[2],c.pos[2]),(0,0,0,1)))
    d=CAMO.data; d.lens=c.lens; d.sensor_width=36; d.clip_start=.01; d.clip_end=1000
    d.dof.use_dof=focus is not None
    if focus is not None: d.dof.focus_distance=float((np.asarray(focus)-c.pos)@c.f); d.dof.aperture_fstop=fstop
def world(col,k):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=k
def setup(w,h,spp,scale=1.):
    r=S.render; r.engine='CYCLES'; r.resolution_x=int(w*scale); r.resolution_y=int(h*scale); r.resolution_percentage=100
    c=S.cycles; c.samples=spp; c.use_denoising=spp>1; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transparent_max_bounces=8; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
    r.use_persistent_data=True; r.threads_mode='AUTO'
    i=r.image_settings; 
    if hasattr(i,'media_type'): i.media_type='IMAGE'
    i.file_format='OPEN_EXR'; i.color_depth='16'; i.color_mode='RGB'; i.exr_codec='DWAA'
    S.view_settings.view_transform='Raw' if False else 'Standard'
def render(path): S.render.filepath=path; bpy.ops.render.render(write_still=True)

# ================= Shot A =================
if MODE=='A':
    a,b=int(ARG[0]),int(ARG[1]); sc=float(ARG[2]) if len(ARG)>2 else 1; spp=int(ARG[3]) if len(ARG)>3 else 40; step=int(ARG[4]) if len(ARG)>4 else 1
    root,state=match_objects(1.,14.)
    # match box lying on its side: striker faces up
    st=N('striker'); v=st.coord(); g=st.noise(v,26,5,.7); gl=st.vor(v,14,'F1'); sc2=st.noise(st.coord((.25,6,1)),3,5,.7)
    st.base(st.mixc(st.ramp(sc2,[(.5,0.),(.72,.7)]),st.mixc(st.ramp(g,[(.3,0.),(.7,1.)]),(.035,.015,.011),(.115,.050,.034)),(.17,.10,.075)),.6,.45)
    st.bump(st.math('ADD',st.math('MULTIPLY',g,.6),st.ramp(gl,[(0,1.),(.45,0.)])),.035,1.)
    card=N('card'); v=card.coord(); card.base(card.mixc(card.ramp(card.noise(v,30,5,.6),[(.4,0.),(.6,1.)]),(.42,.30,.18),(.50,.37,.23)),.85,.2); card.bump(card.noise(v,40,4,.6),.01,.6)
    lab=N('label'); lab.base((.02,.045,.10),.45,.4); lab.bump(lab.noise(lab.coord(),14,4,.6),.01,.5)
    def box(x0,x1,y0,y1,z0,z1,mat,bev=.05):
        v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        o=obj(mesh('box',v,f,mat,False)); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; return o
    box(-6.2,3.6,-.95,.95,-4,-.03,card,.07); box(-6.1,3.5,-.70,.70,-.1,0.,st.m if False else st.m,.02) if False else None
    for o in list(C.objects):
        if o.name=='box': o.data.materials[0]=card.m
    box(-6.1,3.5,-.72,.72,-.1,.0,st.m,.015); box(-6.15,3.55,-.97,-.93,-3.9,-.12,lab.m,.01)
    tb=N('table'); v=tb.coord((.15,1.,1.)); g=tb.noise(v,1.1,8,.6,.8); tb.base(tb.mixc(tb.ramp(g,[(.35,0.),(.65,1.)]),(.030,.016,.009),(.085,.045,.022)),tb.ramp(g,[(0,.35),(1,.6)]),.4); tb.bump(g,.05,.5)
    obj(mesh('table',[(-60,-20,-4),(60,-20,-4),(60,60,-4),(-60,60,-4)],[(0,1,2,3)],tb.m))
    world((.05,.09,.2),.02)
    area('rim',(-9,9,9),(-.5,0,0),1500,4,(.45,.62,1.)); area('fill',(6,-9,6),(-.5,0,0),40,7,(.6,.7,1.))
    for i in range(16):                          # distant camp lights, soft bokeh
        e=N('bk%d'%i); e.base((0,0,0)); c=(1,.45,.14) if i%3 else (.35,.55,1.); e.emit(c,float(rng.uniform(.5,2.2)))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=float(rng.uniform(.10,.22)),location=(rng.uniform(-24,24),rng.uniform(42,55),rng.uniform(-1,17))); bpy.context.object.data.materials.append(e.m)
    fl=light('flame',(0,0,0),1,.32,(1,.50,.19)); 
    for f in range(-1,L.SHOTS['A']+2):
        p,d=L.match_pose(f); pose(root,p,d); root.keyframe_insert('location',frame=f); root.keyframe_insert('rotation_quaternion',frame=f)
    setup(L.W,L.H,spp,sc); S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
    for f in range(a,b,step):
        path=f'{OUT}/A_{f:04d}.exr'
        if os.path.exists(path): continue
        S.render.use_motion_blur=f<76
        p,d=L.match_pose(f); I,flr,stz=L.flame_A(f); S.frame_set(f)
        state(L.char_A(f) if f>=L.IGN else -.5,float(L.ss(L.IGN-1,L.IGN+14,f)),9*float(L.ss(L.IGN,L.IGN+6,f))*(1+.25*L.flick(f/24,4)))
        up=.12+.85*stz+.15*flr; t=f/24
        fl.location=p+np.array([.10*L.flick(t,2)*stz+.10,-.28,up if f>=L.IGN else .02]); fl.data.energy=max(I,1e-4)*270; fl.data.shadow_soft_size=.30 if f>=L.IGN else .08
        S.camera.data.dof.use_dof=True; setcam(L.cam_A(f),p+d*.35,1.0); CAMO.data.dof.aperture_fstop=.9*1.  # macro
        CAMO.data.dof.aperture_fstop=.12
        render(path); print('done',f,flush=True)
    sys.exit()

# ================= Campsite =================
def bark(name,charred=0.):
    m=N(name); v=m.coord((1,1,.32)); w=m.noise(v,16,7,.62,.6); ed=m.vor(m.coord((1,1,.22)),34); fine=m.noise(m.coord((1,1,.5)),120,5,.65)
    pl=m.ramp(ed,[(0,0.),(.20,1.)]); h=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',pl,w),1.15),m.math('MULTIPLY',fine,.16))
    c=m.mixc(m.ramp(h,[(.15,0.),(.75,1.)]),(.020,.012,.008),(.165,.105,.066)); c=m.mixc(m.math('MULTIPLY',m.ramp(w,[(.5,0.),(.75,1.)]),.45),c,(.24,.19,.145))
    # char where the fire reaches: inside of the cone, measured in world space
    g=m.n('ShaderNodeNewGeometry'); sx=m.n('ShaderNodeSeparateXYZ'); m.l(g.outputs['Position'],sx.inputs[0])
    r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',sx.outputs[0],sx.outputs[0]),m.math('MULTIPLY',sx.outputs[1],sx.outputs[1])))
    lim=m.math('SUBTRACT',.36,m.math('MULTIPLY',sx.outputs[2],.42)); nz=m.math('MULTIPLY',m.math('SUBTRACT',m.noise(g.outputs['Position'],7,5,.6),.5),.30)
    hot=m.ramp(m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',lim,r),5.),m.math('ADD',nz,.12)),[(0,0.),(.35,1.)])
    hot=m.math('MULTIPLY',hot,charred)
    m.base(m.mixc(hot,c,m.mixc(pl,(.004,.004,.004),(.024,.021,.020))),.85,.25)
    ck=m.ramp(ed,[(0,1.),(.085,.12),(.15,0.)])
    e=m.math('MULTIPLY',m.math('MULTIPLY',ck,hot),m.ramp(m.noise(g.outputs['Position'],13,4,.6),[(.53,0.),(.72,1.)])); 
    m.emit(m.ramp(e,[(0,(1,.07,.004)),(1,(1,.33,.06))]),m.math('MULTIPLY',e,9. if EMBER and charred else 0.))
    m.disp(h,.013,.45); return m.m
def endgrain():
    m=N('end'); v=m.coord(); w=m.n('ShaderNodeTexWave',wave_type='RINGS',rings_direction='Z'); m.l(v,w.inputs[0]); w.inputs['Scale'].default_value=38; w.inputs['Distortion'].default_value=2.5
    m.base(m.mixc(w.outputs[1],(.16,.085,.040),(.36,.22,.115)),.8,.2); m.bump(w.outputs[1],.001,.6); return m.m
def log(p,q,r,mat,end,seed,n=110):
    p,q=np.array(p,float),np.array(q,float); ln=np.linalg.norm(q-p); k=max(12,int(ln/r*n/6.3)); zs=np.linspace(0,ln,k)
    a=np.arange(n)/n*2*np.pi; V=[]
    bx=[.35*r*noise.noise(Vector((z*2.2,seed,0))) for z in zs]; by=[.35*r*noise.noise(Vector((z*2.2,seed,9))) for z in zs]
    for i,z in enumerate(zs):
        for t in a: 
            rr=r*(1+.13*noise.noise(Vector((math.cos(t)*1.1,math.sin(t)*1.1+seed,z*5)))-.08*z/ln); V.append((bx[i]+rr*math.cos(t),by[i]+rr*math.sin(t),z))
    i=np.arange(k-1)[:,None]*n; j=np.arange(n)[None]; F=np.stack([i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j],-1).reshape(-1,4)
    o=obj(mesh('log',V,F,mat)); V=np.array(V)
    caps=[]
    for s,zz in ((0,.001),(k-1,-.001)):
        ring=V[s*n:(s+1)*n]*[1,1,1]; c=ring.mean(0); vv=np.concatenate([ring,[c]]); ff=[(x,(x+1)%n,n) if s else ((x+1)%n,x,n) for x in range(n)]; caps.append(obj(mesh('cap',vv,ff,end,False)))
    for x in [o]+caps: x.rotation_mode='QUATERNION'; x.rotation_quaternion=Vector(q-p).to_track_quat('Z','Y'); x.location=p
    return o

BARK=bark('bark'); BARKC=bark('barkc',0. if MODE.startswith('B') else 1.); END=endgrain()
for i,(p,q,r) in enumerate(L.LOGS): log(p,q,r,BARKC,END,i*3.1)

def ground():
    m=N('ground'); v=m.coord(); a=m.noise(v,1.3,6,.6); b=m.noise(v,24,8,.68); c=m.vor(v,45,'F1')
    col=m.mixc(m.ramp(b,[(.35,0.),(.7,1.)]),(.030,.019,.012),(.120,.080,.050)); col=m.mixc(m.ramp(a,[(.5,0.),(.68,.6)]),col,(.045,.050,.022))
    s=m.n('ShaderNodeSeparateXYZ'); m.l(v,s.inputs[0]); r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',s.outputs[0],s.outputs[0]),m.math('MULTIPLY',s.outputs[1],s.outputs[1])))
    ash=m.ramp(m.math('ADD',r,m.math('MULTIPLY',m.math('SUBTRACT',b,.5),.25)),[(.30,1.),(.52,0.)]); col=m.mixc(ash,col,m.mixc(b,(.022,.019,.018),(.085,.078,.072)))
    m.base(col,.95,.15); m.bump(m.math('ADD',b,m.math('MULTIPLY',m.ramp(c,[(0,1.),(.6,0.)]),.4)),.018,.9)
    lava=m.math('MULTIPLY',m.ramp(r,[(.0,1.),(.27,0.)]),m.ramp(m.vor(v,38),[(0,1.),(.11,0.)]))
    m.emit((1,.12,.010),m.math('MULTIPLY',m.math('MULTIPLY',lava,m.ramp(m.noise(v,17,4,.6),[(.42,0.),(.62,1.)])),10. if EMBER and MODE!='B' else 0.)); return m.m
def height(x,y): 
    r=math.hypot(x,y); return .10*min(1,max(0,(r-1.2)/3))*(noise.fractal(Vector((x*.35,y*.35,1.7)),1.,2.,4)+.3)+.012*noise.fractal(Vector((x*3,y*3,4)),1.,2.,3)*(1 if r>.35 else r/.35)
gx=np.sinh(np.linspace(-3.6,3.6,260))*1.7; V=[(x,y,height(x,y)) for y in gx for x in gx]; n=len(gx)
i=np.arange(n-1)[:,None]*n; j=np.arange(n-1)[None]; obj(mesh('ground',V,np.stack([i+j,i+j+1,i+n+j+1,i+n+j],-1).reshape(-1,4),ground()))

# stones
sm=N('stone'); v=sm.coord(); a=sm.noise(v,2.6,8,.62); b=sm.noise(v,22,6,.7); rd=sm.rand()
c=sm.mixc(sm.ramp(a,[(.35,0.),(.65,1.)]),(.075,.070,.066),(.24,.225,.205)); c=sm.mixc(sm.math('MULTIPLY',rd,.5),c,(.15,.115,.085)); c=sm.mixc(sm.ramp(b,[(.55,0.),(.75,.6)]),c,(.05,.047,.045))
sm.base(c,.75,.35); sm.bump(sm.math('ADD',a,sm.math('MULTIPLY',b,.35)),.05,.9)
SM=[]
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); o=bpy.context.object; me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    planes=rng.normal(size=(9,3)); planes/=np.linalg.norm(planes,axis=1)[:,None]; off=rng.uniform(.62,.95,9)
    for pl,of in zip(planes,off):                # chipped flat faces
        d=co@pl-of; co-=np.where(d>0,d,0)[:,None]*pl*.85
    w=np.array([.10*noise.fractal(Vector(p)*1.7+Vector((k*5,0,0)),1.,2.,5) for p in co.tolist()]); co*=(1+w)[:,None]
    me.vertices.foreach_set('co',co.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(sm.m); me.update(); C.objects.unlink(o); SM.append(me)
for i in range(15):
    a=2*np.pi*(i+rng.uniform(-.15,.15))/15; r=rng.uniform(.56,.62); s=rng.uniform(.085,.125)
    obj(SM[i%5],(r*np.cos(a),r*np.sin(a),s*.42),rng.uniform(0,6,3),(s*1.15,s,s*.85))
for i in range(260):
    a,r=rng.uniform(0,6.28),.7+rng.exponential(1.8); x,y=r*np.cos(a),r*np.sin(a); s=rng.uniform(.006,.03); obj(SM[i%5],(x,y,height(x,y)+s*.2),rng.uniform(0,6,3),s)

# tinder nest
tm=N('tinder'); T=tm.attr('tone'); tc=tm.ramp(T,[(0,(.20,.115,.045)),(.5,(.43,.29,.125)),(1,(.60,.45,.22))]); f=tm.noise(tm.coord(),160,4,.6)
if CHAR: tc=tm.mixc(f,(.008,.007,.007),(.045,.038,.034))
tm.base(tc,.75,.3); tm.bump(f,.0006,.6)
parts=[];tone=[]
if MODE.startswith('B') :
    for i in range(2700):
        a=rng.uniform(0,6.28); r=.115*np.sqrt(rng.uniform(0,1)); c=np.array([r*np.cos(a),r*np.sin(a),.008+(.060-.055*(r/.115)**2)*rng.uniform(.1,1)])
        th=rng.uniform(0,6.28); ln=rng.uniform(.05,.16); cv=rng.normal(0,9); t=np.linspace(-.5,.5,14)*ln
        ang=th+cv*t; P=np.stack([np.cumsum(np.cos(ang))*ln/14,np.cumsum(np.sin(ang))*ln/14,-rng.uniform(.5,3.5)*t**2+rng.uniform(-.25,.25)*t+.004*np.sin(t*60+i)],1); P-=P[7]; P+=c; P[:,2]=np.maximum(P[:,2],.002)
        R=rng.uniform(.0003,.0008)*(1-.6*np.linspace(0,1,14)); v,fc=tube(P,R,5); parts.append((v,fc)); tone+= [np.clip(rng.normal(.5,.25),0,1)]*len(v)
    v,fc=join(parts); obj(mesh('nest',v,fc,tm.m,True,{'tone':tone}))
    TW=bark('twig')
    for i in range(16):
        a=rng.uniform(0,6.28); r=rng.uniform(.05,.11); p=np.array([r*np.cos(a)*1.5,r*np.sin(a)*1.5+.03,.008]); q=p+np.array([np.cos(a+2.7+rng.uniform(-.4,.4)),np.sin(a+2.7+rng.uniform(-.4,.4)),rng.uniform(.25,.8)])*rng.uniform(.14,.24); 
        if q[1]<.0 or p[1]<-.03: p[1]+=.11; q[1]+=.11
        log(p,q,rng.uniform(.0035,.0075),TW,END,i,40)
else:                                            # embers and charcoal bed
    cm=N('coal'); v=cm.coord(); ed=cm.vor(v,3.); nn=cm.noise(v,2.2,4,.6); cm.base(cm.mixc(nn,(.008,.008,.008),(.05,.046,.043)),.9,.2); cm.bump(ed,.2,1.)
    e=cm.math('MULTIPLY',cm.ramp(cm.math('ADD',cm.math('MULTIPLY',ed,.8),cm.math('MULTIPLY',nn,.5)),[(.22,1.),(.48,0.)]),cm.ramp(cm.rand(),[(.25,.1),(.8,1.)])); cm.emit(cm.ramp(e,[(0,(1,.06,.003)),(1,(1,.36,.07))]),cm.math('MULTIPLY',e,14. if EMBER else 0.))
    CO=[]
    for me in SM: q=me.copy(); q.materials.clear(); q.materials.append(cm.m); CO.append(q)
    for i in range(420):
        r=.29*np.sqrt(rng.uniform(0,1)); a=rng.uniform(0,6.28); s=rng.uniform(.010,.026); obj(CO[i%5],(r*np.cos(a),r*np.sin(a),.012+.05*(1-r/.29)*rng.uniform(0,1.)),rng.uniform(0,6,3),(s*1.5,s,s*.9))

# scatter: pine needles, leaves, grass
nm=N('needle'); nm.base(nm.ramp(nm.attr('tone'),[(0,(.10,.045,.018)),(1,(.30,.17,.07))]),.7,.3)
parts=[];tone=[]
for i in range(16000 if MODE!='D' else 9000):
    a=rng.uniform(0,6.28); r=.40+rng.exponential(.9 if MODE!='D' else 1.8); x,y=r*np.cos(a),r*np.sin(a); th=rng.uniform(0,6.28); ln=rng.uniform(.02,.05); z=height(x,y)+.003
    d=np.array([np.cos(th),np.sin(th),rng.uniform(-.1,.3)])*ln/2; v,fc=tube([np.array([x,y,z])-d*[1,1,0],np.array([x,y,z+.002]),np.array([x,y,z])+d],.0008 if MODE!='D' else .0014,3); parts.append((v,fc)); tone+=[rng.uniform()]*len(v)
v,fc=join(parts); obj(mesh('needles',v,fc,nm.m,True,{'tone':tone}))
gm=N('grass'); gm.base(gm.ramp(gm.attr('tone'),[(0,(.030,.050,.014)),(.6,(.10,.11,.035)),(1,(.28,.22,.09))]),.6,.3); gm.b.inputs['Subsurface Weight'].default_value=0
GR=[]
for k in range(6):
    V=[];F=[];tn=[]
    for b in range(38):
        a=rng.uniform(0,6.28); r=rng.uniform(0,.06); h=rng.uniform(.06,.24); ln=rng.uniform(.2,.9)*h; w=rng.uniform(.0014,.003); th=rng.uniform(0,6.28); o=len(V); tt=rng.uniform()
        for s in range(6):
            t=s/5; cx=r*np.cos(a)+ln*t*t*np.cos(th); cy=r*np.sin(a)+ln*t*t*np.sin(th); z=h*t*(1-.25*t*ln/h); ww=w*(1-t*.95)
            V+=[(cx-ww*np.sin(th),cy+ww*np.cos(th),z),(cx+ww*np.sin(th),cy-ww*np.cos(th),z)]; tn+=[tt*.7+.3*t]*2
        F+=[(o+2*s,o+2*s+1,o+2*s+3,o+2*s+2) for s in range(5)]
    GR.append(mesh('grass%d'%k,V,F,gm.m,True,{'tone':tn}))
for i in range(2600 if MODE=='D' else 700):
    a=rng.uniform(0,6.28); r=1.0+abs(rng.normal(0,4.5)); x,y=r*np.cos(a),r*np.sin(a)
    if noise.noise(Vector((x*.9,y*.9,3)))<-.05: continue
    if MODE=='C' and y<-1.0: continue
    obj(GR[i%6],(x,y,height(x,y)-.005),(rng.normal(0,.12),rng.normal(0,.12),rng.uniform(0,6.28)),rng.uniform(.7,1.5))

if MODE in 'CD':
    # seat logs
    log((-2.05,-.35,.17),(-1.35,1.15,.17),.17,BARK,END,41,300); log((1.55,.75,.16),(2.35,-.55,.16),.16,BARK,END,47,300)
    # tent
    cv=N('canvas'); v=cv.coord(); w1=cv.n('ShaderNodeTexWave'); cv.l(v,w1.inputs[0]); w1.inputs['Scale'].default_value=90; nz=cv.noise(v,2.5,6,.6); cv.base(cv.mixc(nz,(.30,.215,.115),(.46,.35,.205)),.85,.2)
    cv.bump(cv.math('ADD',nz,cv.math('MULTIPLY',w1.outputs[1],.05)),.05,.6)
    def cloth(A,B,Cc,D,sag,n=50):
        A,B,Cc,D=[np.array(x,float) for x in(A,B,Cc,D)]; u=np.linspace(0,1,n); V=[]
        nrm=np.cross(B-A,D-A); nrm/=np.linalg.norm(nrm)
        for s in u:
            for t in u:
                p=(1-s)*((1-t)*A+t*B)+s*((1-t)*D+t*Cc); k=math.sin(math.pi*s)*math.sin(math.pi*t)**.6
                V.append(p-nrm*(sag*k+.02*noise.noise(Vector((s*7,t*4,sag*9)))*math.sin(math.pi*s)))
        i=np.arange(n-1)[:,None]*n; j=np.arange(n-1)[None]; o=obj(mesh('cloth',V,np.stack([i+j,i+j+1,i+n+j+1,i+n+j],-1).reshape(-1,4),cv.m)); return o
    R=Matrix.Translation((-2.25,3.1,.03))@Matrix.Rotation(.42,4,'Z'); h=1.55; wd=1.05; ln=2.3
    os_=[cloth((-wd,0,0),(-wd,ln,0),(0,ln,h),(0,0,h),.07),cloth((wd,ln,0),(wd,0,0),(0,0,h),(0,ln,h),.07),cloth((-wd,0,0),(-.55,-.10,0),(-.02,0,h*.98),(0,0,h),.03),cloth((.55,-.10,0),(wd,0,0),(0,0,h),(.02,0,h*.98),.03),cloth((-wd,ln,0),(wd,ln,0),(0.02,ln,h),(0,ln,h),0.)]
    pm=N('pole'); pm.base((.18,.10,.05),.6); v,fc=tube([(0,-.03,0),(0,-.03,h+.10)],.018,10); os_.append(obj(mesh('pole',v,fc,pm.m)))
    rm=N('rope'); rm.base((.45,.38,.26),.9); v,fc=join([tube([(0,-.03,h+.05),(0,-1.3,0)],.004,5),tube([(-wd*.5,.05,h*.5),(-wd-.75,-.25,0)],.004,5),tube([(wd*.5,.05,h*.5),(wd+.75,-.25,0)],.004,5)]); os_.append(obj(mesh('rope',v,fc,rm.m)))
    for o in os_: o.matrix_world=R
    # pines: whorls of drooping branches carrying flat needle sprays
    pn=N('pine'); pn.base(pn.ramp(pn.attr('tone'),[(0,(.010,.020,.010)),(1,(.045,.075,.030))]),.65,.25)
    PT=[]
    for k in range(4):
        H=rng.uniform(8,12); V=[];F=[];tn=[]; z=H*.10
        def quad(p,d,sd,l,w,t):
            o=len(V); V.extend([p-sd*w,p+sd*w,p+d*l+sd*w*.15,p+d*l-sd*w*.15]); F.append((o,o+1,o+2,o+3)); tn.extend([t]*4)
        while z<H:
            fr=1-z/H; bl=(.25+.21*H*fr**.85)*1.12; nb=int(6+5*fr); a0=rng.uniform(0,6.28)
            for b in range(nb):
                a=a0+6.283*b/nb+rng.uniform(-.25,.25); L_=bl*rng.uniform(.7,1.1); d=np.array([np.cos(a),np.sin(a),0]); sd=np.array([-np.sin(a),np.cos(a),0]); m=int(8+L_*17)
                for s in range(m):
                    t=(s+.5)/m; p=np.array([0,0,z])+d*L_*t+np.array([0,0,-.30*L_*t+.16*L_*t*t]); tl=.13+.34*L_*.42*(1-t)
                    for sg in(-1,1):
                        dd=d*rng.uniform(.5,.9)+sd*sg*rng.uniform(.6,1.)+np.array([0,0,rng.uniform(-.45,-.02)]); dd/=np.linalg.norm(dd); u=np.cross(dd,[0,0,1]); u=u/np.linalg.norm(u)+np.array([0,0,rng.uniform(-.7,.7)]); quad(p,dd,u,tl*rng.uniform(.7,1.2),.013+.012*rng.uniform(),np.clip(t*.7+rng.uniform(0,.3),0,1))
            z+=.13+.20*fr
        v2,f2=tube([(0,0,0),(0,0,H*.5),(0,0,H)],[.015*H,.009*H,.01],10); o=len(V); V=np.concatenate([np.array(V),v2]); F=np.concatenate([np.array(F),f2+o]); tn+=[0.]*len(v2)
        PT.append(mesh('pine%d'%k,V,F,pn.m,False,{'tone':tn}))
    pts=[]
    for i in range(900):
        x=rng.uniform(-34,34); y=rng.uniform(5.5,46); 
        if abs(x)<3.2+.05*y*0 and y<13: continue
        if abs(x-1.5)<.10*y+1.0: continue          # gap that shows the sky
        if any((x-a)**2+(y-b)**2<(1.7+.02*y)**2 for a,b in pts): continue
        pts.append((x,y)); obj(PT[len(pts)%4],(x,y,height(x,y)-.1),(0,0,rng.uniform(0,6.28)),rng.uniform(.62,1.15)*(1 if y<20 else 1.15))
        if len(pts)>120: break
    # distant ridge
    rg=N('ridge'); rg.base((.02,.03,.04),1.,0.); xs=np.linspace(-160,160,300); V=[];F=[]
    for i,x in enumerate(xs): hh=13+9*noise.fractal(Vector((x*.018,3.3,0)),1.,2.,6)+.8*noise.noise(Vector((x*1.1,0,0))); V+=[(x,150,-5),(x,150,hh)]
    obj(mesh('ridge',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(299)],rg.m,False))

# ---------- lights and render ----------
base=MODE[0]
if MODE=='Bm':
    a,b=int(ARG[0]),int(ARG[1]); sc=float(ARG[2]) if len(ARG)>2 else 1; spp=int(ARG[3]) if len(ARG)>3 else 32
    root,state=match_objects(.0125,13.); world((.05,.09,.2),.0); fl=light('m',(0,0,0),1.,.010,(1,.50,.19)); setup(L.PW,L.PH,spp,sc)
    setcam(L.CAMB0.plate(),L.IGNP,1.6); state(1.7,1.,10.); fl.data.energy=1.
    for f in range(a,b):
        path=f'{OUT}/Bm_{f:04d}.exr'
        if os.path.exists(path): continue
        p,d=L.match_B(f); pose(root,p,d); fl.location=p+np.array([0,-.006,.032]); render(path); print('done',f,flush=True)
    sys.exit()
P=ARG[0].replace('_char',''); sc=float(ARG[1]) if len(ARG)>1 else 1; spp=int(ARG[2]) if len(ARG)>2 else 128
if MODE=='B':
    root,state=match_objects(.0125,13.); p,d=L.match_B(L.TOUCH); pose(root,p,d); state(1.7,1.,10. if EMBER or P=='match' else 0.)
cam={'B':L.CAMB0,'C':L.CAMC0,'D':L.CAMD0}[MODE]; pc=cam.plate(); setup(L.PW,L.PH,spp,sc)
foc=dict(B=(L.IGNP,1.6),C=((0,-.1,.3),1.8),D=((0,0,.4),2.8))[MODE]
world((.05,.09,.2),0.)
if P=='depth':
    setcam(pc); S.cycles.samples=1; S.cycles.use_denoising=False; S.cycles.pixel_filter_type='BOX'; S.cycles.filter_width=.01; S.view_layers[0].use_pass_z=True
    i=S.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.color_depth='32'; i.exr_codec='ZIP'
else:
    setcam(pc,*foc)
    if P=='moon':
        world((.10,.17,.36),.10); l=bpy.data.lights.new('moon','SUN'); l.energy=.55; l.angle=.02; l.color=(.55,.70,1.); o=obj(l); o.rotation_euler=Vector((-.55,-.62,-.62)).to_track_quat('-Z','Y').to_euler()
    elif P!='ember':
        for n,p,r in L.LIGHTS[MODE]:
            if n==P: light(n,p if n!='match' else p+np.array([0,-.006,-.003]),1. if MODE=='B' else 40.,r,(1,.50,.19) if n=='match' else (1,.40,.115))
render(f'{OUT}/{MODE}_{ARG[0]}.exr'); print('ok')
