"""Soundtrack for Wake. Cue times come from film.py; sounds are earshot renders."""
import sys,numpy as np,soundfile as sf
sys.path[:0]=['../../skill/.claude/skills/animation-cinematic/scripts','../proj']
import types
import cine.core as core; sys.modules.setdefault('cine.comp',types.SimpleNamespace(Sparks=None)); F=core.load_film('../proj')
SR=48000; FPS=F.FPS; n={k:s.frames for k,s in F.SHOTS.items()}; A,B,C=0,n['A'],n['A']+n['B']; T=sum(n.values())/FPS; out=np.zeros((int(SR*T),2)); rng=np.random.default_rng(2)
import soxr
def ld(p,rate=1.):
  x,sr=sf.read(p+'.wav',always_2d=True); x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]; x=soxr.resample(x,sr*rate,SR); return x/np.abs(x).max()
def put(x,f,g,pan=0.,fi=.005,fo=.05,dur=None):
  x=x[:int(dur*SR)] if dur else x; x=x.copy(); a,b=int(fi*SR),int(fo*SR); a=min(a,len(x)//2);b=min(b,len(x)//2); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]
  i=int(f/FPS*SR); j=min(i+len(x),len(out)); out[i:j]+=x[:j-i]*g*np.array([1-max(pan,0),1+min(pan,0)])
db=lambda v:10**(v/20)
hum=ld('hum'); put(hum,A,db(-25),fi=2.,fo=1,dur=T-.1) if len(hum)/SR>=T-.1 else (put(hum,A,db(-25),fi=2,fo=1.5),put(hum,A+240,db(-25),fi=1.5,fo=1.5,dur=T-10.1))
put(ld('drone'),A,db(-19),fi=1.5,fo=1.6,dur=T-.05)
for f,g in((F.LAMP,-20),(F.LAMP+5,-17),(F.LAMP+10,-19)): put(ld('buzz',.8),A+f,db(g),.15)
cw=ld('clockwork'); put(cw,A+F.GEARS,db(-13),-.1,fo=.4,dur=(n['A']-F.GEARS)/FPS+.15)
tk=ld('tick_metal',.7); [put(tk,A+F.GEARS+k*5.2,db(-22+2*rng.random()),.2) for k in range(11)]
[put(ld('zap',1.4),A+f,db(-29),-.2,dur=.2) for f in(F.GEARS,47)]
put(ld('whoosh_low',.8),B-16,db(-13),fo=.8)
# the swarm: thousands of small grains whose density follows the dots landing
pb=ld('step_pebbles',1.9); G=[pb[i:i+int(.045*SR)] for i in rng.integers(0,len(pb)-3000,60)]
f=B+F.BUILD+16+46*rng.beta(1.5,1.5,2600)+rng.gamma(2.,3.2,2600); early=rng.uniform(B+4,B+50,500)
for k in np.r_[f,early]: put(G[rng.integers(60)],min(k,B+F.BUILT+4),db(-33+8*rng.random()),rng.uniform(-.7,.7),fi=.002,fo=.03)
put(ld('swell_air',.8),B+22,db(-15),fo=1.)
put(ld('tick_metal',.45),B+F.BUILT-2,db(-14)); put(ld('boom_wide'),B+F.BUILT-1,db(-12),fo=1.5)
hb=ld('heartbeat_pulse'); [put(hb,C+k,db(-17),fo=.2) for k in(2,)]
put(ld('heal_glow',.6),C+F.GOLD-4,db(-15),.25,fo=.5); put(ld('buzz',.6),C+F.GOLD,db(-24),.25); put(ld('boom_wide',.8),C+F.GOLD+3,db(-15),fo=2.)
put(ld('servo',1.3),C+F.GOLD+3,db(-31),.2,dur=.6); put(cw,C+F.GOLD+8,db(-29),fi=.6,fo=1.,dur=2.9)
t=np.arange(len(out))/SR; out*=np.clip((T-t)/1.0,0,1)[:,None]**.7
pk=np.abs(soxr.resample(out,SR,SR*4)).max(); import subprocess,re
sf.write('raw.wav',out/pk*.8,SR); r=subprocess.run(['ffmpeg','-i','raw.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); g=min(-19-I,20*np.log10(db(-1.8)/.8))
sf.write('soundtrack.wav',out/pk*.8*db(g),SR); print('seconds',len(out)/SR,'loudness',round(I+g,1),'LUFS, true peak',round(20*np.log10(.8)+g,1),'dB'); print('level per second',[round(20*np.log10(np.sqrt((out[i*SR:(i+1)*SR]**2).mean())/pk*.8*db(g)+1e-9),0) for i in range(int(T))])
