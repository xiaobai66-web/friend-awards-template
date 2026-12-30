"""Frame clock, local recorded voice lines, original stings and banquet sound."""
from foley import R,band,norm,time,env,blank,ring,put,finish,stop,cue
import numpy as np, scipy.signal as sig, soundfile as sf
from banquet import DIR,order,FPS,CALL,LOCK
import json,subprocess
from config import FILE, STYLE
SOURCE=(FILE.parent/order['颁奖录音']).resolve(strict=True) if order['颁奖录音'] else None
if SOURCE:
    recording,sr=sf.read(SOURCE,always_2d=True)
    voice=recording.mean(1)
    if sr!=R:voice=sig.resample_poly(voice,R,sr)
    if not len(voice) or np.max(np.abs(voice))<.001:raise ValueError('报幕无声')
else:voice=np.zeros(round(6.048*R))
START=order['原声起帧']
OFFSET=round(START*R/FPS)
END=OFFSET+len(voice)
WIDE=order['全场帧']
CUT=round(END*FPS/R)+order['揭晓留白帧']
ROLL=CUT-LOCK
assert 0<WIDE<ROLL and END/R<CUT/FPS
AN=ROLL+CALL
CARD=AN+43
QUOTE=CARD+4
TOTAL=CARD+81
duration=TOTAL/FPS
begins=[START+round(t*FPS) for t in order['字幕起点秒']]
assert len(begins)==len(order['lines']) and begins==sorted(begins) and begins[-1]<CUT
events=list(zip(begins,begins[1:]+[CUT-3],order['lines']))

def mux(movie,out):
    T=time(duration)
    def stem():return np.zeros((len(T),2))
    call,score,scene,react=stem(),stem(),stem(),stem()
    # Single continuous take. No reverb, speech generation, word edits or time stretching.
    put(call,START/FPS,norm(voice),.68)
    # Original orchestral pad, brass bloom and cymbal swells
    def chord(at,end,hz,ampl):
        t=time(end-at)
        for j,h in enumerate(hz):
            phase=2*np.pi*t*h+.044*np.sin(30*t+j)
            note=sum(np.sin(phase*k)*(.36**(k-1)) for k in range(1,6))
            note+=.45*np.sin(phase*1.003)+.38*np.sin(phase*.998)
            x=note*env(t,.18,.33)*(.72+.18*np.sin(t*3+j)+.36*np.exp(-t*2))
            put(score,at,x,ampl,(-1)**j*.46)
    w=WIDE/FPS;cut=ROLL/FPS;award=AN/FPS
    chord(0,w*.5+.15,[73.416,146.832,220,293.665,369.994],.026)
    chord(w*.5,w*.77+.09,[55,110,164.81,220,277.18],.022)
    chord(w*.77,w+.15,[61.735,123.47,185,246.94,293.66],.025)
    chord(w,cut+.23,[49,98,196,246.94,293.66],.026)
    chord(award,award+.78,[55,110,220,329.63,440],.029)
    chord(award+.56,duration,[73.416,146.83,220,293.66,369.994,587.33],.032)
    for at in [0,w,award+.16]:
        t=time(1.66)
        put(score,at,env(t,.01,.2)*(ring(t,69,4)+.45*ring(t,139,7)),.184)
        put(score,at,band(t,2800,13000)*env(t,.024,.5)*np.exp(-t*2.8),.018)
    for at in [w-.55,cut-.52]:
        t=time(.64)
        put(scene,at,band(t,240,2500)*np.sin(np.pi*t/.64)**2,.017)
    for at,h in [(.045,739.99),(w,1108.73),(award+.2,1174.66)]:
        t=time(1.59)
        put(score,at,(ring(t,h,3)+.32*ring(t,h*2.012,4))*env(t,.007,.3),.043)
    kit,room,claps=finish()
    for stem1,src,level in [(scene,kit,.55),(scene,room,.89),(react,claps,1.18)]:
        start=round(cut*R)
        if src is kit:src=src*(.36+.64*np.clip((np.arange(len(src))/R-1.2)/.45,0,1))[:,None]
        cnt=min(len(src),len(stem1)-start)
        stem1[start:start+cnt]+=src[:cnt]*level
    # Curtain-call sting, then leave the punchline dry and intimate.
    start=CARD/FPS
    fade=np.clip((start+.13-T)/.29,0,1)[:,None]
    react*=fade
    score*=fade
    t=time(.64)
    put(scene,start-.10,band(t,500,3700)*env(t,.06,.21)*np.exp(-t*8),.038)
    put(score,start,env(t,.004,.17)*(ring(t,659.25,4.6)+.28*ring(t,1318.5,6.1)),.068)
    put(score,start+.086,env(t,.004,.17)*ring(t,987.77,5.6),.056)

    # Match prop beats to the exact same normalized animation clock.
    for origin,span in [(CUT/FPS,76/FPS),(start,3.48)]:
        def tone(phase,hz,gain=.092,decay=11,delay=0,pan=0):
            t=time(.63)
            put(scene,origin+span*phase+delay,env(t,.002,.06)*(ring(t,hz,decay)+.22*ring(t,hz*2.06,decay*1.2)),gain,pan)
        def swish(phase,length=.13,gain=.016):
            t=time(length)
            put(scene,origin+span*phase,band(t,440,3990)*env(t,length*.4,length*.54),gain)
        if STYLE==0:
            if origin==start:
                for j in range(3):
                    t=time(.29)
                    put(scene,start+.32+j*.49,np.sin(2*np.pi*(315*t-133*t*t))*env(t,.052,.135),.092)
                    swish(.11+j*.142)
            else:swish(.21,.39);tone(.378,990);tone(.378,1320,delay=.084)
        elif STYLE==1:
            tone(.233,1174);tone(.258,1568)
            for j in range(8):tone(.324+j*.021,830-50*j,.043,62)
            for j in range(4):tone(.509+j*.032,531+109*j,.051,41)
            tone(.621,1174,.053,16);tone(.65,1760,.045,14)
        elif STYLE==2:
            for h,l in [(1572,.146),(2199,.081),(3817,.045)]:tone(.381,h,l,6,pan=.16)
            tone(.784,142,.065,33)
        elif STYLE==3:
            swish(.09,.28,.012);tone(.258,657,.081,13);tone(.275,473,.053,12)
            tone(.482,375,.097,33);tone(.52,740,.07,11);tone(.55,985,.057,11)
        elif STYLE==4:
            # A metallic trill with a separate spring impact on each downbeat.
            for j in range(3):
                at=.009+j*.15
                for k in range(6):
                    tone(at+k*.022,1445+437*(k%2),.088+.009*j,19,pan=.19)
                    tone(at+k*.022,2954,.036,31,pan=.19)
                tone(at,118,.11,21);swish(at,.071,.019)
            swish(.407,.16,.033);swish(.46,.069,.069);tone(.46,158,.205,27)
            tt=time(.29)
            put(scene,origin+span*.464,np.sin(2*np.pi*(568*tt+761*tt**2))*env(tt,.011,.21),.095,.59)
            swish(.627,.41,.018)
        else:
            for at in (.045,.225):swish(at,.21,.012)
            for at in (.492,.631,.788):
                swish(at,.31,.016);tone(at+.04,419,.047,16);tone(at+.063,592,.036,17)
    chord(start+2.71,duration,[146.83,220,369.99,587.33],.017)
    # Keep the backing low until the last syllable; let the roll rise into the cut.
    lift=np.clip((T-END/R+.12)/.39,0,1)[:,None]
    if not SOURCE:lift=np.ones_like(lift)
    score*=.45+.55*lift
    scene*=.39+.61*lift
    mix=stem()
    for name,arr in [('颁奖原声',call),('典礼配乐',score),('现场与鼓',scene),('掌声',react)]:
        if SOURCE and name=='颁奖原声':sf.write(DIR/(name+'.wav'),arr,R,subtype='FLOAT')
        mix+=arr
    instrumental=(score+scene+react)*env(T,.012,.225)[:,None]
    sf.write(DIR/'伴奏与现场.wav',norm(instrumental)*.84,R,subtype='PCM_24')
    mix=norm(mix*env(T,.012,.225)[:,None])*.84
    master=DIR/('master.wav' if SOURCE else '伴奏与现场.wav')
    if SOURCE:sf.write(master,mix,R,subtype='PCM_24')
    subprocess.run(['ffmpeg','-v','error','-n','-i',str(movie),'-i',str(master),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)],check=True)
if __name__=='__main__':print(events,WIDE,CUT,TOTAL)