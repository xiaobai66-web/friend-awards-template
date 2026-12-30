from pathlib import Path
import sys, math, subprocess, random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import cv2
from math import sin,cos,pi
from functools import lru_cache
from config import FILE, DIR, STYLE, order
FPS=24
FRAMES=126
LOCK=52
LOOK=71
CALL=89
S=2
W,H=960,1280
ink='#160f21'; gold='#f7be60'; cream='#fff0c9'; wine='#82122b'
cv2.setNumThreads(3)
def ease(t,a,b):
    v=max(0,min(1,(t-a)/(b-a)))
    return v*v*(3-2*v)
def key(t,*points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if t<=b:return x+(y-x)*ease(t,a,b)
    return points[-1][1]
def layer(w=W,h=H):return Image.new('RGBA',(w*S,h*S))
def start(im):
    global d
    d=ImageDraw.Draw(im)
def xy(x,y):return round(x*S),round(y*S)
def oval(x,y,a,b,c,k=None,r=2):
    d.ellipse((*xy(x-a,y-b),*xy(x+a,y+b)),c,k,round(r*S))
def line(p,c,w=2):
    d.line([xy(*q) for q in p],c,round(w*S),joint='curve')
    for x,y in (p[0],p[-1]):oval(x,y,w/2,w/2,c)
def poly(p,c,k=None,w=2):
    d.polygon([xy(*q) for q in p],c)
    if k:line(p+[p[0]],k,w)
def bez(p,*curves):
    out=[p]
    for a,b,z in curves:
        o=out[-1]
        for t in np.linspace(.05,1,20):
            u=1-t
            out.append(tuple(u**3*i+3*u*u*t*j+3*u*t*t*k+t**3*l for i,j,k,l in zip(o,a,b,z)))
    return out
def star(x,y,r,c):
    poly([(x+r*(.26 if i%2 else 1)*cos(i*pi/4),y+r*(.26 if i%2 else 1)*sin(i*pi/4)) for i in range(8)],c)
def blur(im,r):return im.filter(ImageFilter.GaussianBlur(S*r))
@lru_cache(None)
def hall():
    rng=random.Random(3)
    im=Image.new('RGB',(W*S,H*S),'#210f20');start(im)
    glow=layer();g=ImageDraw.Draw(glow)
    def bulb(x,y,r):
        oval(x,y,r,r,'#ffebae')
        g.ellipse((*xy(x-r*3,y-r*3),*xy(x+r*3,y+r*3)),(255,148,49,170))
    # Red velvet balcony, gilded pilasters and chandelier drops
    for x in range(0,W,4):
        v=int(33+28*cos(x*.063)+8*cos(x*.126))
        line([(x,0),(x,640)],(49+v,15+v//7,30+v//5),5)
    for x in range(-80,1100,235):
        for r,c in [(88,'#84402a'),(79,'#2d1622'),(70,'#b06c38'),(66,'#401529')]:
            oval(x,210,r,174,c)
        for i in range(-2,3):
            line([(x+i*17,90+abs(i)*26),(x+i*17,330)],'#9f5537',3)
            bulb(x+i*17,150+abs(i)*27,5)
    for x in [32,260,720,950]:
        for j in range(-6,7):
            y=154-abs(j)*11
            line([(x+12*j,0),(x+12*j,y)],'#be7646',2)
            for i in range(4):bulb(x+12*j,y-17*i,4)
    for y,w,c in [(228,79,'#240f1e'),(189,6,'#e89a54'),(202,2,'#ffbe68'),(257,8,'#8c422b'),(273,3,gold)]:
        line([(x,y+40*sin(x*.0032)) for x in range(-5,W+10,5)],c,w)
    for x in range(0,W,27):bulb(x,229+40*sin(x*.0032),4)
    for row in range(3):
        for x in range(-40,W+50,84+row*22):
            y=361+row*81+rng.randint(-23,23)
            x+=rng.randint(-20,20)
            oval(x,y+72,65,47,'#221625')
            poly([(x-25,y+34),(x+20,y+33),(x,y+87)],'#aa795b')
            oval(x,y,29+row*6,43+row*5,rng.choice(['#9b4d3a','#c3835a','#844133']))
            oval(x-6,y-22,33+row*6,27+row*4,ink)
            oval(x,y+46,17,7,ink)
            bulb(x+38,y+82,6)
            if row==2:oval(x,y+189,96,86,'#50142a',gold,4)
    im.paste((255,151,51),mask=blur(glow,13).getchannel('A'))
    im=blur(im,5)
    start(im)
    for x in [189,473,760]:
        for w,h,c in [(156,208,'#75402c'),(152,205,'#d48b48'),(146,199,'#68152e'),(135,189,'#3e1325')]:
            oval(x,754,w,h,c)
    return im
def guest(x,y,sign,turn,lady=False):
    # Both look upstage first, then turn inwards.
    skin,shade=('#e29b74','#af5541') if lady else ('#d08a5b','#934032')
    coat='#22525b' if lady else '#252238'
    oval(x,y+270,154,194,coat,ink,5)
    line([(x,y+64),(x,y+139)],shade,72)
    if not lady:
        poly([(x-73,y+109),(x,y+139),(x+67,y+109),(x,y+301)],'#fff0ce',ink,3)
        for s in [-1,1]:
            poly([(x+s*65,y+94),(x+s*106,y+149),(x+s*76,y+160),(x+s*99,y+181),(x,y+325)],'#3c3447',ink,3)
            poly([(x,y+155),(x+s*43,y+137),(x+s*40,y+176)],'#160f21')
        oval(x,y+156,10,11,'#432231')
        for j in range(3):oval(x,y+193+j*26,5,5,ink)
    else:
        oval(x,y+135,67,30,skin)
        for i in range(15):
            a=i*pi/14
            oval(x+65*cos(a),y+133+46*sin(a),6,6,cream)
    x+=sign*turn*14
    face=x+sign*(-23+turn*56)
    if lady:oval(x+31,y-109,57,53,ink,gold,3)
    oval(x,y-23,103,125,ink)
    for s in [-1,1]:
        oval(x+91*s,y+14,21,27,skin,ink,4)
        if lady:oval(x+94*s,y+44,9,12,gold)
    oval(x,y,93,113,skin,ink,4)
    oval(x,y-77,96,52,ink)
    oval(x-47,y-69,50,35,ink)
    line(bez((x-76,y-81),((x-54,y-120),(x+12,y-119),(x+26,y-105))),'#583745',6)
    for s in [-1,1]:
        a=face+s*33
        b=y-3+turn*6
        oval(a,b,19,16+turn*4,'#fff3d5',ink,2)
        oval(a+sign*(-4+turn*14),b-6+turn*10,7,10,ink)
        line([(a-14,b-28-turn*7),(a+12,b-30-turn*10)],ink,6)
        if not lady:oval(a,b,29,28,None,ink,5)
    if not lady:line([(face-5,y),(face+5,y)],ink,4)
    line([(face,y+8),(face+sign*(turn*12-6),y+26),(face-3,y+27)],shade,5)
    oval(face,y+54,13-6*turn,3+8*turn,'#602038' if lady else ink)
    if not lady:
        for s in [-1,1]:oval(face+s*15,y+42,17,7,ink)

def suit():
    oval(482,861,192,215,'#171526',ink,4)
    poly([(377,679),(469,622),(565,674),(475,865)],cream,ink,5)
    poly([(438,596),(526,584),(518,685),(475,710),(443,683)],'#b86c57',ink,3)
    for s in [-1,1]:
        poly([(478+s*63,643),(478+s*130,708),(478+s*97,721),(478+s*126,749),(478,906)],'#363046',ink,4)
        poly([(478+s*20,702),(478+s*62,650),(478+s*67,698),(478+s*39,743)],'#fff6e0','#be9074',2)
        poly([(478,713),(478+s*46,692),(478+s*42,738)],'#a31329',ink,3)
    oval(478,714,13,15,'#d82c33',ink,2)
skin='#f7af87'
@lru_cache(None)
def table():
    # Red theatre seats: only the front row backs intrude into the aisle shot.
    im=layer();start(im)
    for x,y in [(50,1094),(471,1120),(894,1094)]:
        for dx,col in [(0,ink),(7,'#b77a48'),(11,'#65132c'),(21,'#440e25'),(29,'#5b1022')]:
            d.rounded_rectangle((*xy(x-210+dx,y-150+dx),*xy(x+210-dx,1390)),radius=90*S,fill=col)
    return blur(im,6)
yy,xx=np.mgrid[:H,:720].astype('float32')
def frame(n):
    im=hall().copy();start(im)
    guest(170+(90 if STYLE==0 else 0),488+sin(n*.25)*2,1,ease(n,51,58)-.92*ease(n,61,69)*(STYLE==0))
    if STYLE!=5:guest(760-(70 if STYLE==0 else 0),496+cos(n*.19)*2,-1,ease(n,53,62),True)
    from acting import act
    act(im,(n-LOCK)/76,'hall')
    tbl=table();im.paste(tbl,mask=tbl)
    # One uninterrupted camera move, accelerating when the eyes meet the lens.
    z=key(n,(52,2.22),(57,2.18),(69,1.99),(83,2.10),(89,2.02),(100,1.62),(153,1.71))
    cx=key(n,(52,466),(64,456),(78,478),(93,476),(153,471))
    cy=key(n,(52,552),(61,551),(69,549),(81,521),(90,538),(100,591),(153,585))
    # Keep adjacent hands at the frame edge and the props above the nameplate.
    z*= [ .81,.93,.81,.90,.85,.87 ][STYLE]
    cy+= [21,13,66,12,38,20][STYLE]
    ox,oy=cx-360/z,cy-640/z
    im=im.crop((*xy(ox,oy),*xy(cx+360/z,cy+640/z))).resize((720,H),Image.Resampling.LANCZOS)
    x=xx/z+ox;y=yy/z+oy
    spot=key(n,(0,166),(12,217),(28,827),(35,776),(LOCK,477))
    sy=key(n,(0,520),(19,363),(28,497),(LOCK,611))
    rad=key(n,(0,163),(33,181),(LOCK,244))
    q=((x-spot)/rad)**2+((y-sy)/(rad*1.39))**2
    halo=np.exp(-q*1.5)
    disk=np.clip((1.135-q)*3.7,0,1)
    slope=(spot-135)/(sy+350)
    dist=abs(x-spot-(y-sy)*slope)/(rad*(y+350)/(sy+350))
    cone=np.clip((1.03-dist)*12,0,1)*np.clip((sy+13-y)/262,0,1)
    spill=cone*(.45+.55*np.clip(1-dist,0,1))
    shade=.54-.105*ease(n,40,52)+.12*ease(n,89,99)
    brightness=shade+(.958-shade)*disk+.083*halo
    edge=np.clip((xx/360-1)**2+(yy/640-1)**2,0,2)
    rgb=np.asarray(im,np.float32)
    gain=brightness*(1-.19*edge)
    color=np.array([1,.94,.80],np.float32)
    rgb=rgb*gain[:,:,None]+(spill*(51+59*np.clip((420-y)/120,0,1))+halo*4)[:,:,None]*color
    rgb+=(1-brightness[:,:,None])*np.array([1,3,18],np.float32)
    rgb+=np.random.default_rng(n).normal(0,1.55,(H,720,1)).astype('float32')
    out=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    return out
