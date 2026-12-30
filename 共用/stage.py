"""Stage, camera, practicals, award typography and subtitles."""
import ctypes as ct,random,math
import cv2,numpy as np
from math import sin,cos,pi
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from config import BASE,STYLE
from banquet import DIR,order,ease,key
cv2.setNumThreads(3)
W,H=720,1280
y,x=np.mgrid[:H,:W].astype(np.float32)
dll=ct.CDLL(str(BASE/'cup.dll'))
render=dll.draw
render.restype=None
render.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_double]*6+[ct.c_int]
def trophy(cx,cy,z,a,tilt,t,k=1):
    buf=np.zeros((H*k,W*k,4),np.uint8)
    render(buf.ctypes.data,W*k,H*k,cx*k,cy*k,z*k,a,tilt,t,STYLE)
    return cv2.resize(buf,(W,H),interpolation=cv2.INTER_AREA) if k!=1 else buf
def blur(a,n):
    return cv2.GaussianBlur(a,(0,0),n)
def mix(a,b,v):
    return cv2.addWeighted(a,1-v,b,v,0)
def bloom(a):
    b=cv2.subtract(cv2.resize(a,(180,320),interpolation=cv2.INTER_AREA),(159,127,84,0))
    h=cv2.addWeighted(blur(b,3),.66,blur(b,11),.42,0)
    return cv2.add(a,cv2.resize(h,(W,H)))
def glow(a,u,v,r,gain=1):
    u,v=round(u),round(v)
    if u<0 or v<0 or u>=W or v>=H:return
    R=int(r*3)
    p,q=max(0,v-R),max(0,u-R)
    cut=a[p:v+R,q:u+R]
    yy,xx=np.mgrid[:cut.shape[0],:cut.shape[1]].astype(np.float32)
    xx=(xx+q-u)/r;yy=(yy+p-v)/r
    val=np.exp(-5*(xx*xx+yy*yy))+.56*np.exp(-np.abs(xx)*1.4-abs(yy)*43)+.45*np.exp(-abs(yy)*3-abs(xx)*28)
    cut[:]=np.minimum(cut+val[:,:,None]*np.array([250,188,103])*gain,255)
def star(d,u,v,r,c):
    d.polygon([(u+cos(j*pi/4)*r*(.23 if j%2 else 1),v+sin(j*pi/4)*r*(.23 if j%2 else 1)) for j in range(8)],fill=c)
@lru_cache(None)
def font(s,face='STZHONGS.TTF'):return ImageFont.truetype('C:/Windows/Fonts/'+face,s)
def center(d,t,y,s,col='#fff1bd',gap=0,face='STZHONGS.TTF',stroke=0):
    f=font(s,face)
    w=sum(f.getlength(j) for j in t)+gap*(len(t)-1)
    u=(720-w)/2
    for char in t:
        d.text((u,y),char,fill=col,font=f,anchor='lm',stroke_width=stroke,stroke_fill='#1b0807')
        u+=f.getlength(char)+gap
@lru_cache(None)
def room():
    r=random.Random(55)
    # velvet curtains and a deep wine-coloured cyc
    val=(.35+.27*np.cos(x*.066)+.09*np.sin(x*.133))*(.27+.73*np.exp(-((y-440)/470)**2))
    val*=.26+.74*(abs(x-360)/360)**1.1
    a=np.stack([16+156*val,4+19*val,15+27*val],axis=2)
    a+=np.exp(-((y-570)**2+(x-360)**2)/190000)[:,:,None]*[65,17,4]
    im=Image.fromarray(a.astype('uint8'));d=ImageDraw.Draw(im)
    for rad,col,w in [(454,'#763112',16),(446,'#f8c777',3),(414,'#ffc056',2),(380,'#ae5a24',5),(374,'#ffdf95',2)]:
        d.ellipse((360-rad,592-rad,360+rad,592+rad),outline=col,width=w)
    for j in range(130):
        u=360+431*cos(j*pi/65);v=592+431*sin(j*pi/65)
        d.ellipse((u-4,v-4,u+4,v+4),fill='#ffe5a1')
    for sign in [-1,1]:
        for i in range(6):
            u=360+sign*(267+i*18)
            d.line((u,538-i*47,u,830),fill='#b76f37',width=5)
            d.line((u+2,538-i*47,u+2,830),fill='#ffe49e',width=1)
            star(d,u,538-i*47,9,'#ffd186')
    # podium
    for j in range(6):
        rad=610-j*76; h=948-j*20
        for off,col in [(23,'#260e16'),(16,'#c37525'),(14,'#ffe5a6'),(10,'#602414'),(0,'#170f18')]:
            d.ellipse((360-rad,h-65+off,360+rad,h+65+off),fill=col)
    for j in range(3):
        for i in range(12):
            u=i*87-87+r.uniform(-32,32);v=984+j*98+r.uniform(-25,25)
            d.ellipse((u-66,v+38,u+66,v+232),fill='#110d16',outline='#4f2821',width=1)
            d.ellipse((u-36,v-38,u+36,v+49),fill='#120b12',outline='#724325',width=1)
            d.rectangle((u-17,v+28,u+17,v+60),fill='#120b12')
            if i%3==1:d.ellipse((u-13,v-56,u+24,v-17),fill='#170f17')
            if i%3==2:d.rounded_rectangle((u-39,v-39,u+39,v+89),radius=36,fill='#0e080e',outline='#452122')
            if i%3==0:d.arc((u-31,v-34,u+29,v+7),190,305,fill='#704022',width=2)
    return np.array(im)
rng=random.Random(782)
flecks=[(rng.uniform(-50,770),rng.random()*1300,rng.random()*6.28,rng.uniform(.5,2.6)) for _ in range(152)]
def dust(a,t):
    for x0,y0,k,z in flecks:
        u=round(x0+19*sin(t*.52+k));v=round((y0-t*14*z)%1320-20)
        value=(.3+.7*sin(k+t*1.2)**2)
        cv2.circle(a,(u,v),round(z*.65),tuple(round(q*value) for q in (255,186,85)),-1,cv2.LINE_AA)

@lru_cache(None)
def backdrop():
    a=blur(room(),11)
    m=np.clip((y-915)/80,0,1)
    env=(.11+.69*np.exp(-((x-360)/252)**2))*(1-.8*m)
    a=a.astype(np.float32)*env[:,:,None]
    a+=np.exp(-((x-346)/233)**2-((y-576)/320)**2)[:,:,None]*[98,52,5]
    return np.uint8(np.minimum(a,255))
def paste(im,buf):
    m=buf[:,:,3:4].astype('float32')/255
    return np.uint8(im*(1-m)+buf[:,:,:3]*m)
def close(t):
    a=backdrop().copy()
    a=cv2.convertScaleAbs(a,alpha=.58)
    dust(a,t)
    z=key(t,(0,345),(2.4,273),(5.0,283))
    cy=key(t,(0,577),(2.38,594),(5,588))
    theta=key(t,(0,-.73),(2.6,-.15),(5,.35))
    buf=trophy(360,cy,z,theta,.091+.04*sin(t*.97),t,2)
    yy=round(cy+z*1.10)
    if yy<H-1:
        l=min(H-yy,yy)
        fade=(.275*np.exp(-np.arange(l)/47))[:,None,None]
        ref=blur(buf[yy-l:yy, :, :3][::-1],3)
        a[yy:yy+l]=np.uint8(np.minimum(255,ref*fade+a[yy:yy+l]))
    a=paste(a,buf)
    mark=Image.fromarray(a)
    d=ImageDraw.Draw(mark)
    center(d,order['典礼'],cy+.866*z,round(z*.089),'#f8d895',3)
    a=bloom(np.asarray(mark))
    if t>3.15:
        mark=Image.fromarray(a)
        d=ImageDraw.Draw(mark)
        for s in [-1,1]:
            d.line((360+s*187,1025,360+s*278,1025),'#bd8853',1)
            star(d,360+s*178,1025,7,'#ffdc93')
        center(d,order['奖名'],1025,54,'#ffdf9f',8)
        a=mix(a,np.array(mark),ease(t,3.15,3.51))
    return cv2.convertScaleAbs(a,alpha=.68+.32*ease(t,-.07,.42))
@lru_cache(None)
def widebase():
    im=Image.fromarray(room())
    d=ImageDraw.Draw(im)
    center(d,order['典礼'],309,min(61,470//len(order['典礼'])),'#ffe49b',7,stroke=1)
    for side in [-1,1]:
        d.line((360+side*13,373,360+side*156,373),fill='#ce8c43',width=2)
    star(d,360,373,10,'#ffda81')
    return np.array(im)
def wide(p):
    t=3.2*p
    a=widebase().copy()
    mask=np.zeros((640,360),np.uint8)
    for side in (-1,1):
        for j in range(4):
            k=side*(.08+j*.32+.25*sin(t*1.6))
            u=360+side*(138+j*44)
            v=828+10*j
            centerx=u-v*k
            tmp=np.zeros_like(mask)
            cv2.fillConvexPoly(tmp,np.int32([[u,v],[centerx-109,0],[centerx+109,0]])//2,37)
            mask=cv2.add(mask,tmp)
            glow(a,u,v,39)
    val=cv2.resize(blur(mask,7),(W,H))[:,:,None]
    a=cv2.add(a,np.uint8(val*np.array([1,.77,.48])))
    buf=trophy(360,631,181,-.46+.65*p,.075,t,2)
    # Ground the trophy in the glossy rostrum.
    shine=blur(buf[754:834,:,:3][::-1],2)
    a[834:914]=np.minimum(255,a[834:914]+shine*(.34*np.exp(-np.arange(80)/21))[:,None,None]).astype('uint8')
    a=paste(a,buf)
    glow(a,254+206*ease(p,.12,.76),816,22,.81)
    dust(a,t)
    a[987:]=cv2.convertScaleAbs(blur(a[987:],1.6),alpha=.7)
    a=bloom(a)
    z=1+.22*ease(p,0,1)
    return cv2.warpAffine(a,cv2.getRotationMatrix2D((360,565),0,z),(720,1280),borderMode=cv2.BORDER_REFLECT)
def sub(a,text):
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    center(d,text.rstrip('。！ ，'),1088,39,'#fff8e4',2,'msyhbd.ttc',2)
    return np.array(im)
