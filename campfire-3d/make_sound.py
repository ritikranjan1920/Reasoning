"""Synthesizes the soundtrack: night crickets, the falling match, the catch, and a growing fire. Usage: make_sound.py out.wav"""
import numpy as np, wave, sys
sr=48000; D=13; N=sr*D; t=np.arange(N)/sr; g=np.random.default_rng(11); HIT=2.42
def band(lo,hi):
    X=np.fft.rfft(g.standard_normal(N)); f=np.fft.rfftfreq(N,1/sr); X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4)
    x=np.fft.irfft(X,N); return x/x.std()
env=lambda *p: np.interp(t,*zip(*p))
slow=lambda r: np.interp(t,np.arange(0,D+1,1/r),g.random(len(np.arange(0,D+1,1/r))))
fire=env((0,0),(2.6,0),(4.4,.18),(5.4,.42),(6.6,.8),(8,1),(13,1)); out=[]
for ch in range(2):
    x=band(500,2600)*env((0,.15),(1.2,.5),(2.35,1),(2.45,0),(13,0))*(.6+.4*slow(14))*.030            # air rushing past the match
    x+=band(60,300)*fire*(.55+.45*slow(6))*.075+band(400,1600)*fire*(.4+.6*slow(9))*.022+band(2500,8000)*fire*(.3+.7*slow(16))*.008
    x+=band(200,1500)*env((0,0),(4.5,0),(6.2,1),(7.6,.2),(8.6,0),(13,0))*.040                          # kindling catching
    for f0,r,ph in ((4300,2.1,.1+ch*.2),(3750,1.6,.5-ch*.2)):                                           # crickets
        p=((t*r+ph)%1); x+=np.sin(2*np.pi*f0*t)*(p<.28)*np.sin(np.pi*np.clip(p/.28,0,1))*(.5+.5*np.sin(2*np.pi*31*t))*.010*(1-.6*fire)
    out.append(x)
x=np.array(out)
def hit(a,amp,ln,pan,lo=False):
    n=int(sr*ln); i=int(a*sr); c=g.standard_normal(n)*np.exp(-np.arange(n)/(n/5))
    if lo: c=np.convolve(c,np.ones(24)/8,'same')
    e=min(n,N-i); x[0,i:i+e]+=c[:e]*amp*(1-pan); x[1,i:i+e]+=c[:e]*amp*pan
hit(HIT,.30,.03,.55,True); hit(HIT+.23,.12,.02,.52,True)
for _ in range(330):
    a=g.uniform(2.6,12.9); f=np.interp(a,t,fire)
    if g.random()<.12+.88*f: hit(a,(.03+.40*g.random()**5)*(.4+.6*f),g.uniform(.002,.014),g.uniform(.25,.75),g.random()<.4)
for k in range(9): hit(8.6+.05*k*g.random()*3,.35*g.random(),.012,g.uniform(.3,.7),k%2==0)               # log cracks, sparks fly
x=np.tanh(x*1.4); x*=.8/abs(x).max(); x*=env((0,0),(.25,1),(12.2,1),(12.95,0),(13,0))
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x.T*32767).astype('<i2').tobytes()); w.close()
