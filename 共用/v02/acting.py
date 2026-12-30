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
def face(im,x,y,w,rot=0,eyes=1,smile=0,royal=False,turn=0,hearts=0):
    angle=rot+cal['旋转'];scale=w/382*cal['缩放'];x+=cal['横移'];y+=cal['纵移']
    m=cv2.getRotationMatrix2D((191,203),angle,scale*b.S)
    pad=round(382*scale*1.41);m[:,2]+=np.array([pad,pad])-[191,203]
    src=pose(round(eyes,2),round(smile*.53,2))
    if abs(turn)>.001:
        # The nose leads the face; the hair silhouette hardly moves.
        dx=turn*(34*bell(177,256,112,149)+11*bell(183,285,41,49))
        for u,v in ((114,230),(218,211)):dx+=turn*6*bell(u,v,24,14)
        src=cv2.remap(src,X-dx,Y+turn*.038*(X-188),cv2.INTER_CUBIC)
    a=cv2.warpAffine(src,m,(pad*2,pad*2),flags=cv2.INTER_CUBIC)
    # Lower edge contact shadow on the collar and the pillow, derived from alpha.
    alpha=cv2.GaussianBlur(cv2.resize(a[:,:,3],(pad//2,pad//2)),(0,0),3)
    shadow=Image.new('RGBA',(2*pad,2*pad),'#280e1c')
    shadow.putalpha(Image.fromarray(cv2.resize(alpha,(pad*2,pad*2))//2))
    blit(im,shadow,x+2,y+8)
    if royal:
        edge=cv2.dilate(a[:,:,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
        rim=Image.new('RGBA',(2*pad,2*pad),'#fff3cb');rim.putalpha(Image.fromarray(edge));rim.alpha_composite(Image.fromarray(a))
        patch=rim
    else:patch=Image.fromarray(a)
    blit(im,patch,x,y)
    if hearts>.01:
        for u,v in [(114,230),(218,211)]:
            ux,uy=(m@np.array([u,v,1])-pad)/2
            heart(x+ux,y+uy,29*hearts)
            if hearts>.82:star(x+ux-13,y+uy-14,6,cream)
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
def arm(a,h,c='#282338'):
    x,y=h;u,v=a
    # Sleeve and cuff inherit the wrist tangent, fingers are drawn over props.
    length=max(1,((u-x)**2+(v-y)**2)**.5);tx=(u-x)/length;ty=(v-y)/length
    def along(q,r=0):return (x+q*tx-r*ty,y+q*ty+r*tx)
    stroke([a,along(24)],c,57,3)
    line([along(length*.94,-14),along(28,-14)],'#46415b' if c=='#282338' else '#47657a',8)
    stroke([along(min(43,length*.78)),along(24)],cream,48,3)
    oval(x,y,30,29,'#d5896b',ink,3);oval(x-2,y-5,26,21,skin)
def grip(x,y,side=1):
    for j in range(3):
        a=y-13+j*13;u=x-side*(14-j*2)
        stroke([(x+side*6,a),(u,a-2)],'#f8b691',13,2)
        line([(x+side*5,a-3),(u,a-5)],'#ffd0a6',3)
def pulse(x,y,r):
    for i in range(7):
        a=i*pi/4+.19
        line([(x+r*cos(a),y+r*sin(a)),(x+1.42*r*cos(a),y+1.42*r*sin(a))],cream,4)
def phone(x,y,w,h,on=True):
    box(x,y+4,w+3,h+4,'#514153',20);box(x,y,w,h,'#343046',19,'#10101b',3);box(x,y+1,w-14,h-15,'#fff8e9' if on else '#303046',14,'#0c0a16',2)
    box(x,y-h/2+12,39,8,ink,4,None);box(x,y+h/2-15,48,3,'#9596a1',1,None)
def heart(x,y,r):
    path=[(x+r*sin(a)**3,y-r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in np.linspace(0,2*pi,42)]
    poly(path,'#ff2952','#791437',2);oval(x-.37*r,y-.39*r,r*.18,r*.13,'#ffdae1')
def tux(x,y,lean=0):
    # Moving collar hides the lower cutout. Entire yoke follows the head.
    cx=478+lean*.65;top=y+88
    coat=bez((cx-174,1035),((cx-183,top+65),(cx-164,top+25),(cx,top+25)),((cx+164,top+25),(cx+186,top+65),(cx+174,1035)))
    poly(coat,'#201e32',ink,5)
    for j in (0,1):oval(cx,top+268+j*43,6,6,'#d7b574',ink,2)
    poly([(cx-87,top+58),(cx,top+8),(cx+87,top+58),(cx,top+253)],'#ffe8c2',ink,4)
    poly([(x-45,y+37),(x+47,y+37),(cx+44,top+58),(cx,top+85),(cx-46,top+58)],'#c07556',ink,3)
    for s in (-1,1):
        poly([(cx+s*51,top+27),(cx+s*122,top+70),(cx+s*94,top+86),(cx+s*133,top+111),(cx,top+253)],'#413c53',ink,4)
        line([(cx+s*50,top+32),(cx+s*110,top+69)],'#665877',3)
        poly([(cx+s*44,top+32),(cx+s*65,top+63),(cx+s*44,top+108),(cx,top+82)],'#fff5d9','#956446',2)
        poly([(cx,top+83),(cx+s*44,top+64),(cx+s*40,top+105)],'#ad1830',ink,3)
    oval(cx,top+85,12,13,'#ea4144',ink,3)
def crest(x,y,r):
    for q in (-1,1):
        line([(x+q*r,y-7),(x+q*(r+11),y-18)],cream,4)
        line([(x+q*r,y+3),(x+q*(r+17),y+1)],gold,4)
def bird(im,p,royal):
    wave=sin(2*pi*p);bob=sin(6*pi*p);x=477+13*wave;y=502+7*bob
    for u in (431,510):
        stroke([(u,693),(u+7,753),(u+37,755)],'#f69e46',12,3)
        line([(u+9,751),(u-8,761)],'#f69e46',8)
    for j in range(3):stroke([(406,664),(284+8*j,594+29*j+wave*11)],'#b9cae8',28)
    oval(x-14,638,141,95,'#c7d8e8',ink,5);oval(x+41,635,87,84,'#fff5dc')
    wing=bez((x+2,624),((x-38,575),(x-124,612),(x-159,676-14*wave)),((x-57,717),(x+26,696),(x+2,624)))
    poly(wing,'#899dbf',ink,4)
    for j in range(3):line(bez((x-102+21*j,640),((x-99+21*j,652),(x-111+21*j,664),(x-121+21*j,666))),'#435373',5)
    line([(x-16,622),(x-44,614)],'#c8deea',6)
    face(im,x+27,y,254,6*wave,1-ease(p,.41,.44)+ease(p,.44,.48),0,royal)
    for j in (-1,1):star(x+177*j,y+24*j,11+6*wave*j,gold)
def absent(im,p,royal):
    if royal:return bird(im,p,True)
    box(477,644,243,367,'#451128',72,'#341120',10);box(477,644,231,353,'#831836',69,'#ebaf62',6)
    box(477,644,207,330,'#63112a',62,'#af4c47',3)
    for j in range(3):
        for k in range(2):oval(414+64*j,530+80*k,6,6,'#cc6f53','#43112b',2)
    box(477,644,192,60,'#fff0bf',5,'#ad703a',4);txt(477,642,'获奖席',33,'#692037')
    lift=ease(p,.19,.37);lit=ease(p,.36,.41);x=444+33*lift;y=1072-480*lift-10*sin(pi*lift)
    arm((244,852),(x-110,y+87),'#373049');phone(x,y,237,322,lit>.08)
    if lit>.08:
        oval(x,y-49,77,77,'#e6e3de');face(im,x,y-48,129,0,1)
        txt(x,y+48,order['昵称'],25,ink,198)
        box(x,y+100,209,51,'#8be4af',14,None);txt(x,y+98,order['消息'],30,ink,192)
        if .4<p<.49:pulse(x+108,y-135,29)
    grip(x-113,y+82,-1)
    stroke([(x-125,y+62),(x-103,y+42)],skin,16,2)

def love(im,p,royal):
    # A cold draft, one incoming message, backspace, then an enthusiastic reply.
    arrive=ease(p,.225,.266)-ease(p,.872,.942)
    spark=key(p,(0,0),(.267,0),(.313,1.13),(.36,.98),(.50,1.08),(.59,1),(.83,1),(.915,0))
    sit=key(p,(0,0),(.25,0),(.329,1.17),(.40,.88),(.58,1),(.84,1),(.96,0))
    tap=sin(p*34*pi)*(.1+.9*(ease(p,.29,.34)-ease(p,.597,.64)))
    x=476+6*sin(2*pi*p)+9*sit;y=492-20*sit+2*cos(6*pi*p)
    tux(x,y,10*sit);face(im,x,y,271,-3-7*sit,.15+.85*arrive,.84*sit,royal,hearts=spark)
    x=478+4*sin(4*pi*p);y=704-5*sit+1.8*tap
    for s in (-1,1):arm((477+s*137,813),(x+s*139,y+22))
    phone(x,y,308,166)
    if arrive>.04:
        u=x-57-30*(1-arrive)
        box(u,y-32,126,44,'#dedee8',14,None);txt(u,y-34,order['来信'],27,ink,110)
        if .258<p<.335:crest(x+76,y-34,27)
    else:txt(x,y-32,'对方正在输入…',19,'#736e86')
    draft=order['草稿'];reply=order['回复']
    if p<.49:msg=draft[:round(len(draft)*(1-ease(p,.325,.479)))]
    elif p<.93:msg=reply[:round(len(reply)*(ease(p,.503,.624)-ease(p,.871,.93)))]
    else:msg=draft[:round(len(draft)*ease(p,.938,.985))]
    sent=.62<=p<.89
    box(x,y+26,260,51,'#88e4ac' if sent else '#fff',11,'#c6cac8',2)
    txt(x,y+24,msg+('' if sent else '│'),31 if sent else 25,ink,222)
    grip(x-146,y+27,-1);grip(x+147,y+23,1)
    stroke([(x+153,y+43),(x+119-8*tap,y+48+5*tap)],skin,18,2)
    if .26<p<.87:
        for j in range(4):
            v=(p-.272-j*.085)/.32
            if 0<v<1:heart(477+(-1)**j*(118+v*38),549-197*v,2+22*sin(v*pi))

def glass(x,y,side):
    arm((x-116*side,737),(x,y+99),'#29243c' if side>0 else '#27595a')
    oval(x,y+131,33,7,cream,ink,3);stroke([(x,y+131),(x,y+44)],'#f9d689',8,3)
    path=bez((x-40,y),((x-42,y+90),(x+42,y+90),(x+40,y)))
    poly(path,cream,ink,4);poly(bez((x-35,y+15),((x-29,y+79),(x+29,y+79),(x+35,y+15))),'#ae123a')
    oval(x,y,40,6,'#ffefc2',ink,3);oval(x,y+17,34,5,'#ed4d4d');line([(x-25,y+22),(x-20,y+39)],'#ffd8c5',4)
    grip(x-9*side,y+96,-side)
    stroke([(x+side*19,y+83),(x+side*5,y+91)],'#ffc39b',15,2)

def toast(im,p,royal):
    b.suit();box(481,835,587,135,'#621227',8,ink,5);line([(206,782),(756,782)],gold,5)
    stroke([(292,731),(453,732)],'#383248',68)
    line([(299,707),(400,710)],'#544861',5)
    face(im,397,608+4*sin(4*pi*p),265,39+1.2*sin(4*pi*p),.015,0,royal)
    k=key(p,(0,0),(.226,0),(.384,1),(.446,.84),(.61,.8),(.79,0))
    h=key(p,(0,0),(.052,0),(.264,1),(.39,1),(.534,.88),(.73,0))
    glass(834-199*h,639-106*h,-1);glass(534+21*k,639-106*k,1)
    if .378<p<.49:pulse(595,529,12+180*(p-.38))
    txt(318,466+sin(6*pi*p)*8,'Z',32,cream);txt(294,434+sin(6*pi*p)*12,'z',24,gold)

def late(im,p,royal):
    # Tilt up the lock screen, double take, set an absurdly short bedtime.
    lift=ease(p,.05,.24)-ease(p,.813,.965)
    shock=key(p,(0,0),(.225,0),(.305,1.18),(.364,.86),(.47,1),(.61,.14),(.77,.25),(.94,0))
    decide=ease(p,.438,.57)-ease(p,.799,.915)
    blink=ease(p,.35,.378)-ease(p,.378,.405)
    x=469-13*lift;y=505+5*sin(4*pi*p)-27*shock+8*decide
    tux(x,y,-14*lift);face(im,x,y,272,-3-8*lift+8*shock,(.17+.81*min(1,shock))*(1-blink),.57*decide,royal,turn=.38*lift)
    x=509-16*lift;y=749-52*lift+3*sin(4*pi*p)
    arm((622,819),(x+98,y+35));phone(x,y,221,179)
    box(x,y+1,199,148,'#171842',12,None);box(x,y-63,37,7,'#090b23',3,None)
    when=order['时间'];h,m=map(int,when.split(':'));dt=order['延后分钟'];later=(60*h+m+dt)%1440
    txt(x,y-33,when,45,'#f3f8ff',159)
    if lift<.61:
        box(x,y+26,160,42,'#343669',10,None);txt(x,y+25,'已是凌晨',21,'#dadfef')
    elif decide>.52:
        box(x,y+29,174,54,'#65e7c1',13,None)
        txt(x,y+27,f'{later//60:02}:{later%60:02} 睡',27,'#0c2642',163)
    else:
        box(x,y+29,176,54,'#484f85',13,None);txt(x,y+26,f'再熬{dt}分钟',24,'#f5f4ff',160)
    grip(x+104,y+32)
    press=key(p,(0,0),(.31,0),(.48,1),(.51,1),(.65,0))
    u=x-132+56*press;v=y+62-14*press
    arm((347,819),(u,v))
    stroke([(u+6,v-9),(u+26+27*press,v-22)],'#ffc19b',21,3)
    if .24<p<.438:
        txt(595,430-15*shock,'！',59,'#ffe178');star(572,406,8,cream)
    if .51<p<.59:crest(x,y+29,114)

def clock(im,x,y,p,angle,squash,ringing):
    small=b.layer(212,208);b.start(small)
    for s in (-1,1):
        kick=5*sin(34*pi*p)*s
        stroke([(106+s*24,138),(106+s*37,161+kick)],gold,9,3)
        oval(106+s*39,161+kick,13,7,'#bf292e',ink,3)
        oval(106+s*36,59,25,18,'#e03534',ink,4)
        line([(106+s*26,49),(106+s*38,46)],'#ffb05e',4)
    stroke([(106,60),(106+10*sin(38*pi*p),40)],cream,7,2)
    oval(106+10*sin(38*pi*p),38,10,7,gold,ink,2)
    oval(106,102,60,58,'#c12233',ink,4);oval(106,102,49,48,'#fff0bb',ink,3)
    for j in range(12):oval(106+42*sin(j*pi/6),102-40*cos(j*pi/6),2,2,'#9c583a')
    for s in (-1,1):
        oval(106+s*16,92,5,8,ink);line([(106+s*8,83),(106+s*24,77)],ink,4)
    oval(106,109,10,10 if ringing else 6,'#69182a',ink,2)
    box(106,130,68,20,ink,6,None);txt(106,129,order['闹钟'],16,cream,62)
    b.start(im)
    small=small.resize((round(424*(1+.1*squash)),round(416*(1-.11*squash))),Image.Resampling.LANCZOS)
    blit(im,small.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True),x,y)
    if ringing:
        for s in (-1,1):
            for j in (0,1):
                u=x+s*(72+j*16);v=y-30
                stroke([(u,v+14),(u+s*9,v),(u+s*3,v-4),(u+s*14,v-20)],'#ffd557',5,1.5)

def slap_hand(x,y,reach):
    # Outstretched palm and fingers share a contact target.
    oval(x,y,33,24,skin,ink,3)
    for j in range(3):
        v=y-14+j*14
        stroke([(x+9,v),(x+reach-6*abs(j-1),v-5)],'#ffbe95',14,2)
    oval(x+2,y,20,19,'#ffbe95');stroke([(x-13,y-12),(x-4,y-29)],skin,15,2)

def sleep(im,p,royal):
    # Three landings. The third compresses the quilt; a side swipe launches the clock.
    tuck=ease(p,.626,.762)-ease(p,.868,.984)
    peek=ease(p,.318,.395)-ease(p,.445,.525)
    phase=min(p,.45)/.15;hop=sin(pi*phase)**2
    bounce=hop**.68;dent=(1-hop)**5 if p<=.46 else ease(p,.954,.989)
    box(453,539,307,291,'#f8dec2',62,'#804534',5)
    box(453,539,281,264,'#ffefd4',52,'#eac39a',3)
    face(im,432-5*peek,515+8*dent+15*tuck+3*sin(p*4*pi),251,12-7*peek,.04+.41*peek,0,royal)
    y=632-100*tuck+5*sin(4*pi*p)+6*dent
    hem=bez((258,778),((278,y+7),(333,y-37),(445,y-4)),((529,y+14),(635,y-41),(673,733)))
    poly(hem+[(685,982),(244,982)],'#305c94',ink,5)
    poly(hem+[(668,790),(562,786),(465,850),(329,825),(274,839)],'#5287b8')
    for j in range(6):
        u=311+j*60;v=y+55+15*(j%2)
        star(u,v,10,'#ffe4a6');star(u+15,v+50,7,'#a4dfee')
    stroke(hem,'#81b8d4',36);line([(u,v-9) for u,v in hem[3:-3]],'#c5e9ec',9)
    fly=max(0,p-.46);u=553+9*sin(12*pi*p)+fly*2680
    v=650-112*bounce+7*dent-1770*fly+4300*fly**2
    if p>=.89: # drop back from above at the GIF boundary
        k=1-ease(p,.89,.972);u=553+80*k;v=657-660*k;fly=-k*.14;dent=1-k
    if p<.61 or p>=.905:
        if p<.47 or p>.955:oval(553,717,47-21*bounce,8-4*bounce,'#325684')
        clock(im,u,v,p,10*sin(p*32*pi)-fly*1840,dent,p<.451 or p>.963)
    # Keep the arm behind the upper edge until it comes out, then tuck the fingers over it.
    show=ease(p,.301,.39)-ease(p,.58,.64)
    if show>.01:
        x=key(p,(0,310),(.31,310),(.39,324),(.419,307),(.46,457),(.501,570),(.548,529),(.64,421))
        z=key(p,(0,679),(.32,679),(.415,597),(.46,648),(.515,640),(.633,637))
        path=bez((333,687),((305,656),(x-68,z+12),(x-11,z)))
        stroke(path,'#97c8e7',37*show,3)
        hand=b.layer(180,156);b.start(hand);slap_hand(90,78,34)
        b.start(im);blit(im,hand.resize((max(1,round(360*show)),max(1,round(312*show))),Image.Resampling.LANCZOS),x,z)
    if .45<=p<.52:
        star(492,646,38*sin(pi*(p-.45)/.07),'#ffdc58');star(492,646,17,cream)
        for j in range(3):line([(363,610+21*j),(417,620+18*j)],'#fff0bd',4)
    if .585<p<.827:
        a=ease(p,.585,.635)-ease(p,.764,.827)
        x=431+32*(1-a);v=y+3+12*(1-a)
        if a>.02:
            for j in range(3):stroke([(x+j*14,v-18*a),(x+3+j*14,v+5*a)],skin,11*a+2,2)
    if tuck>.6:
        txt(553,424-8*sin(10*p),'Z',33,cream);txt(577,393-6*sin(11*p),'z',24,gold)

def pet(im,p,royal):
    # Eyes dart first. Shoulders follow, then settle back around the fish.
    def glance(t):return key(t,(0,0),(.106,-1),(.194,-1),(.286,1),(.368,1),(.462,0),(1,0))
    g=glance(p);lean=glance(max(0,p-.029));cuddle=ease(p,.39,.506)-ease(p,.85,.98)
    wave=sin((p-.462)*6*pi)*cuddle
    x=471+lean*64+wave*7;y=489-21*abs(lean)+cuddle*28+4*sin(4*pi*p)
    tux(x,y,lean*57);face(im,x,y,254,-2-lean*15+wave*4,1-.75*cuddle,.63*cuddle,royal,turn=g)
    # The curve used by the palm is the fish's actual dorsal outline.
    fx=476+wave*4;fy=700+3*cos(6*pi*p)+4*cuddle
    def back(t):return fy-67*max(0,1-((t-fx)/132)**2)**.5
    arm((638,802),(552,754))
    flick=sin(12*pi*p)*(.35+.65*cuddle)
    tail=bez((fx-93,fy),((fx-125,fy-21),(fx-174,fy-48+16*flick),(fx-201,fy-47+15*flick)),((fx-188,fy-11),(fx-175,fy+4),(fx-187,fy+48+15*flick)),((fx-137,fy+39),(fx-120,fy+16),(fx-93,fy)))
    poly(tail,'#ee8040',ink,4)
    for j in (-1,0,1):line([(fx-121,fy),(fx-168,fy+j*27+flick*10)],'#ad4831',3)
    oval(fx,fy,133,68,'#159994',ink,4)
    oval(fx+4,fy+10,125,54,'#70d5bf')
    poly(bez((fx-105,fy+33),((fx-13,fy+3),(fx+44,fy+39),(fx+122,fy+8)),((fx+97,fy+74),(fx-60,fy+83),(fx-105,fy+33))),'#fff0bf')
    for j in range(5):
        u=fx-87+25*j
        for k in range(2):
            v=fy-14+k*20-7*(j%2)
            line(bez((u,v-6),((u-12,v-3),(u-10,v+7),(u,v+9))),'#2e9e90',3)
    poly(bez((fx+30,fy+12),((fx+5,fy+9),(fx-12,fy+19),(fx-23,fy+38)),((fx+9,fy+45),(fx+35,fy+37),(fx+30,fy+12))),'#ff9954',ink,3)
    line(bez((fx+54,fy-41),((fx+38,fy-8),(fx+45,fy+27),(fx+57,fy+37))),'#136666',4)
    if cuddle>.64:
        line(bez((fx+70,fy-15),((fx+77,fy-31),(fx+89,fy-31),(fx+95,fy-16))),ink,5)
        oval(fx+85,fy+4,11,5,'#ff9382')
    else:
        oval(fx+84,fy-14,16,16,cream,ink,3);oval(fx+84+5*g,fy-15,7,9,ink);oval(fx+86+5*g,fy-19,3,3,'white')
    line(bez((fx+102,fy+8),((fx+109,fy+17),(fx+119,fy+18),(fx+127,fy+7))),ink,4)
    # Palm under belly, fingertips wrapped around the near edge.
    for j in range(3):stroke([(525+14*j,764),(527+14*j,745+j*2)],skin,14,2)
    oval(547,767,25,10,skin)
    u=fx-79+87*cuddle+51*wave;v=back(u)+4
    path=bez((307,765),((274,713),(u-84,v-12),(u-16,v-12)))
    stroke(path,'#2f2a42',49,3);stroke(path[-5:],'#fff1cc',41,3)
    oval(u+7,v+8,35,11,'#187e78')
    oval(u,v-10,32,21,skin,ink,3)
    for j in range(3):
        jx=u+6+11*j;stroke([(jx,v-13),(jx+7,back(jx+7)+5+j)],'#ffc194',13,2)
    oval(u+9,v-13,19,10,'#ffc194')
    if cuddle>.3:
        for t in (0,.32):
            q=(p-.46-t)/.21
            if 0<q<1:heart(597+18*q,615-55*q,13*sin(pi*q)+2)

def act(im,p,mode):
    b.start(im);royal=mode!='hall'
    if mode!='chat':p=min(p,[.97,.823,.935,.763,.849,.935][STYLE])
    [absent,love,toast,late,sleep,pet][STYLE](im,p,royal)

def rig(p,chat=False):
    im=b.layer(960,980);act(im,p,'chat' if chat else 'card')
    cx,cy,w=[(478,525,586),(478,514,592),(478,575,563),(475,536,592),(470,556,570),(471,514,590)][STYLE]
    im=im.crop(((cx*2-w),(cy*2-w),cx*2+w,cy*2+w))
    return im.resize((720,720),Image.Resampling.LANCZOS)
