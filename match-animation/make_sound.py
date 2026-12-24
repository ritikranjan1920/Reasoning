import numpy as np, wave, sys
sr=48000; N=sr*10; t=np.arange(N)/sr; g=np.random.default_rng(7)
IGN,DIE,OUT=.9,7.3,7.9
def band(lo,hi):
    X=np.fft.rfft(g.standard_normal(N)); f=np.fft.rfftfreq(N,1/sr)
    X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4)
    x=np.fft.irfft(X,N); return x/x.std()
def env(p): return np.interp(t,*zip(*p))
def slow(r): return np.interp(t,np.arange(0,10.5,1/r),g.random(len(np.arange(0,10.5,1/r))))
out=[]
for ch in range(2):
    scratch=band(1800,7500)*env([(0,0),(.55,0),(.6,.5),(.75,.3),(.86,.8),(.92,.6),(1.0,0),(10,0)])*(.5+.5*slow(90))*.10
    whoosh=band(250,3200)*env([(0,0),(IGN-.02,0),(IGN+.06,1),(IGN+.3,.55),(IGN+.9,.12),(IGN+1.8,0),(10,0)])*.17
    boom=band(40,170)*env([(0,0),(IGN,0),(IGN+.08,1),(IGN+.6,.2),(IGN+1.2,0),(10,0)])*.12
    e=env([(0,0),(IGN,0),(IGN+.6,1),(DIE-1,1),(DIE,.6),(OUT,0),(10,0)])
    flame=band(60,420)*e*(.45+.55*slow(8))*.045+band(1500,6000)*e*(.4+.6*slow(12))*.007
    hiss=band(3000,9000)*env([(0,0),(DIE+.25,0),(OUT,1),(OUT+.5,.35),(9.6,0),(10,0)])*.014
    out.append(scratch+whoosh+boom+flame+hiss)
x=np.array(out)
for _ in range(95):                       # crackles
    a=g.uniform(IGN+.2,8.6); 
    if a>OUT and g.random()<.6: continue
    n=int(sr*g.uniform(.002,.012)); i=int(a*sr); amp=.05+.30*g.random()**4
    c=g.standard_normal(n)*np.exp(-np.arange(n)/(n/5))*amp; pan=g.uniform(.3,.7)
    x[0,i:i+n]+=c*(1-pan); x[1,i:i+n]+=c*pan
x=np.tanh(x*1.4); x*=.8/abs(x).max(); x*=env([(0,1),(9.4,1),(9.95,0),(10,0)])
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x.T*32767).astype('<i2').tobytes()); w.close()
