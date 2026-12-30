"""Decode delivery files, verify timing, and build the visual review sheet."""
from pathlib import Path
import subprocess,sys,json,hashlib
import cv2,numpy as np,soundfile as sf
from PIL import Image,ImageSequence
out=Path(sys.argv[-1])
video=out/'颁奖.mp4';gif=out/'聊天.gif'
def read(name):return json.loads((out/name).read_text(encoding='utf-8-sig'))
t=read('时间线.json');order=read('订单快照.json')
cut=t['cut'];card=t['card'];event=t['action'];total=t['frames']
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))
v,a=probe['streams'];assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],a['codec_name'],a['channels'])==('h264',720,1280,'24/1','aac',2)
assert int(v['nb_frames'])==total and abs(float(a['duration'])-total/24)<.025
assert order['奖名'] in t['cues'][-1][2] and t['quote']==order['获奖感言']
frames=[22,cut-21,cut-1,cut+8,cut+21,cut+29,cut+35,cut+37,cut+45,cut+57,card+17,card+56]
sheet=Image.new('RGB',(1200,912))
cap=cv2.VideoCapture(str(video));count=0
while True:
    ok,frame=cap.read()
    if not ok:break
    if count in frames:
        i=frames.index(count);im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB));sheet.paste(im.resize((200,356)),(200*(i%6),356*(i//6)))
    count+=1
cap.release();assert count==total
with Image.open(gif) as im:
    assert im.size==(240,240) and im.info['loop']==0
    seq=[];dur=0
    for i,f in enumerate(ImageSequence.Iterator(im)):
        p=f.convert('RGB');dur+=f.info['duration'];seq.append(np.asarray(p,dtype=np.float32))
        if i in (0,9,19,28,40,59):sheet.paste(p.resize((200,200)),((0,9,19,28,40,59).index(i)*200,712))
assert len(seq)==60 and dur==3600
motion=np.array([np.abs(seq[j]-seq[j-1]).mean() for j in range(60)])
assert motion[0]<np.percentile(motion,95)+1 and np.median(motion)>0
sheet.save(out/'复核.jpg',quality=96,subsampling=0)
raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',video,'-map','0:a','-f','f32le','-'])
y=np.frombuffer(raw,'<f4').reshape(-1,2)
ref,r=sf.read(out/('master.wav' if order['颁奖录音'] else '伴奏与现场.wav'))
assert r==48000 and len(ref)==2000*total and len(ref)<=len(y)<len(ref)+2048
y=y[:len(ref)];cor=float(np.corrcoef(y[:,0],ref[:,0])[0,1]);assert cor>.93
rms=lambda s:round(float(np.sqrt(np.mean(s*s))),5)
levels=[rms(y[(cut+j)*2000:(cut+k)*2000]) for j,k in [(-12,0),(0,3),(46,65)]]
assert levels[0]>levels[1] and levels[2]>.003
voice_corr=None
if order['颁奖录音']:
    source,sr=sf.read(out/order['颁奖录音'],always_2d=True)
    if sr!=r:
        import scipy.signal as sig
        source=sig.resample_poly(source,r,sr,axis=0)
    start=round(order['原声起帧']*r/24);stop=start+len(source)
    vref=source.mean(axis=1);voice_corr=float(np.corrcoef(y[start:stop].mean(axis=1),vref)[0,1]);assert voice_corr>.46,voice_corr
    host,sr=sf.read(out/'颁奖原声.wav');assert abs(np.corrcoef(host[start:stop,0],vref)[0,1]-1)<.0001 and not host[stop:].any()
summary=dict(hostFromEncodedAudio=voice_corr,award=order['奖名'],name=order['昵称'],renderSeconds=t['renderSeconds'],sampleFrames=frames,decoded=count,video='H264 720x1280 24fps',seconds=total/24,audio='AAC 48k stereo',host=t['host'],audioReferenceCorrelation=round(cor,6),rmsRollPauseApplause=levels,peak=float(np.abs(y).max()),gifFrames=len(seq),gifMs=dur,loopDelta=round(float(motion[0]),3),medianDelta=round(float(np.median(motion)),3),sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (video,gif,out/'订单快照.json')})
(out/'复核.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
print('已解码',order['奖名'],count,len(seq),levels,flush=True)