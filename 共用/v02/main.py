import config
from stage import *
import banquet as table
import track
from track import events,TOTAL,CUT,WIDE,AN,ROLL,CARD,QUOTE
from encore import finale
from crowd import reverse
from banquet import CALL,FPS
import subprocess,sys,json
MOV=DIR/'picture.mp4'
OUT=DIR/'颁奖.mp4'
@lru_cache(None)
def lower():
    im=Image.new('RGBA',(720,1280))
    d=ImageDraw.Draw(im)
    for j in range(876,1280):
        k=int(245*ease(j,876,993))
        d.line((0,j,720,j),fill=(31,5,15,k))
    for s in [-1,1]:
        d.line((360+62*s,974,360+198*s,974),fill='#eeba65',width=2)
        star(d,360+211*s,974,8,'#ffdd91')
    center(d,'获奖人',973,31,'#ffdb8a',6,stroke=2)
    center(d,order['昵称'],1040,min(78,444//max(1,len(order['昵称']))),'#ffedc5',6,'msyhbd.ttc',1)
    center(d,order['奖名'],1145,min(62,324//len(order['奖名'])),'#ffdb89',8,stroke=1)
    buf=trophy(111,1079,65,-.13,.1,4,2)
    im.alpha_composite(Image.fromarray(buf))
    return im
def end(a,n):
    dt=(n-CALL)/24
    if dt<0:return a
    rng=random.Random(333)
    for j in range(120):
        s=(-1)**j;l=dt-rng.uniform(.03,.6)
        speed=rng.uniform(490,1180);u=360+s*(372-rng.uniform(55,340)*l)
        v=856-speed*l+385*l*l;angle=360*sin(l*8+j)
        if l>0 and not (117<u<605 and 250<v<864):
            shape=cv2.boxPoints(((u,v),(5+5*abs(sin(l*8+j)),16),angle))
            cv2.fillConvexPoly(a,shape.astype('int32'),[(246,167,55),(255,243,172),(229,92,29)][j%3],cv2.LINE_AA)
    o=Image.fromarray(a)
    y=round(key(dt,(0,337),(.25,-7),(.36,0)))
    o.paste(lower(),(0,y),lower())
    out=np.array(o)
    if .18<dt<1.6:glow(out,72+126*ease(dt,.21,1.5),1059,17,1)
    return out
def compose(n):
    if n>=CARD:return finale(n-CARD)
    if n<CUT:
        a=wide(n/WIDE) if n<WIDE else reverse((n-WIDE)/(CUT-WIDE))
        for start,b,text in events:
            if start<=n<b:
                a=sub(a,text)
    else:
        m=n-ROLL
        a=np.array(table.frame(m))
        a=end(a,m)

    return a
def render():
    enc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','24','-i','pipe:0','-c:v','libx264','-crf','16','-threads','5','-preset','fast','-pix_fmt','yuv420p',str(MOV)],stdin=subprocess.PIPE)
    try:
        for n in range(TOTAL):
            enc.stdin.write(compose(n).tobytes())
            if n%48==0:print(n,'/',TOTAL,flush=True)
    finally:
        enc.stdin.close()
        if enc.wait():raise RuntimeError('ffmpeg')

def run():
    from config import FILE,STYLE,LIB
    from encore import make_gif
    from time import perf_counter
    import hashlib,os
    t0=perf_counter()
    if not DIR.is_relative_to(LIB):raise ValueError('输出只写入母版库内新版本')
    DIR.mkdir(parents=True,exist_ok=False)
    snapshot=json.loads(FILE.read_text('utf-8-sig'))
    for k in ('头像','颁奖录音'):
        if snapshot[k]:snapshot[k]=os.path.relpath((FILE.parent/snapshot[k]).resolve(),DIR)
    def save(f,d): (DIR/f).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
    save('订单快照.json',snapshot)
    render();track.mux(MOV,OUT);MOV.unlink()
    make_gif()
    save('时间线.json',dict(fps=FPS,frames=TOTAL,cues=events,audience=WIDE,roll=ROLL,drumStop=CUT,cut=CUT,
         action=CUT+round([.38,.29,.381,.42,.46,.52][STYLE]*76),award=AN,card=CARD,quoteTextFrame=QUOTE,
         quote=order['获奖感言'],host=order['报幕模式'] if track.SOURCE else '无配音',
         voiceStart=track.START if track.SOURCE else None,voiceEnd=track.END/track.R if track.SOURCE else None,
         renderSeconds=round(perf_counter()-t0,2)))
    print(order['奖名'],DIR,'渲染完成',flush=True)
if __name__=='__main__':run()