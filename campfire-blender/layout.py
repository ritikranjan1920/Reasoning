"""Shared timing, cameras and placement. Used by Blender (scene.py), the simulator and the compositor.
Shot A works in centimetres (macro), shots B-D in metres."""
import numpy as np
FPS=24; W,H=1920,804; MARGIN=1.10            # plates carry 10% margin for camera moves
PW,PH=int(W*MARGIN)//2*2,int(H*MARGIN)//2*2
SHOTS=dict(A=132,B=104,C=72,D=168)           # frames: strike+flame, tinder, blaze, reveal

def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def flick(t,seed=0,rate=1.):
    """Smooth layered flicker around 0, roughly -1..1."""
    s=0
    for i,(f,a) in enumerate([(1.3,.35),(2.9,.3),(5.3,.22),(8.7,.13)]):
        s+=a*np.sin(2*np.pi*f*rate*t+seed*7.1+i*2.3+1.7*np.sin(t*f*.9*rate+seed+i))
    return s

class Cam:
    def __init__(s,pos,tgt,lens,w=W,h=H,sensor=36.):
        s.pos=np.array(pos,float); s.tgt=np.array(tgt,float); s.lens=lens; s.w=w; s.h=h
        f=s.tgt-s.pos; s.f=f/np.linalg.norm(f)
        r=np.cross(s.f,[0,0,1]); s.r=r/np.linalg.norm(r); s.u=np.cross(s.r,s.f)
        s.fpx=lens/sensor*w
    def project(s,p):
        d=np.asarray(p,float)-s.pos; z=d@s.f; zz=np.maximum(z,1e-6)
        return s.w/2+s.fpx*(d@s.r)/zz, s.h/2-s.fpx*(d@s.u)/zz, z
    def plate(s):                              # same focal length in pixels, wider canvas
        return Cam(s.pos,s.tgt,s.lens/MARGIN,PW,PH)

# ---------- Shot A: strike (cm) ----------
STRIKE0,STRIKE1,IGN=20,33,29                 # drag start/end, ignition frame
def match_pose(f):
    """Head position and stick direction (head -> hand) at frame f."""
    x=-2.3+2.9*np.clip((f-STRIKE0)/(STRIKE1-STRIKE0),0,1)**1.6
    z=.17+.5*(1-ss(4,17,f))
    ang=np.radians(24)
    lift=ss(33,74,f)
    p=mix([x,0,z],[-.75,-.1,1.75],lift)
    p[0]+=.35*np.sin(np.pi*ss(33,60,f))
    ang=ang*(1-lift)+np.radians(-9)*lift
    p[2]+=.018*np.sin(f*.11)*lift; ang+=.006*np.sin(f*.083)*lift
    return p,np.array([np.cos(ang),.10,np.sin(ang)])/np.linalg.norm([np.cos(ang),.10,np.sin(ang)])
def flame_A(f):
    """(light intensity, flare amount, steady flame size)"""
    if f<IGN: 
        k=.10*ss(STRIKE0+1,STRIKE0+4,f)*(1+.6*np.sin(f*2.9)); return k,0.,0.
    fl=ss(IGN,IGN+4,f)*(1-ss(IGN+8,IGN+34,f)); st=ss(IGN+6,IGN+34,f)
    t=f/FPS; return (3.2*fl+st)*(1+.10*flick(t,1,.7)),fl,st
def char_A(f): return .12+.40*ss(IGN+4,IGN+40,f)+.62*np.clip((f-IGN-20)/90,0,1)   # cm along the stick
def cam_A(f):
    t=ss(24,80,f); d=f/132
    return Cam(mix([-.7,-8.6,1.5],[-.1,-8.4,2.4],t)+np.array([0,.9*d,0]),mix([-.75,0,.55],[-.05,0,2.50],t),62-21*t)

# ---------- Campsite (m) ----------
TOUCH=30
IGNP=np.array([.012,-.052,.071])             # where the match meets the tinder
def match_B(f):
    k=ss(0,TOUCH,f); d=np.array([.62,-.18,.62]); d/=np.linalg.norm(d)
    return IGNP+np.array([.05,-.01,.13])*(1-k)+np.array([0,0,.0015*np.sin(f*.17)])*(1-k),d
def cam_B(f):
    d=f/SHOTS['B']; return Cam([.05-.03*d,-.50+.055*d,.17-.01*d],[.012,0,.082+.012*d],58)
CAMB0=cam_B(52)
def cam_C(f):
    d=ss(-20,95,f); return Cam([-.50+.14*d,-1.75+.10*d,.30+.05*d],[0,0,.40+.04*d],42)
CAMC0=cam_C(36)
def cam_D(f):
    d=ss(-25,195,f); return Cam([.70-.35*d,-3.75-.75*d,.80+.35*d],[.10,0,.72+.25*d],30)
CAMD0=cam_D(84); CAMD0=Cam(CAMD0.pos,CAMD0.tgt+[0,0,.08],CAMD0.lens)   # the plate was framed slightly higher

def shot_cam(name,f):
    """Camera used in the final frame: the plate camera plus a restrained part of the planned move."""
    c0,c=(CAMB0,cam_B(f)) if name=='B' else (CAMC0,cam_C(f)) if name=='C' else (CAMD0,cam_D(f))
    k={'B':.40,'C':.32,'D':np.array([.35,.75,.6])}[name]
    if name=='D': c0t=c0.tgt-[0,0,.045]
    else: c0t=c0.tgt
    return Cam(c0.pos+k*(c.pos-c0.pos),c0t+k*(c.tgt-c0t),c.lens*(1.03 if name!='D' else 1.035))
rng=np.random.default_rng(11)
LOGS=[]                                       # (base, tip, radius)
for i in range(9):
    a=2*np.pi*(i+.5)/9+rng.uniform(-.12,.12)
    if -2.15<((a+np.pi)%(2*np.pi)-np.pi)<-1.05: a+=.42*(1 if (a%(2*np.pi))>4.71 else -1)  # window to camera
    r=rng.uniform(.33,.40); h=rng.uniform(.54,.68); b=a+np.pi+rng.uniform(-.35,.35); o=rng.uniform(.03,.08)
    LOGS.append((np.array([r*np.cos(a),r*np.sin(a),.02]),np.array([o*np.cos(b),o*np.sin(b),h]),rng.uniform(.030,.043)))
LIGHTS={'B':[('match',IGNP+[0,0,.035],.010),('left',np.array([-.05,-.02,.11]),.03),('right',np.array([.06,.0,.12]),.03)],
        'C':[('low',np.array([.0,-.12,.15]),.07),('left',np.array([-.13,-.04,.36]),.09),('right',np.array([.12,-.06,.50]),.09)],}
LIGHTS['D']=LIGHTS['C']
