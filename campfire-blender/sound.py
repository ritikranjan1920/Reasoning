"""Synthesised sound: strike, flare, crackle, fire roar, night crickets, soft low pad.  python sound.py OUT.wav"""
import sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import layout as L
R=48000; TA,TB,TC,TD=[L.SHOTS[k]/L.FPS for k in 'ABCD']; T=TA+TB+TC+TD; N=int(T*R); t=np.arange(N)/R; r=np.random.default_rng(2)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=R,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,fs=R,output='sos'),x)
def env(pts): return np.interp(t,*zip(*pts))
out=np.zeros((N,2)); st=lambda x,p=0.:np.stack([x*np.sqrt(.5*(1-p)),x*np.sqrt(.5*(1+p))],1)*1.41
def noise(): return r.normal(size=N)
s0,s1,ig=L.STRIKE0/24,L.STRIKE1/24,L.IGN/24; B=TA; TT=TA+L.TOUCH/24; C=TA+TB; D=C+TC
# strike scrape, flare hiss, small match flutter
grit=1+.8*bp(noise(),30,160)*3
out+=st(bp(noise(),1800,9000)*grit*env([(0,0),(s0,0),(s0+.06,.05),(s1-.1,.16),(s1+.03,0),(T,0)]),.1)
out+=st(bp(noise(),500,6500)*env([(0,0),(ig-.02,0),(ig+.05,.34),(ig+.35,.17),(ig+1.1,.03),(ig+2,0),(T,0)]),.05)
out+=st(lp(noise(),180)*env([(0,0),(ig,0),(ig+.09,1.5),(ig+.6,.25),(ig+1.6,0),(T,0)]))
fl=1+.7*lp(noise(),9)*40/ (np.std(lp(noise(),9))*40*3)
out+=st(bp(noise(),90,700)*fl*env([(0,0),(ig+.5,0),(ig+1.4,.05),(TT,.055),(C,.02),(T,0)]))
# fire body
sw=lp(noise(),3); sw/=sw.std(); roar=lp(noise(),320)*(1+.28*sw); out+=np.stack([roar,np.roll(roar,900)],1)*env([(0,0),(TT+.3,0),(C-.6,.42),(C,.62),(C+.1,1.25),(D-.05,1.25),(D+.05,.62),(T-1.4,.55),(T,0)])[:,None]
hiss=bp(noise(),1200,6000)*(1+.3*np.roll(sw,5000)); out+=np.stack([hiss,np.roll(hiss,700)],1)*env([(0,0),(TT,0),(TT+.6,.012),(C,.018),(C+.1,.034),(D,.034),(D+.1,.016),(T-1,.014),(T,0)])[:,None]
# crackles and pops
rate=env([(0,0),(ig+.8,0),(ig+1,2),(TT,3),(TT+.5,16),(C,30),(D,30),(D+.1,20),(T-1.2,16),(T,3)])
for k in np.where(r.random(N)<rate/R)[0]:
    big=r.random()<.10; n=int(R*(.05 if big else r.uniform(.004,.016))); e=np.exp(-np.arange(n)/(n*(.20 if big else .25))); f=r.uniform(700,1600) if big else r.uniform(1800,6500)
    x=e*(r.normal(size=n)*.6+np.sin(2*np.pi*f*np.arange(n)/R)); a=(.30 if big else .10)*r.uniform(.3,1)*(1 if t[k]>TT else .35)*(.7 if t[k]>D else 1.); q=min(n,N-k); out[k:k+q]+=st(x[:q]*a,r.uniform(-.7,.7))
# night
def cricket(f,rt,p,g):
    ph=(t*rt)%1; b=(ph<.42)*np.abs(np.sin(np.pi*ph/.14))**1.2; out[:]+=st(np.sin(2*np.pi*f*t)*b*g*(.7+.3*np.sin(t*.7+f)),p)
ng=env([(0,.8),(ig,.5),(C,.18),(D,.22),(D+1,1),(T-1.4,1),(T,0)])
for f,rt,p,g in((4350,1.9,-.7,.010),(4720,2.3,.75,.008),(3980,1.4,.3,.005)): cricket(f,rt,p,g*ng)
w=bp(noise(),150,520)*(1+.5*np.roll(sw,20000)); out+=np.stack([w,np.roll(w,2400)],1)*(env([(0,.05),(C,.02),(D,.03),(D+1.5,.07),(T,0)]))[:,None]
# pad: open fifths swelling into the reveal
for f,a,p in((55,.050,0),(82.4,.032,-.3),(110,.026,.3),(164.8,.014,-.5),(220,.010,.5),(277.2,.0065,.2),(329.6,.006,-.2)):
    m=env([(0,0),(ig+1,.25),(TT,.35),(C,.7),(D,1.),(D+2,1.35),(T-1.2,.9),(T,0)]) if f<200 else env([(0,0),(C,0),(D,.35),(D+2.2,1.3),(T-1.2,.9),(T,0)])
    out+=np.stack([np.sin(2*np.pi*(f*1.0015)*t+1),np.sin(2*np.pi*(f*.9985)*t)],1)*(m*a*(1+.15*np.sin(t*1.1+f)))[:,None]
n=int(R*1.3); ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/R*5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(out[:,i],ir[:,i])[:N] for i in(0,1)],1); out=out+.13*wet
out*=.80/np.percentile(np.abs(out),99.9); out=np.tanh(out); out*=.89/np.abs(out).max(); wavfile.write(sys.argv[1],R,(out*32767).astype('i2')); print(T,'s, rms',np.sqrt((out**2).mean()))
