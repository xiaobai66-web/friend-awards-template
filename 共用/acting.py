"""Shot-local coordinates at 2x supersampling. Phase 0..1; chat returns to zero."""
from math import sin,cos,pi
from functools import lru_cache
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFont
import banquet as b
from banquet import line,poly,oval,bez,star,xy,ink,cream,skin,gold,key,ease
from config import LIB,FILE,order,STYLE
crown=Image.open(LIB/'素材/crown.png').convert('RGBA')
cal=order['校准']
source=ImageOps.exif_transpose(Image.open(FILE.parent/order['头像'])).convert('RGBA')
if source.getchannel('A').getextrema()[0]==255:raise ValueError('请先抠出透明头像 PNG')
# Fit the three measured anchors to the portrait space of the original rig.
anchors=np.float32([cal[k] for k in ('左眼','右眼','唇中')])
M=cv2.getAffineTransform(anchors,np.float32([(114,230),(218,211),(184,333)]))
if np.linalg.det(M[:,:2])<=0:raise ValueError('请按画面左、右眼和嘴唇中点顺序校准')
raw=cv2.warpAffine(np.asarray(source),M,(382,407),flags=cv2.INTER_CUBIC)
Y,X=np.mgrid[:407,:382].astype('float32')
def bell(x,y,w,h):return np.exp(-((X-x)/w)**2-((Y-y)/h)**2)
@lru_cache(70)
def pose(look,smile):
    a=raw.copy(); close=1-look
    dy=13*close*bell(174,224,121,122);dx=0*dy
    for x,y in [(114,230),(218,211)]:
        u=X-x;v=Y-y+.17*u
        mask=np.exp(-(u/23)**4-(v/11)**4)*close
        col=cv2.remap(raw,X,Y-19,cv2.INTER_LINEAR)
        a[:,:,:3]=a[:,:,:3]*(1-mask[:,:,None])+col[:,:,:3]*mask[:,:,None]
        lid=np.exp(-((v-4+u*u*.011)/3.6)**2-(u/21)**6)*close
        a[:,:,:3]=a[:,:,:3]*(1-.68*lid[:,:,None])
        dy+=.31*(v-1)*bell(x,y,25,14)*look+7*look*bell(x,y-35,35,23)
        dx+=2*look*bell(x,y,19,12)
    for s in (-1,1):
        dy+=smile*(15*bell(184+s*39,326-s*4,29,30)+6*bell(184+s*59,295,49,44))
        dx-=smile*s*5*bell(184+s*39,325,27,22)
    dy-=smile*4*bell(184,334,21,14)
    return cv2.remap(a,X+dx,Y+dy,cv2.INTER_CUBIC)
def face(im,x,y,w,rot=0,eyes=1,smile=0,royal=False):
    angle=rot+cal['旋转'];scale=w/382*cal['缩放'];x+=cal['横移'];y+=cal['纵移']
    m=cv2.getRotationMatrix2D((191,203),angle,scale*b.S)
    pad=round(382*scale*1.41);m[:,2]+=np.array([pad,pad])-[191,203]
    a=cv2.warpAffine(pose(round(eyes,2),round(smile,2)),m,(pad*2,pad*2),flags=cv2.INTER_CUBIC)
    if royal:
        edge=cv2.dilate(a[:,:,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
        rim=Image.new('RGBA',(2*pad,2*pad),'#fff3cb');rim.putalpha(Image.fromarray(edge));rim.alpha_composite(Image.fromarray(a))
        patch=rim
    else:patch=Image.fromarray(a)
    blit(im,patch,x,y)
    if royal:
        r=angle*pi/180
        hat=crown.resize((round(w*.81),round(w*.81*crown.height/crown.width)),Image.Resampling.LANCZOS).rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
        blit(im,hat,x+w*(.11*cos(r)-.42*sin(r)),y-w*(.42*cos(r)+.11*sin(r)))
def blit(im,p,x,y):
    pos=(round(x*2-p.width/2),round(y*2-p.height/2))
    if im.mode=='RGBA':im.alpha_composite(p,pos)
    else:im.paste(p,pos,p)
@lru_cache(None)
def font(s):return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',round(s*2))
def txt(x,y,t,s,c=ink,limit=400):
    if not t:return
    f=font(min(s,limit/max(1,len(t))))
    b.d.text(xy(x,y),t,font=f,fill=c,anchor='mm')
def box(x,y,w,h,c,r=10,k=ink,z=4):
    b.d.rounded_rectangle((*xy(x-w/2,y-h/2),*xy(x+w/2,y+h/2)),radius=round(2*r),fill=c,outline=k,width=round(z*2))
def stroke(path,c,w,border=4):
    line(path,ink,w+border*2);line(path,c,w)
def arm(a,h,c='#29243c'):
    x,y=h;u,v=a
    stroke([a,h],c,53);stroke([(x*.76+u*.24,y*.76+v*.24),h],cream,48,3)
    oval(x,y,32,32,skin,ink,4)
def grip(x,y,side=1):
    for j in range(3):stroke([(x+side*5,y-14+j*14),(x-side*12,y-12+j*14)],skin,13,2)
def pulse(x,y,r):
    for i in range(7):
        a=i*pi/4+.19
        line([(x+r*cos(a),y+r*sin(a)),(x+1.42*r*cos(a),y+1.42*r*sin(a))],cream,4)
def phone(x,y,w,h,on=True):
    box(x,y,w,h,'#2d2d43',19);box(x,y+1,w-14,h-15,'#fff8e9' if on else '#303046',14,'#0c0a16',2)
    box(x,y-h/2+12,39,8,ink,4,None);box(x,y+h/2-15,48,3,'#9596a1',1,None)
def heart(x,y,r):
    path=[(x+r*sin(a)**3,y-r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in np.linspace(0,2*pi,42)]
    poly(path,'#f34664','#841531',2);oval(x-.37*r,y-.39*r,r*.18,r*.13,'#ffdae1')
def bird(im,p,royal):
    wave=sin(2*pi*p);bob=sin(6*pi*p);x=477+9*wave;y=502+7*bob
    for u in (431,510):
        stroke([(u,693),(u+7,753),(u+37,755)],'#f69e46',12,3)
        line([(u+9,751),(u-8,761)],'#f69e46',8)
    for j in range(3):stroke([(406,664),(284+8*j,594+29*j+wave*11)],'#b9cae8',28)
    oval(x-14,638,141,95,'#c7d8e8',ink,5);oval(x+41,635,87,84,'#fff5dc')
    for j in range(3):
        stroke([(x-21,634+j*13),(x-161+22*j,636+24*j-17*wave)],['#97b3d3','#758cb1','#546c98'][j],39,3)
    face(im,x+27,y,254,6*wave,1-ease(p,.41,.44)+ease(p,.44,.48),0,royal)
    for j in (-1,1):star(x+177*j,y+24*j,11+6*wave*j,gold)
def absent(im,p,royal):
    if royal:return bird(im,p,True)
    box(477,644,243,367,'#451128',72,'#341120',10);box(477,644,231,353,'#831836',69,'#ebaf62',6)
    box(477,644,207,330,'#63112a',62,'#af4c47',3)
    for j in range(3):
        for k in range(2):oval(414+64*j,530+80*k,6,6,'#cc6f53','#43112b',2)
    box(477,644,192,60,'#fff0bf',5,'#ad703a',4);txt(477,642,'获奖席',33,'#692037')
    lift=ease(p,.19,.37);lit=ease(p,.36,.41);x=467+10*lift;y=1080-482*lift
    arm((244,852),(x-110,y+87),'#373049');phone(x,y,237,322,lit>.08)
    if lit>.08:
        face(im,x,y-48,146,0,1)
        txt(x,y+48,order['昵称'],25,ink,198)
        box(x,y+100,209,51,'#8be4af',14,None);txt(x,y+98,order['消息'],30,ink,192)
        if .4<p<.49:pulse(x+108,y-135,29)
    grip(x-113,y+82,-1)
def dressed(x,y):
    b.suit()
    stroke([(x,y+44),(478,656)],'#ca7e61',63,3)
    poly([(432,667),(476,699),(438,691)],cream,ink,2)
    poly([(524,667),(476,699),(522,691)],cream,ink,2)

def love(im,p,royal):
    reply=ease(p,.254,.29)-ease(p,.87,.98);laugh=ease(p,.37,.54)-ease(p,.81,.95)
    dressed(479,489-18*laugh);face(im,479+14*laugh,489-18*laugh+3*cos(p*4*pi),300,-5-9*laugh,.11+.89*reply-.32*laugh,laugh,royal)
    x=466+12*laugh;y=715-39*laugh
    arm((329,806),(x-119,y+25));arm((613,816),(x+118,y+41))
    phone(x,y,258,158);grip(x-122,y+29,-1);grip(x+121,y+42)
    if reply>.4:
        box(x-28,y-31,136,41,'#98e7b3',13,None);txt(x-28,y-33,order['来信'],25,ink,121)
        heart(x+83,y-31,17)
    else:txt(x,y-30,'对方正在输入…',18,'#797587')
    draft=order['草稿'];count=round(len(draft)*key(p,(0,.54),(.126,1),(.30,1),(.475,0),(.84,0),(1,.54)))
    box(x,y+24,215,46,'#fff',8,'#c0bbb6',2);txt(x,y+22,draft[:count]+'|',25,ink,197)
    stroke([(x+118,y+41),(x+96-23*laugh,y+23+5*sin(24*pi*p))],skin,19,3)
    if laugh>.02:
        # Fingers curl around both ends when she hugs the phone.
        for side in (-1,1):
            for j in range(3):
                stroke([(x+side*121,y+37+j*13),(x+side*(115-47*laugh+j*4),y+30+j*13)],'#ffc29a',13,2)
    if .27<p<.37:pulse(x+119,y-74,22)
    for j in range(3):
        v=(p-.39-j*.088)/.34
        if 0<v<1:heart(478+(-1)**j*(129+v*30),563-155*v,2+22*sin(v*pi))

def glass(x,y,side):
    arm((x-82*side,752),(x,y+99),'#29243c' if side>0 else '#27595a')
    oval(x,y+131,33,7,cream,ink,3);stroke([(x,y+131),(x,y+44)],'#f9d689',8,3)
    path=bez((x-40,y),((x-42,y+90),(x+42,y+90),(x+40,y)))
    poly(path,cream,ink,4);poly(bez((x-35,y+15),((x-29,y+79),(x+29,y+79),(x+35,y+15))),'#ae123a')
    oval(x,y,40,6,'#ffefc2',ink,3);oval(x,y+17,34,5,'#ed4d4d');line([(x-25,y+22),(x-20,y+39)],'#ffd8c5',4)
    grip(x-13*side,y+96,-side)

def toast(im,p,royal):
    b.suit();box(481,835,587,135,'#621227',8,ink,5);line([(206,782),(756,782)],gold,5)
    stroke([(302,739),(457,738)],'#383248',70)
    face(im,402,613+3*sin(4*pi*p),276,42,.015,0,royal)
    k=key(p,(0,0),(.226,0),(.384,1),(.446,.84),(.61,.8),(.79,0))
    h=key(p,(0,0),(.052,0),(.264,1),(.38,1),(.534,.88),(.73,0))
    glass(794-159*h,639-106*h,-1);glass(528+27*k,639-106*k,1)
    if .378<p<.49:pulse(595,529,12+180*(p-.38))
    txt(318,466+sin(6*pi*p)*8,'Z',32,cream);txt(294,434+sin(6*pi*p)*12,'z',24,gold)

def feed(x,y,p):
    phone(x,y,129,207)
    box(x,y+4,109,164,'#23233c',10,None)
    shift=round(156*(ease(p,.439,.54)-ease(p,.82,.94)))
    for i in (0,1):
        v=y+4+156*i-shift;top=max(y-73,v-78);bot=min(y+81,v+78)
        if bot<=top:continue
        box(x,(top+bot)/2,102,bot-top,['#924c81','#35768c'][i],2,None)
        if abs(v-y)<50:
            oval(x,v,26,26,'#f8c264');poly([(x-7,v-13),(x+14,v),(x-7,v+13)],cream)
    line([(x-39,y+69),(x+21,y+69)],cream,3)
def late(im,p,royal):
    drop=key(p,(0,0),(.19,.17),(.294,1),(.36,-.19),(.48,.05),(.68,0),(1,0))
    nod=key(p,(0,0),(.26,1),(.358,-.39),(.52,0),(.83,0),(1,0))
    awake=key(p,(0,.33),(.14,.02),(.299,.01),(.345,1),(.632,1),(1,.33))
    dressed(451+12*nod,518+35*nod);face(im,451+12*nod,518+35*nod,293,-5-8*nod,awake,0,royal)
    x=589-57*drop;y=578-34*drop+4*sin(2*pi*p)
    arm((627,810),(x+44,y+66));feed(x,y,p);grip(x+55,y+65)
    swipe=ease(p,.421,.525)-ease(p,.586,.742)
    arm((356,809),(x-98,y+137-72*swipe));stroke([(x-98,y+137-72*swipe),(x-18,y+63-110*swipe)],skin,22,3)
    oval(x-85,y+123-78*swipe,16,16,skin)
    if .292<p<.383:pulse(x-68,y-12,22)
    box(386,708,135,54,'#26213e',17,'#a1cae7',3);txt(386,706,order['时间'],32,'#b6e8ff')
def alarm(x,y,p,down):
    for side in (-1,1):
        stroke([(x+side*34,y+40),(x+side*45,y+63)],gold,10)
        oval(x+side*42,y-41,28,18,'#dc2c39',ink,4)
    box(x,y-61+down*11,42,15,gold,7,ink,3)
    oval(x,y,63,62,'#b41936',ink,4);oval(x,y,52,51,cream,ink,3)
    for i in range(12):oval(x+43*sin(i*pi/6),y-43*cos(i*pi/6),2.4,2.4,ink)
    line([(x-14,y+24),(x,y),(x,y-33)],ink,5);oval(x,y,5,5,'#d51a2f')
    box(x,y+27,72,23,'#312035',7,None);txt(x,y+26,order['闹钟'],18,cream,69)
    if down<.05 and p<.33:
        for side in (-1,1):
            for j in (0,1):line([(x+side*(68+j*12),y-36),(x+side*(79+j*12),y-50)],gold,4)

def sleep(im,p,royal):
    press=ease(p,.194,.355)-ease(p,.405,.556)
    tuck=ease(p,.478,.64)-ease(p,.85,1)
    peek=ease(p,.14,.25)-ease(p,.33,.429)
    box(455,553,306,296,'#ffe6c9',66,'#965a44',6)
    face(im,444,527-16*peek+27*tuck,268,9+6*tuck,.59*peek,0,royal)
    box(457,792,386,320,'#48769a',73,ink,6)
    y=618-83*tuck+4*sin(p*4*pi)
    edge=bez((268,743),((284,y-24),(351,y-48),(451,y-13)),((530,y+17),(608,y-8),(645,718)))
    poly(edge+[(639,914),(272,914)],'#507ca6',ink,4)
    stroke(edge,'#a9dbee',32)
    for j in range(5):
        u=319+j*53;v=y+57+17*(j%2)
        star(u,v,12,cream);star(u+22,v+54,7,'#a6cdea')
    hit=ease(p,.306,.353)-ease(p,.387,.437)
    u=596+sin(66*pi*p)*4*(p<.338);v=688
    alarm(u,v,p,hit)
    # Reach out of the fold, meet the button, catch the hem on the way home.
    a=key(p,(0,0),(.128,0),(.303,1),(.392,1),(.536,.34),(.65,.29),(.715,0))
    if a>.008:
        x=450+145*a;z=key(p,(0,674),(.128,674),(.27,555),(.35,614),(.39,614),(.516,590),(.653,531),(.715,578))
        stroke([(423,y+5),(x-25,z+8)],'#34608d',38)
        oval(x-5,z,30,24,skin,ink,3)
        for j in range(3):stroke([(x-17+13*j,z),(x-15+13*j,z+16)],skin,12,2)
        if hit>.6:star(631,606,12,cream)

def laptop(x,y,sheet,p):
    box(x,y,274,163,'#36405c',11,ink,5);box(x,y-1,248,136,'#fffdf3',4,ink,2)
    if sheet:
        box(x,y-52,246,31,'#227758',2,None);txt(x-54,y-53,'工作进度',17,'#fff')
        for j in range(6):line([(x-122,y-33+18*j),(x+122,y-33+18*j)],'#9aaead',1)
        for j in range(5):line([(x-81+42*j,y-35),(x-81+42*j,y+60)],'#9aaead',1)
        for j in range(5):
            for k in range(4):line([(x-116+k*42,y-25+18*j),(x-99+k*42+6*sin(j+k),y-25+18*j)],'#486666',4)
        for j in range(3):box(x+83+j*13,y+41-j*9,9,29+j*18,'#25a374',1,None)
    else:
        box(x,y-1,246,133,'#614592',3,None)
        # Cartoon cat clip, with a moving seek bar and like button.
        yy=y-2+sin(12*pi*p)*7
        for s in (-1,1):poly([(x+s*42,yy-4),(x+s*45,yy-49),(x+s*10,yy-27)],'#ffc15e',ink,3)
        oval(x,yy,45,35,'#ffb449',ink,3)
        for s in (-1,1):oval(x+s*16,yy-3,5,6,ink)
        poly([(x-5,yy+6),(x+5,yy+6),(x,yy+11)],ink)
        heart(x+91,y-22,14+2*sin(10*pi*p));poly([(x-102,y-11),(x-82,y),(x-102,y+12)],cream)
        line([(x-101,y+48),(x+98,y+48)],cream,3);line([(x-101,y+48),(x+10+65*sin(2*pi*p),y+48)],'#ff3659',5)
    poly([(x-136,y+78),(x+136,y+78),(x+159,y+107),(x-159,y+107)],'#ccd4e1',ink,4)
    for j in range(11):line([(x-107+21*j,y+89),(x-95+21*j,y+89)],'#363247',6)
def work(im,p,royal):
    lean=ease(p,.075,.273)-ease(p,.601,.749)
    switch=ease(p,.265,.35)-ease(p,.76,.856)
    tap=sin(pi*ease(p,.189,.314))+sin(pi*ease(p,.713,.81))
    dressed(435-5*switch,513-40*switch);face(im,435-5*switch,513-40*switch,263,-13+17*switch,.42+.58*switch,.8*(1-switch),royal)
    if lean>0:b.guest(854-242*lean,497-43*lean,-1,lean,True)
    laptop(464,685,.277<=p<.785,p)
    arm((625,826),(610,752-tap*22));stroke([(612,756-22*tap),(552,753+20*tap)],skin,17,3)
    if .279<p<.34:star(552,774,15,cream)

def act(im,p,mode):
    b.start(im);royal=mode!='hall'
    if not royal and STYLE==5:p=min(p,.59)
    if not royal and STYLE==1:p=min(p,.69)
    if not royal and STYLE==4:p=min(p,.78)
    if not royal and STYLE==3:p=min(p,.76)
    [absent,love,toast,late,sleep,work][STYLE](im,p,royal)

def rig(p,chat=False):
    im=b.layer(960,980);act(im,p,'chat' if chat else 'card')
    cx,cy,w=[(478,525,586),(478,510,607),(478,575,563),(478,508,580),(470,555,570),(471,503,610)][STYLE]
    im=im.crop(((cx*2-w),(cy*2-w),cx*2+w,cy*2+w))
    return im.resize((720,720),Image.Resampling.LANCZOS)
