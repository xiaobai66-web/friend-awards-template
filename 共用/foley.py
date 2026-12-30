import numpy as np, soundfile as sf, scipy.signal as sig, subprocess
from banquet import DIR,FPS,LOCK,CALL
FRAMES=162
R=48000
D=FRAMES/FPS
stop=LOCK/FPS
cue=CALL/FPS
g=np.random.default_rng(995)
def time(d):return np.arange(round(R*d))/R
def norm(a):return a/max(1e-7,np.abs(a).max())
def band(t,a,b):
    x=sig.sosfilt(sig.butter(2,[a,b],fs=R,output='sos',btype='bandpass'),g.normal(size=len(t)))
    return x/np.std(x)
def put(track,start,x,vol,pan=0):
    i=round(start*R)
    k=min(len(track)-i,len(x))
    if k>0:track[i:i+k]+=vol*x[:k,None]*np.sqrt([1-pan,1+pan])
def blank():return np.zeros((round(R*D),2))
def env(t,a,b):return np.clip(t/a,0,1)*np.clip((t[-1]-t)/b,0,1)
def ring(t,hz,k):return np.sin(2*np.pi*hz*t)*np.exp(-t*k)
def finish():
    T=time(D)
    kit,room,voice,crowd=[blank() for i in range(4)]
    # Rising snare rolls in pairs over floor tom accents, hard stop on light lock.
    for j,at in enumerate([.012,.368,.725,1.083,1.389,1.673,1.917,2.068]):
        t=time(.47)
        f=[82,123,108,79,126,107,88,68][j]
        x=np.sin(2*np.pi*(t*f+1.65*(1-np.exp(-41*t))))+.48*ring(t,1.62*f,3)
        x+=.39*band(t,240,4900)*np.exp(-108*t)
        put(kit,at,x*env(t,.002,.02)*np.exp(-t*10),.33,(-1)**j*.17)
    for i,at in enumerate(np.linspace(0,1,39,endpoint=False)):
        a=.04+2.12*(1.41*at-.41*at**2)
        t=time(.20)
        x=(.66*band(t,1100,8600)*np.exp(-t*31)+ring(t,g.uniform(186,204),27)+.51*ring(t,341,40))
        put(kit,a,x*env(t,.0012,.04),(.052+.092*at)*(1.55 if i%4==0 else 1),(-1)**i*.22)
    for at,pan in [(.10,-.55),(1.20,.55)]:
        t=time(.88)
        put(kit,at,band(t,170,1400)*np.sin(np.pi*t/.88)**2,.025,pan)
    kit*=np.clip((stop-T)/.014,0,1)[:,None]
    for k in [-1,1]:
        put(room,0,band(T,165,790)*(.7+.22*np.sin(13*T+k)),.004,k*.82)
    # Individual hand pairs, irregular rate, delayed swell after the word starts.
    for j in range(59):
        at=cue+.23+g.uniform(.01,.43)
        pan=g.uniform(-.9,.9)
        while at<D:
            t=time(.092)
            x=band(t,g.uniform(530,1390),g.uniform(3050,6900))*env(t,.0007,.02)*np.exp(-t*g.uniform(51,106))
            put(crowd,at,x,.039*g.uniform(.24,1.2),pan)
            at+=g.uniform(.18,.39)
    t=time(.52)
    put(crowd,cue+.155,ring(t,89,10)+.34*ring(t,177,15),.155)
    return kit,room,crowd