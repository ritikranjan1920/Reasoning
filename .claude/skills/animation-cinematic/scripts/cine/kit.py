"""Blender helpers for set.py: geometry, materials, scatter, lights. Everything is procedural."""
import bpy, math
import numpy as np
from mathutils import Vector, noise as mnoise
PASS = 'beauty'                 # set by render.py; emissive materials only light up in the 'ember' pass (or animated frames)
rng = np.random.default_rng(5)

# ---------- geometry ----------
def mesh(name, v, f, mat=None, smooth=True, attrs={}):
    m=bpy.data.meshes.new(name);v=np.asarray(v,np.float32);f=np.asarray(f,np.int32);m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel());k=f.shape[1]
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32));m.update(calc_edges=True);m.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    for n,a in attrs.items():m.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,np.float32))
    if mat:m.materials.append(getattr(mat,'m',mat))
    return m
def obj(m, loc=(0,0,0), rot=(0,0,0), scale=1):
    """Place a mesh. Reusing one mesh for many objects is instancing: cheap."""
    o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(scale,)*3 if np.isscalar(scale) else scale;return o
def tube(P, R, n=6):
    P=np.asarray(P,float);k=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;up=np.where(np.abs(T[:,2:])>.9,[[1,0,0]],[[0,0,1]]);A=np.cross(T,up);A/=np.linalg.norm(A,axis=1)[:,None];B=np.cross(T,A)
    a=np.arange(n)/n*2*np.pi;R=np.broadcast_to(R,(k,));V=P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*A[:,None]+np.sin(a)[None,:,None]*B[:,None]);return V.reshape(-1,3),_quads(k,n)
def _quads(k, n):
    i=np.arange(k-1)[:,None]*n;j=np.arange(n)[None];return np.stack([i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j],-1).reshape(-1,4)
def join(parts):
    V,F,o=[],[],0
    for v,f in parts:V.append(v);F.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(F)
def lathe(profile, n=96, wobble=0., seed=0.):
    """Spin (radius, z) points around z: candles, cups, bottles, bowls. End at a tiny radius to close it."""
    p=np.asarray(profile,float);a=np.arange(n)/n*2*np.pi;V=[]
    for r,z in p:
        for t in a:w=1+wobble*mnoise.noise(Vector((math.cos(t)*1.3,math.sin(t)*1.3+seed,z*2.)));V.append((r*w*math.cos(t),r*w*math.sin(t),z))
    return np.array(V),_quads(len(p),n)
def box(x0, x1, y0, y1, z0, z1, mat, bevel=0.):
    o=obj(mesh('box',[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,False))
    if bevel:m=o.modifiers.new('b','BEVEL');m.width=bevel;m.segments=3
    return o
def log(p, q, r, mat, end, seed=0., n=110):
    """Gnarled log between two points with cut ends."""
    p,q=np.array(p,float),np.array(q,float);ln=np.linalg.norm(q-p);k=max(12,int(ln/r*n/6.3));zs=np.linspace(0,ln,k);V=[]
    for z in zs:
        bx,by=.35*r*mnoise.noise(Vector((z*.08/r,seed,0))),.35*r*mnoise.noise(Vector((z*.08/r,seed,9)))
        for t in np.arange(n)/n*2*np.pi:rr=r*(1+.13*mnoise.noise(Vector((math.cos(t)*1.1,math.sin(t)*1.1+seed,z*.18/r)))-.08*z/ln);V.append((bx+rr*math.cos(t),by+rr*math.sin(t),z))
    os_=[obj(mesh('log',V,_quads(k,n),mat))];V=np.array(V)
    for s in (0,k-1):ring=V[s*n:(s+1)*n];os_.append(obj(mesh('cap',np.concatenate([ring,[ring.mean(0)]]),[(x,(x+1)%n,n) if s else ((x+1)%n,x,n) for x in range(n)],end,False)))
    for o in os_:o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(q-p).to_track_quat('Z','Y');o.location=p
    return os_[0]
def rocks(mat, variants=5, detail=6):
    """Chipped stones of radius ~1: a list of meshes to instance."""
    out=[]
    for k in range(variants):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail,radius=1);o=bpy.context.object;me=o.data;co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);pl=rng.normal(size=(9,3));pl/=np.linalg.norm(pl,axis=1)[:,None]
        for a,b in zip(pl,rng.uniform(.62,.95,9)):d=co@a-b;co-=np.where(d>0,d,0)[:,None]*a*.85
        co*=(1+np.array([.10*mnoise.fractal(Vector(p)*1.7+Vector((k*5,0,0)),1.,2.,5) for p in co.tolist()]))[:,None];me.vertices.foreach_set('co',co.astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.materials.append(getattr(mat,'m',mat));me.update();bpy.context.scene.collection.objects.unlink(o);out.append(me)
    return out
def grass(mat, variants=6, height=(.06,.24)):
    """Grass tufts to instance; the material can read the 'tone' attribute."""
    out=[]
    for k in range(variants):
        V,F,tn=[],[],[]
        for b in range(38):
            a,r,h,th,o,tt=rng.uniform(0,6.28),rng.uniform(0,.06),rng.uniform(*height),rng.uniform(0,6.28),len(V),rng.uniform();ln=rng.uniform(.2,.9)*h;w=rng.uniform(.0014,.003)
            for s in range(6):
                t=s/5;cx,cy,z,ww=r*np.cos(a)+ln*t*t*np.cos(th),r*np.sin(a)+ln*t*t*np.sin(th),h*t*(1-.25*t*ln/h),w*(1-t*.95);V+=[(cx-ww*np.sin(th),cy+ww*np.cos(th),z),(cx+ww*np.sin(th),cy-ww*np.cos(th),z)];tn+=[tt*.7+.3*t]*2
            F+=[(o+2*s,o+2*s+1,o+2*s+3,o+2*s+2) for s in range(5)]
        out.append(mesh('grass%d'%k,V,F,mat,True,{'tone':tn}))
    return out
def pines(mat, variants=4, height=(8,12)):
    """Pine trees to instance."""
    out=[]
    for k in range(variants):
        H=rng.uniform(*height);V,F,tn,z=[],[],[],H*.10
        while z<H:
            fr=1-z/H;bl=(.25+.21*H*fr**.85)*1.12;nb=int(6+5*fr);a0=rng.uniform(0,6.28)
            for b in range(nb):
                a=a0+6.283*b/nb+rng.uniform(-.25,.25);L=bl*rng.uniform(.7,1.1);d=np.array([np.cos(a),np.sin(a),0]);sd=np.array([-np.sin(a),np.cos(a),0]);m=int(8+L*17)
                for s in range(m):
                    t=(s+.5)/m;p=np.array([0,0,z])+d*L*t+np.array([0,0,-.30*L*t+.16*L*t*t]);tl=.13+.34*L*.42*(1-t)
                    for sg in(-1,1):
                        dd=d*rng.uniform(.5,.9)+sd*sg*rng.uniform(.6,1.)+np.array([0,0,rng.uniform(-.45,-.02)]);dd/=np.linalg.norm(dd);u=np.cross(dd,[0,0,1]);u=u/np.linalg.norm(u)+np.array([0,0,rng.uniform(-.7,.7)]);l=tl*rng.uniform(.7,1.2);w=.013+.012*rng.uniform();o=len(V)
                        V.extend([p-u*w,p+u*w,p+dd*l+u*w*.15,p+dd*l-u*w*.15]);F.append((o,o+1,o+2,o+3));tn.extend([np.clip(t*.7+rng.uniform(0,.3),0,1)]*4)
            z+=.13+.20*fr
        v2,f2=tube([(0,0,0),(0,0,H*.5),(0,0,H)],[.015*H,.009*H,.01],10);o=len(V);out.append(mesh('pine%d'%k,np.concatenate([np.array(V),v2]),np.concatenate([np.array(F),f2+o]),mat,False,{'tone':tn+[0.]*len(v2)}))
    return out
def terrain(height, mat, size=60., n=260):
    """Ground dense near the origin. height(x, y) -> z."""
    g=np.sinh(np.linspace(-3.6,3.6,n))*size/18.3;i=np.arange(n-1)[:,None]*n;j=np.arange(n-1)[None];return obj(mesh('ground',[(x,y,height(x,y)) for y in g for x in g],np.stack([i+j,i+j+1,i+n+j+1,i+n+j],-1).reshape(-1,4),mat))
def fractal(x, y, z=0., octaves=4): return mnoise.fractal(Vector((x,y,z)),1.,2.,octaves)

# ---------- materials ----------
class Mat:
    """Small node-graph builder around a Principled BSDF. Methods return sockets that feed other methods."""
    def __init__(s, name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial');s.b=s.n('ShaderNodeBsdfPrincipled');s.l(s.b.outputs[0],s.out.inputs[0])
    def n(s, k, **p):
        n=s.t.nodes.new(k)
        for a,v in p.items():setattr(n,a,v)
        return n
    def l(s, a, b): s.t.links.new(a,b)
    def set(s, i, v):
        if hasattr(v,'node'):s.l(v,i)
        else:i.default_value=v
    def math(s, op, a, b=0.):
        n=s.n('ShaderNodeMath',operation=op);s.set(n.inputs[0],a);s.set(n.inputs[1],b);return n.outputs[0]
    def coord(s, scale=(1,1,1), kind='Object'):
        c,m=s.n('ShaderNodeTexCoord'),s.n('ShaderNodeMapping');m.inputs['Scale'].default_value=scale;s.l(c.outputs[kind],m.inputs[0]);return m.outputs[0]
    def world(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def xyz(s, v): n=s.n('ShaderNodeSeparateXYZ');s.l(v,n.inputs[0]);return n.outputs
    def noise(s, v, scale, detail=6, rough=.6, dist=0.):
        n=s.n('ShaderNodeTexNoise');s.l(v,n.inputs['Vector'])
        for k,x in(('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)):n.inputs[k].default_value=x
        return n.outputs[0]
    def cells(s, v, scale, feature='DISTANCE_TO_EDGE'): n=s.n('ShaderNodeTexVoronoi',feature=feature);s.l(v,n.inputs['Vector']);n.inputs['Scale'].default_value=scale;return n.outputs[0]
    def ramp(s, x, stops):
        """stops: [(position, grey or (r,g,b)), ...]"""
        n=s.n('ShaderNodeValToRGB');s.set(n.inputs[0],x);e=n.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(c,c,c,1) if np.isscalar(c) else (*c,1)
        return n.outputs[0]
    def blend(s, f, a, b):
        n=s.n('ShaderNodeMix',data_type='RGBA');s.set(n.inputs[0],f)
        for i,v in((6,a),(7,b)):s.set(n.inputs[i],v if hasattr(v,'node') else (*v,1))
        return n.outputs[2]
    def attr(s, name): return s.n('ShaderNodeAttribute',attribute_name=name).outputs['Fac']
    def random(s): return s.n('ShaderNodeObjectInfo').outputs['Random']
    def value(s, name, v): """A number set.py's animate() can change: mat.m.node_tree.nodes[name].outputs[0].default_value""";n=s.n('ShaderNodeValue',name=name);n.outputs[0].default_value=v;return n.outputs[0]
    def bump(s, h, dist, strength=1.): n=s.n('ShaderNodeBump');s.l(h,n.inputs['Height']);n.inputs['Distance'].default_value=dist;n.inputs['Strength'].default_value=strength;s.l(n.outputs[0],s.b.inputs['Normal'])
    def displace(s, h, scale, mid=.5): n=s.n('ShaderNodeDisplacement');s.l(h,n.inputs['Height']);n.inputs['Scale'].default_value=scale;n.inputs['Midlevel'].default_value=mid;s.l(n.outputs[0],s.out.inputs['Displacement']);s.m.displacement_method='BOTH'
    def base(s, color, rough=.8, spec=.3, metal=0.):
        s.set(s.b.inputs['Base Color'],color if hasattr(color,'node') else (*color,1));s.set(s.b.inputs['Roughness'],rough);s.b.inputs['Specular IOR Level'].default_value=spec;s.b.inputs['Metallic'].default_value=metal;return s
    def translucent(s, weight, radius, scale): s.b.inputs['Subsurface Weight'].default_value=weight;s.b.inputs['Subsurface Radius'].default_value=radius;s.b.inputs['Subsurface Scale'].default_value=scale;return s
    def emit(s, color, strength, always=False):
        """Glowing parts. Off in light passes so ember brightness stays adjustable in comp."""
        s.set(s.b.inputs['Emission Color'],color if hasattr(color,'node') else (*color,1));s.set(s.b.inputs['Emission Strength'],strength if always or PASS in('ember','beauty') else 0.);return s
def _k(size): return 1./size
def wood(name='wood', size=1., dark=(.030,.016,.009), light=(.085,.045,.022), rough=(.35,.6), axis=0):
    """Planed wood, grain along axis. size = rough width of the visible area in scene units."""
    m=Mat(name);s=[1.,1.,1.];s[axis]=.15;g=m.noise(m.coord(tuple(x*_k(size)*4 for x in s)),1.6,8,.6,.8);m.base(m.blend(m.ramp(g,[(.35,0.),(.65,1.)]),dark,light),m.ramp(g,[(0,rough[0]),(1,rough[1])]),.4);m.bump(g,.012*size,.5);return m
def bark(name='bark', size=.08, char=None):
    """Displaced bark; use on log() meshes. size = log diameter. char = (inner radius, outer radius): burnt near the z axis, with embers."""
    m=Mat(name);k=.08/size;v=m.coord((k,k,.32*k));w=m.noise(v,16,7,.62,.6);ed=m.cells(m.coord((k,k,.22*k)),34);pl=m.ramp(ed,[(0,0.),(.20,1.)]);h=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',pl,w),1.15),m.math('MULTIPLY',m.noise(m.coord((k,k,.5*k)),120,5,.65),.16))
    c=m.blend(m.ramp(h,[(.15,0.),(.75,1.)]),(.020,.012,.008),(.165,.105,.066))
    if char:
        p=m.world();x=m.xyz(p);r=m.math('SQRT',m.math('ADD',m.math('MULTIPLY',x[0],x[0]),m.math('MULTIPLY',x[1],x[1])));r=m.math('ADD',r,m.math('MULTIPLY',m.math('SUBTRACT',m.noise(p,7*k,5),.5),.6*(char[1]-char[0])))
        hot=m.math('SUBTRACT',1.,m.ramp(m.math('DIVIDE',r,2*char[1]),[(char[0]/char[1]/2,0.),(.5,1.)]));c=m.blend(hot,c,m.blend(pl,(.004,.004,.004),(.024,.021,.020)));e=m.math('MULTIPLY',m.math('MULTIPLY',m.ramp(ed,[(0,1.),(.085,.12),(.15,0.)]),hot),m.ramp(m.noise(p,13*k,4),[(.53,0.),(.72,1.)]))
        m.emit(m.ramp(e,[(0,(1,.07,.004)),(1,(1,.33,.06))]),m.math('MULTIPLY',e,9.) if PASS in('ember','beauty') else 0.)
    m.base(c,.85,.25);m.displace(h,.16*size,.45);return m
def cut_wood(name='cut', size=.08): m=Mat(name);w=m.n('ShaderNodeTexWave',wave_type='RINGS',rings_direction='Z');m.l(m.coord(),w.inputs[0]);w.inputs['Scale'].default_value=3./size;w.inputs['Distortion'].default_value=2.5;m.base(m.blend(w.outputs[1],(.16,.085,.040),(.36,.22,.115)),.8,.2);m.bump(w.outputs[1],.012*size,.6);return m
def stone(name='stone', size=1.):
    m=Mat(name);k=_k(size);v=m.coord((k,k,k));a,b=m.noise(v,2.6,8,.62),m.noise(v,22,6,.7);c=m.blend(m.ramp(a,[(.35,0.),(.65,1.)]),(.075,.070,.066),(.24,.225,.205));c=m.blend(m.math('MULTIPLY',m.random(),.5),c,(.15,.115,.085));m.base(m.blend(m.ramp(b,[(.55,0.),(.75,.6)]),c,(.05,.047,.045)),.75,.35);m.bump(m.math('ADD',a,m.math('MULTIPLY',b,.35)),.05*size,.9);return m
def soil(name='soil', size=1.):
    m=Mat(name);k=_k(size);v=m.coord((k,k,k));b=m.noise(v,24,8,.68);m.base(m.blend(m.ramp(b,[(.35,0.),(.7,1.)]),(.030,.019,.012),(.120,.080,.050)),.95,.15);m.bump(b,.018*size,.9);return m
def cloth(name='cloth', size=1., a=(.30,.215,.115), b=(.46,.35,.205)):
    m=Mat(name);k=_k(size);v=m.coord((k,k,k));n=m.noise(v,2.5);m.base(m.blend(n,a,b),.85,.2);m.bump(n,.03*size,.6);return m
def wax(name='wax', size=.03, color=(.78,.66,.47)):
    """Candle wax: light bleeds through the top."""
    m=Mat(name);k=_k(size);n=m.noise(m.coord((k,k,.5*k)),1.4,5,.55);m.base(m.blend(n,tuple(c*.9 for c in color),color),.42,.45).translucent(.9,(1.,.45,.18),.35*size);m.bump(n,.05*size,.5);return m
def toned(name, stops, rough=.65):
    """Colour from a mesh's 'tone' attribute (grass, pines, straw)."""
    m=Mat(name);m.base(m.ramp(m.attr('tone'),stops),rough,.3);return m
GRASS=[(0,(.030,.050,.014)),(.6,(.10,.11,.035)),(1,(.28,.22,.09))];PINE=[(0,(.010,.020,.010)),(1,(.045,.075,.030))];STRAW=[(0,(.20,.115,.045)),(.5,(.43,.29,.125)),(1,(.60,.45,.22))]

# ---------- lights ----------
def point(name, pos, watts, radius, color):
    l=bpy.data.lights.new(name,'POINT');l.energy=watts;l.shadow_soft_size=radius;l.color=color;return obj(l,pos)
def area(name, pos, target, watts, size, color):
    l=bpy.data.lights.new(name,'AREA');l.energy=watts;l.size=size;l.color=color;o=obj(l,pos);o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler();return o
def moon(direction=(-.55,-.62,-.62), strength=.55, color=(.55,.70,1.), sky=(.10,.17,.36), sky_strength=.10):
    l=bpy.data.lights.new('moon','SUN');l.energy=strength;l.angle=.02;l.color=color;obj(l).rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler();world(sky,sky_strength)
def world(color, strength):
    s=bpy.context.scene;w=s.world or bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes.get('Background')
    if b is None:b=w.node_tree.nodes.new('ShaderNodeBackground');o=w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(b.outputs[0],o.inputs[0])
    b.inputs[0].default_value=(*color,1);b.inputs[1].default_value=strength
